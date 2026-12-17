"""Reproducible, dataset-bound teaching experiment. No patient inference API."""
from pathlib import Path
import argparse
import hashlib
import io
import json
import urllib.request

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
RESULTS = ROOT / "research"
REVISION = "773fc92acdd0f62b48ca283b378aa93d54618f5c"
BASE = f"https://huggingface.co/datasets/adrianrm/pneumoniamnist/resolve/{REVISION}"
SHA = {
    "train": "ea21c2ef9f38cbaa2b1009d23e3bc8837aaf4070d6a990c6ac7e140c3166d2c5",
    "val": "1d126a05f7d7f59c31956656c2da9e58c6b81ee1d4053eef4cfc1f8d5e83acf5",
    "test": "3c83ff3d8c354ad18171a17760bc39151ef1ec7ad8de17a44f87ff4cc9930867",
}


def verified(split, download=False):
    path = DATA / f"{split}.parquet"
    if download and not path.exists():
        DATA.mkdir(exist_ok=True)
        tmp = path.with_suffix(".part")
        url = f"{BASE}/{split}-all-res224/{split}-00000-of-00001.parquet"
        urllib.request.urlretrieve(url, tmp)
        if hashlib.sha256(tmp.read_bytes()).hexdigest() != SHA[split]:
            raise ValueError("Unexpected dataset revision")
        tmp.replace(path)
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA[split]:
        raise ValueError("Checksum mismatch for " + split)
    return path


def load(split):
    import pyarrow.parquet as pq
    table = pq.read_table(verified(split))
    pixels = []
    for record in table["image"]:
        with Image.open(io.BytesIO(record.as_py()["bytes"])) as image:
            if image.mode != "L" or image.size != (224, 224):
                raise ValueError("Unexpected benchmark format")
            pixels.append(np.asarray(image))
    return np.stack(pixels), np.array(table["label"].to_pylist()).ravel()


def features(images):
    # Average non-overlapping 8x8 patches. The input scale is fixed, not fitted.
    if images.ndim != 3 or images.shape[1:] != (224, 224) or images.dtype != np.uint8:
        raise ValueError("Expected an array of 224x224 grayscale benchmark images")
    return images.reshape(-1, 28, 8, 28, 8).mean(axis=(2, 4)).reshape(-1, 784) / 255


def summarize(y, score, threshold):
    pred = score >= threshold
    tn, fp, fn, tp = np.bincount(2 * y + pred, minlength=4).tolist()
    sensitivity = tp / (tp + fn)
    specificity = tn / (tn + fp)
    return dict(threshold=float(threshold), tn=tn, fp=fp, fn=fn, tp=tp,
                sensitivity=sensitivity, specificity=specificity,
                balanced_accuracy=(sensitivity + specificity) / 2)


def train():
    import sklearn
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import roc_auc_score
    from threadpoolctl import threadpool_limits

    x, y = load("train")
    vx, vy = load("val")
    digests = lambda rows: {hashlib.sha256(row).digest() for row in rows}
    seen = digests(x)
    val_hashes = digests(vx)
    # Audit found repeated pixels in the upstream split. Keep the validation
    # and test sets intact. Remove train/validation overlap and repeat train rows.
    train_counts = np.bincount(y).tolist()
    unique = {}
    for i, image in enumerate(x):
        digest = hashlib.sha256(image).digest()
        if digest not in val_hashes:
            unique.setdefault(digest, i)
    keep = list(unique.values())
    x, y = x[keep], y[keep]
    x, vx = features(x), features(vx)
    with threadpool_limits(limits=1):
        model = LogisticRegression(class_weight="balanced", max_iter=2000, C=0.1, tol=1e-7)
        model.fit(x, y)
        validation = model.predict_proba(vx)[:, 1]
        # Freeze the threshold before reading test images. Prefer 0.5 in a tie.
        candidates = [summarize(vy, validation, t) for t in np.arange(1, 100) / 100]
        best = max(candidates, key=lambda r: (r["balanced_accuracy"], -abs(r["threshold"] - .5)))
        tx, ty = load("test")
        test_hashes = digests(tx)
        scores = model.predict_proba(features(tx))[:, 1]
    result = summarize(ty, scores, best["threshold"])
    rng = np.random.default_rng(42)
    auc = []
    for _ in range(1000):
        idx = rng.integers(0, len(ty), size=len(ty))
        auc.append(roc_auc_score(ty[idx], scores[idx]))
    result.update(roc_auc=float(roc_auc_score(ty, scores)),
                  auc_interval=np.quantile(auc, [.025, .975]).tolist())
    report = {
        "source": BASE, "sha256": SHA, "sklearn": sklearn.__version__,
        "original_train_counts": train_counts,
        "unique_test_images": len(test_hashes),
        "unique_validation_images": len(val_hashes),
        "counts_normal_pneumonia": [np.bincount(labels).tolist() for labels in (y, vy, ty)],
        "shared_pixel_hashes": {"train_val": len(seen & val_hashes),
                                "train_test": len(seen & test_hashes),
                                "val_test": len(val_hashes & test_hashes)},
        "validation": best, "test": result,
        "sweep": [summarize(ty, scores, t) for t in np.arange(1, 100) / 100],
    }
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "metrics.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    params = dict(weights=model.coef_[0].tolist(), bias=float(model.intercept_[0]),
                  threshold=best["threshold"], test_sha256=SHA["test"])
    (RESULTS / "weights.json").write_text(json.dumps(params, allow_nan=False) + "\n")
    print({k: v for k, v in report.items() if k != "sweep"})


def benchmark():
    """Only verified test cases enter the viewer's ML path."""
    params = json.loads((RESULTS / "weights.json").read_text())
    if params["test_sha256"] != SHA["test"]:
        raise ValueError("Incompatible benchmark")
    images, labels = load("test")
    logits = features(images) @ params["weights"] + params["bias"]
    return images, labels, 1 / (1 + np.exp(-logits)), params["threshold"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("task", choices=("samples", "train", "reproduce"))
    task = parser.parse_args().task
    if task in ("samples", "reproduce"):
        for split in (["test"] if task == "samples" else SHA):
            verified(split, download=True)
    if task != "samples":
        train()

import json
import unittest
from unittest.mock import patch
import numpy as np
import pneumonia as model


class ResearchTests(unittest.TestCase):
    def test_pool(self):
        pixels = np.zeros((1, 224, 224), dtype=np.uint8)
        pixels[0, :8, :8] = 255
        result = model.features(pixels)
        self.assertEqual(result.shape, (1, 784))
        self.assertEqual(result[0, 0], 1)
        self.assertEqual(result.sum(), 1)
        with self.assertRaises(ValueError):
            model.features(pixels.astype(float))

    def test_threshold_inclusive(self):
        result = model.summarize(np.array([0, 1]), np.array([.3, .4]), .4)
        self.assertEqual(result["balanced_accuracy"], 1)

    def test_reject_unknown_data(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as folder, patch.object(model, "DATA", Path(folder)):
            (model.DATA / "test.parquet").write_bytes(b"other file")
            with self.assertRaises(ValueError):
                model.verified("test")

    def test_sweep(self):
        report = json.loads((model.RESULTS / "metrics.json").read_text())
        last = 624
        for row in report["sweep"]:
            self.assertEqual(row["tp"] + row["fn"], 390)
            self.assertEqual(row["tn"] + row["fp"], 234)
            self.assertLessEqual(row["tp"] + row["fp"], last)
            last = row["tp"] + row["fp"]

    @unittest.skipUnless((model.DATA / "test.parquet").exists(), "download test split for integration check")
    def test_saved_model(self):
        _, labels, scores, threshold = model.benchmark()
        actual = model.summarize(labels, scores, threshold)
        expected = json.loads((model.RESULTS / "metrics.json").read_text())["test"]
        for key, value in actual.items():
            self.assertEqual(value, expected[key])

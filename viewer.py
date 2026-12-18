"""Local-only Streamlit viewer. The upload path is deliberately separate from ML."""
import io
import json

import numpy as np
import pydicom
import streamlit as st
from pydicom.uid import CTImageStorage, ExplicitVRLittleEndian, ImplicitVRLittleEndian

from demo import phantom
from pneumonia import DATA, RESULTS, benchmark
from TDM2 import window_image

st.set_page_config(page_title="Imagerie · Laboratoire", layout="wide")
st.caption("GÉNIE BIOMÉDICAL   /   IMAGERIE   •   USAGE PÉDAGOGIQUE")
st.title("Imagerie et apprentissage automatique")
st.warning("Prototype de recherche. Aucun diagnostic. Utilisez uniquement des données fictives ou anonymisées.")
mode = st.radio("Espace", ["Radiographies · modèle", "Scanner · DICOM"], horizontal=True)


def read_ct(payload):
    ds = pydicom.dcmread(io.BytesIO(payload))
    if ds.file_meta.TransferSyntaxUID not in (ExplicitVRLittleEndian, ImplicitVRLittleEndian):
        raise ValueError
    if (ds.SOPClassUID != CTImageStorage or ds.Modality != "CT"
            or ds.PhotometricInterpretation != "MONOCHROME2" or ds.SamplesPerPixel != 1
            or int(getattr(ds, "NumberOfFrames", 1)) != 1 or ds.BitsAllocated != 16
            or not 1 <= ds.Rows <= 2048 or not 1 <= ds.Columns <= 2048
            or len(ds.PixelData) != 2 * ds.Rows * ds.Columns):
        raise ValueError
    slope, intercept = float(ds.RescaleSlope), float(ds.RescaleIntercept)
    if not np.isfinite([slope, intercept]).all() or slope == 0:
        raise ValueError
    return ds.pixel_array, slope, intercept


if mode.startswith("Scanner"):
    st.subheader("Fenêtrage d’une coupe TDM")
    st.caption("Aucune prédiction sur les fichiers importés. Le modèle a été entraîné sur des radiographies.")
    upload = st.file_uploader("Coupe DICOM locale · CT monochrome 16 bits non compressée, 10 Mo maximum", type=["dcm"])
    if upload:
        try:
            if upload.size > 10_000_000:
                raise ValueError
            pixels, slope, intercept = read_ct(upload.getvalue())
        except Exception:
            st.error("Fichier illisible ou format non pris en charge. Vérifiez le type et les paramètres de la coupe.")
            st.stop()
    else:
        st.caption("Objet de démonstration synthétique")
        pixels, slope, intercept = phantom(), 1, -1024
    left, right = st.columns([1, 1])
    with right:
        c = st.slider("Centre (HU)", -1000, 1000, 40)
        w = st.slider("Largeur (HU)", 1, 4000, 160)
        view, hu = window_image(pixels, c, w, intercept, slope, rescale=True)
        st.metric("Intervalle affiché", f"{c-w/2:g} à {c+w/2:g} HU")
        st.caption("La plage affichée change avec les curseurs. Les valeurs originales restent inchangées.")
        st.write(f"Coupe entière · min {hu.min():.1f} HU · max {hu.max():.1f} HU")
    left.image(view, width="stretch")
    st.stop()

report = json.loads((RESULTS / "metrics.json").read_text())
test = report["test"]
st.subheader("PneumoniaMNIST · Radiographies pédiatriques")
st.caption("Régression logistique · 4 682 images d’entraînement · 524 de validation · 624 de test")
a, b, c, d = st.columns(4)
a.metric("AUC ROC", f"{test['roc_auc']:.3f}")
b.metric("Sensibilité", f"{test['sensitivity']:.1%}")
c.metric("Spécificité", f"{test['specificity']:.1%}")
d.metric("Seuil de validation", f"{test['threshold']:.2f}")
st.caption("Évaluation sur le jeu de test au seuil fixé sur la validation. Le score ne mesure pas un risque individuel.")


@st.cache_data(show_spinner=False)
def cases(file_time, model_time):
    return benchmark()


if (DATA / "test.parquet").exists():
    try:
        images, labels, scores, threshold = cases((DATA / "test.parquet").stat().st_mtime_ns,
                                                  (RESULTS / "weights.json").stat().st_mtime_ns)
    except (ValueError, OSError):
        st.error("Échantillons incompatibles. Vérifiez les fichiers du banc d’essai.")
        st.stop()
    left, right = st.columns([1, 1.4])
    with right:
        pred = scores >= threshold
        groups = {"Toutes les images": np.ones(len(labels), dtype=bool),
                  "Faux positifs": pred & (labels == 0), "Faux négatifs": ~pred & (labels == 1)}
        group = st.selectbox("Sélection au seuil de validation", list(groups))
        indices = np.flatnonzero(groups[group])
        if len(indices) == 0:
            st.info("Aucun exemple dans cette catégorie. Sélectionnez un autre groupe.")
        else:
            index = int(indices[0]) if len(indices) == 1 else int(indices[st.slider("Exemple", 1, len(indices), 1, key=f"case-{group}") - 1])
            names = ["normal", "pneumonie"]
            st.metric("Score du modèle", f"{scores[index]:.4f}")
            st.write(f"Classe prédite **{names[int(pred[index])]}** · Référence **{names[labels[index]]}**")
            if pred[index] != labels[index]:
                st.warning("Erreur de classification sur cet exemple.")
    if len(indices):
        left.image(images[index], caption=f"PneumoniaMNIST · test #{index} · 224 × 224 pixels", width=320)
else:
    st.info("Pour explorer les images de test, lancez python pneumonia.py samples puis rechargez la page.")

st.divider()
st.subheader("Que change le seuil de décision ?")
value = st.slider("Seuil exploratoire (%)", 1, 99, int(round(test["threshold"] * 100)))
row = report["sweep"][value - 1]
a, b, c, d = st.columns(4)
for col, label, key in zip([a,b,c,d], ["Vrais positifs", "Faux positifs", "Faux négatifs", "Vrais négatifs"], ["tp","fp","fn","tn"]):
    col.metric(label, row[key])
st.caption("Ce réglage explore les compromis du jeu de test. Il ne modifie ni le modèle ni le seuil de référence.")
st.markdown("[PneumoniaMNIST](https://medmnist.com/) · Yang et al. (2023), données sources de Kermany et al. (2018) · CC BY 4.0 · images redimensionnées.")

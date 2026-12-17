"""Exemple numérique reproductible, sans données de patient."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from TDM2 import window_image


def phantom():
    y, x = np.mgrid[-128:128, -128:128]
    radius = np.hypot(x, y)
    hu = np.where(radius < 115, 35, -1000)
    hu[(radius > 104) & (radius < 112)] = 850
    for angle, value in zip(np.arange(6) * np.pi / 3, [-750, -90, 0, 25, 60, 450]):
        hu[np.hypot(x - 67*np.cos(angle), y - 67*np.sin(angle)) < 21] = value
    return (hu + 1024).astype(np.uint16)


def main():
    pixels = phantom()
    fig, axes = plt.subplots(1, 3, figsize=(10, 4.1), facecolor="#10283a")
    for ax, (center, width) in zip(axes, [(0, 2000), (40, 160), (400, 1200)]):
        view, _ = window_image(pixels, center, width, -1024, 1, rescale=True)
        ax.imshow(view, cmap="gray", vmin=0, vmax=255)
        ax.set_title(f"Centre {center}  ·  Largeur {width}", color="#b7ede2", pad=10)
        ax.axis("off")
    fig.suptitle("Même objet synthétique, trois fenêtres en HU", color="white", fontsize=16)
    fig.subplots_adjust(top=0.78, bottom=0.04, left=0.02, right=0.98, wspace=0.06)
    fig.savefig(Path(__file__).with_name("fenetrage.png"), dpi=140)
    plt.close(fig)


if __name__ == "__main__":
    main()

"""Part 4 (analyzer-angle series) and part 5 (computed color vs photo)."""
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

FOLDER = Path(__file__).parent  # put data and photos next to this script

# EDIT: part 5, three patches: (label, spectrum CSV, photo)
PATCHES = [
    ("Patch 1", "patch1.csv", "patch1.png"),
    ("Patch 2", "patch2.csv", "patch2.png"),
    ("Patch 3", "patch3.csv", "patch3.png"),
]

# EDIT: part 4, two favorites: (your actual angle, spectrum CSV, photo)
ANGLES = (0, 18, 36, 54, 72, 90)
SERIES = {
    name: [(a, f"{name}_{a}.csv", f"{name}_{a}.png") for a in ANGLES]
    for name in ("fav1", "fav2")
}


def load_spectrum(filename):
    """Visible wavelengths and dark-subtracted counts from a one-capture CSV."""
    with open(FOLDER / filename, newline="", encoding="utf-8-sig") as f:
        delimiter = "\t" if "\t" in f.readline() else ","
        f.seek(0)
        rows = list(csv.DictReader(f, delimiter=delimiter))
    if len({r["capture_id"] for r in rows}) != 1:
        raise ValueError(f"{filename} should hold exactly one capture")
    wl = np.array([float(r["wavelength_nm"]) for r in rows])
    counts = np.array([float(r["intensity_counts"]) for r in rows])
    dark_text = rows[0].get("optical_dark_mean_counts")
    dark = float(dark_text) if dark_text else counts.min()
    visible = (wl >= 380) & (wl <= 780)
    order = np.argsort(wl[visible])
    return wl[visible][order], np.clip(counts[visible][order] - dark, 0, None)


def photo_color(filename):
    img = plt.imread(FOLDER / filename)[..., :3].astype(float)
    if img.max() > 1:
        img /= 255
    h, w = img.shape[:2]
    center = img[2 * h // 5: 3 * h // 5, 2 * w // 5: 3 * w // 5]
    return np.median(center.reshape(-1, 3), axis=0)


def swatch(ax, color, title):
    ax.imshow([[color]])
    ax.set_title(f"{title}\n" + str(tuple(int(v) for v in np.round(color * 255))), fontsize=9)
    ax.axis("off")


def lobe(wl, mu, left, right):
    return np.exp(-0.5 * ((wl - mu) / np.where(wl < mu, left, right)) ** 2)


def to_srgb(wl, intensity):
    # CIE 1931 color-matching curves (Wyman-Sloan-Shirley fit)
    x = (1.056 * lobe(wl, 599.8, 37.9, 31.0) + 0.362 * lobe(wl, 442.0, 16.0, 26.7)
         - 0.065 * lobe(wl, 501.1, 20.4, 26.2))
    y = 0.821 * lobe(wl, 568.8, 46.9, 40.5) + 0.286 * lobe(wl, 530.9, 16.3, 31.1)
    z = 1.217 * lobe(wl, 437.0, 11.8, 36.0) + 0.681 * lobe(wl, 459.0, 26.0, 13.8)
    xyz = np.array([np.trapezoid(intensity * c, wl) for c in (x, y, z)])

    matrix = np.array([[3.2406, -1.5372, -0.4986],
                       [-0.9689, 1.8758, 0.0415],
                       [0.0557, -0.2040, 1.0570]])
    rgb = np.clip(matrix @ xyz, 0, None)
    rgb = rgb / rgb.max()
    return np.where(rgb <= 0.0031308, 12.92 * rgb, 1.055 * rgb ** (1 / 2.4) - 0.055)


def compare_patches():
    fig, axes = plt.subplots(len(PATCHES), 3, figsize=(11, 3 * len(PATCHES)),
                             width_ratios=[3, 1, 1], squeeze=False)
    for row, (label, data_file, photo_file) in zip(axes, PATCHES):
        wl, counts = load_spectrum(data_file)
        spec = counts / counts.max()
        row[0].plot(wl, spec, color="black")
        row[0].set(title=label, xlabel="Wavelength (nm)", ylabel="Normalized intensity")
        swatch(row[1], to_srgb(wl, spec), "Computed")
        swatch(row[2], photo_color(photo_file), "Photo")
    fig.tight_layout()
    fig.savefig(FOLDER / "part5_comparison.png", dpi=200)


def plot_series(name, shots):
    fig = plt.figure(figsize=(11, 8))
    grid = fig.add_gridspec(3, len(shots), height_ratios=[3, 1, 1])
    top = fig.add_subplot(grid[0, :])
    spectra = [load_spectrum(data_file) for _, data_file, _ in shots]
    # One common scale, so intensity changes between angles stay visible
    highest = max(counts.max() for _, counts in spectra)
    shades = plt.cm.viridis(np.linspace(0, 0.9, len(shots)))

    for i, ((angle, _, photo_file), (wl, counts)) in enumerate(zip(shots, spectra)):
        top.plot(wl, counts / highest, color=shades[i], label=f"{angle}°")
        swatch(fig.add_subplot(grid[1, i]), to_srgb(wl, counts / highest), f"{angle}° computed")
        swatch(fig.add_subplot(grid[2, i]), photo_color(photo_file), f"{angle}° photo")

    top.set(title=name, xlabel="Wavelength (nm)", ylabel="Relative intensity")
    top.legend(title="Analyzer angle")
    fig.tight_layout()
    fig.savefig(FOLDER / f"part4_{name}.png", dpi=200)


if __name__ == "__main__":
    compare_patches()
    for name, shots in SERIES.items():
        plot_series(name, shots)
    plt.show()

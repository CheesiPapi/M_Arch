"""Birefringence lab: spectra -> sRGB, compared with photos.

Completed version.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

# EDIT: (label, spectrum file, photo file) for your three patches
PATCHES = [
    ("red", "red.txt", "red.jpg"),
    ("green", "green.txt", "green.jpg"),
    ("blue", "blue.txt", "blue.jpg"),
]


def load_spectrum(path):
    """Read two numeric columns (wavelength in nm, intensity); skip header lines."""
    rows = []
    for line in Path(path).read_text(errors="ignore").splitlines():
        parts = line.replace(",", " ").split()
        try:
            rows.append((float(parts[0]), float(parts[1])))
        except (ValueError, IndexError):
            continue
    if not rows:
        raise ValueError(f"No numeric data found in {path}")
    wl, intensity = np.array(rows).T
    visible = (wl >= 380) & (wl <= 780)
    return wl[visible], intensity[visible]


def lobe(wl, mu, s_left, s_right):
    """Gaussian with a different width on each side of its peak."""
    s = np.where(wl < mu, s_left, s_right)
    return np.exp(-0.5 * ((wl - mu) / s) ** 2)


def color_matching(wl):
    """CIE 1931 x, y, z curves (Wyman-Sloan-Shirley 2013 analytic fit)."""
    x = (1.056 * lobe(wl, 599.8, 37.9, 31.0) + 0.362 * lobe(wl, 442.0, 16.0, 26.7)
         - 0.065 * lobe(wl, 501.1, 20.4, 26.2))
    y = 0.821 * lobe(wl, 568.8, 46.9, 40.5) + 0.286 * lobe(wl, 530.9, 16.3, 31.1)
    z = 1.217 * lobe(wl, 437.0, 11.8, 36.0) + 0.681 * lobe(wl, 459.0, 26.0, 13.8)
    return x, y, z


def normalize(intensity):
    # Subtract the baseline (detector dark offset), then scale the peak to 1.
    # If you took a dark spectrum, subtracting that is better than the minimum.
    shifted = intensity - intensity.min()
    return shifted / shifted.max()


def spectrum_to_xyz(wl, intensity):
    # Weight the spectrum by each color-matching curve and integrate.
    return np.array([np.trapezoid(intensity * bar, wl) for bar in color_matching(wl)])


def xyz_to_linear_rgb(xyz):
    # Standard XYZ -> linear sRGB matrix (D65 white point).
    matrix = np.array([[ 3.2406, -1.5372, -0.4986],
                       [-0.9689,  1.8758,  0.0415],
                       [ 0.0557, -0.2040,  1.0570]])
    rgb = np.clip(matrix @ xyz, 0, None)  # out-of-gamut negatives -> 0
    return rgb / rgb.max()                # brightest channel -> 1


def gamma_encode(linear):
    # Piecewise sRGB curve: linear near black, power law elsewhere.
    return np.where(linear <= 0.0031308,
                    12.92 * linear,
                    1.055 * linear ** (1 / 2.4) - 0.055)


def photo_color(path):
    """Median color of the central part of a photo, as values from 0 to 1."""
    img = plt.imread(path)[..., :3].astype(float)
    if img.max() > 1:
        img /= 255
    h, w = img.shape[:2]
    center = img[2 * h // 5: 3 * h // 5, 2 * w // 5: 3 * w // 5]
    return np.median(center.reshape(-1, 3), axis=0)


def main():
    fig, axes = plt.subplots(len(PATCHES), 3, figsize=(11, 3 * len(PATCHES)),
                             width_ratios=[3, 1, 1], squeeze=False)
    for row, (label, spec_file, photo_file) in zip(axes, PATCHES):
        wl, raw = load_spectrum(spec_file)
        spec = normalize(raw)
        rgb = gamma_encode(xyz_to_linear_rgb(spectrum_to_xyz(wl, spec)))

        row[0].plot(wl, spec, color="black")
        row[0].set(title=label, xlabel="Wavelength (nm)", ylabel="Normalized intensity")
        row[1].imshow([[rgb]])
        row[1].set_title("Computed: " + ", ".join(f"{v:.2f}" for v in rgb), fontsize=9)
        row[2].imshow([[photo_color(photo_file)]])
        row[2].set_title("Photo")
        row[1].axis("off")
        row[2].axis("off")

    fig.tight_layout()
    fig.savefig("color_comparison.png", dpi=200)
    plt.show()


if __name__ == "__main__":
    main()

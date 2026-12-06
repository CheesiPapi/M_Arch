"""Birefringence lab: spectra -> sRGB, compared with photos.

File loading and plot setup are done for you. Fill in the four TODOs.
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
    # TODO 1: return the spectrum scaled so its maximum is 1.
    # Think: what should happen to the detector's dark offset first?
    raise NotImplementedError("TODO 1: normalize")


def spectrum_to_xyz(wl, intensity):
    # TODO 2: X is the integral of intensity * xbar over wavelength; same for Y, Z.
    # Useful: color_matching(wl), np.trapezoid(values, wl) (np.trapz on old NumPy)
    # Return np.array([X, Y, Z]).
    raise NotImplementedError("TODO 2: spectrum_to_xyz")


def xyz_to_linear_rgb(xyz):
    # TODO 3: build the 3x3 XYZ -> sRGB matrix from Appendix 2.A and apply it (@).
    # Then handle values below 0, and scale so the largest channel is 1.
    raise NotImplementedError("TODO 3: xyz_to_linear_rgb")


def gamma_encode(linear):
    # TODO 4: apply the piecewise sRGB gamma curve to each channel.
    # Useful: np.where(condition, if_true, if_false)
    raise NotImplementedError("TODO 4: gamma_encode")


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

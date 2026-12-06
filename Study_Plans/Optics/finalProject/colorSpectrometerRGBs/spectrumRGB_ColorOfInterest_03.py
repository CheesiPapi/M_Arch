import csv
import sys
from pathlib import Path

import numpy as np
print("\n")
path = Path(sys.argv[1] if len(sys.argv) > 1 else r"D:\Coding\M_Arch\Study_Plans\Optics\finalProject\ColorOfInterest_03.csv")

# Read the file, whether it is tab- or comma-separated
with open(path, newline="", encoding="utf-8-sig") as f:
    delimiter = "\t" if "\t" in f.readline() else ","
    f.seek(0)
    rows = list(csv.DictReader(f, delimiter=delimiter))

# Keep separate spectra separate, in case one file holds several
spectra = {}
for row in rows:
    key = (row["capture_id"], row["sample_label"], row["spectrum_type"])
    spectra.setdefault(key, []).append(row)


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


output = Path(__file__).with_name("spectrumColors.txt")

for (capture, label, kind), data in spectra.items():
    wl = np.array([float(r["wavelength_nm"]) for r in data])
    counts = np.array([float(r["intensity_counts"]) for r in data])

    # Subtract the dark level; fall back to the minimum if it is blank
    dark_text = data[0].get("optical_dark_mean_counts")
    dark = float(dark_text) if dark_text else counts.min()

    visible = (wl >= 380) & (wl <= 780)
    order = np.argsort(wl[visible])
    wl = wl[visible][order]
    intensity = np.clip(counts[visible][order] - dark, 0, None)

    if intensity.size == 0 or intensity.max() <= 0:
        print(f"Skipping {label} ({kind}): no visible signal above dark")
        continue

    peak = wl[np.argmax(intensity)]
    r, g, b = np.round(to_srgb(wl, intensity / intensity.max()) * 255).astype(int)
    line = (f"{path.stem} | {label} | {kind} | capture {capture}: "
            f"\nsRGB ({r}, {g}, {b})  Hex #{r:02X}{g:02X}{b:02X}  peak {peak:.1f} nm  "
            f"max counts {counts.max():.0f}  dark {dark:.0f}\n")
    print(line)
    with open(output, "a") as f:
        f.write(line + "\n")

output = Path(__file__).with_name("spectrumColors.txt")
with open(output, "a") as f:
    f.write(line + "\n")

print("Wrote to:", output.resolve())
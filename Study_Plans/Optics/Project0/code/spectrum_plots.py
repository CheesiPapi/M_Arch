import numpy as np
import matplotlib.pyplot as plt
from PIL import Image, ImageOps
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

def extract_profile(path, y_frac, x_frac, flip=True):
    """Crop a horizontal strip using fractional coordinates (0.0 to 1.0)
    so it works regardless of image resolution."""
    img = np.array(ImageOps.exif_transpose(Image.open(BASE_DIR / path).convert("RGB")))
    h, w, _ = img.shape
    strip = img[int(h*y_frac[0]):int(h*y_frac[1]), int(w*x_frac[0]):int(w*x_frac[1]), :]
    
    # Luminance average across rows
    gray = 0.299 * strip[:, :, 0] + 0.587 * strip[:, :, 1] + 0.114 * strip[:, :, 2]
    profile = gray.mean(axis=0)
    if flip:
        profile = profile[::-1]  # Flip 700->400 nm to 400->700 nm
    
    # Normalize 0 to 1
    profile = (profile - profile.min()) / (profile.max() - profile.min() + 1e-9)
    wl = np.linspace(400, 700, len(profile))
    return wl, profile

# Fractional crop boxes [y_min, y_max], [x_min, x_max] tuned to your 3 images
wl_cfl, y_cfl = extract_profile("20261130_222304.jpg", (0.31, 0.36), (0.00, 0.19))
wl_led, y_led = extract_profile("20261130_222500.jpg", (0.43, 0.47), (0.01, 0.21))
wl_las, y_las = extract_profile("Screenshot 2026-11-30 225511.png", (0.31, 0.42), (0.08, 0.40))

# --- Publication-Quality Stacked Plot ---
fig, axes = plt.subplots(3, 1, figsize=(8, 6.5), sharex=True)

# 1. Fluorescent (CFL)
axes[0].plot(wl_cfl, y_cfl, color="#1f77b4", lw=1.8)
axes[0].fill_between(wl_cfl, y_cfl, alpha=0.15, color="#1f77b4")
axes[0].set_title("Fluorescent Bulb (Discrete Atomic & Phosphor Lines)", fontweight="bold", loc="left")
for line, lbl in [(436, "Hg 436"), (546, "Hg 546"), (611, "Eu 611")]:
    axes[0].axvline(line, color="gray", ls="--", lw=1, alpha=0.7)
    axes[0].text(line + 4, 0.82, lbl, fontsize=8, color="dimgray")

# 2. White LED
axes[1].plot(wl_led, y_led, color="#ff7f0e", lw=1.8)
axes[1].fill_between(wl_led, y_led, alpha=0.15, color="#ff7f0e")
axes[1].set_title("White LED (Blue Diode Peak + Broad Yellow Phosphor)", fontweight="bold", loc="left")
axes[1].axvline(450, color="gray", ls="--", lw=1, alpha=0.7)
axes[1].text(454, 0.82, "InGaN ~450 nm", fontsize=8, color="dimgray")

# 3. Green Laser
axes[2].plot(wl_las, y_las, color="#2ca02c", lw=1.8)
axes[2].fill_between(wl_las, y_las, alpha=0.15, color="#2ca02c")
axes[2].set_title("Green Laser (Monochromatic Stimulated Emission)", fontweight="bold", loc="left")
axes[2].axvline(532, color="gray", ls="--", lw=1, alpha=0.7)
axes[2].text(536, 0.82, "532 nm", fontsize=8, color="dimgray")

for ax in axes:
    ax.set_ylabel("Norm. Intensity")
    ax.set_ylim(-0.05, 1.1)
    ax.grid(alpha=0.3)

axes[2].set_xlabel("Approximate Wavelength (nm)", fontweight="bold")
axes[2].set_xlim(400, 700)

plt.tight_layout()
plt.savefig("spectral_fingerprints.png", dpi=300)
plt.show()
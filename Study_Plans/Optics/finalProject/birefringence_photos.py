"""Birefringence lab, photos only: patch colors and color vs analyzer angle."""
import matplotlib.pyplot as plt
import numpy as np

# EDIT: your photo filenames
PATCHES = {"red": "red.jpg", "green": "green.jpg", "blue": "blue.jpg"}

# EDIT: for each favorite patch, (analyzer angle in degrees, photo)
SERIES = {
    "favorite 1": [(a, f"fav1_{a}.jpg") for a in (0, 18, 36, 54, 72, 90)],
    "favorite 2": [(a, f"fav2_{a}.jpg") for a in (0, 18, 36, 54, 72, 90)],
}


def photo_color(path):
    """Median color of the central fifth (each direction), values 0 to 1."""
    img = plt.imread(path)[..., :3].astype(float)
    if img.max() > 1:
        img /= 255
    h, w = img.shape[:2]
    center = img[2 * h // 5: 3 * h // 5, 2 * w // 5: 3 * w // 5]
    return np.median(center.reshape(-1, 3), axis=0)


def plot_patches():
    fig, axes = plt.subplots(1, len(PATCHES), figsize=(2.5 * len(PATCHES), 3), squeeze=False)
    for ax, (name, path) in zip(axes[0], PATCHES.items()):
        rgb = photo_color(path)
        ax.imshow([[rgb]])
        ax.set_title(f"{name}\nRGB " + ", ".join(str(round(v * 255)) for v in rgb), fontsize=10)
        ax.axis("off")
    fig.tight_layout()
    fig.savefig("patch_colors.png", dpi=200)


def plot_series(name, shots):
    angles = [a for a, _ in shots]
    colors = np.array([photo_color(p) for _, p in shots])

    fig, (top, bottom) = plt.subplots(2, 1, figsize=(8, 6), height_ratios=[1, 3])
    top.imshow([colors])
    top.set_xticks(range(len(angles)), [f"{a}°" for a in angles])
    top.set_yticks([])
    top.set_title(name)

    for i, (channel, color) in enumerate([("R", "red"), ("G", "green"), ("B", "blue")]):
        bottom.plot(angles, colors[:, i] * 255, "o-", color=color, label=channel)
    bottom.set(xlabel="Analyzer angle (degrees)", ylabel="Pixel value (0-255)")
    bottom.legend()
    fig.tight_layout()
    fig.savefig(name.replace(" ", "_") + ".png", dpi=200)


if __name__ == "__main__":
    plot_patches()
    for name, shots in SERIES.items():
        plot_series(name, shots)
    plt.show()

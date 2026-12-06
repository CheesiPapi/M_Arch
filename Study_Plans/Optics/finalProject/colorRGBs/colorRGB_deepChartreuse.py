import sys

import numpy as np
from PIL import Image
from pathlib import Path

path = sys.argv[1] if len(sys.argv) > 1 else r"D:\Coding\M_Arch\Study_Plans\Optics\finalProject\pictures\colorsOfInterest\deepChartreuse.png"

img = np.array(Image.open(path).convert("RGB"))
h, w, _ = img.shape

# middle fifth of the width and height
center = img[2*h//5 : 3*h//5, 2*w//5 : 3*w//5]
r, g, b = np.median(center.reshape(-1, 3), axis=0).astype(int)

print(f"\n{Path(path).stem}: RGB: ({r}, {g}, {b})")
print(f"Scaled 0-1: ({r/255:.3f}, {g/255:.3f}, {b/255:.3f})")
print(f"Hex: #{r:02X}{g:02X}{b:02X}")

line = f"{Path(path).stem}: RGB ({r}, {g}, {b})  Hex #{r:02X}{g:02X}{b:02X}"
print(line)
line += f"  Scaled ({r/255:.3f}, {g/255:.3f}, {b/255:.3f})"

output = Path(__file__).with_name("colors.txt")
with open(output, "a") as f:
    f.write(line + "\n")

print("Wrote to:", output.resolve())
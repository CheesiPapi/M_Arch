import math
import re
from pathlib import Path

pathColors = Path(r"D:\Coding\M_Arch\Study_Plans\Optics\finalProject\colorRGBs\colors.txt")
pathSpecColors = Path(r"D:\Coding\M_Arch\Study_Plans\Optics\finalProject\colorSpectrometerRGBs\spectrumColors.txt")

THRESHOLD = 175  # max RGB distance (0 = identical, about 441 = black vs white)

# Six hex digits standing alone, or right after "#" or "Hex"
HEX_PATTERN = re.compile(r"(?:(?<=Hex)|(?<![\w.]))#?([0-9A-Fa-f]{6})(?!\w|\.\d)")


def read_colors(path):
    """Return a list of (line_number, hex_code)."""
    found = []
    with open(path, encoding="utf-8-sig") as f:
        for number, line in enumerate(f, start=1):
            for code in HEX_PATTERN.findall(line):
                found.append((number, code.upper()))
    return found


def hex_to_rgb(code):
    return tuple(int(code[i:i + 2], 16) for i in (0, 2, 4))


def main():
    colors = read_colors(pathColors)
    spec = read_colors(pathSpecColors)
    print(f"Found {len(colors)} colors in {pathColors.name}")
    print(f"Found {len(spec)} colors in {pathSpecColors.name}\n")

    matches = []
    for line_a, a in colors:
        for line_b, b in spec:
            distance = math.dist(hex_to_rgb(a), hex_to_rgb(b))
            if distance <= THRESHOLD:
                matches.append((distance, line_a, a, line_b, b))

    for distance, line_a, a, line_b, b in sorted(matches):
        print(f"{pathColors.name} line {line_a}: #{a}  <->  "
              f"{pathSpecColors.name} line {line_b}: #{b}  (distance {distance:.1f})")

    print(f"\n{len(matches)} similar pairs")


if __name__ == "__main__":
    main()
import re
import csv
import sys
import numpy as np
from pathlib import Path

# "Hex", optional space, optional #, then exactly six hex digets
HEX_PATTERN = re.compile(r"Hex\s*#?([0-9A-Fa-f]{6})\b")

pathColors = Path(r"D:\Coding\M_Arch\Study_Plans\Optics\finalProject\colorRGBs\colors.txt")
pathSpecColors = Path(r"D:\Coding\M_Arch\Study_Plans\Optics\finalProject\colorSpectrometerRGBs\spectrumColors.txt")

with open(pathColors, newline="", encoding="utf-8-sig") as f:
    delimiter = "\t" if "\t" in f.readline() else ","
    f.seek(0)
    rowsColors = list(csv.DictReader(f, delimiter=delimiter))

with open(pathSpecColors, newline="", encoding="utf-8-sig") as f:
    delimiter = "\t" if "\t" in f.readline() else ","
    f.seek(0)
    rowsSpecColors = list(csv.DictReader(f, delimiter=delimiter))



outputColors = Path(__file__).with_name("colors.txt")
outputSpecColors = Path(__file__).with_name("spectrumColors.txt")
print(HEX_PATTERN.findall(outputColors.resolve(), f": Hex {}")) # ['FF8800]
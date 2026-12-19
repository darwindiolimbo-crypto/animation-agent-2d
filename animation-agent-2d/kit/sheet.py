#!/usr/bin/env python3
"""Contact sheet: python3 sheet.py <dir_with_jpgs> <out.jpg> [cols]"""
import sys, glob
from PIL import Image, ImageDraw
d, out = sys.argv[1], sys.argv[2]; cols = int(sys.argv[3]) if len(sys.argv) > 3 else 4
files = sorted(glob.glob(f"{d}/*.jpg") + glob.glob(f"{d}/*.png"))
if not files: sys.exit("no images in " + d)
tw = 270; th = int(tw * 16 / 9); rows = -(-len(files) // cols)
sheet = Image.new('RGB', (cols * tw, rows * th), (20, 20, 24))
for i, fp in enumerate(files):
    im = Image.open(fp).convert('RGB').resize((tw, th)); ImageDraw.Draw(im).text((8, 6), fp.split('/')[-1], fill=(255, 255, 255))
    sheet.paste(im, ((i % cols) * tw, (i // cols) * th))
sheet.save(out, quality=88); print("wrote", out, f"({len(files)} stills)")

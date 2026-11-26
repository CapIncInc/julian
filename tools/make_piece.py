import os
import urllib.request

import numpy as np
from PIL import Image, ImageFilter

Image.MAX_IMAGE_PIXELS = None

URL = "https://www.dropbox.com/scl/fi/ywdqipxzw35opcpbbsbth/Scan-3.jpg?rlkey=lspx2z12c3pl63zy3qyc8cvji&st=48j17vi8&dl=1"

os.makedirs("bilder", exist_ok=True)
if not os.path.exists("/tmp/scan.jpg"):
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req) as r, open("/tmp/scan.jpg", "wb") as f:
        f.write(r.read())

im = Image.open("/tmp/scan.jpg").convert("L")
a = np.array(im)
h, w = a.shape

# sudda bort skanningslinjer
dark = a < 160
rows_line = np.where(dark.mean(axis=1) > 0.55)[0]
cols_line = np.where(dark.mean(axis=0) > 0.55)[0]
a[rows_line, :] = 255
a[:, cols_line] = 255
a[a > 244] = 255

# granser for teckningen
small = Image.fromarray(a).resize((900, round(900 * h / w)), Image.LANCZOS).filter(ImageFilter.MedianFilter(5))
sa = np.array(small) < 180
cols = np.where(sa.sum(axis=0) > 2)[0]
rows = np.where(sa.sum(axis=1) > 2)[0]

s = w / 900
pad_in = int(w * 0.02)
box = (max(0, int(cols.min() * s) - pad_in), max(0, int(rows.min() * s) - pad_in),
       min(w, int((cols.max() + 1) * s) + pad_in), min(h, int((rows.max() + 1) * s) + pad_in))

fig = Image.fromarray(a).crop(box)
fw, fh = fig.size
pad = int(max(fw, fh) * 0.055)
canvas = Image.new("L", (fw + pad * 2, fh + pad * 2), 255)
canvas.paste(fig, (pad, pad))

MAX_H = 3600
if canvas.height > MAX_H:
    canvas = canvas.resize((round(canvas.width * MAX_H / canvas.height), MAX_H), Image.LANCZOS)
    canvas = canvas.filter(ImageFilter.UnsharpMask(radius=1.2, percent=40, threshold=2))

canvas.convert("RGB").save("bilder/verk.png", "PNG", optimize=True)
print("klar", canvas.size)

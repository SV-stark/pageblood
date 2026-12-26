"""Differential visual regression check: pageblood vs MuPDF (pymupdf).

Usage:
    python scripts/diff_mupdf.py <pageblood_exe> <input.pdf> [dpi]
"""
import os
import subprocess
import sys
import tempfile
import pymupdf
from PIL import Image


def compare_pngs(pb_path: str, mu_path: str) -> tuple[float, float, int]:
    a = Image.open(pb_path).convert("RGB")
    b = Image.open(mu_path).convert("RGB")
    w = min(a.width, b.width)
    h = min(a.height, b.height)
    pa = list(a.crop((0, 0, w, h)).getdata())
    pb = list(b.crop((0, 0, w, h)).getdata())
    n = len(pa)
    if n == 0:
        return 0.0, 100.0, 0
    total_err = 0
    close_px = 0
    for (r1, g1, b1), (r2, g2, b2) in zip(pa, pb):
        d = abs(r1 - r2) + abs(g1 - g2) + abs(b1 - b2)
        total_err += d
        if d <= 24:  # avg <= 8/channel tolerance for AA differences
            close_px += 1
    mae = total_err / (n * 3.0)
    pct_match = (close_px / n) * 100.0
    return mae, pct_match, n


def main() -> int:
    if len(sys.argv) < 3:
        print("usage: python scripts/diff_mupdf.py <pageblood_exe> <input.pdf> [dpi]")
        return 2
    pb_exe = sys.argv[1]
    pdf_path = sys.argv[2]
    dpi = int(sys.argv[3]) if len(sys.argv) >= 4 else 144

    with tempfile.TemporaryDirectory() as td:
        pb_png = os.path.join(td, "pb.png")
        mu_png = os.path.join(td, "mu.png")
        subprocess.run([pb_exe, pdf_path, pb_png, str(dpi)], check=True, stdout=subprocess.DEVNULL)
        doc = pymupdf.open(pdf_path)
        doc[0].get_pixmap(dpi=dpi).save(mu_png)
        doc.close()
        mae, pct, n = compare_pngs(pb_png, mu_png)
        print(f"{os.path.basename(pdf_path)}: pixels={n} MAE={mae:.2f}/255 match(<=8/ch)={pct:.2f}%")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

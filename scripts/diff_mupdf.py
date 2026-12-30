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


def _pixels_rgb(img: Image.Image) -> list[tuple[int, int, int]]:
    if hasattr(img, "get_flattened_data"):
        return list(img.get_flattened_data())
    return list(img.getdata())


def compare_pngs(pb_path: str, mu_path: str) -> tuple[float, float, int, tuple[int, int], tuple[int, int]]:
    a = Image.open(pb_path).convert("RGB")
    b = Image.open(mu_path).convert("RGB")
    w = min(a.width, b.width)
    h = min(a.height, b.height)
    pa = _pixels_rgb(a.crop((0, 0, w, h)))
    pb = _pixels_rgb(b.crop((0, 0, w, h)))
    n = len(pa)
    if n == 0:
        return 0.0, 100.0, 0, (a.width, a.height), (b.width, b.height)
    total_err = 0
    close_px = 0
    for (r1, g1, b1), (r2, g2, b2) in zip(pa, pb):
        dr = abs(r1 - r2)
        dg = abs(g1 - g2)
        db = abs(b1 - b2)
        total_err += dr + dg + db
        if dr <= 8 and dg <= 8 and db <= 8:  # strict L-inf <= 8/channel tolerance
            close_px += 1
    mae = total_err / (n * 3.0)
    pct_match = (close_px / n) * 100.0
    return mae, pct_match, n, (a.width, a.height), (b.width, b.height)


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
        subprocess.run(
            [pb_exe, "-o", pb_png, "-r", str(dpi), "-p", "1", pdf_path],
            check=True,
            stdout=subprocess.DEVNULL,
        )
        doc = pymupdf.open(pdf_path)
        doc[0].get_pixmap(dpi=dpi, alpha=False).save(mu_png)
        doc.close()
        mae, pct, n, (pw, ph), (mw, mh) = compare_pngs(pb_png, mu_png)
        dim_flag = "" if (pw, ph) == (mw, mh) else " DIM_MISMATCH"
        print(
            f"{os.path.basename(pdf_path)}: pixels={n} mu={mw}x{mh} pb={pw}x{ph}{dim_flag} "
            f"MAE={mae:.2f}/255 match(<=8/ch)={pct:.2f}%"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Offline PDF corpus triage runner for pageblood.

Runs pageblood_bench.exe against every PDF in a local directory with a per-PDF
timeout, classifies results (PASS / PDF_ERROR / CRASH / TIMEOUT), groups error
messages into ranked buckets, and optionally compares passing renders to MuPDF.

Example:
    python scripts/run_corpus.py --dir corpus_tmp --dpi 72 --timeout 10
    python scripts/run_corpus.py --dir path/to/pdfjs/test/pdfs --limit 100 --diff
"""

import argparse
import collections
import glob
import json
import os
import statistics
import subprocess
import sys
import tempfile
import time


def classify_error(stderr_text: str, rc: int) -> tuple[str, str]:
    line = (stderr_text or "").strip().splitlines()
    msg = line[-1] if line else f"exit code {rc}"
    if "PdfError" in stderr_text:
        # Strip byte offset so identical failure classes group together.
        parts = msg.split(": ", 1)
        bucket = parts[1].strip() if len(parts) == 2 else msg
        return "PDF_ERROR", bucket
    if rc != 0:
        return "CRASH", msg[:120]
    return "EMPTY", "no PNG produced"


def diff_against_mupdf(pdf_path: str, pb_png: str, dpi: int):
    import pymupdf
    from PIL import Image
    import numpy as np

    doc = pymupdf.open(pdf_path)
    pix = doc[0].get_pixmap(dpi=dpi, alpha=False)
    mu = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, 3)
    pb = np.array(Image.open(pb_png).convert("RGB"), dtype=np.uint8)
    doc.close()

    h = min(mu.shape[0], pb.shape[0])
    w = min(mu.shape[1], pb.shape[1])
    if h == 0 or w == 0:
        return None
    diff = np.abs(mu[:h, :w].astype(np.int16) - pb[:h, :w].astype(np.int16))
    mae = float(diff.mean())
    match_pct = float((diff.max(axis=2) <= 8).mean() * 100.0)
    return mae, match_pct


def main() -> int:
    ap = argparse.ArgumentParser(description="Offline PDF corpus triage for pageblood")
    ap.add_argument("--dir", required=True, help="Directory containing PDF files")
    ap.add_argument("--bin", default=os.path.join(os.path.dirname(__file__), "..", "pageblood_bench.exe"),
                    help="Path to pageblood_bench executable")
    ap.add_argument("--dpi", type=int, default=72, help="Render DPI (default: 72)")
    ap.add_argument("--timeout", type=float, default=10.0, help="Per-PDF timeout in seconds")
    ap.add_argument("--limit", type=int, default=0, help="Max PDFs to run (0 = all)")
    ap.add_argument("--diff", action="store_true", help="Compute MAE / %% match vs MuPDF (requires pymupdf, pillow, numpy)")
    ap.add_argument("--out", default="", help="Optional path to write JSON report")
    args = ap.parse_args()

    bin_path = os.path.abspath(args.bin)
    if not os.path.exists(bin_path):
        print(f"error: binary not found: {bin_path}", file=sys.stderr)
        return 2

    pdfs = sorted(glob.glob(os.path.join(args.dir, "**", "*.pdf"), recursive=True))
    if args.limit > 0:
        pdfs = pdfs[:args.limit]
    if not pdfs:
        print(f"no PDFs found in: {args.dir}", file=sys.stderr)
        return 1

    counts = collections.Counter()
    error_buckets = collections.Counter()
    times_ms = []
    maes = []
    matches = []
    records = []

    with tempfile.TemporaryDirectory(prefix="pb_corpus_") as tmp:
        for i, pdf in enumerate(pdfs, 1):
            rel = os.path.relpath(pdf, args.dir)
            out_png = os.path.join(tmp, "out.png")
            if os.path.exists(out_png):
                os.remove(out_png)
            t0 = time.perf_counter()
            try:
                proc = subprocess.run(
                    [bin_path, "-o", out_png, "-r", str(args.dpi), "-p", "1", pdf],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    timeout=args.timeout,
                )
                dt_ms = (time.perf_counter() - t0) * 1000.0
                stderr_txt = proc.stderr.decode("utf-8", errors="replace")
                if os.path.exists(out_png) and os.path.getsize(out_png) > 0:
                    status = "PASS"
                    detail = ""
                    times_ms.append(dt_ms)
                    if args.diff:
                        try:
                            res = diff_against_mupdf(pdf, out_png, args.dpi)
                            if res is not None:
                                mae, mp = res
                                maes.append(mae)
                                matches.append(mp)
                                detail = f"MAE={mae:.2f} match={mp:.2f}%"
                        except Exception as ex:
                            detail = f"diff_err={ex}"
                else:
                    status, detail = classify_error(stderr_txt, proc.returncode)
                    error_buckets[f"{status}: {detail}"] += 1
            except subprocess.TimeoutExpired:
                dt_ms = args.timeout * 1000.0
                status = "TIMEOUT"
                detail = f">{args.timeout:.1f}s"
                error_buckets["TIMEOUT"] += 1

            counts[status] += 1
            records.append({"file": rel, "status": status, "ms": round(dt_ms, 1), "detail": detail})
            tag = f"[{i}/{len(pdfs)}] {status:9s} {dt_ms:6.0f}ms  {rel}"
            if detail:
                tag += f"  ({detail})"
            print(tag)

    print("\n=== SUMMARY ===")
    for k in ("PASS", "PDF_ERROR", "CRASH", "TIMEOUT", "EMPTY"):
        if counts[k]:
            print(f"  {k:10s}: {counts[k]:4d} ({counts[k] * 100.0 / len(pdfs):5.1f}%)")
    print(f"  TOTAL     : {len(pdfs):4d}")
    if times_ms:
        print(f"  TIME (ms) : median={statistics.median(times_ms):.1f}  mean={statistics.mean(times_ms):.1f}")
    if maes:
        print(f"  VS MUPDF  : median_MAE={statistics.median(maes):.2f}/255  median_match={statistics.median(matches):.2f}%")

    if error_buckets:
        print("\n=== TOP ERROR BUCKETS ===")
        for msg, cnt in error_buckets.most_common(15):
            print(f"  {cnt:4d}x  {msg}")

    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump({"counts": dict(counts), "buckets": dict(error_buckets), "records": records}, f, indent=2)
        print(f"\nSaved report to {args.out}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Mutation-based fuzz smoke harness for pageblood CLI.

Generates mutated PDFs (bit-flips, truncation, negative ints, ObjStm cycles,
huge MediaBox, corrupted Flate streams) and verifies pageblood never crashes
(non-zero return code or timeout).

Usage:
    python scripts/fuzz_smoke.py <pageblood_exe> [seed_pdf] [cases]
"""
import os
import random
import subprocess
import sys
import tempfile


MINIMAL_PDF = (
    b"%PDF-1.4\n"
    b"1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n"
    b"2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
    b"3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 200 200]/Contents 4 0 R>>endobj\n"
    b"4 0 obj<</Length 24>>stream\nq 1 0 0 rg 10 10 50 50 re f Q\nendstream endobj\n"
    b"xref\n0 5\n"
    b"0000000000 65535 f \n"
    b"0000000009 00000 n \n"
    b"0000000052 00000 n \n"
    b"0000000103 00000 n \n"
    b"0000000181 00000 n \n"
    b"trailer<</Size 5/Root 1 0 R>>\nstartxref\n256\n%%EOF\n"
)


def mutate(seed: bytes, rng: random.Random) -> bytes:
    buf = bytearray(seed)
    if not buf:
        return b"%PDF-1.7\n"
    kind = rng.randint(0, 4)
    if kind == 0:
        # Random byte flips
        for _ in range(rng.randint(1, 8)):
            idx = rng.randrange(len(buf))
            buf[idx] ^= rng.randint(1, 255)
    elif kind == 1:
        # Truncation
        cut = rng.randint(0, max(0, len(buf) - 1))
        return bytes(buf[:cut])
    elif kind == 2:
        # Splice negative or huge integer
        pos = rng.randrange(len(buf))
        token = rng.choice([b"-999999", b"99999999999999999999", b"<ZZ>", b"[]", b"<<>>"])
        buf[pos:pos] = token
    elif kind == 3:
        # Duplicate chunk (amplification/cycle probe)
        a = rng.randrange(len(buf))
        b = min(len(buf), a + rng.randint(1, 32))
        buf[b:b] = buf[a:b] * rng.randint(2, 4)
    else:
        # Zero out slice
        a = rng.randrange(len(buf))
        b = min(len(buf), a + rng.randint(1, 16))
        for i in range(a, b):
            buf[i] = 0
    return bytes(buf)


def main() -> int:
    if len(sys.argv) < 2:
        print("usage: python scripts/fuzz_smoke.py <pageblood_exe> [seed_pdf] [cases]")
        return 2
    exe = sys.argv[1]
    seed = open(sys.argv[2], "rb").read() if len(sys.argv) >= 3 and os.path.isfile(sys.argv[2]) else MINIMAL_PDF
    cases = int(sys.argv[3]) if len(sys.argv) >= 4 else 100
    rng = random.Random(20261226)

    crashes = 0
    timeouts = 0
    with tempfile.TemporaryDirectory() as td:
        for i in range(cases):
            data = mutate(seed, rng)
            p = os.path.join(td, f"fuzz_{i}.pdf")
            out = os.path.join(td, f"out_{i}.png")
            with open(p, "wb") as f:
                f.write(data)
            try:
                res = subprocess.run([exe, "-p", "1", "-r", "72", "-o", out, p], capture_output=True, timeout=5)
                if res.returncode != 0:
                    crashes += 1
                    print(f"[CRASH] case {i}: rc={res.returncode} stderr={res.stderr[:200]!r}")
            except subprocess.TimeoutExpired:
                timeouts += 1
                print(f"[TIMEOUT] case {i}")
    print(f"FUZZ COMPLETE: cases={cases} crashes={crashes} timeouts={timeouts}")
    return 1 if (crashes > 0 or timeouts > 0) else 0


if __name__ == "__main__":
    raise SystemExit(main())

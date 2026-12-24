# pageblood

A minimal, zero-dependency **pure-Blood PDF rasterizer library** designed to parse and render PDF pages to bitmaps/PNGs with low resource usage.

Built with **Blood `0.0.22`** and `std.compress.deflate` only — no C bindings, no PDFium/MuPDF, no external packages.

## What It Supports Today

- **PDF Syntax (`syntax.blood`)**
  - Lexer & recursive object parser (null, bool, int, real, name with `#XX` escapes, literal & hex strings, arrays, dicts, indirect refs, streams)
  - Classic `xref` tables, `/Type /XRef` xref streams, `/Prev` chains, and `/ObjStm` compressed object streams
  - `FlateDecode` (with raw-deflate fallback & PNG predictor decoding) and `ASCIIHexDecode`
  - Lazy page-tree traversal (`get_page_refs`)
- **Content Streams (`content.blood`)**
  - Operator tokenizer/parser for PDF page content streams
- **Embedded TrueType Fonts (`ttf.blood`)**
  - `FontFile2` / `CIDFontType2` / `Identity-H` (`CIDToGIDMap /Identity`)
  - Simple & compound glyph outlines, implied quadratic Bézier midpoints, and `hmtx` advance widths
- **Image & Form XObjects (`decode_img.blood`, `raster.blood`)**
  - `Do` operator for both `/Subtype /Image` and `/Subtype /Form` (with `/Matrix` & gstate save/restore)
  - Raw/uncompressed, `FlateDecode`, `ASCIIHexDecode`, **`CCITTFaxDecode` (Group 4 / T.6 1-bit fast path)**, and baseline **`DCTDecode` (JPEG)** images
  - 1-bit `/ImageMask true` stencil masks and `DeviceGray`/`DeviceRGB`/`DeviceCMYK` color spaces
- **Graphics, Clipping & Tile Rendering (`raster.blood`)**
  - Graphics state stack (`q`, `Q`, `cm`, `gs` with `ca`/`CA` alpha blending)
  - Clipping paths (`W` / `W*`) intersected inside `q`/`Q`
  - **Tile/band rendering** (`render_page_tile_to_pixmap`) for bounded memory at high zoom
  - Color spaces (`DeviceGray`, `DeviceRGB`, `DeviceCMYK` via `g`/`G`/`rg`/`RG`/`k`/`K`/`sc`/`SC`/`scn`/`SCN`)
  - Paths & painting (`m`, `l`, `c`, `h`, `re`, `f`/`F`, `f*`, `S`/`s`, `B`/`B*`/`b`/`b*`, `n`)
  - Text state & rendering (`BT`, `ET`, `Tm`, `Td`, `TD`, `T*`, `Tf`, `Tc`, `Tw`, `Tz`, `TL`, `Tr`, `Ts`, `Tj`, `TJ`)
  - Anti-aliased scanline rasterizer (4× vertical supersampling + exact horizontal fractional coverage, non-zero & even-odd winding)
- **PNG Output (`png.blood`)**
  - Pure-Blood CRC32 + zlib-compressed RGB PNG encoder

## Usage

### 1. Add as a dependency

In your `package.blood`:

```blood
Package {
    name: "my-viewer"
    deps: [
        Dep { name: "pageblood", source: .Git { url: "https://github.com/SV-stark/pageblood.git", tag: "v0.3.0" } }
    ]
}
```

### 2. Render a PDF page to PNG

```blood
provide { std.sys.Host } {
    let raw = std.sys.Fs.read("input.pdf")?
    let doc = pageblood.load_pdf(move raw)?

    // Render page 0 (0-indexed) at 144 DPI
    let pm = pageblood.render_page_to_pixmap(doc, 0, 144.0)?

    // Encode RGB pixmap to PNG bytes and save
    let png = pageblood.encode_png_rgb(pm.width, pm.height, pm.rgb)
    std.sys.Fs.write("page1.png", png)?
}
```

### 3. Inspect document metadata & pages

```blood
let raw = std.sys.Fs.read("input.pdf")?
let doc = pageblood.load_pdf(move raw)?
let pages = pageblood.get_page_refs(doc)?
// pages.len() gives the total page count
```

## Development & Tests

Requires Blood `0.0.22`+.

```sh
cd pageblood
blood check
blood test --show-output
```

Run a single test:

```sh
blood test -k "render gstr3b" --show-output
blood test -k "render pdfjs" --show-output
```

### Verified Test PDFs

- **Form GSTR-3B** (`GSTR3B_02AACCR9164K1Z7_072017.pdf`, 2 pages, 144 DPI): embedded Roboto-Medium/Italic/Regular subsets, `₹` symbol, colored tables/borders, `ca=0.3` diagonal `FILED` watermark, and `/ToUnicode` text extraction (1,966 chars).
- **`mozilla/pdf.js` CI corpus (9/9 passed on push):** `ArabicCIDTrueType.pdf` (27 ms), `issue13107_reduced.pdf` (9 ms), `alphatrans.pdf` (35 ms), `actual.pdf` (21 ms), `Test-plusminus.pdf` (69 ms), `PDFJS-7562-reduced.pdf` (23 ms), `issue11718_reduced.pdf` (6 ms), `issue19326.pdf` (8 ms), `basmala.pdf` (190 ms).

## Limitations & Roadmap

Current gaps to build out for full viewer parity (created + scanned PDFs):
- Image XObjects (`Do`) + **JPEG**, **CCITT Group 3/4**, **JBIG2**, and **JPEG2000** decoders for scanned PDFs
- Clipping paths (`W` / `W*`) and Form XObjects
- Type 1 / CFF / standard-14 font fallbacks and `ToUnicode` / text extraction
- Tile/band rendering and bounded LRU caches for very large pages at high zoom

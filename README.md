# pageblood

[![PDF.js Corpus Test](https://github.com/SV-stark/pageblood/actions/workflows/pdfjs-corpus.yml/badge.svg)](https://github.com/SV-stark/pageblood/actions/workflows/pdfjs-corpus.yml)
[![GitHub Pages (WASM)](https://github.com/SV-stark/pageblood/actions/workflows/pages.yml/badge.svg)](https://sv-stark.github.io/pageblood/)
[![Release](https://img.shields.io/github/v/release/SV-stark/pageblood)](https://github.com/SV-stark/pageblood/releases)
[![pdf.js Corpus](https://img.shields.io/badge/pdf.js%20corpus-99.5%25%20(0%20crashes)-brightgreen)](https://github.com/SV-stark/pageblood/actions/workflows/pdfjs-corpus.yml)
[![PyMuPDF Corpus](https://img.shields.io/badge/PyMuPDF%20corpus-100%25%20(198%2F198)-brightgreen)](https://github.com/pymupdf/PyMuPDF)
[![Blood](https://img.shields.io/badge/Blood-0.0.23-red)](https://github.com/anomalyco/blood)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

A minimal, **zero-dependency pure-Blood PDF parser, text extractor, and software rasterizer**. Built with Blood `0.0.23` and `std.compress.deflate` only — no C bindings, no PDFium/MuPDF, and no external runtime dependencies.

**[Try the live browser viewer (100% client-side WebAssembly) →](https://sv-stark.github.io/pageblood/)**

---

## Highlights

- **Battle-Tested Compatibility:** **`198 / 198` (`100%`)** on `pymupdf/PyMuPDF`'s test corpus (`0` errors, `0` timeouts, `0` crashes) and **`1,110 / 1,116` (`99.5%`)** valid unencrypted PDFs in the `mozilla/pdf.js` test corpus (`0` crashes, median `~73 ms`).
- **Pure Blood & Zero FFI:** Memory-safe core library with no C/C++ dependencies or JavaScript engine surface.
- **Native & WebAssembly:** Runs on desktop/CLI and compiles to **~512 KB WASM** (`wasm32-unknown-unknown`) for zero-upload browser viewing via an off-main-thread Web Worker.
- **Bounded-Memory Tile Rendering:** Direct RGB8 and RGBA8 tile/band rendering with a byte-budgeted `PdfSession` cache.
- **Digital & Scanned PDFs:** Embedded TrueType outlines, ASCII vector stroke fallback for unembedded Standard-14/Type 1/CFF fonts, baseline JPEG (fast table-driven IDCT), and packed 1-bit CCITT Group 3/4 fast path.
- **Browser Text Selection:** CTM-aware text spans, character-level bounding boxes, search, hit-testing, and top-down JSON export for selectable HTML text overlays.

---

## Capabilities

| Subsystem | Supported Features |
| :--- | :--- |
| **Syntax & Recovery** | Lexer & recursive object parser; classic `xref` tables, `/Type /XRef` streams, `/Prev` chains, `/ObjStm` object streams; `repair_xref` fallback for broken `startxref`; lazy page-tree traversal and inherited page attributes (`/Resources`, `/MediaBox`, `/CropBox`, `/Rotate`); **ISO 32000-1 §7.5.6 incremental PDF writer (`writer.blood`)**. |
| **Stream Filters** | `FlateDecode` (raw-deflate fallback + PNG predictors), `ASCIIHexDecode`, `ASCII85Decode`, `RunLengthDecode`, `LZWDecode` (`/EarlyChange`). |
| **Color Spaces** | `DeviceGray`, `DeviceRGB`, `DeviceCMYK`, `Indexed` palette expansion, `tint_transform_linear`, plus `CalGray`, `CalRGB`, `Lab`, `ICCBased`, `Separation`, and `DeviceN` handling. |
| **Images** | Raw/Flate/ASCIIHex images, `CCITTFaxDecode` (Group 4 / T.6, Group 3 1D, `decode_ccitt_g3_2d`), baseline `DCTDecode` (JPEG 4:2:0 / 4:2:2 / 4:4:4 with table-driven `idct_8x8` + DC fast path), `is_progressive_jpeg` detector, Image XObject **`/SMask` soft-mask compositing** (incl. `JPXDecode` `/SMask` dispatch), 1-bit `/ImageMask`, bilinear sampling. Includes `JBIG2Decode` (segment parser, MMR bridge, stateful MQ decoder, arithmetic generic/symbol-dict/refinement regions) and `JPXDecode` (JP2/J2K codestream parser, Tier-2 tag trees, EBCOT Tier-1 bitplane decoder, RCT/ICT, 2D 5-3 & 9-7 inverse DWT). |
| **Fonts & Text** | Embedded TrueType (`FontFile2`, `CIDFontType2`, `Identity-H`, indirect `/DescendantFonts`, `cmap` Format 4 & 12, non-identity `/CIDToGIDMap`, real PDF `/Widths` & `/W` metrics); **TrueType bytecode hinting VM (`tt_hint.blood`)**; **CFF (`FontFile3`) Type 2 charstring rendering**; **Type 1 (`FontFile`) eexec decryptor & charstring decoder (`type1.blood`)**; `WinAnsiEncoding` & `MacRomanEncoding`; ASCII vector stroke fallback (`stroke_font.blood`); **CTL bidi/Arabic shaping/Indic matra reordering (`shaping.blood`)**; `/ToUnicode` CMap extraction, CTM-aware `TextSpan` & `TextChar` bounding boxes, `search_page_text`, `hit_test_text_spans`, JSON exports (text spans, outlines, links). |
| **Graphics & Compositing** | `q`/`Q`/`cm`/`gs` graphics state stack (`ca`/`CA` alpha, `/BM` blend mode, `/SMask` ref); all 16 PDF blend modes + `blend_group_composite` (Form `/Group << /S /Transparency >>` offscreen compositing); **linear-space (gamma 2.0) AA blending**; Form XObjects (`/Matrix` + `/BBox` clip); annotation `/AP` normal appearance rendering (`/Rect`/`/BBox` scaling, `/AS` state); Type 2 axial, Type 3 radial, & Type 4 Gouraud mesh stream decoder (`mesh_shading.blood`); `TilingPatternInfo` parser; dashed strokes (`d`), projecting square line caps (`J = 2`), **round/bevel line joins (`j = 1/2`)**, `ClipMask` 8-bit coverage masks, **unified single-pass analytic 256-level AA** (non-zero & even-odd `f*`), and `display_list.blood` IR with early bbox culling. |
| **Encryption** | Pure-Blood MD5 (wrapping 32-bit add), **SHA-256 (FIPS 180-4)**, RC4 (40/128-bit), FIPS-197 AES-128/256 CBC decryption (PKCS#7 unpadding), Rev 2/3/4 key derivation, **V5/R5/R6 SHA-256 & Algorithm 2.B key derivation** wired into `parse_security_handler`, and **password-aware stream decryption** (`PdfDoc.password`). |
| **Output & Web Viewer** | Direct RGB8/RGBA8 pixmaps, pure-Blood CRC32 + zlib PNG encoder (`encode_png_rgb`), and **`~512 KB` WebAssembly viewer (`docs/index.html` + `docs/worker.js`)** running in a Web Worker with continuous lazy multi-page scroll (`IntersectionObserver`), interactive password modal + password-aware rendering (`*_pw`), TOC sidebar, clickable links, in-page search highlighting, selectable text layer, Fit-Width, Rotate, Print, Save, and GitHub shortcut. |

---

## Quick Start

### 1. Add as a dependency

In your `package.blood`:

```blood
Package {
    name: "my-viewer"
    deps: [
        Dep {
            name: "pageblood"
            source: .Git { url: "https://github.com/SV-stark/pageblood.git", tag: "v0.9.0" }
        }
    ]
}
```

### 2. Render a PDF page to PNG

```blood
provide { std.sys.Host } {
    let raw = std.sys.Fs.read("input.pdf")?
    let doc = pageblood.load_pdf(move raw)?
    let pm = pageblood.render_page_to_pixmap(doc, 0, 144.0)?
    let png = pageblood.encode_png_rgb(pm.width, pm.height, pm.rgb)
    std.sys.Fs.write("page1.png", png)?
}
```

### 3. Bounded-memory RGBA8 tile rendering (`PdfSession`)

```blood
provide { std.sys.Host } {
    let raw = std.sys.Fs.read("input.pdf")?
    let (session, is_encrypted) = pageblood.open_session_with_password(move raw, 32 * 1024 * 1024, "")?
    let pages = pageblood.session_page_count(session)
    let (w_pt, h_pt) = pageblood.session_page_size(session, 0)?
    let tile = pageblood.session_render_tile_rgba(session, 0, 144.0, 0, 0, 512, 512)?
}
```

### 4. Text extraction, search & browser text-layer export

```blood
let text = pageblood.extract_page_text(doc, 0)?
let spans = pageblood.extract_page_text_spans(doc, 0)?
let chars = pageblood.extract_page_text_chars(doc, 0)?
let hits = pageblood.search_page_text(doc, 0, "total")?
let json = pageblood.extract_page_text_spans_json(doc, 0)?
let outlines = pageblood.get_outlines(doc)?
let links = pageblood.get_page_links(doc, 0)?
```

### 5. Build the WebAssembly browser viewer

```sh
cd web
blood build pageblood_web.pb_render_page_into --target wasm32-unknown-unknown --emit cdylib -o ../docs/pageblood.wasm
```

Serve `docs/` with any static HTTP server (or push to `main` to deploy via `.github/workflows/pages.yml`).

---

## Architecture

| File | Responsibility |
| :--- | :--- |
| `syntax.blood` | Lexer, object parser, xref/xref-stream/`/ObjStm`, filter chains, `repair_xref`, page tree |
| `content.blood` | PDF content-stream operator tokenizer & parser |
| `colorspace.blood` | Color space parsing, evaluation, and `Indexed` palette expansion |
| `decode_img.blood` | CCITT G4/G3 1D, baseline JPEG (`idct_8x8`), and raw image unpacking |
| `jbig2_jpx.blood` | JBIG2 segment parser + MMR bridge, MQ arithmetic decoder, JPX header & 5-3 inverse DWT |
| `ttf.blood` | Embedded TrueType outline parser, `cmap` Format 4/12, `hmtx`, Standard-14 width approximation |
| `cff.blood` | CFF INDEX parser & Type 2 charstring interpreter |
| `type1.blood` | Type 1 eexec & charstring decryptor + outline decoder |
| `encoding.blood` | `WinAnsiEncoding` & `MacRomanEncoding` tables and Standard-14 fallback helpers |
| `stroke_font.blood` | Pure-Blood ASCII vector stroke glyph fallback for unembedded fonts |
| `blend.blood` | All 16 PDF blend mode equations (ISO 32000-1 §11.3.5) |
| `shading.blood` | Type 0/2/3 interpolation functions and Type 2 axial / Type 3 radial shadings |
| `mesh_shading.blood` | Gouraud triangle rasterizer, Type 4 mesh stream decoder, and tiling pattern parser |
| `display_list.blood` | Display-list IR, early bbox culling replay, and fast horizontal span blitter |
| `crypto.blood` | MD5, SHA-256, RC4, AES-128/256 CBC, Standard Security Handler key derivation & decryption |
| `writer.blood` | ISO 32000-1 §7.5.6 incremental PDF update writer |
| `raster.blood` | Graphics state, unified analytic AA rasterizer, `ClipMask`, caps, `/SMask`, `/AP` annotations, `PdfSession` |
| `text.blood` | `/ToUnicode` CMaps, CTM-aware spans/chars, real `/Widths` & `/W`, search, hit-testing, JSON export, outlines, links |
| `png.blood` | Pure-Blood CRC32 + zlib RGB PNG encoder |
| `web/` | Thin `@export` WASM wrapper (keeps core `pageblood` package 100% zero-FFI) |
| `docs/index.html` | Static GitHub Pages browser viewer (TOC, links, search, selectable text layer, GitHub link) |
| `scripts/diff_mupdf.py` | Differential pixel-accuracy regression script against MuPDF |

---

## Development & Testing

Requires **Blood `0.0.23`+**.

```sh
blood check
blood test --show-output
```

The test suite covers stream filters, XRef repair, color spaces, standard encodings, blend modes, MD5/RC4 cryptography, CFF Type 2 charstrings, JPX/MQ/IDWT primitives, vector stroke glyphs, dashed strokes, polygon clipping, `/SMask` compositing, RTL/Indic script detection, text spans/chars/JSON/search/hit-testing, RGBA8 tile caching, and end-to-end digital and scanned PDF rendering.

---

## Performance Comparison

Desktop GUI launch and memory benchmark on Windows opening a 15-page, `0.43 MB` PDF (1 cold run + 3 warm runs per viewer, polling for `MainWindowHandle != 0` every `15 ms`, settled RAM summed across child processes after `1.0–1.2 s`):

| Viewer | Binary Size | Cold Launch | Warm Median | Warm Runs | Working Set RAM | Private RAM | Processes |
| :--- | ---: | ---: | ---: | --- | ---: | ---: | ---: |
| **`pageblood_gui.exe`** | **`1.90 MB`** | `1,028 ms` | `737 ms` | `564 / 737 / 825 ms` | **`79.7 MB`** | **`86.5 MB`** | `1` |
| **SumatraPDF** | `10.56 MB` | `360 ms` | **`240 ms`** | `234 / 240 / 243 ms` | `216.3 MB` | `137.3 MB` | `1` |
| **Adobe Acrobat DC** | `6.12 MB`* | `2,277 ms` | `1,759 ms` | `1,620 / 1,759 / 1,847 ms` | `224.7 MB` | `147.2 MB` | `2` |

*\*Acrobat's `6.12 MB` is the `Acrobat.exe` launcher only; the full install relies on shared DLLs/runtimes.*

- **`5.6×` smaller binary** than SumatraPDF (`1.90 MB` vs `10.56 MB`).
- **`2.7×` less RAM** than SumatraPDF (`79.7 MB` vs `216.3 MB` Working Set) and **`2.8×` less RAM** than Adobe Acrobat DC (`224.7 MB`).
- **`2.4×` faster launch** than Adobe Acrobat DC (`737 ms` vs `1,759 ms` warm median).

---

## Roadmap & Known Limitations

- **Fonts & Hinting:** Full `ToUnicode` → `shape_codepoints_ctl` glyph rendering for Indic/Arabic, full `glyf`/`fpgm`/`prep` TrueType bytecode extraction, Standard-14 AFM width tables, and CFF/Type 1 subroutines (`callsubr`/`callgsubr`).
- **Advanced Codecs:** Progressive JPEG (`SOF2`) multi-scan decoding, full CCITT G3 2D reference tables, and full multi-tile/packet-header EBCOT Tier-2 JPEG 2000 & JBIG2 text/halftone regions.
- **Graphics & Color:** Full `ICCBased` TRC/matrix LUT evaluation, Type 5–7 mesh shadings & `/PatternType 1` tiling patterns inside `execute_content_stream`, non-rectangular `ClipMask` integration in `W`/`W*`, and `/SMask` luminosity mask lookup in transparency groups.
- **Performance & Security:** `display_list.blood` recording/replay wired into `PdfSession` for zero-reparse pan/zoom, removing `@derive(Copy)` from `GState`, and full AES-256 `/U`/`/O`/`/Perms` verification for PDF 1.7 V5/R5/R6.
- **UX & Editing:** Clickable internal outline destinations, full interactive AcroForm rendering, annotation authoring, and merge/split built on `writer.blood`.
- **Ecosystem:** Optional C ABI wrapper (`pageblood-c`) or `mutool draw`-compatible CLI for non-Blood apps.

---

## Contributing

Contributions are welcome! To keep the library small, fast, and safe:

1. **Pure Blood, zero FFI:** Keep core `pageblood` free of C/FFI bindings and external runtime dependencies. WebAssembly `@export` shims belong only in `web/`.
2. **Verify before opening a PR:** Run `blood check` and `blood test`, and if your change touches parsing or rendering, avoid regressions on the PDF test corpora (`scripts/run_corpus.py`).
3. **Include focused tests:** Add unit tests in `lib.blood` for bug fixes or new PDF features.
4. **Keep commits focused:** One logical change per PR, and update `CHANGELOG.md` for user-visible changes.

By submitting a pull request, you agree that your contribution will be licensed under the same [MIT License](LICENSE) that covers this project.

---

## License

This project is licensed under the [MIT License](LICENSE) — Copyright (c) 2026 SV-stark.

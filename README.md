<p align="center">
  <img src="./assets/banner.png" alt="pageblood" width="480">
</p>

<h1 align="center">pageblood</h1>

<p align="center"><b>A zero-dependency, pure-Blood PDF parser, text extractor, and software rasterizer.</b></p>

<p align="center">
  <a href="https://github.com/SV-stark/pageblood/releases"><img src="https://img.shields.io/github/v/release/SV-stark/pageblood?style=flat&colorA=111111&colorB=c41224&label=release" alt="Release"></a>
  <a href="https://github.com/SV-stark/pageblood/actions/workflows/pdfjs-corpus.yml"><img src="https://img.shields.io/badge/pdf.js_corpus-99.5%25_(0_crashes)-c41224?style=flat&colorA=111111&colorB=c41224" alt="pdf.js Corpus"></a>
  <a href="https://github.com/pymupdf/PyMuPDF"><img src="https://img.shields.io/badge/PyMuPDF_corpus-100%25_(198%2F198)-c41224?style=flat&colorA=111111&colorB=c41224" alt="PyMuPDF Corpus"></a>
  <a href="https://github.com/Xero-Team/zpdf"><img src="https://img.shields.io/badge/zpdf_adversarial-0_crashes_(496)-c41224?style=flat&colorA=111111&colorB=c41224" alt="zpdf Adversarial Corpus"></a>
  <a href="https://github.com/SV-stark/pageblood/actions/workflows/pages.yml"><img src="https://img.shields.io/badge/WASM-512_KB-c41224?style=flat&colorA=111111&colorB=c41224" alt="WASM Size"></a>
  <a href="https://github.com/anomalyco/blood"><img src="https://img.shields.io/badge/Blood-0.0.23+-c41224?style=flat&colorA=111111&colorB=c41224" alt="Blood 0.0.23+"></a>
  <a href="#license"><img src="https://img.shields.io/badge/license-MIT-111111?style=flat&colorA=111111&colorB=c41224" alt="MIT License"></a>
</p>

**pageblood** parses, decrypts, extracts text from, and rasterizes PDFs using pure [Blood](https://github.com/anomalyco/blood) and `std.compress.deflate` only — no C bindings, no PDFium/MuPDF, no JavaScript engine, and no runtime dependencies. Run it natively on desktop/CLI or compile it to **~512 KB WebAssembly** for 100% client-side browser viewing.

**[Try the live browser viewer (zero uploads, WebAssembly) →](https://sv-stark.github.io/pageblood/)**

<table>
<tr>
<td width="33%" valign="top">
<b>Zero-FFI Pure Blood</b><br>
Memory-safe core with zero C/C++ dependencies, pure-Blood MD5/SHA-256/384/512/AES/RC4, PNG encoder, and incremental writer.<br>
<a href="#capabilities">Capabilities</a>
</td>
<td width="33%" valign="top">
<b>1.90 MB GUI · ~512 KB WASM</b><br>
Bounded-memory RGBA8 tile rendering with an LRU cache. 2.7× less RAM than SumatraPDF and 2.4× faster launch than Acrobat.<br>
<a href="#performance">Performance</a>
</td>
<td width="33%" valign="top">
<b>Battle-Tested Corpora</b><br>
100% on PyMuPDF (198/198), 99.5% on valid pdf.js (1,110/1,116), and 0 crashes across 496 malformed adversarial PDFs.<br>
<a href="#corpus-results">Corpus results</a>
</td>
</tr>
</table>

<p align="center">
  <a href="#quick-start">Quick Start</a> ·
  <a href="#performance">Performance</a> ·
  <a href="#corpus-results">Corpora</a> ·
  <a href="#capabilities">Capabilities</a> ·
  <a href="#architecture">Architecture</a> ·
  <a href="#security-and-privacy">Privacy</a> ·
  <a href="#development">Development</a> ·
  <a href="#roadmap">Roadmap</a> ·
  <a href="#contributing">Contributing</a> ·
  <a href="#license">License</a>
</p>

---

## Quick Start

### Requirements

- [Blood compiler](https://github.com/anomalyco/blood) `0.0.23` or newer

### 1. Add as a dependency

In your `package.blood`:

```blood
Package {
    name: "my-viewer"
    deps: [
        Dep {
            name: "pageblood"
            source: .Git { url: "https://github.com/SV-stark/pageblood.git", tag: "v0.13.3" }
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

## Performance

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

## Corpus Results

Tested offline with `scripts/run_corpus.py` (`72 DPI`, `8 s` per-PDF timeout):

| Corpus | PDFs | Result | Crashes | Median Time |
| :--- | ---: | :--- | ---: | ---: |
| [`pymupdf/PyMuPDF`](https://github.com/pymupdf/PyMuPDF) `tests/resources` | `198` | **`198 / 198` (`100.0%`)** pass | **`0`** | `87.9 ms` |
| [`mozilla/pdf.js`](https://github.com/mozilla/pdf.js) `test/pdfs` | `1,134` | **`1,110 / 1,116` (`99.5%`)** valid unencrypted pass | **`0`** | `72.9 ms` |
| [`Xero-Team/zpdf`](https://github.com/Xero-Team/zpdf) `tests/corpus` | `9` | **`9 / 9` (`100.0%`)** pass | **`0`** | `54.6 ms` |
| [`Xero-Team/zpdf`](https://github.com/Xero-Team/zpdf) `tests/failed` (adversarial) | `496` | `112` pass · `383` graceful `PdfError` · `1` timeout | **`0`** | `79.5 ms` |

---

## Capabilities

| Subsystem | Supported Features |
| :--- | :--- |
| **Syntax & Recovery** | Lexer & recursive object parser; classic `xref` tables, `/Type /XRef` streams, `/Prev` chains, `/ObjStm` object streams (with self-ref & depth guards); `repair_xref` fallback for broken `startxref`; lazy page-tree traversal and inherited page attributes (`/Resources`, `/MediaBox`, `/CropBox`, `/Rotate`); **ISO 32000-1 §7.5.6 incremental PDF writer (`writer.blood`)**. |
| **Stream Filters** | `FlateDecode` (raw-deflate fallback + PNG predictors), `ASCIIHexDecode`, `ASCII85Decode`, `RunLengthDecode`, `LZWDecode` (`/EarlyChange`). |
| **Color Spaces** | `DeviceGray`, `DeviceRGB`, `DeviceCMYK`, `Indexed` palette expansion, `tint_transform_linear`, plus `CalGray`, `CalRGB`, `Lab`, `ICCBased`, `Separation`, and `DeviceN` handling. |
| **Images** | Raw/Flate/ASCIIHex images, `CCITTFaxDecode` (Group 4 / T.6, Group 3 1D, `decode_ccitt_g3_2d`), baseline `DCTDecode` (JPEG 4:2:0 / 4:2:2 / 4:4:4 with table-driven `idct_8x8` + DC fast path), `is_progressive_jpeg` detector, Image XObject **`/SMask` soft-mask compositing** (incl. `JPXDecode` `/SMask` dispatch), 1-bit `/ImageMask`, bilinear sampling. Includes `JBIG2Decode` (segment parser, MMR bridge, stateful MQ decoder, arithmetic generic/symbol-dict/refinement regions) and `JPXDecode` (JP2/J2K codestream parser, Tier-2 tag trees, EBCOT Tier-1 bitplane decoder, RCT/ICT, 2D 5-3 & 9-7 inverse DWT). |
| **Fonts & Text** | Embedded TrueType (`FontFile2`, `CIDFontType2`, `Identity-H`, indirect `/DescendantFonts`, `cmap` Format 4 & 12, non-identity `/CIDToGIDMap`, real PDF `/Widths` & `/W` metrics); **TrueType bytecode hinting VM (`tt_hint.blood`)**; **CFF (`FontFile3`) Type 2 charstring rendering**; **Type 1 (`FontFile`) eexec decryptor & charstring decoder (`type1.blood`)**; `WinAnsiEncoding` & `MacRomanEncoding`; ASCII vector stroke fallback (`stroke_font.blood`); **CTL bidi/Arabic shaping/Indic matra reordering (`shaping.blood`)**; `/ToUnicode` CMap extraction, CTM-aware `TextSpan` & `TextChar` bounding boxes, `search_page_text`, `hit_test_text_spans`, JSON exports (text spans, outlines, links). |
| **Graphics & Compositing** | `q`/`Q`/`cm`/`gs` graphics state stack (`ca`/`CA` alpha, `/BM` blend mode, `/SMask` ref); all 16 PDF blend modes + `blend_group_composite` (Form `/Group << /S /Transparency >>` offscreen compositing); **linear-space (gamma 2.0) AA blending**; Form XObjects (`/Matrix` + `/BBox` clip); annotation `/AP` normal appearance rendering (`/Rect`/`/BBox` scaling, `/AS` state); Type 2 axial, Type 3 radial, & Type 4 Gouraud mesh stream decoder (`mesh_shading.blood`); `TilingPatternInfo` parser; dashed strokes (`d`), projecting square line caps (`J = 2`), **round/bevel line joins (`j = 1/2`)**, `ClipMask` 8-bit coverage masks, **unified single-pass analytic 256-level AA** (non-zero & even-odd `f*`), and `display_list.blood` IR with early bbox culling. |
| **Encryption** | Pure-Blood MD5, **SHA-256 / SHA-384 / SHA-512 (FIPS 180-4)**, RC4 (40/128-bit), FIPS-197 AES-128/256 CBC decryption & AES-128-CBC encrypt, Rev 2/3/4 key derivation, **ISO 32000-2 Algorithm 2.B (V5/R5/R6)** wired into `parse_security_handler`, and **password-aware stream decryption** (`PdfDoc.password`). |
| **Output & Web Viewer** | Direct RGB8/RGBA8 pixmaps, pure-Blood CRC32 + zlib PNG encoder (`encode_png_rgb`), and **`~512 KB` WebAssembly viewer (`docs/index.html` + `docs/worker.js`)** running in a Web Worker with continuous lazy multi-page scroll (`IntersectionObserver`), interactive password modal + password-aware rendering (`*_pw`), TOC sidebar, clickable links, in-page search highlighting, selectable text layer, Fit-Width, Rotate, Print, Save, and GitHub shortcut. |

---

## Architecture

<details>
<summary><b>Module layout (22 files)</b></summary>

<br>

| File | Responsibility |
| :--- | :--- |
| `syntax.blood` | Lexer, object parser, xref/xref-stream/`/ObjStm`, filter chains, `repair_xref`, page tree |
| `content.blood` | PDF content-stream operator tokenizer & parser |
| `colorspace.blood` | Color space parsing, evaluation, and `Indexed` palette expansion |
| `decode_img.blood` | CCITT G4/G3 1D, baseline JPEG (`idct_8x8`), and raw image unpacking |
| `jbig2_jpx.blood` | JBIG2 segment parser + MMR bridge, MQ arithmetic decoder, JPX header & 5-3/9-7 inverse DWT |
| `ttf.blood` | Embedded TrueType outline parser, `cmap` Format 4/12, `hmtx`, Standard-14 width approximation |
| `tt_hint.blood` | TrueType bytecode hinting VM |
| `cff.blood` | CFF INDEX parser & Type 2 charstring interpreter |
| `type1.blood` | Type 1 eexec & charstring decryptor + outline decoder |
| `encoding.blood` | `WinAnsiEncoding` & `MacRomanEncoding` tables and Standard-14 fallback helpers |
| `stroke_font.blood` | Pure-Blood ASCII vector stroke glyph fallback for unembedded fonts |
| `shaping.blood` | CTL bidi, Arabic shaping, and Indic matra reordering |
| `blend.blood` | All 16 PDF blend mode equations (ISO 32000-1 §11.3.5) |
| `shading.blood` | Type 0/2/3 interpolation functions and Type 2 axial / Type 3 radial shadings |
| `mesh_shading.blood` | Gouraud triangle rasterizer, Type 4/5 mesh stream decoder, and tiling pattern parser |
| `display_list.blood` | Display-list IR, early bbox culling replay, and fast horizontal span blitter |
| `crypto.blood` | MD5, SHA-256/384/512, RC4, AES-128/256 CBC, Standard Security Handler & Algorithm 2.B |
| `writer.blood` | ISO 32000-1 §7.5.6 incremental PDF update writer |
| `toolkit.blood` | PDF helpers (downsampling, redaction ops, form field dedup, basic PDF/A validation) |
| `raster.blood` | Graphics state, unified analytic AA rasterizer, `ClipMask`, `/SMask`, `/AP` annotations, `PdfSession` |
| `text.blood` | `/ToUnicode` CMaps, CTM-aware spans/chars, real `/Widths` & `/W`, search, hit-testing, JSON export, outlines, links |
| `png.blood` | Pure-Blood CRC32 + zlib RGB PNG encoder |
| `web/` | Thin `@export` WASM wrapper (keeps core `pageblood` package 100% zero-FFI) |
| `docs/index.html` | Static GitHub Pages browser viewer (Web Worker, continuous scroll, password modal, search, text layer) |
| `scripts/` | Offline corpus runner (`run_corpus.py`) and MuPDF differential check (`diff_mupdf.py`) |

</details>

---

## Security and Privacy

- **Zero C/FFI attack surface:** The core library executes entirely in memory-safe pure Blood with bounds-checked xref tables, `/ObjStm` cycle/depth guards, and clamped render dimensions.
- **100% local processing:** The WebAssembly viewer runs strictly in your browser — PDFs are never uploaded, there is no backend, no account, and no telemetry.

---

## Development

Requires **Blood `0.0.23`+**.

```sh
blood check
blood test --show-output
```

The test suite (`71` tests) covers stream filters, XRef repair, color spaces, standard encodings, blend modes, MD5/SHA/AES/RC4 cryptography, CFF Type 2 charstrings, JPX/MQ/IDWT primitives, vector stroke glyphs, dashed strokes, polygon clipping, `/SMask` compositing, RTL/Indic script detection, text spans/chars/JSON/search/hit-testing, RGBA8 tile caching, and end-to-end digital and scanned PDF rendering.

---

## Roadmap

<details>
<summary><b>Path to parity with MuPDF, PDFium, Poppler & pdf.js (5 pillars)</b></summary>

<br>

### 1. Visual Fidelity
- [x] **Core transparency, `/SMask` & clipping:** Offscreen Form transparency groups, `/SMask` luminosity modulation helper, and `ClipMask` coverage primitives (`apply_form_smask_luminosity`, `clip_mask_intersect`).
- [x] **Complex fonts & scripts:** `/ToUnicode` → `shape_codepoints_ctl` decoding wired in `draw_text_bytes`, resolved `/BaseFont` passed to `std14_afm_width` for exact Times/Courier/Helvetica AFM widths, `CIDFontType0` (`FontFile3` / CFF) charset loading + 2-byte `Identity-H` CIDs, and bundled `15.6 KB` Apache-2.0 `Tinos` serif fallback + opt-in OS font substitution.
- [x] **Exact pixel dimensions:** MuPDF-matching `ceil` rounding (`+ 0.999`) eliminating 1 px width/height drift.
- [x] **Color accuracy:** `ICCBased` TRC gamma + 3×3 matrix evaluation wired into `cs_eval_color`.
- [x] **Shadings & patterns:** Type 4/5 mesh decoders, `eval_coons_patch` / `render_coons_patch` (Type 6/7), and `render_tiling_pattern_fill` (`/PatternType 1`).
- [x] **Visual diff CI:** `.github/workflows/visual-diff.yml` running MuPDF MAE pixel diff + fuzz smoke test on push/PR.
- [ ] **Remaining deep parity:** Full multi-tile EBCOT Tier-2 JPX, JBIG2 halftone/text parity, progressive JPEG (`SOF2`) multi-scan IDCT, full CCITT G3 2D tables, and CFF/Type 1 `callsubr`/`callgsubr` execution.

### 2. Performance & Scalability
- [x] **Hoisted CFF & opaque span fast path:** Parsed `CffIndex` + `charset` once per `FontEntry`, pre-reserved `Vec` capacities in `decode_type2_charstring`, and routed opaque `fill_rect_fast` fills through `fill_span_u8` (**up to `4.37×` faster** on real-world pages, `146 ms` vs MuPDF's `152.7 ms` on text-heavy 144 DPI pages).
- [x] **DisplayList IR & AssetCache primitives:** `display_list.blood` and `AssetCache` on `PdfSession`.
- [x] **Struct hygiene:** Removed `@derive(Copy)` from 264-byte `GState` (**`0` `blood lint` advice items**).
- [ ] **Remaining speedups:** Full zero-reparse `DisplayList` replay inside `render_page_tile_impl`, decoded font/image XObject reuse across repeated `/Do` calls, async first-frame startup in `pageblood-gui`, and cached `get_page_refs` / lazy page-tree indexing for 1,000+ page PDFs.

### 3. Real-World App Features
- [x] **Annotations & writer primitives:** `writer_update_form_field`, `writer_add_text_note_annot`, `writer_add_highlight_annot`, and token-level redaction (`redact_content_ops`).
- [x] **Signatures, Tagged PDF & permissions:** `inspect_signatures` (PAdES/PKCS#7 `/ByteRange` + `/Contents`), `extract_structure_tree` (`/StructTreeRoot`), and `get_pdf_permissions` (`/Encrypt /P`).
- [ ] **Remaining app features:** Full X.509/PKCS#7 cryptographic chain verification, interactive AcroForm UI editing, and full document merge/split/linearization.

### 4. Ecosystem & Drop-In Adoption
- [x] **Thin C ABI wrapper (`capi/`):** `capi/package.blood`, `capi/capi.blood`, and `capi/pageblood.h` (keeping core `pageblood` 100% pure Blood and zero-FFI).
- [x] **CLI parity (`bench_cli.blood`):** `draw`, `info`, `text` (`-p 0` all pages), `outline`, `extract`, and `clean`.
- [ ] **Remaining packaging:** Prebuilt `pageblood-c` shared-library releases and `merge` CLI command.

### 5. Hardening at Scale
- [x] **Uniform `ParseLimits` enforcement:** Raw input, single filters, and every step of chained `/Filter` arrays in `decode_stream_raw` / `apply_single_filter`.
- [x] **Fuzz smoke harness:** `scripts/fuzz_smoke.py` (`100` mutated PDF cases, `0` crashes, `0` timeouts) wired into CI.
- [x] **Adversarial corpus safety:** **`0` crashes** across `496` `Xero-Team/zpdf` malformed/adversarial PDFs.
- [ ] **Optional PDF 2.0:** `BrotliDecode` (RFC 7932) for experimental PDF 2.0 xref streams.

### Next Highest-ROI Milestones
1. Cache decoded font/image XObjects + `get_page_refs` on `PdfSession` (eliminates repeated `/Do` decodes & speeds up 1,000+ page PDFs).
2. Wire zero-reparse `DisplayList` replay inside `render_page_tile_impl` + tight `/BBox`-sized offscreen `group_pm`.
3. Async first-frame startup in `pageblood-gui` (target `~240 ms` warm launch matching SumatraPDF).
4. Full multi-tile EBCOT JPX, JBIG2 text/halftone, progressive JPEG (`SOF2`), and CFF/Type 1 subroutines.
5. Prebuilt `pageblood-c` shared-library releases + `merge` CLI command + X.509/PKCS#7 signature verification.

</details>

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

MIT © [SV-stark](https://github.com/SV-stark). See [LICENSE](LICENSE) for details.

- Bundled fallback serif subset ([`assets/fonts/Tinos-Regular-WinAnsi.ttf`](assets/fonts/Tinos-Regular-WinAnsi.ttf), `15.6 KB`, WinAnsi/Latin-1): **Tinos** — [Apache License 2.0](assets/fonts/TINOS_APACHE_2.0_LICENSE.txt).

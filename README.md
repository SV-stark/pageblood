<p align="center">
  <img src="./assets/banner.png" alt="pageblood" width="480">
</p>

<h1 align="center">pageblood</h1>

<p align="center"><b>A zero-dependency, pure-Blood PDF parser, text extractor, and software rasterizer.</b></p>

<p align="center">
  <a href="https://github.com/SV-stark/pageblood/releases"><img src="https://img.shields.io/github/v/release/SV-stark/pageblood?style=flat&colorA=111111&colorB=c41224&label=release" alt="Release"></a>
  <a href="https://github.com/SV-stark/pageblood/actions/workflows/pdfjs-corpus.yml"><img src="https://img.shields.io/badge/pdf.js_corpus-98.6%25_(0_crashes)-c41224?style=flat&colorA=111111&colorB=c41224" alt="pdf.js Corpus"></a>
  <a href="https://github.com/pymupdf/PyMuPDF"><img src="https://img.shields.io/badge/MuPDF_corpus-100%25_(199%2F199)-c41224?style=flat&colorA=111111&colorB=c41224" alt="MuPDF Corpus"></a>
  <a href="https://github.com/Xero-Team/zpdf"><img src="https://img.shields.io/badge/zpdf_adversarial-0_crashes_(505)-c41224?style=flat&colorA=111111&colorB=c41224" alt="zpdf Adversarial Corpus"></a>
  <a href="https://github.com/SV-stark/pageblood/actions/workflows/pages.yml"><img src="https://img.shields.io/badge/WASM-512_KB-c41224?style=flat&colorA=111111&colorB=c41224" alt="WASM Size"></a>
  <a href="https://github.com/anomalyco/blood"><img src="https://img.shields.io/badge/Blood-0.0.30+-c41224?style=flat&colorA=111111&colorB=c41224" alt="Blood 0.0.30+"></a>
  <a href="#license"><img src="https://img.shields.io/badge/license-MIT-111111?style=flat&colorA=111111&colorB=c41224" alt="MIT License"></a>
</p>

**pageblood** parses, decrypts, extracts text from, and rasterizes PDFs using pure [Blood](https://github.com/anomalyco/blood) (`std.compress.deflate` + official zero-FFI `brotli`, `image`, `color`, `xml`, & `regex` packages) — no C bindings, no PDFium/MuPDF, no JavaScript engine, and no native runtime dependencies. Run it natively on desktop/CLI or compile it to **~512 KB WebAssembly** for 100% client-side browser viewing.

**[Try the live browser viewer (zero uploads, WebAssembly) →](https://sv-stark.github.io/pageblood/)**

<table>
<tr>
<td width="33%" valign="top">
<b>Zero-FFI Pure Blood</b><br>
Memory-safe core with zero C/C++ dependencies, pure-Blood MD5/SHA-256/384/512/AES/RC4, `image.png_encode` PNG output, and incremental writer.<br>
<a href="#capabilities">Capabilities</a>
</td>
<td width="33%" valign="top">
<b>1.90 MB GUI · ~512 KB WASM</b><br>
Bounded-memory RGBA8 tile rendering with an LRU cache. 2.7× less RAM than SumatraPDF and 2.4× faster launch than Acrobat.<br>
<a href="#performance">Performance</a>
</td>
<td width="33%" valign="top">
<b>Battle-Tested Corpora</b><br>
100% on MuPDF (199/199, 0 HIGH >15 MAE), 98.6% overall on pdf.js (1,118/1,134, 0 timeouts), and 0 crashes across 505 adversarial PDFs.<br>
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

- [Blood compiler](https://github.com/anomalyco/blood) `0.0.30` or newer

### 1. Add as a dependency

In your `package.blood`:

```blood
Package {
    name: "my-viewer"
    deps: [
        Dep {
            name: "pageblood"
            source: .Git { url: "https://github.com/SV-stark/pageblood.git", tag: "v0.24.0" }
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

### CLI vs PyMuPDF `2.3` (MuPDF `1.28.7`) at `144 DPI`

3-run median cold CLI render + PNG encode benchmark on a multi-page technical document (`pageblood_bench.exe` **`1.01 MB`** pure Blood, zero FFI):

| Page Type | `pageblood` ms | MuPDF ms (cold Py) | Speedup | `pageblood` Peak RSS | MuPDF Peak RSS | Dimensions | `MAE / 255` | `<= 5/255` % |
| :--- | ---: | ---: | ---: | ---: | ---: | :---: | ---: | ---: |
| Cover (CFF + emblem + `ClipMask`) | **`184.5`** | `426.0` | **`2.3×`** | **`44.7 MB`** | `53.3 MB` | `905×1356` (exact) | **`2.50`** | **`89.06%`** |
| `Type0` text page | **`128.6`** | `402.7` | **`3.1×`** | **`24.1 MB`** | `59.8 MB` | `900×1332` (exact) | **`2.05`** | **`95.29%`** |
| Dense TrueType text page A | **`136.7`** | `366.0` | **`2.7×`** | **`14.9 MB`** | `52.7 MB` | `900×1332` (exact) | **`4.13`** | **`90.84%`** |
| Dense TrueType text page B | **`127.6`** | `355.2` | **`2.8×`** | **`14.7 MB`** | `52.7 MB` | `900×1332` (exact) | **`4.05`** | **`91.00%`** |

- **`2.5×–3.6×` less peak RAM** on text pages than PyMuPDF (`14.7–24.1 MB` vs `52.7–59.8 MB`).
- **Warm in-process MuPDF reference** (excluding Python + import startup): `54.3–89.7 ms` (so cold `pageblood` CLI is within `1.5×–2.35×` of warm C MuPDF).

---

### Full-Corpus Speed & RAM vs `mutool.exe 1.28.5` (`199` PDFs @ `72 DPI`)

Head-to-head cold CLI benchmark across the entire `pymupdf/PyMuPDF` `tests` corpus (`199` PDFs, page 1, `72 DPI`, `10 s` timeout, Win32 `GetProcessMemoryInfo`):

| Metric | **`pageblood_bench.exe` (`v0.21.0`)** | `mutool.exe 1.28.5` | Comparison |
| :--- | ---: | ---: | :--- |
| **Binary size** | **`1.59 MiB`** | `44.32 MiB` | **`27.8×` smaller** |
| **Success rate** | **`199 / 199`** (`0` err, `0` timeout) | `195 / 199` (`3` err, `1` timeout) | **`+4` PDFs** |
| **Time — Mean** | **`199.0 ms`** | `738.2 ms` | **`3.71×` faster** |
| **Time — Median** | **`129.8 ms`** | `651.8 ms` | **`0.19×` (`5.02×` faster)** |
| **Time — p95** | **`590.7 ms`** | `1,016.7 ms` | **`1.72×` faster** |
| **Time — Max** | **`1,773.7 ms`** | `4,724.2 ms` | **`2.66×` faster** |
| **Time — Total** | **`39.60 s`** (199 PDFs) | `143.95 s` (195 OK) | **`3.64×` faster** |
| **Peak RSS — Mean** | **`15.32 MiB`** | `14.58 MiB` | `+0.74 MiB` |
| **Peak RSS — Median** | **`12.20 MiB`** | `12.16 MiB` | **`0.98×` (lower on `102/195`)** |
| **Peak RSS — p95** | **`24.51 MiB`** | `23.29 MiB` | `+1.22 MiB` |
| **Peak RSS — Max** | **`83.10 MiB`** | `102.69 MiB` | **`19.6 MiB` lower max** |
| **Peak Commit — Mean** | **`13.85 MiB`** | `43.02 MiB` | **`3.11×` lower** |
| **Peak Commit — Median** | **`10.65 MiB`** | `40.45 MiB` | **`3.80×` lower** |

- **Faster head-to-head:** **`190 / 195` (`97.4%`)** common OK PDFs (median ratio `0.19×`).
- **Lower Peak RSS head-to-head:** **`102 / 195` (`52.3%`)** common OK PDFs (median ratio `0.98×`).
- **Visual fidelity (`v0.21.0`, `198 / 199` compared):** Mean MAE **`3.82 / 255`**, Median MAE **`2.84 / 255`**, Median match (`≤8/ch`) **`94.73%`**, `GOOD (≤5)` **`144 / 198` (`72.7%`)**, `HIGH (>15)` **`4 / 198`** (after `test_4846.pdf` CFF fix).

---

## Corpus Results

Tested offline with `scripts/run_corpus.py` (`72 DPI`, Blood `0.0.30`, `15 s` per-PDF timeout):

| Corpus | PDFs | Result | Crashes | Median Time |
| :--- | ---: | :--- | ---: | ---: |
| [`pymupdf/PyMuPDF`](https://github.com/pymupdf/PyMuPDF) `tests` | `199` | **`199 / 199` (`100.0%`)** pass · `0` `HIGH (>15)` MAE · mean `3.42 / 255` | **`0`** | `132.7 ms` |
| [`mozilla/pdf.js`](https://github.com/mozilla/pdf.js) `test/pdfs` | `1,134` | **`1,118 / 1,134` (`98.6%`)** pass · `16` `PdfError` · **`0` timeout** | **`0`** | `102.3 ms` |
| [`Xero-Team/zpdf`](https://github.com/Xero-Team/zpdf) `tests` (incl. `failed`) | `505` | **`129` pass** · `375` graceful `PdfError` · `1` timeout | **`0`** | `75.2 ms` |

---

## Capabilities

| Subsystem | Supported Features |
| :--- | :--- |
| **Syntax & Recovery** | Lexer & recursive object parser; classic `xref` tables, `/Type /XRef` streams, `/Prev` chains, `/ObjStm` object streams (with self-ref & depth guards); `repair_xref` fallback for broken `startxref`; lazy page-tree traversal and inherited page attributes (`/Resources`, `/MediaBox`, `/CropBox`, `/Rotate`); **ISO 32000-1 §7.5.6 incremental PDF writer (`writer.blood`)**. |
| **Stream Filters** | `FlateDecode` (raw-deflate fallback + PNG predictors), **`BrotliDecode` (RFC 7932 via official pure-Blood `brotli 0.1.0`)**, `ASCIIHexDecode`, `ASCII85Decode`, `RunLengthDecode`, `LZWDecode` (`/EarlyChange`). |
| **Color Spaces** | `DeviceGray`, `DeviceRGB`, `DeviceCMYK`, `Indexed` palette expansion, `tint_transform_linear`, `CalGray`, `CalRGB`, `Lab`, `Separation`, `DeviceN`, and **`ICCBased`** (`/Alternate` fallback, `rTRC`/`kTRC` `curv` gamma, `rXYZ`/`gXYZ`/`bXYZ` `XYZType` 3×3 matrix, `mft1` 8-bit trilinear & `mft2` 16-bit CLUT evaluation, wired live into `ImgData.Rgb8` image decoding via `eval_icc_rgb_with_profile`). |
| **Images** | Raw/Flate/ASCIIHex images, `CCITTFaxDecode` (Group 4 / T.6, Group 3 1D, `decode_ccitt_g3_2d`), **`DCTDecode` via official pure-Blood `image 0.1.0` (`SOF0` / `SOF1` / progressive `SOF2`, Adobe/JFIF/RGB component IDs, restart intervals, with fallback to custom `idct_8x8` baseline decoder)**, Image XObject **`/SMask` soft-mask compositing** (incl. `JPXDecode` `/SMask` dispatch), 1-bit `/ImageMask`, bilinear sampling. Includes `JBIG2Decode` (segment parser, MMR bridge, stateful MQ decoder, arithmetic generic/symbol-dict/refinement regions) and `JPXDecode` (JP2/J2K codestream parser, Tier-2 tag trees, EBCOT Tier-1 bitplane decoder, RCT/ICT, 2D 5-3 & 9-7 inverse DWT). |
| **Fonts & Text** | Embedded TrueType (`FontFile2`, `CIDFontType2`, `Identity-H`, indirect `/DescendantFonts`, `cmap` Format 4 & 12, non-identity `/CIDToGIDMap`, real PDF `/Widths` & `/W` metrics, `std14_afm_width`); **TrueType bytecode hinting VM (`tt_hint.blood`)** with real `fpgm`/`prep`/`cvt`, `FDEF`/`ENDF`/`CALL`, `SHP`/`SHC`/`SHPIX`, and `DELTAP1–3`/`DELTAC1–3`; **CFF (`FontFile3`) Type 2 charstrings** with live `callgsubr`/`callsubr` & charset Fmt 0–2; **Type 1 (`FontFile`) eexec decryptor & `callsubr`/`return`** (`type1.blood`); **Type 3 `/CharProcs`**; `WinAnsiEncoding` & `MacRomanEncoding`; bundled `15.6 KB` Apache-2.0 `Tinos` serif fallback + opt-in OS substitution; **OpenType `GSUB`/`GPOS` shaping (`shaping.blood`)** (`ScriptList`/`FeatureList`/`LookupList`, `GSUB` Types 1–4, `GPOS` Types 1/2/4/6 with live `PairPos` Format 2 class-based kerning, Arabic Lam-Alef ligatures & Indic pre-base matra reordering); `/ToUnicode` CMap extraction, CTM-aware `TextSpan`/`TextChar` bounding boxes, `search_page_text`, `hit_test_text_spans`, JSON exports (text spans, outlines, links). |
| **Graphics & Compositing** | `q`/`Q`/`cm`/`gs` graphics state stack (`ca`/`CA` alpha, `/BM` blend mode, `/SMask` ref); all 16 PDF blend modes + `blend_group_composite` & **ISO 32000-1 §11.4.6 `blend_knockout_object`** (tight `/BBox` offscreen Form transparency groups, `/Group /I` isolated/non-isolated, `/Group /K` knockout, live `/SMask /G` luminosity); **linear-space (gamma 2.0) AA blending**; Form XObjects (`/Matrix` + `/BBox` clip); annotation `/AP` normal appearance rendering; **Shadings Types 2–7** (axial, radial, Type 4/5 mesh, Type 6/7 Coons/tensor patch); **live `/PatternType 1` tiling fill (`f`/`F`/`f*`/`B`/`b`/`B*`/`b*`) & stroke (`S`/`s`/`B`/`b`/`B*`/`b*`)** via `scn`/`sc`/`SCN`/`SC`; dashed strokes (`d`), projecting square caps (`J = 2`), round/bevel joins (`j = 1/2`), **live bbox-scoped non-rectangular `ClipMask` (`W`/`W*` → `n`)**, **unified single-pass analytic 256-level AA** (non-zero & even-odd `f*`), `GlyphCache` (TTF outlines, Form streams, bounded decoded Image XObjects), and `display_list.blood` IR (`session_render_page_cached_dl`). |
| **Encryption** | Pure-Blood MD5, **SHA-256 / SHA-384 / SHA-512 (FIPS 180-4)**, RC4 (40/128-bit), FIPS-197 AES-128/256 CBC decryption & AES-128-CBC encrypt, Rev 2/3/4 key derivation, **ISO 32000-2 Algorithm 2.B (V5/R5/R6)**, **Algorithm 12 owner password verification**, **`perms` magic (`'adb'`)**, **Table 22 permission decoding** (`PdfPermissions`), and password-aware stream decryption (`PdfDoc.password`). |
| **Output & Web Viewer** | Direct RGB8/RGBA8 pixmaps, PNG encoding via pure-Blood `image.png_encode` (`encode_png_rgb`), and **`~512 KB` WebAssembly viewer (`docs/index.html` + `docs/worker.js`)** running in a Web Worker with continuous lazy multi-page scroll (`IntersectionObserver`), interactive password modal + password-aware rendering (`*_pw`), TOC sidebar, clickable links, in-page search highlighting, selectable text layer, Fit-Width, Rotate, Print, Save, and GitHub shortcut. |

---

## Architecture

<details>
<summary><b>Module layout (25 `.blood` files + web/docs/scripts)</b></summary>

<br>

| File | Responsibility |
| :--- | :--- |
| `lib.blood` | Public API re-exports and 95 unit tests |
| `bench_cli.blood` | CLI entry point (`draw`, `info`, `text`, `outline`, `extract`, `clean`, `merge`, `md`, `json`, `html`) |
| `syntax.blood` | Lexer, object parser, xref/xref-stream/`/ObjStm`, filter chains, `repair_xref`, page tree |
| `content.blood` | PDF content-stream operator tokenizer & parser |
| `colorspace.blood` | Color space parsing, evaluation, and `Indexed` palette expansion |
| `decode_img.blood` | CCITT G4/G3 1D, baseline JPEG (`idct_8x8`), and raw image unpacking |
| `jbig2_jpx.blood` | JBIG2 segment parser + MMR bridge, MQ arithmetic decoder, JPX header & 5-3/9-7 inverse DWT |
| `jpx_t2.blood` | Multi-tile JPEG 2000 EBCOT Tier-2 packet/tag-tree parser & Annex D Tier-1 decoder |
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
| `png.blood` | RGB-to-RGBA wrapper delegating PNG encoding to `image.png_encode` |
| `web/` | Thin `@export` WASM wrapper (keeps core `pageblood` package 100% zero-FFI) |
| `docs/index.html` | Static GitHub Pages browser viewer (Web Worker, continuous scroll, password modal, search, text layer) |
| `scripts/` | Offline corpus runner (`run_corpus.py`), MuPDF differential check (`diff_mupdf.py`), and fuzz smoke harness (`fuzz_smoke.py`) |

</details>

---

## Security and Privacy

- **Zero C/FFI attack surface:** The core library executes entirely in memory-safe pure Blood with bounds-checked xref tables, `/ObjStm` cycle/depth guards, and clamped render dimensions.
- **100% local processing:** The WebAssembly viewer runs strictly in your browser — PDFs are never uploaded, there is no backend, no account, and no telemetry.

---

## Development

Requires **Blood `0.0.30`+**.

```sh
blood check
blood test --show-output
```

The test suite (**`95` tests**, on Blood `0.0.30`) covers stream filters (incl. `BrotliDecode`), XRef repair, color spaces, ICC `curv`/`para`/`XYZ`/`mft1`/`mft2`/`mAB`/`mBA`/intent/Bradford/BPC, `color` contrast/sRGB curves, `xml` XMP metadata scanning, `regex` text search, pure-Blood LCS line diff, standard encodings, all 16 blend modes & knockout compositing, MD5/SHA/AES/RC4 cryptography & V5 permissions, CFF/Type 1 subroutines, TrueType `fpgm`/`prep`/`FDEF`/`CALL`/`SHPIX`/`DELTAP`, OpenType `GSUB` Types 1–6 & `GPOS` Types 1/2/4/6/7/8 (incl. recursive `LookupRecord` execution), CCITT G4/G3 1D/G3 2D, JPX/MQ/IDWT & multi-tile EBCOT Tier-2/Tier-1, JBIG2 halftone regions, vector stroke glyphs, dashed strokes, bbox-scoped polygon clipping, `/PatternType 1` tiling, `/SMask` & explicit `/Mask` compositing, RTL/Indic script detection, text spans/chars/JSON/search/hit-testing, structured Markdown/HTML/JSON export, page extract/reorder/split/merge, RGBA8 tile caching, and end-to-end digital and scanned PDF rendering.

---

## Roadmap

<details>
<summary><b>Path to parity with MuPDF, PDFium, Poppler & pdf.js (5 pillars)</b></summary>

<br>

### 1. Visual Fidelity
- [x] **Core transparency, `/SMask` & clipping:** Tight `/BBox` offscreen Form transparency groups, `/Group /I` isolated/non-isolated, `/Group /K` knockout (`blend_knockout_object`), live `/SMask /G` luminosity modulation, and **live bbox-scoped non-rectangular `ClipMask` (`W`/`W*` → `n`)**.
- [x] **Complex fonts & scripts:** `/ToUnicode` → `shape_codepoints_ctl` decoding wired in `draw_text_bytes`, resolved `/BaseFont` passed to `std14_afm_width`, `CIDFontType0` (`FontFile3` / CFF) with live `callgsubr`/`callsubr` & Type 1 `callsubr`, TrueType VM (`fpgm`/`prep`/`cvt`, `FDEF`/`ENDF`/`CALL`, `SHP`/`SHC`/`SHPIX`, `DELTAP`/`DELTAC`), OpenType `GSUB` Types 1–4 & `GPOS` Types 1/2/4/6 (live `PairPos` kerning), bundled `15.6 KB` Apache-2.0 `Tinos` serif fallback + opt-in OS font substitution.
- [x] **Exact pixel dimensions:** MuPDF-matching `ceil` rounding (`+ 0.999`) eliminating 1 px width/height drift.
- [x] **Color accuracy:** `ICCBased` `/Alternate` fallback, `rTRC`/`kTRC` `curv`, `rXYZ`/`gXYZ`/`bXYZ` 3×3 matrix, `mft1` 8-bit trilinear & `mft2` 16-bit CLUT evaluation (`eval_icc_rgb_with_profile` wired live into `ImgData.Rgb8`).
- [x] **Shadings & patterns:** Types 2–7 all dispatched inside `render_shading` (axial, radial, lattice mesh, Coons/tensor patch), and live `/PatternType 1` tiling fill & stroke dispatch (`f`/`F`/`f*`/`S`/`s`/`B`/`b`/`B*`/`b*`).
- [x] **Visual diff CI:** `.github/workflows/visual-diff.yml` running MuPDF MAE pixel diff + fuzz smoke test on push/PR.
- [x] **Deep spec core:** `GSUB 5/6` & `GPOS 7/8` (Formats 1–3 + recursive `LookupRecord`), full T.4 `CCITT G3 2D` row-tag decoding, `SOF2` progressive JPEG (via `image.jpeg_decode_with`), `JBIG2` halftone regions (`22/23`), and ICC `para` TRC / intent `A2B*` / trilinear `mft2` / `B2A*` / `mAB`/`mBA` / Bradford D50→D65 / ISO 18619 BPC.
- [ ] **Remaining deep parity:** Full JPX edge-case parity (arbitrary progressions/ROIs beyond `jpx_t2.blood`), JBIG2 text-region parity, and full `mAB`/`mBA` B/M/A curve-stage integration.

### 2. Performance & Scalability
- [x] **Hoisted CFF & opaque span fast path:** Parsed `CffIndex` + `charset` + `gsubrs` once per `FontEntry`, pre-reserved `Vec` capacities in `decode_type2_charstring`, and routed opaque `fill_rect_fast` fills through `fill_span_u8`.
- [x] **Bbox-scoped `ClipMask` & asset caching:** Scoped non-rectangular `ClipMask` to `path_bbox` (`801 ms → 184.5 ms`), bounded decoded Image XObject cache (`128` entries / `4M px`), Form stream `AssetCache`, single-pass `get_page_refs`, and `session_render_page_cached_dl`.
- [x] **Struct hygiene:** Removed `@derive(Copy)` from 264-byte `GState` (**`0` `blood lint` advice items**).
- [ ] **Remaining speedups:** Full-op zero-reparse `DisplayList` replay inside `render_page_tile_with_pages` and lazy page-tree indexing for 1,000+ page PDFs.

### 3. Real-World App Features
- [x] **Annotations & writer primitives:** `writer_update_form_field`, `writer_add_text_note_annot`, `writer_add_highlight_annot`, and token-level redaction (`redact_content_ops`).
- [x] **Signatures, Tagged PDF & permissions:** `inspect_signatures` (PAdES/PKCS#7 `/ByteRange` + `/Contents`), `extract_structure_tree` (`/StructTreeRoot`), and `get_pdf_permissions` (`/Encrypt /P`).
- [x] **Page manipulation & structured exports (`writer.blood`, `toolkit.blood`):** `extract_pages`, `extract_page_range`, `reorder_pages`, `split_pdf`, `merge_pdfs`, and Markdown/HTML/JSON export.
- [ ] **Remaining app features:** Full X.509/PKCS#7 cryptographic chain verification, interactive AcroForm UI editing, and PDF linearization (Fast Web View).

### 4. Ecosystem & Drop-In Adoption
- [x] **Thin C ABI wrapper (`capi/`):** `capi/package.blood`, `capi/capi.blood`, and `capi/pageblood.h` (keeping core `pageblood` 100% pure Blood and zero-FFI).
- [x] **CLI parity (`bench_cli.blood`):** `draw`, `info`, `text` (`-p 0` all pages), `outline`, `extract`, `clean`, `merge`, `md`, `json`, and `html`.
- [ ] **Remaining packaging:** Prebuilt `pageblood-c` shared-library releases and Linux/macOS CLI release builds.

### 5. Hardening at Scale
- [x] **Uniform `ParseLimits` enforcement:** Raw input, single filters, and every step of chained `/Filter` arrays in `decode_stream_raw` / `apply_single_filter`.
- [x] **Fuzz smoke harness:** `scripts/fuzz_smoke.py` (`100` mutated PDF cases, `0` crashes, `0` timeouts) wired into CI.
- [x] **Adversarial corpus safety:** **`0` crashes** across `505` `Xero-Team/zpdf` malformed/adversarial PDFs.
- [x] **PDF 2.0 `BrotliDecode` (RFC 7932):** Implemented via official pure-Blood `brotli` package.

### Next Highest-ROI Milestones
1. Sync and verify `pageblood-gui` (now using `vendor/poraui/*`) under Blood `0.0.30` and put it under version control.
2. Full-op zero-reparse `DisplayList` replay inside `render_page_tile_with_pages` + lazy page-tree indexing for 1,000+ page PDFs.
3. Contextual OpenType shaping (`GSUB` 5/6, `GPOS` 5/7/8) & scaled `ppem` TrueType hinting.
4. Remaining deep parity: JPX edge cases, JBIG2 text/halftone, progressive JPEG (`SOF2`), and LittleCMS-grade multi-tag/PCS/intent ICC.
5. Prebuilt `pageblood-c` shared-library releases + Linux/macOS CLI builds + X.509/PKCS#7 signature verification.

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

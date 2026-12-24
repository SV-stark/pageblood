# Changelog

All notable changes to `pageblood` are documented in this file.

## [0.4.0] - 2026-12-25

### Added
- **Direct RGBA8 rendering (`raster.blood`):** `Pixmap.channels` (`3` RGB8 / `4` RGBA8), `pixmap_white_rgba`, `render_page_tile_to_rgba`, `render_page_to_rgba`, and `session_render_tile_rgba` to eliminate RGB→RGBA conversion copies for GPU viewers.
- **Fallback XRef repair (`syntax.blood`):** `repair_xref` scans raw PDF bytes for `N G obj` definitions and `/Type /Catalog` when `startxref` is missing or broken.
- **TrueType `cmap` Format 12 (`ttf.blood`):** non-BMP Unicode codepoint lookup alongside Format 4.
- **Standard-14 font metrics helper (`ttf.blood`):** `std14_approx_advance` for Courier/Times/Helvetica width estimation.
- **Form XObject `/BBox` clipping (`raster.blood`):** intersects Form XObject `/BBox` transformed into viewport space with the active clip rect.
- **Simple TrueType `/ToUnicode` → `cmap` mapping (`raster.blood`):** fixed Georgian/Cyrillic/Greek subset TrueType rendering (verified on `mozilla/pdf.js` `issue13107_reduced.pdf`).
- **CI workflows:** `pdfjs-corpus.yml` (9/9 passing on push) and `release.yml` (Windows release binary on `v*` tag push).

## [0.3.0] - 2026-12-24

### Added
- **Stream filter chains & decoders (`syntax.blood`):** `/Filter [...]` arrays with matching `/DecodeParms`, `ASCII85Decode`, `RunLengthDecode`, and `LZWDecode` (with `/EarlyChange`).
- **Inherited page attributes (`syntax.blood`, `raster.blood`):** `page_get_inherited` walks `/Parent` for `/Resources`, `/MediaBox`, `/CropBox`, and `/Rotate` (90°/180°/270°).
- **Text extraction & navigation (`text.blood`):** `/ToUnicode` CMap parser (`beginbfchar` & `beginbfrange`, UTF-16BE→UTF-8), `extract_page_text`, `get_outlines` (bookmarks/TOC), and `get_page_links` (`/Annots` Link URIs).
- **Font & scanned-image fidelity (`ttf.blood`, `decode_img.blood`):** TrueType `cmap` Format 4 lookup, non-identity `/CIDToGIDMap` streams, baseline JPEG chroma subsampling (`4:2:0`, `4:2:2`, `4:4:4`), CCITT Group 3 1D (`K >= 0`) decoder, and bilinear image sampling.
- **Performance & Reader API (`raster.blood`):**
  - Per-page **flattened glyph outline cache** (`GlyphCache`) eliminating repeated TrueType parsing and Bézier flattening per character.
  - **Axis-aligned rectangle & H/V line fast path** (`fill_rect_fast`) bypassing 4× supersampling and winding sort for table/border fills.
  - Cubic Bézier `v` and `y` operators + `J`/`j` line cap/join state.
  - **`PdfSession` reader API** (`open_session`, `session_page_count`, `session_page_size`, `session_render_tile`, `session_extract_text`) with a bounded byte-budget tile cache.

## [0.2.0] - 2026-12-24

### Added
- **Image XObjects (`Do`)** supporting raw/uncompressed, `FlateDecode`, `ASCIIHexDecode`, `CCITTFaxDecode` (Group 4 / T.6), and baseline `DCTDecode` (JPEG) images, including 1-bit `/ImageMask true` stencil masks and `DeviceGray`/`DeviceRGB`/`DeviceCMYK` color spaces.
- **1-bit monochrome fast path** (`decode_img.blood`) keeping CCITT Group 4 scanned pages packed at 1 bit per pixel until composited into the target viewport/tile.
- **Baseline JPEG decoder** (`decode_jpeg` in `decode_img.blood`) supporting `SOF0`, `DQT`, `DHT`, `DRI`, `SOS`, fast integer/float 8×8 IDCT, grayscale, YCbCr→RGB, and CMYK sampling.
- **Form XObjects (`Do` with `/Subtype /Form`)** with saved/restored graphics state, `/Matrix` transform, and resource lookup.
- **Clipping paths (`W` / `W*`)** with active clip rectangle and per-pixel coverage mask support inside `q`/`Q`.
- **Tile / band rendering API** (`render_page_tile_to_pixmap`) that allocates and rasterizes only the requested `[tile_x, tile_y, tile_w, tile_h]` region at any DPI for bounded memory usage.
- Unit & integration tests for CCITT G4 decoding, clipping paths, and tile rendering on Form GSTR-3B.

### Changed
- Renamed package and namespace from `blood_pdf_raster` to `pageblood` / `pageblood`.
- `render_page_to_pixmap` now delegates to `render_page_tile_to_pixmap`.

## [0.1.0] - 2026-12-24

### Added
- Initial pure-Blood PDF parser (`syntax.blood`): xref tables, `/Type /XRef` streams, `/ObjStm` compressed objects, `FlateDecode` (with raw-deflate fallback & PNG predictors), `ASCIIHexDecode`, and lazy page-tree traversal.
- Content-stream operator tokenizer/parser (`content.blood`).
- Embedded TrueType (`FontFile2` / `CIDFontType2` / `Identity-H`) outline parser (`ttf.blood`).
- Anti-aliased 2D software rasterizer (`raster.blood`) with graphics state stack, `ca`/`CA` alpha blending, `DeviceGray`/`DeviceRGB`/`DeviceCMYK`, paths, and text rendering.
- Pure-Blood RGB PNG encoder (`png.blood`).
- Verified against Form GSTR-3B (`GSTR3B_02AACCR9164K1Z7_072017.pdf`) and `mozilla/pdf.js` `ArabicCIDTrueType.pdf`.

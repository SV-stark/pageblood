# pageblood

A minimal, zero-dependency **pure-Blood PDF rasterizer library** designed to parse and render PDF pages to bitmaps/PNGs with low resource usage.

Built with **Blood `0.0.22`** and `std.compress.deflate` only — no C bindings, no PDFium/MuPDF, no external packages.

## What It Supports Today

- **PDF Syntax & Recovery (`syntax.blood`)**
  - Lexer & recursive object parser (null, bool, int, real, name with `#XX` escapes, literal & hex strings, arrays, dicts, indirect refs, streams)
  - Classic `xref` tables, `/Type /XRef` xref streams, `/Prev` chains, `/ObjStm` compressed object streams, and `repair_xref` fallback for broken/missing `startxref`
  - `FlateDecode` (with raw-deflate fallback & PNG predictors), `ASCIIHexDecode`, `ASCII85Decode`, `RunLengthDecode`, and `LZWDecode` (with `/EarlyChange`)
  - Lazy page-tree traversal (`get_page_refs`) and inherited page attributes (`/Resources`, `/MediaBox`, `/CropBox`, `/Rotate`)
- **Color Spaces (`colorspace.blood`)**
  - `DeviceGray`, `DeviceRGB`, `DeviceCMYK`, `CalGray`, `CalRGB`, `Lab`, `ICCBased`, `Separation`, `DeviceN`, and **`Indexed` palette image expansion** (`expand_indexed_image`)
- **Content Streams (`content.blood`)**
  - Operator tokenizer/parser for PDF page content streams
- **Embedded TrueType Fonts & Encodings (`ttf.blood`, `encoding.blood`)**
  - `FontFile2` / `CIDFontType2` / `Identity-H` with `cmap` Format 4 & 12, non-identity `/CIDToGIDMap`, simple & compound glyph outlines, implied quadratic Bézier midpoints, and `hmtx` advance widths
  - `WinAnsiEncoding` & `MacRomanEncoding` Unicode tables (`winansi_to_cp`, `macroman_to_cp`, `decode_encoded_bytes`)
  - Standard-14 width approximation (`std14_approx_advance`) and fallback box metrics (`std14_fallback_box`)
- **Text Extraction, Spans & Navigation (`text.blood`)**
  - `/ToUnicode` CMap parser (`beginbfchar` / `beginbfrange`, UTF-16BE→UTF-8) with `WinAnsiEncoding` fallback
  - Plain text extraction (`extract_page_text`) and bounding-box spans (`extract_page_text_spans` returning `Vec<TextSpan>`)
  - Document outlines/bookmarks (`get_outlines`) and link annotations (`get_page_links`)
- **Image, Form & Annotation Rendering (`decode_img.blood`, `jbig2_jpx.blood`, `raster.blood`)**
  - `Do` operator for `/Subtype /Image` and `/Subtype /Form` (with `/Matrix`, `/BBox` clipping & gstate save/restore)
  - Annotation `/AP` normal appearance stream rendering (`render_page_annotations`) with `/Rect`/`/BBox` scaling and `/AS` state selection
  - Raw/uncompressed, `FlateDecode`, `ASCIIHexDecode`, **`CCITTFaxDecode` (Group 4 / T.6 & Group 3 1D)**, and baseline **`DCTDecode` (JPEG 4:2:0/4:2:2/4:4:4)**
  - `JBIG2Decode` segment parser + MMR→CCITT G4 bridge and `JPXDecode` JP2/codestream header parser (`jbig2_jpx.blood`)
  - 1-bit `/ImageMask true` stencil masks and bilinear image sampling
- **Graphics, Blend Modes, Shadings & Tile Rendering (`raster.blood`, `blend.blood`, `shading.blood`)**
  - Graphics state stack (`q`, `Q`, `cm`, `gs` with `ca`/`CA` alpha & `/BM` blend mode)
  - All 16 PDF blend mode math functions (`blend.blood`), wired via `blend_pixel_bm` / `fill_rect_bm` (preserving `fill_rect_fast` for `BlendMode.Normal`)
  - Type 0/2/3 interpolation functions and Type 2 axial / Type 3 radial shading rasterizer (`shading.blood` + `find_shading_in_dict`)
  - Clipping paths (`W` / `W*`) intersected inside `q`/`Q`
  - **Direct RGB8 / RGBA8 tile rendering** (`render_page_tile_to_pixmap`, `render_page_tile_to_rgba`) and **`PdfSession`** bounded byte-budget tile cache
  - Color spaces (`g`/`G`/`rg`/`RG`/`k`/`K`/`sc`/`SC`/`scn`/`SCN`), paths & painting (`m`, `l`, `c`, `v`, `y`, `h`, `re`, `f`/`F`, `f*`, `S`/`s`, `B`/`B*`/`b`/`b*`, `n`), and text operators (`BT`, `ET`, `Tm`, `Td`, `TD`, `T*`, `Tf`, `Tc`, `Tw`, `Tz`, `TL`, `Tr`, `Ts`, `Tj`, `TJ`)
  - Anti-aliased scanline rasterizer (4× vertical supersampling + exact horizontal fractional coverage, non-zero & even-odd winding)
- **Encryption Primitives (`crypto.blood`)**
  - Pure-Blood MD5, RC4 (40/128-bit), FIPS-197 **AES-128/256 CBC** decryption with PKCS#7 unpadding, Rev 2/3/4 key derivation, and `/Encrypt` dictionary parser (`parse_security_handler`, `decrypt_object_bytes`)
- **PNG Output (`png.blood`)**
  - Pure-Blood CRC32 + zlib-compressed RGB PNG encoder

## Usage

### 1. Add as a dependency

In your `package.blood`:

```blood
Package {
    name: "my-viewer"
    deps: [
        Dep { name: "pageblood", source: .Git { url: "https://github.com/SV-stark/pageblood.git", tag: "v0.5.0" } }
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

### 3. Use `PdfSession` for direct RGBA8 tile rendering (GPU viewers)

```blood
provide { std.sys.Host } {
    let raw = std.sys.Fs.read("input.pdf")?
    // 32 MiB bounded tile cache
    let session = pageblood.open_session(move raw, 32 * 1024 * 1024)?
    let count = pageblood.session_page_count(session)
    let (w_pt, h_pt) = pageblood.session_page_size(session, 0)?
    let tile = pageblood.session_render_tile_rgba(session, 0, 144.0, 0, 0, 512, 512)?
    // tile.rgb contains tightly packed RGBA8 bytes (tile.channels == 4)
}
```

### 4. Extract text, bounding-box spans, outlines & links

```blood
let raw = std.sys.Fs.read("input.pdf")?
let doc = pageblood.load_pdf(move raw)?

let text = pageblood.extract_page_text(doc, 0)?
let spans = pageblood.extract_page_text_spans(doc, 0)? // Vec<TextSpan> with x, y, width, height, font_size
let outlines = pageblood.get_outlines(doc)?
let links = pageblood.get_page_links(doc, 0)?
```

### 5. Open an encrypted PDF session

```blood
let (session, is_encrypted) = pageblood.open_session_with_password(move raw, 32 * 1024 * 1024, "")?
// Or use load_pdf_with_password + decrypt_and_decode_stream directly for low-level object access
```

## Development & Tests

Requires Blood `0.0.22`+.

```sh
cd pageblood
blood check
blood test --show-output
```

Covers unit tests for stream filters, XRef repair, color spaces (`Indexed`), standard encodings (`WinAnsi`/`MacRoman`), blend modes, MD5/RC4 crypto, JPX/MQ/IDWT primitives, vector stroke fallback fonts, RTL/Indic script detection, text spans, clipping, and RGBA8 tile caching, as well as digital and scanned PDF rendering tests.

## Limitations & Roadmap

Current gaps toward full MuPDF parity:
- Full `ICCBased` profile evaluation, `Separation`/`DeviceN` `TintTransform` functions, and `/SMask` / transparency groups
- Type 1 / CFF (`FontFile` / `FontFile3`) outline parsers and real Standard-14 glyph outlines (vector stroke fallback covers ASCII today), plus complex shaping/bidi
- Dash segment subdivision in `stroke_segments_aa` (dash state & `d` op parsed), rendered line caps/joins (`J`/`j`), and non-rectangular clip masks
- Full arithmetic JBIG2 decoding and JPEG2000 EBCOT/tier-1+2 decoding (segment parser, MMR bridge, MQ decoder, and 5-3 inverse DWT core are implemented)
- Hooking `decrypt_object_bytes` automatically inside `get_object` / `get_stream_bytes` and adding a password input prompt in `pageblood-gui`
- Incremental update writer & interactive AcroForm editing

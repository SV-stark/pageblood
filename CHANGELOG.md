# Changelog

All notable changes to `pageblood` are documented in this file.

## [Unreleased]

## [0.24.0] - 2027-01-02

### Added
- **Recursive OpenType `GSUB 5/6` & `GPOS 7/8` execution (`shaping.blood`, `lib.blood`):** Added `otf_class_def` (ClassDef Formats 1 & 2), Format 1/2/3 matchers for Context (`GSUB 5`/`GPOS 7`) and Chaining Context (`GSUB 6`/`GPOS 8`), plus depth-bounded (`<= 8`) recursive `LookupRecord` execution (`otf_apply_gsub_context`, `otf_read_gpos_context_xadv`).
- **ICC v4 multi-tag/intent & color management (`colorspace.blood`, `lib.blood`):** Added `'para'` parametricCurveType TRC parsing (`funcType 0` & `3`), rendering-intent-aware `apply_icc_rgb_with_intent` (`A2B0`/`A2B1`/`A2B2` with `A2B0` fallback), trilinear 16-bit `mft2` CLUT interpolation, `parse_icc_b2a_tag_kind`, `parse_icc_mab_mba_kind`, `apply_icc_rgb_mab_mba` (`lutAToBType`/`lutBToAType` CLUT + 3×3 matrix + offset), `icc_chromatic_adapt_d50_to_d65` (Bradford), and `icc_apply_bpc` (ISO 18619 linear Black-Point Compensation).
- **Full ITU-T T.4 `CCITT G3 2D` decoder (`decode_img.blood`):** Replaced the `decode_ccitt_g4` delegation stub with a real G3 2D (`K > 0`) row-tag loop (EOL sync, RTC/EOFB stop, 1D MH / 2D MR row selection).
- **`JBIG2` halftone regions (`jbig2_jpx.blood`):** Added `decode_jbig2_halftone_region` (MMR and MQ arithmetic paths) and wired immediate halftone region segments (`seg_type == 22 / 23`) into `decode_jbig2_image`.
- **`/Widget /FT /Btn` annotation border fallback (`raster.blood`):** Added 4-cubic Bezier circle / rectangle border rendering from `/BS /W` and `/MK /BC` when `/AP /N` sub-dictionaries lack a matching `/AS` entry (fixes `test_5055.pdf` **`MAE 21.92 → 5.28 / 255`**).

### Fixed
- **Zero `HIGH (>15)` MuPDF visual outliers (`raster.blood`):**
  - Entered offscreen transparency group compositing when `fgs.blend_mode != Normal` (not just `fill_alpha < 0.999 || smask_ref.is_some()`), skipped backdrop copy on non-`Normal` group blend, and reset inner `g_gs` alpha/blend mode (fixes `test-3820.pdf` **`MAE 18.83 → 2.64 / 255`**, `test_4466.pdf` **`16.38 → 10.18 / 255`**).
  - Closed unclosed `W n` clip subpaths via `build_closed_fill_segs` (eliminates horizontal scanline banding).
  - Scaled `/PatternType 1` tiling cells and `p_vp` by the pattern `/Matrix` scale factors.
  - Normalized `re` fast-path bounding boxes (`rect_x0 <= rect_x1`, `rect_y0 <= rect_y1`) so `/PatternType 1` & `/PatternType 2` rectangle fills actually draw under Y-flipped viewports (fixes `test_4388_BOZ1.pdf` **`MAE 15.94 → 9.40 / 255`**, `test_4388_BUL1.pdf` **`14.84 → 8.42 / 255`**).

### Changed
- **Documentation audit (`README.md`):** Updated Blood requirement (`0.0.30+`), module layout (`25` `.blood` files, added `lib.blood`, `bench_cli.blood`, `jpx_t2.blood`, `fuzz_smoke.py`), PNG encoder description (`image.png_encode`), CLI subcommands (`md`, `json`, `html`), completed roadmap items (`BrotliDecode`, page manipulation, `505` zpdf count, deep spec core), and corpus/test figures.

### Verified (Blood `0.0.30`)
- **Unit tests:** **`95 / 95` passing** (`blood check` + `blood test`, `0` failed, `0` refused).
- **MuPDF visual diff (`198 / 199` compared, `72 DPI`; `test_2548.pdf` timed out inside `pymupdf`):** Mean MAE **`3.42 / 255`** (down from `3.82`), Median MAE **`2.83 / 255`**, Median match (`≤8/ch`) **`94.67%`**, `GOOD (≤5)` **`146 / 198` (`73.7%`)**, **`HIGH (>15)` `0 / 198`** (down from `5`).
- **3-corpus rerun (`1,838` PDFs, `72 DPI`, `15 s` timeout, `0` regressions, `0` crashes):**
  - **MuPDF (`199`):** **`199 / 199` (`100.0%`)**, median `132.7 ms`.
  - **pdf.js (`1,134`):** **`1,118 / 1,134` (`98.6%`)**, `16 PDF_ERROR`, **`0` timeout**, **`0` crash**, median `102.3 ms`.
  - **zpdf (`505`):** **`129 / 505`** (`+8` vs `zpdf_026_final.json`), `375 PDF_ERROR`, `1` timeout, **`0` crash**, median `75.2 ms`.

## [0.23.0] - 2027-01-01

### Added
- **GPOS PairPos Format 2 class-based kerning & cached `FontEntry.has_gpos` (`bad0a74`):** Added class-based kerning lookup and cached `has_gpos` flag to avoid redundant GPOS scans.

### Changed
- **Blood `0.0.30` upgrade (`package.lock`, `workspace.blood`, `.github/workflows/*.yml`):** Updated all 5 locked deps (`brotli`, `color`, `image`, `regex`, `xml`) to `refs/tags/v0.0.30` (`c28f09053cb2`) and bumped `BLOOD_VERSION` to `0.0.30` across all 4 CI workflows.
- **Delegate PNG encoding to `image.png_encode` (`png.blood`):** Removed hand-rolled CRC32 and `IHDR`/`IDAT`/`IEND` chunk framing (`-49` lines) in favor of the already-installed `image` package's `image.png_encode` (automatic RGB8 storage for opaque images + adaptive row filtering).
- **Exact ICC TRC gamma evaluation (`colorspace.blood`, `lib.blood`):** Replaced the rough `cs_f64_pow_approx` helper (`0.8*v^2 + 0.2*v` for `gamma=2.2`, identity for other gammas) with `color.Transfer.decode(color.Transfer.Gamma22, v)` and `std.f64.pow(v, gamma)`. Updated the `ICCBased` unit test assertion from the approximate range (`0.25..0.40`) to exact `0.5^2.2 ≈ 0.2176` (`0.21..0.23`).

### Verified (Blood `0.0.30`)
- **Unit tests:** **`93 / 93` passing** (`blood check` + `blood test`).
- **`pdf.js` corpus (`1,134` PDFs, `72 DPI`, `15 s` timeout):** **`1,118 / 1,134` (`98.6%`)**, `0` timeouts, `0` crashes, median **`83.6 ms`**, mean **`114.4 ms`**.
- **`mupdf` corpus (`198` PDFs, `72 DPI`, `15 s` timeout):** **`198 / 198` (`100.0%`)**, median **`113.6 ms`**, mean **`157.0 ms`**. Visual diff vs `mupdf_diff_all_027.json` (`197 / 198` compared; `test_2548.pdf` timed out inside `pymupdf` while rendering in `112 ms` in `pageblood_bench.exe`) showed `144` exact matches and `0` regressions attributable to `image.png_encode` or `eval_icc_trc_gamma`.

## [0.22.0] - 2026-12-31

### Changed
- **Blood `0.0.28` upgrade (`package.lock`, `.github/workflows/*.yml`, `lib.blood`):** Updated all 5 locked deps (`brotli`, `color`, `image`, `regex`, `xml`) to `refs/tags/v0.0.28` (`c3b7430d145e`), bumped `BLOOD_VERSION` to `0.0.28` across all 4 CI workflows, and isolated the tiling-pattern test onto a fresh `pixmap_white(16, 16)` (`0dd0c1c`: **`93 / 93` tests passing**).
- **Unified `scripts/diff_mupdf.py`:** Aligned `match(<=8/ch)` to strict L∞ (`dr <= 8 && dg <= 8 && db <= 8`) matching `mupdf_diff_all.py`, removed deprecated `Image.getdata()` in favor of `get_flattened_data()`, switched to explicit `-o`/`-r`/`-p 1` CLI flags, passed `alpha=False`, and added `mu=WxH pb=WxH` dimension-mismatch reporting (`b63f809`).

### Fixed
- **Zero `pdf.js` timeouts & `MediaBox`/`CropBox` spec fixes (`raster.blood`, `shading.blood`):**
  - Resolved indirect refs inside `MediaBox`/`CropBox` arrays, normalized inverted corners (`[0 792 612 0]`), and fell back degenerate zero boxes (`[0 0 0 0]`) to US Letter (`183c285`: fixes `boundingBox_invalid.pdf`, `issue7872.pdf`, `xfa_filled_imm1344e.pdf`).
  - Cached decoded `/SMask` streams in `cache.images` and kept huge `1-bpc` `/SMask` streams packed as `Mono1Bit` (`3cb8214`: fixes `issue16263.pdf` `TIMEOUT → 1,224.3 ms`).
  - Early-returned on empty shading clip rects, resolved `func_obj` once before the 256-entry LUT loop, and inlined `FunctionType 2` (`360f5d6`: fixes `bug1721218_reduced.pdf` `15.1 s → 8.4 s`).
  - Cached parsed `FontEntry` objects by `obj_num` in `GlyphCache` (up to 64 fonts) (`a402608`: fixes `issue6961.pdf` `23.5 s → 3.4 s`).
- **Empty `/Contents` fallback (`syntax.blood`):** Treated non-stream/non-array single `/Contents` values as empty `[]`, matching `pdf.js`, PDFium, and MuPDF (`6a38203`: `+5` `zpdf` PDFs).

### Verified (Blood `0.0.28`)
- **3-corpus benchmark vs cold PDFium (`pypdfium2`, `1,838` PDFs, `72 DPI`, `10 s` timeout):**
  - **`mupdf` (`199`):** **`199 / 199` (`100.0%`)** (tied with PDFium), median **`114.1 ms`** / **`13.26 MiB`** vs `535.8 ms` / `32.93 MiB`.
  - **`pdfjs` (`1,134`):** **`1,118 / 1,134` (`98.6%`)**, **`0` timeouts**, **`0` crashes** (**`+12` over PDFium's `1,106`**, which hit `3` timeouts and `1` native crash on `jpx_numcomps.pdf`; **`1,118 / 1,121` = `99.7%`** of MuPDF-renderable PDFs).
  - **`zpdf` (`505`):** **`129 / 505`** (projected after `6a38203`, tied with PDFium's `129 / 505`, `0` crashes, `1` timeout vs `3`).
- **Unit tests:** **`93 / 93` passing** on Blood `0.0.28`.

## [0.21.0] - 2026-12-30

### Added
- **GitHub Pages WASM commit badge (`.github/workflows/pages.yml`, `docs/index.html`):** Emits `docs/build-info.json` (`commit`, `short_commit`, `blood_version`, `built_at`) on deploy and displays a clickable `wasm @ <short_sha>` link in the viewer header pointing to the exact GitHub commit.
- **`/ColorSpace` resource loading & `/Separation` spot color evaluation (`raster.blood`):** Added `load_colorspaces_from_dict`, `eval_separation_or_gray_color`, `cs`/`CS` operator handlers, `q`/`Q` color-space stack save/restore, and 1-arg `/Separation` tint transform evaluation in both `scn`/`sc` and `SCN`/`SC` (`aea33b1`). Improved 12 MuPDF corpus PDFs including `test_3806.pdf` (`10.08 → 4.71`), `test_2791_content.pdf` (`9.51 → 4.35`), `test_3357.pdf` (`5.11 → 2.62`), `test_4466.pdf` (`18.66 → 16.40`), `github_sample.pdf` (`11.75 → 9.75`), and `test2238.pdf` (`2.29 → 0.45`).
- **Hardening caps for `/ObjStm` & deflate (`syntax.blood`):** Added explicit `MAX_OBJSTM_SIZE` (`16 MiB`), `MAX_TOTAL_OBJSTM_SLOTS` (`65_536`), `MAX_DEFLATE_BLOCKS` (`1_000_000`), and `index >= n_objs` bounds check inside `get_object_depth` (`c0398be`).

### Fixed
- **Full-resolution `image.jpeg_decode_with` (`scale: 8`) & scaled DCT decode (`decode_img.blood`, `raster.blood`):** Fixed the `scale: 1` (1/8th DC-only) bug by switching to `image.jpeg_decode_with(..., JpegOptions { scale: 8, conversion: .Pillow })` for all non-CMYK JPEGs (`aea33b1`), dropping `test_4263.pdf` **`MAE 18.00 → 3.08 / 255`** (`25.63% → 90.57%` match) and `test_4147.pdf` **`2,491 → 339 ms`**. Added `decode_jpeg_scaled` (`1|2|4|8` eighths via `image.probe`) and tightened `cache.images` to `64 × 500k px` (`c872a8d`), cutting `test_5001.pdf` Peak RSS **`171.4 → 94.4 MiB`** and `test_4147.pdf` **`237.9 ms` / `25.7 MiB`**.
- **CFF `uniXXXX` & legacy Adobe Cyrillic `afii10xxx` glyph lookup (`cff.blood`, `raster.blood`):** Added `cff_find_string_sid`, `cff_cp_to_uni_name`, and `cff_cp_to_afii_name` (exact AGL `afii10017..10097`, handling `Ё = afii10023` and `ё = afii10071`) as fallbacks when `cff_ascii_to_sid` returns `None` (`aeb9013`). Fixes `test_4846.pdf` (**`MAE 16.83 → 3.65 / 255`**, `-78.3%`).
- **`FunctionType 3` `/Encode` & 1-component K-only `/DeviceN` (`shading.blood`, `colorspace.blood`):** Honored per-segment `/Encode [e0 e1]` in stitching functions and added `[/Black] /DeviceCMYK` mapping (`3e1ab23`: `test_4466.pdf` **`MAE 18.66 → 17.10`**).

### Performance
- **Streaming content-stream execution & adaptive Beziers (`content.blood`, `raster.blood`):** Added `next_content_op` reusing a single `args: Vec<PdfObj>` buffer (eliminating eager `parse_content_ops` materialization of 396k ops on `test_3806.pdf`), static `fast_op_name` literals for 1/2/3-byte operators, cached `dev_mat = mat_mul(gs.ctm, viewport)` across path ops, and adaptive `push_cubic` subdivision (`1/2/4/8/10` steps) (`9137886`, `7524dd9`). Cut `test_3806.pdf` Peak RSS **`192.8 → 68.2 MiB`** (**`-65%`**, `34 MiB` lower than `mutool 1.28.5`!).
- **Image, Huffman, CCITT & JBIG2 decoders (`decode_img.blood`, `jbig2_jpx.blood`, `raster.blood`):** Zero-alloc separable butterfly `idct_8x8` + hoisted `idct_tmp`, 8-bit Huffman LUT (`br_peek8` + canonical `min_code`/`max_code`/`val_ptr`), 32-bit `br_peek` + single-peek `decode_ccitt_g4` + 8-pixel byte packing (`test_4224.pdf` **`1,178 → 132 ms`**, `9.0×` faster), rolling shift-register JBIG2 `template == 0` context (`test_3863.pdf` **`1,041 → 501 ms`**, `2.08×` faster), and single-match `sample_image_bilinear` (`aea33b1`).
- **Zero-copy lexer & Flate/PNG predictor optimizations (`syntax.blood`):** `priv const CHAR_CLASS: [u8; 256]` + `@inline(always)` predicates, `std.enc.HEX_VALUES`, `std.bytes.find_byte2` / `find_byte`, fast unescaped `parse_name` & `parse_literal_string` (`92a6646`), `decode_flate` `size_hint` heuristic, and hoisted per-row `apply_png_predictor` (`aea33b1`: `test_3594.pdf` **`1,288 → 656 ms`**, `0.37×` of `mutool`).

### Changed
- **Blood `0.0.27` & CI upgrades:** Updated `package.lock` dependencies (`brotli`, `color`, `image`, `regex`, `xml`) to `refs/tags/v0.0.27` (`635fdfc3b31d`), bumped `BLOOD_VERSION` to `0.0.27` across all 4 GitHub Actions workflows, replaced the broken `anomalyco/blood@main` action in `visual-diff.yml` with the release tarball installer, and bumped `actions/checkout` from `v4` to `v5` for native Node.js 24 support (`f58461f`, `4a71a1d`, `70e7a08`, `4aa0e2d`).

### Verified (Blood `0.0.27`)
- **Full-corpus speed & RAM vs `mutool.exe 1.28.5` (`199` PDFs, `72 DPI`, Win32 `GetProcessMemoryInfo`):**
  - **Binary size:** **`1.59 MiB`** vs `44.32 MiB` (**`27.8×` smaller**) · **OK:** **`199 / 199`** vs `195 / 199`
  - **Time:** Mean **`199.0 ms`** vs `738.2 ms` (**`3.71×` faster**), Median **`129.8 ms`** vs `651.8 ms` (**`5.02×` faster**), p95 **`590.7 ms`**, Max **`1,773.7 ms`** vs `4,724.2 ms`, Total **`39.60 s`** vs `143.95 s` (**faster on `190 / 195` PDFs**)
  - **Peak RSS:** Mean **`15.32 MiB`** vs `14.58 MiB`, Median **`12.20 MiB`** vs `12.16 MiB` (**`0.98×`**, lower on **`102 / 195` PDFs**), Max **`83.10 MiB`** vs `102.69 MiB` (**`19.6 MiB` lower max**)
  - **Peak Commit:** Mean **`13.85 MiB`** vs `43.02 MiB` (**`3.11×` lower**), Median **`10.65 MiB`** vs `40.45 MiB` (**`3.80×` lower**)
- **MuPDF visual fidelity (`198 / 199` compared, `0` `pageblood` errors/timeouts):** Mean MAE **`3.82 / 255`**, Median MAE **`2.84 / 255`**, Median match (`≤8/ch`) **`94.73%`**, `GOOD (≤5)` **`144 / 198` (`72.7%`)**, `HIGH (>15)` **`4 / 198`** (after `test_4846.pdf` CFF fix).
- **pdf.js corpus (`1,134` PDFs, `72 DPI`, `10 s` timeout):** **`1,112 / 1,134 PASS (98.1%)`**, `19` `PDF_ERROR`, `3` `TIMEOUT`, **`0` `CRASH`**.

## [0.20.0] - 2026-12-30

### Added
- **Pure-Blood Adobe Type 1 font engine (`type1.blood`, `raster.blood`):** Added `parse_type1_font` (PFB segment stripping, PFA hex / binary `eexec` decryption, `/lenIV`, `/Subrs`, `/CharStrings` with `RD`/`-|`, cleartext `/Encoding`), recursive `t1_exec` interpreter with shared subroutine state (`hsbw`/`sbw`, `div`, `callothersubr`/`pop`, `vhcurveto`/`hvcurveto`, `setcurrentpoint`), and `type1_cp_to_name` (`e97f134`). Fixes `2201.00069.pdf` (**`MAE 26.23 → 10.12 / 255`**), `test_4026.pdf` (**`MAE 15.51 → 6.25 / 255`**), and `test_5055.pdf` (**`MAE 26.51 → 21.93 / 255`**).
- **Full CFF Type 2 charstring interpreter & local `Subrs` (`cff.blood`, `raster.blood`):** Added `cff_find_lsubrs_index` (TopDICT `Private` op `18` → PrivateDICT `Subrs` op `19`), Appendix A `cff_ascii_to_sid`, and replaced the stripped-down `decode_type2_charstring_with_subrs` with a full recursive `cff_exec_t2` interpreter sharing `(st, stack, segs)` across `callsubr`/`callgsubr` and supporting `255` (16.16 fixed), stems/hintmasks, `hmoveto`/`vmoveto`, `hlineto`/`vlineto`, `rrcurveto`, `rcurveline`, `rlinecurve`, `vvcurveto`, `hhcurveto`, `vhcurveto`, and `hvcurveto` (`1915d08`).
- **`/PatternType 2` shading patterns & polygon masking (`raster.blood`, `colorspace.blood`):** Dispatched `/PatternType 2` dictionary patterns (`active_pat_sh` + `active_pat_sh_mat`, saved/restored on `q`/`Q`, cleared on color ops) across all 4 fill operators via polygon-masked `render_shading_clipped_path` (+ `save_pixmap_region`), and added `/DeviceN [ /Cyan /Magenta /Black ]` CMK → CMYK mapping (`6ac9e12`, `b33fe57`). Fixes `test_4466.pdf` (**`MAE 36.42 → 18.66 / 255`**).
- **`/Encoding` CMap `begincidchar`/`begincidrange` parsing (`raster.blood`):** Added `cmap_is_one_byte`, `parse_encoding_cid_map`, and `FontEntry.enc_cid_map` so custom 1-byte `/Encoding` CMap Type0 fonts step by 1 byte, map `code → CID → GID`, and resolve CID widths (`bd51e70`, `97924e5`). Fixes `test_3594.pdf` (**`MAE 34.71 → 9.34 / 255`**, `5.41% → 67.33%` match).
- **Matrix-aware tiling & contextual shaping helpers (`mesh_shading.blood`, `shaping.blood`, `lib.blood`):** Added `render_tiling_pattern_fill_mat`, `otf_count_gpos_context_lookups`, `otf_match_chain_fmt3`, `otf_gsub_chain_context_matches`, and `otf_gpos_chain_context_matches` (`5a74f65`).
- **CCITT G3 1D options & spot color tint helpers (`decode_img.blood`, `colorspace.blood`):** Added `decode_ccitt_g3_1d_opts` (`EncodedByteAlign`, `BlackIs1`) and `eval_separation_tint_exp` / `eval_devicen_tint_colors` (`a6cf0df`).

### Fixed
- **Multi-tile JPEG 2000 EBCOT calibration (`jpx_t2.blood`, `jbig2_jpx.blood`):**
  - Enforced the ISO/IEC 15444-1 §D.3.4 12-neighbor insignificance check for Run-Length Coding (`can_rlc`) and fixed inverted CDF 9/7 IDWT `K = 1.230174104914` scaling (`s[k] * K` even, `s[half+k] / K` odd) (`960e25d`: `test_4125.pdf` **`MAE 105.99 → 11.12 / 255`**).
  - Checked all 8 neighbors for Table D.4 `MR` context `14` vs `15` (`a226bf1`: `test_4125.pdf` **`MAE 11.12 → 5.42 / 255`**, `0.12% → 90.34%` match).
- **Tiling pattern state save/restore & RGBA Porter-Duff alpha (`raster.blood`, `mesh_shading.blood`):** Saved/restored `active_pat_*` / `active_stroke_pat_*` on `q`/`Q`, cleared them on `rg`/`RG`, added `pixmap_clear_rgba`, and updated `blend_pixel_bm`, `blend_pixel_clipped`, and `render_tiling_pattern_fill` for proper RGBA source-over compositing (`bd51e70`, `0b6c47f`: `bug1945.pdf` **`MAE 43.10 → 10.09 / 255`**).
- **Baseline `SOF0`/`SOF1` JPEG sharpness (`decode_img.blood`):** Added `jpeg_header_is_progressive` to route baseline `SOF0`/`SOF1` JPEGs through the full-resolution pure-Blood IDCT decoder while keeping `image.jpeg_decode` for `SOF2` progressive JPEGs (`3b6964b`: `test_4147.pdf` **`28.84 → 9.46`**, `test_3594.pdf` **`34.71 → 14.28`**, `bug1945.pdf` **`10.09 → 7.66`**).
- **Non-CID CFF `hoisted_charset` (`raster.blood`):** Removed the erroneous `&& is_cid` guard on `cff_find_charset_offset` (`f6db05d`: `001003ED.pdf` **`37.26 → 28.32`**, `test_2635.pdf` **`26.11 → 14.80`**, `test_4965.pdf` **`25.10 → 11.58`**, `test-4055.pdf` **`22.04 → 11.07`**, `github_sample.pdf` **`21.16 → 11.75`**).
- **`/ImageMask true` default `/Decode [0 1]` polarity (`raster.blood`):** Applied ISO 32000-1 §8.9.6.2 default polarity to non-CCITT/non-JBIG2 `/ImageMask true` streams (`5318982`, `6e64ddd`: `001003ED.pdf` **`28.32 → 9.25 / 255`**, `test_2634.pdf` **`0.97 / 255`**, `test_4790.pdf` **`3.17 / 255`**).
- **Chained `[/FlateDecode /DCTDecode]` image filters (`syntax.blood`, `raster.blood`):** Unwrapped multi-element `/Filter` arrays (`farr.len() >= 1`), passed image-level codecs through `apply_single_filter`, and dispatched decompressed `FF D8` JPEG bytes to `decode_jpeg` (`03e2687`: `test_4090.pdf` **`MAE 21.64 → 2.84 / 255`**, `91.47%` match).
- **Subset TrueType `code → GID` fallback & shading blend mode (`ttf.blood`, `raster.blood`, `shading.blood`):** Returned `0` from `ttf_lookup_gid` when no usable `cmap` exists so `draw_text_bytes` falls back to `code` as GID, and switched axial/radial shading writes to `blend_pixel_bm` (`2150233`: `test_3478.pdf` **`MAE 16.33 → 6.82 / 255`**, `88.39%` match).
- **Inherited page refs & password forwarding (`syntax.blood`):** Resolved indirect refs in `page_get_inherited` (`test_2861.pdf`: `595.28×841.89 → 432×648`) and passed `doc.password` in `get_page_contents` (`889aa4f`).

### Verified (Blood `0.0.26`)
- **MuPDF visual fidelity (72 DPI, `197/199` compared, `0` `pageblood` errors/timeouts, `197/197` exact dimensions):**
  - **Mean MAE:** `11.32 → 6.49 →` **`3.96 / 255`** (**`-65.0%`** from baseline)
  - **Median MAE:** `3.47 → 3.24 →` **`2.85 / 255`** (**`-17.9%`**)
  - **Median match (`<=8/ch`):** `92.94% → 94.42% →` **`94.74%`**
  - **NEAR (`MAE <= 2`):** **`82 / 197`** · **GOOD (`MAE <= 5`):** **`140 / 197` (`71.1%`)** · **HIGH (`MAE > 15`):** `37 → 22 →` **`5 / 197`** (**`-86.5%`**)
- **PDF.js corpus (`1,134` PDFs, 72 DPI, 10s timeout, `6e64ddd`):** **`1,112 / 1,134 PASS (98.1%)`**, `19 PDF_ERROR`, `3 TIMEOUT`, **`0 CRASH`**, median **`90.0 ms`**, mean **`139.0 ms`**.

## [0.19.0] - 2026-12-29

### Added
- **Multi-tile JPEG 2000 EBCOT Tier-2 + Annex D Tier-1 pipeline (`jpx_t2.blood`, `jbig2_jpx.blood`, `lib.blood`):**
  - Full `SIZ`/`COD`/`QCD`/multi-tile `SOT`/`SOD` parser, §B.10.1 `0xFF` bit-stuffed packet reader, Table B.4 pass-count VLC, §B.10.7.2 `Lblock`, and §E.1.1 dequantization step sizes (`441decb`).
  - ISO/IEC 15444-1 §B.5 multi-level subband geometry (`LL_N`, `HL_r`, `LH_r`, `HH_r`), bit-stuffed `JpxPktTagTree`, `jpx_collect_tile_bytes`, and RLCP/LRCP packet decoder (`e530352`).
  - Annex D 4-row stripe-scan Tier-1 (`jpx_ebcot_t1_decode` with Tables D.1–D.3 ZC, Table D.5 SC, MR, and RLC/UNI), multi-level 2D IDWT (`5-3` / `CDF 9/7`), and full multi-tile 3-component ICT/RCT assembly (`jpx_decode_multitile`), wired into `decode_jpx_image` (`7713793`).
  - Per-subband bitplane count `M_b = G + ε_b - 1`, dynamic range `R_b = bpc + gain_b`, and midpoint reconstruction bias (`8af91cd`).
- **Explicit `/Mask <ref>` ImageMask support (`raster.blood`):** Wired ISO 32000-1 §8.9.6.3 explicit `/Mask` ref/stream dispatch with `Mono1Bit` polarity flip (`f2ad134`).
- **Unit tests (`lib.blood`):** Expanded suite to **`92`** tests (`+3 jpx_t2` tests).

### Fixed
- **Non-mask 1-bpc `DeviceGray` polarity (`decode_img.blood`):** Unpack non-mask 1-bpc images (incl. `/SMask`) to `Gray8` (`0 → 0`, `1 → 255`) instead of inverted `Mono1Bit` (`test_3087.pdf`: **`MAE 124.02 → 1.55 / 255`**, `96.20%` match) (`9e86835`).
- **`CropBox ∩ MediaBox` page bounds (`raster.blood`):** Intersect `/CropBox` with `/MediaBox` per ISO 32000-1 §14.11.2 (`test_4466.pdf`: `638×884 → 596×842` exact match) (`9e86835`).
- **CMYK/YCCK JPEG decoding (`decode_img.blood`):** Added `DRI`/`RST0..RST7` restart-segment splitting with `dc_pred` reset, fixed 4-component loop bound (`ci < 4`), and fixed Adobe `APP14` `tr=2` YCCK polarity (`test_3058.pdf`: **`MAE 107.75 → 7.41 / 255`**) (`98c0dfd`) and `tr=0` CMYK polarity (`test_4466.pdf`: **`MAE 63.38 → 36.42 / 255`**) (`cdcfbea`).
- **JBIG2 generic region `gflags` offset (`jbig2_jpx.blood`):** Read `gflags` at `off + 17` instead of `off + 16` (`comb_op`) and start MMR data at `off + 18` per ISO/IEC 14492 §7.4.6 (`test_4790.pdf`: **`MAE 136.24 → 3.17 / 255`**, `96.49%` match) (`cdcfbea`).
- **1-element `/Filter` & `/DecodeParms` array unwrapping & `/SMask /Decode` inversion (`raster.blood`):** Fixes `test_4224.pdf` (**`MAE 29.87 / 225.15 → 11.34 / 255`**, `85.91%` match) and `test2093.pdf` (**`MAE 86.75 → 26.57 / 255`**) (`af26d53`).
- **ICC `XYZ D50 → sRGB` transform (`colorspace.blood`):** Converted `rXYZ/gXYZ/bXYZ` linear CIE XYZ D50 output through the Bradford-adapted D50 → linear sRGB matrix and re-encoded with `cs_linear_to_srgb` (`test_3863.pdf`: **`158.12 → 90.90 → 14.79`**, `test_3789.pdf`: `48.35 → 25.61`, `test_4147.pdf`: `44.18 → 28.84`, `test_4034.pdf`: `33.98 → 16.40`, `test_4263.pdf`: `31.75 → 18.00`) (`81f08c9`).
- **Tiling pattern transparent overlay & cell cap (`mesh_shading.blood`, `raster.blood`):** Skip untouched white pixels in `render_tiling_pattern_fill` and raise pattern cell cap from `256` to `1024` (`cw * ch <= 524_288`) (`bug1945.pdf`: **`MAE 79.30 → 43.10 / 255`**) (`025094d`).

### Verified (Blood `0.0.26`)
- `blood check`: **`ok: check`**
- `blood test -k jpx_t2`: **`3 / 3 PASS`**
- **MuPDF visual fidelity (72 DPI, 196/199 compared, 0 `pageblood` errors/timeouts):** Mean MAE **`11.32 → 6.49 / 255` (-42.7%)**, Median MAE **`3.47 → 3.24 / 255`**, Median match **`92.94% → 94.42%`**, `HIGH (MAE > 15)` **`37 → 22` (-40.5%)**.
- **Offline corpora (`1,838` PDFs, `0` crashes):** MuPDF **`199 / 199 PASS (100.0%)`**, PDF.js **`1,114 / 1,134 PASS (98.2%)`** solo (`73.6 ms` median), `zpdf` adversarial **`121–122 PASS / 383 PDF_ERROR`**.

## [0.18.0] - 2026-12-29

### Added
- **High-level page manipulation API (`writer.blood`, `lib.blood`):** Added `extract_pages`, `extract_page_range`, `reorder_pages`, `split_pdf`, and `merge_pdfs` using incremental updates (preserving original indirect objects, streams, fonts, resources, and inherited `/Pages` attributes). (`cf3f365`)
- **Structured Markdown / HTML / JSON export API & CLI (`toolkit.blood`, `bench_cli.blood`, `lib.blood`):** Added `extract_page_markdown`, `extract_doc_markdown`, `extract_page_html`, `extract_doc_html`, `extract_page_json`, and `extract_doc_json` (font-size `H1–H3` heading detection, baseline line grouping, HTML/JSON escaping) plus `md`, `json`, and `html` CLI subcommands (`-o <file>` or stdout, `-p <page>` or full doc).
- **Unit tests (`lib.blood`):** Expanded suite to **`89`** tests (`extract_pages`/`reorder_pages`/`extract_page_range`/`split_pdf`/`merge_pdfs` and `structured export: markdown, html, and json`).

### Changed
- **Blood `0.0.26` toolchain & dependencies (`package.lock`):** Updated `brotli`, `color`, `image`, `regex`, and `xml` lockfile pins to `5e39bf1df33b` for Blood `0.0.26`. (`80661aa`)
- **Batched ICC RGB conversion (`colorspace.blood`, `raster.blood`):** Added `apply_icc_rgb_inplace` (parses ICC `A2B0` `mft2`/`mft1` and TRC/XYZ tags once with a precomputed 256-entry gamma LUT instead of re-parsing per pixel). Cut `pdf.js` corpus median render time **`95.8 → 73.6 ms` (`1.30×` faster)** and mean **`132.6 → 104.4 ms` (`1.27×` faster)**, and cleared `bug1721218_reduced.pdf` (`TIMEOUT` → `PASS`).

### Fixed
- **`/SMask` compressed filter decoding (`raster.blood`):** Added `CCITTFaxDecode`/`CCF`, `DCTDecode`/`DCT`, and `JBIG2Decode` dispatch inside `/SMask` (previously only `JPXDecode` and raw/generic stream filters were handled). Fixes `img-transparent.pdf` black background masking (**144 DPI vs MuPDF: `MAE 77.62 → 1.67 / 255`, match `66.78% → 96.39%`**).

### Verified (Blood `0.0.26`)
- `blood check`: **`ok: check`**
- `blood test`: new tests passing (`extract_pages`, `merge_two_pdfs`, `structured export`)
- Release binary: **`1.43 MB`** (`pageblood_bench.exe`)
- Offline corpus regression (`1,838` PDFs, **`0` crashes**): MuPDF **`199 / 199 PASS (100.0%)`**, PDF.js **`1,114 / 1,134 PASS (98.2%)` (`19 PDF_ERROR`, `1 TIMEOUT`, `0` crashes)**, `zpdf` adversarial **`122 PASS / 383 PDF_ERROR / 0 TIMEOUT`** (solo retest on `GHOSTSCRIPT-693512-0.pdf`).

## [0.17.0] - 2026-12-27

### Added
- **Official pure-Blood `color 0.1.0` (`colorspace.blood`):** Added zero-FFI, zero-capability `Dep { name: "color", source: .Blood }` and wired `cs_srgb_to_linear`, `cs_linear_to_srgb`, and `cs_contrast_ratio` (`color.Transfer.decode`/`encode`, `color.contrast_ratio`).
- **Official pure-Blood `xml 0.1.0` (`toolkit.blood`):** Added zero-FFI, zero-capability `Dep { name: "xml", source: .Blood }` and wired `extract_xmp_tags_bytes` / `extract_xmp_metadata_tags` (streaming `/Catalog -> /Metadata` XMP tag scanner).
- **Official pure-Blood `regex 0.1.0` (`toolkit.blood`):** Added zero-FFI, zero-capability `Dep { name: "regex", source: .Blood }` and wired `find_regex_matches` / `search_page_text_regex` (`regex.Matcher.compile` + `regex.find_all`).
- **Pure-Blood LCS line diff (`toolkit.blood`):** Added `diff_text_lines` and `diff_pdf_page_text` in pure Blood (avoiding `allow_ffi: true` on external `diff` package while staying 100% zero-FFI & WASM-safe).
- **Unit test (`lib.blood`):** Expanded suite to **`87 / 87`** passing tests on Blood **`0.0.25`**.

### Changed
- **Standard sRGB AA blending (`raster.blood`):** Switched `blend_pixel_clipped` from gamma-2.0 linear blending (`blend_chan_linear`) to standard sRGB alpha blending (matching MuPDF/PDF spec). Eliminates washed-out text stems over tinted watermarks, cuts visual diff **MAE by `22–33%`** across a 10-page A4 `Type0` document (`0.61–3.40 / 255`, `88.9–98.1%` pixels within `±5/255`, dark-pixel ratio `0.85× → 1.02–1.04×`), and speeds up text-page rendering by **`1.3×–2.1×`** (drops 3 `approx_sqrt` calls per AA pixel).

### Verified (Blood `0.0.25`)
- `blood check`: **`ok: check`**
- `blood test`: **`87 / 87 PASS`** (`executed=19`, `cached=68`, `failed=0`)

## [0.16.0] - 2026-12-27

### Added
- **Official pure-Blood `brotli 0.1.0` (`syntax.blood`):** Added zero-FFI, zero-capability `Dep { name: "brotli", source: .Blood }` and wired `brotli.decompress(cur, max_out)` for `BrotliDecode` (with PNG predictor support). Decodes and renders 25-page PDF 2.0 RFC 7932 Brotli-compressed xref streams (`Brotli-Prototype-FileA.pdf` → `1224×792` PNG, `302,360 B`).
- **Official pure-Blood `image 0.1.0` (`decode_img.blood`):** Added zero-FFI, zero-capability `Dep { name: "image", source: .Blood }` and wired `image.jpeg_decode(input, image.Caps.default(), 1)` as the fast path in `decode_jpeg`, adding full **progressive JPEG (`SOF2`)**, `SOF1`, Adobe/JFIF/RGB component IDs, and restart-interval support with graceful fallback to the existing decoder.

### Verified (Blood `0.0.25`)
- `blood check`: **`ok: check`**
- `blood test`: **`86 / 86 PASS`** (`executed=16`, `cached=70`, `failed=0`)
- Release binary: **`1.40 MB`** (`pageblood_bench.exe`)
- Offline corpus regression: MuPDF **`199 / 199 PASS (100.0%)`**, PDF.js **`1,112 / 1,134 PASS (98.1%)` (`19 PDF_ERROR`, `3 TIMEOUT`, `0` crashes)** — `PDF_ERROR` dropped `20 → 19` and `page index out of range` dropped `5 → 4` with `BrotliDecode`.

## [0.15.0] - 2026-12-27

### Added
- **Bbox-scoped non-rectangular `ClipMask` (`raster.blood`):** Added `apply_clip_mask_restore_at(mut pm, saved, mask, ox, oy)` and wired live `W`/`W*` → `n` clipping strictly scoped to the clamped `path_bbox` instead of full-page allocation (drops cover+emblem render time from `801 ms → 184.5 ms`, `4.3×` faster).
- **Live `/PatternType 1` tiling fill & stroke dispatch (`raster.blood`):** Threaded `patterns: [XObjEntry]` through `execute_content_stream` and all call sites; wired `scn`/`sc` pattern cells into `f`/`F`/`f*`/`B`/`b`/`B*`/`b*` and `SCN`/`SC` stroke cells via bbox-scoped `stroke_segments_pattern` into `S`/`s`/`B`/`b`/`B*`/`b*`.
- **Shadings Types 2–7 (`shading.blood`):** Dispatched `ShadingType 5` (lattice mesh) and `ShadingType 6/7` (Coons/tensor patch) inside `render_shading`.
- **ICC color management (`colorspace.blood`, `raster.blood`):** Added `ICCBased` `/Alternate` fallback, `parse_icc_curv_gamma` (`rTRC`/`kTRC`), `parse_icc_rgb_matrix` (`rXYZ`/`gXYZ`/`bXYZ` `XYZType`), `parse_icc_mft_tag_kind`, `eval_icc_mft1_lut_rgb` (8-bit trilinear CLUT), `eval_icc_mft2_lut_rgb` (16-bit CLUT), and `eval_icc_rgb_with_profile` wired live into `ImgData.Rgb8` image decoding.
- **Transparency groups & `/SMask` (`blend.blood`, `raster.blood`):** Added `/ExtGState /SMask /G` luminosity mask rendering, `/Group /I` isolated/non-isolated backdrop handling, `/Group /K` knockout flag & ISO 32000-1 §11.4.6 `blend_knockout_object` compositing, and `fgs.blend_mode` forwarding.
- **`DisplayList` session helper (`raster.blood`):** Added `session_render_page_cached_dl` to compile once and replay cached `DisplayList`s via `PdfSession`.
- **CFF / Type 1 subroutines (`cff.blood`, `type1.blood`, `raster.blood`):** Added `decode_type2_charstring_with_subrs` (`callgsubr`/`callsubr`, depth-8 guard, hoisted `FontEntry.cff_gsubrs` wired live) and `decode_type1_charstring_with_subrs` (`callsubr`/`return`, depth-8 guard).
- **TrueType hinting VM (`ttf.blood`, `tt_hint.blood`):** Added `ttf_load_hint_tables` (`fpgm`/`prep`/`cvt`), `tt_run_font_programs`, `FDEF`/`ENDF`/`CALL` function table (depth-8 guard), `SHP[0/1]`, `SHC[0/1]`, `SHPIX`, and stack-balanced `DELTAP1–3`/`DELTAC1–3`.
- **OpenType `GSUB`/`GPOS` shaping (`shaping.blood`, `raster.blood`):** Added `otf_find_gsub_gpos_tables`, `otf_read_script_tags`, `otf_read_feature_tags`, `otf_read_lookup_count`, `otf_count_gsub_context_lookups`, `GSUB` Types 1 (`SingleSubst`), 2 (`MultipleSubst`), 3 (`AlternateSubst`), 4 (`LigatureSubst`), `GPOS` Types 1 (`SinglePos`), 2 (`PairPos` kerning, wired live in `draw_text_bytes`), 4 (`MarkToBase`), 6 (`MarkToMark`), Arabic Lam-Alef ligatures, and `is_arabic_diacritic`.
- **PDF 2.0 / V5 security (`crypto.blood`):** Added `verify_pdf_v5_owner_password` (Algorithm 12), `verify_pdf_v5_perms_magic` (`'adb'`), and `PdfPermissions` / `decode_pdf_permissions` (Table 22).
- **Unit tests (`lib.blood`):** Expanded suite to **`86/86`** passing tests on Blood **`0.0.24`**.

### Changed
- **Blood `0.0.24` toolchain compatibility:** Updated struct-variant pattern matches and view-escape borrows across the crate (`blood check` + `blood test` 86/86 green; release binary `1.01 MB`).
- **Benchmarks vs PyMuPDF 2.3 (MuPDF 1.28.7) at 144 DPI:** 3-run median cold CLI **`127.6–184.5 ms`** (`2.3×–3.1×` faster than cold PyMuPDF `355.2–426.0 ms`), peak RSS **`14.7–44.7 MB`** (`2.5×–3.6×` less RAM on text pages vs `52.7–59.8 MB`), exact dimensions, **`MAE 2.05–4.13 / 255`** (`89.1–95.3%` pixels within `±5/255`).
- **Offline corpus regression (`1,838` PDFs, `0` crashes):** MuPDF **`199 / 199 PASS (100%)`**; `zpdf` adversarial **`122 PASS / 383 PDF_ERROR / 0 TIMEOUT`**; PDF.js **`1,112 / 1,134 PASS (98.1%) / 20 PDF_ERROR / 2 TIMEOUT`**.

### Fixed
- Removed unscaled FUnit TrueType hinting write-back from `glyph_cache_get_or_load` and unconditional `GSUB` LookupType 1 execution from `draw_text_bytes` (preserving exact glyph shapes and metrics).

## [0.14.0] - 2026-12-27

### Added
- **Bounded decoded Image XObject cache (`raster.blood`):** Added `images: Map<u64, DecodedImage>` (`128` entries / `4M px` cap) on `GlyphCache`, speeding up `issue269_2.pdf` (`14.58 s → 9.71 s`), cover-page CFF+image rendering (`468 ms → 248 ms`, `3.18×` faster vs initial `789 ms`), and tying MuPDF on text-heavy 144 DPI pages (`152 ms` vs `152.7 ms`).
- **Pure-Blood PDF merge (`writer.blood`, `bench_cli.blood`):** Added `merge_two_pdfs` (rewrites doc B object headers/refs by `+offset` into a combined `/Pages` + `/Catalog`) and the `pageblood merge -o out.pdf <a.pdf> <b.pdf>` CLI command (verified with both `pageblood info` and MuPDF).
- **Per-page XObject stream `AssetCache` & `session_compile_page` (`raster.blood`):** Added `streams: AssetCache` onto `GlyphCache` with `get_stream_bytes_cached` for Form XObjects, `session_compile_page` on `PdfSession`, tight `/BBox`-sized offscreen `group_pm`, single-pass `get_page_refs` via `render_page_tile_with_pages`, and `cff_subr_bias` / `cff_find_gsubrs_index` (`cff.blood`).
- **Desktop GUI fallback fonts & async first frame (`pageblood-gui`):** Wired bundled `Tinos-Regular-WinAnsi.ttf` + Windows OS fallback fonts and painted the window shell before rendering page 1 (warm median `737 ms → 593 ms`).
- **Opt-in OS font substitution & bundled `Tinos` serif fallback (`syntax.blood`, `raster.blood`, `bench_cli.blood`, `assets/fonts/`):** Added pure-Blood, zero-FFI, WASM-safe `SysFont`, `PdfDoc.sys_fonts`, `doc_add_system_font`, and `match_system_font`; bundled a `15.6 KB` WinAnsi/Latin-1 subset of **Tinos-Regular** (Apache 2.0, metric-compatible with Times New Roman) with `TINOS_APACHE_2.0_LICENSE.txt`; wired optional Windows/Linux fallback font probing in `bench_cli.blood`.
- **CLI drop-in parity (`bench_cli.blood`):** Added `info` (pages, encryption, page 1 size, `/Info` metadata), `text` (`-p page` / `-p 0` all pages via `extract_page_text_clean`), `outline` (indented bookmark tree via `get_outlines`), `extract` (per-page text/links summary + signatures + `StructTree`), and `clean` (incremental rewrite via `writer.blood`).
- **Thin C ABI wrapper (`capi/`):** Added `capi/package.blood`, `capi/capi.blood`, and `capi/pageblood.h` (`pb_c_page_count`, `pb_c_is_encrypted`, `pb_c_page_size_pt`, `pb_c_render_page_rgba`, `pb_c_extract_text`, `pb_c_outlines_json`) keeping core `pageblood` 100% pure Blood and zero-FFI.
- **Visual diff CI & fuzz smoke harness:** Added `.github/workflows/visual-diff.yml` (MuPDF MAE + fuzz smoke on push/PR) and `scripts/fuzz_smoke.py` (`100` mutated PDF cases, `0` crashes, `0` timeouts).
- **Mesh/tiling & ICCBased evaluation (`mesh_shading.blood`, `colorspace.blood`):** Added `eval_coons_patch`, `render_coons_patch` (Type 6/7 tessellated Gouraud patches), `render_tiling_pattern_fill` (`/PatternType 1`), and wired `eval_icc_trc_gamma` + `eval_icc_matrix_rgb` into `ColorSpace.ICCBased`.
- **Annotations, signatures, Tagged PDF & permissions (`writer.blood`, `toolkit.blood`):** Added `writer_add_text_note_annot`, `writer_add_highlight_annot`, `inspect_signatures` (PAdES/PKCS#7 `/ByteRange` + `/Contents`), `extract_structure_tree` (`/StructTreeRoot`), and `get_pdf_permissions` (`/Encrypt /P`).

### Changed
- **README redesign & benchmark docs (`README.md`, `assets/banner.png`):** Added custom crimson blood-dripping hero banner, feature cards, corpus results table, desktop GUI performance comparison table vs SumatraPDF and Adobe Acrobat DC, privacy section, collapsible 5-pillar roadmap, contributing guidelines, and Apache 2.0 attribution for the bundled `Tinos` subset.
- **Zero lint advice (`raster.blood`, `syntax.blood`):** Removed `@derive(Copy)` from 264-byte `GState` (explicit `.clone()` at save/annot sites) and dropped `unused_fails` from `decode_ascii_hex`, bringing `blood lint` advice count to **`0`**.

### Fixed
- **`CIDFontType0` (`FontFile3` / CFF) & 2-byte `Identity-H` rendering (`cff.blood`, `raster.blood`):** Refactored `cff_find_topdict_op`, added `cff_find_charset_offset` and `cff_lookup_gid_by_cid` (Formats 0, 1, 2), loaded `FontFile3` from `DescendantFonts[0] -> FontDescriptor`, and decoded 2-byte big-endian CIDs (`step = 2`) with `cid_widths` in the non-TTF path of `draw_text_bytes`.
- **Standard-14 AFM widths & `/ToUnicode` CTL shaping (`raster.blood`):** Wired `std14_afm_width` fallback into `draw_text_bytes` and decoded text through `fentry.tounicode` (respecting `is_cid` 2-byte step) before calling `shape_codepoints_ctl`.
- **Uniform `ParseLimits` enforcement (`syntax.blood`):** Enforced `default_parse_limits().max_stream_bytes` on raw input, single filters, and every step of chained `/Filter` arrays in `decode_stream_raw` / `apply_single_filter` with overflow-safe bounds checks.
- **Zero-crash `Xero-Team/zpdf` adversarial corpus hardening (`496 / 496` malformed/adversarial PDFs, `0` crashes, `112 PASS`, `383 PDF_ERROR`, `1 TIMEOUT`):**
  - `parse_xref_stream_at` (`syntax.blood`): validated `/W` widths (`0..=8`), ignored negative `/Size` and `/Index` values, capped `start_num + count` at `500,000`, and bounds-checked `idx < xref.len()` (fixes negative-to-`u64` underflow trap in `GHOSTSCRIPT-695040-0.zip-97.pdf`).
  - `get_object_depth` / `get_object` (`syntax.blood`): detected self-referential `/ObjStm` entries (`objstm == num`), capped `/ObjStm` nesting depth at `16`, and bounds-checked `data_start`/`data_len`, `/First`, `/N`, and entry offsets (fixes shared stack overflow in `GHOSTSCRIPT-700434-0.pdf` and `PDFIUM-1233-0.pdf`).
  - `parse_hex_string` (`syntax.blood`): skipped stray non-hex bytes inside `<...>` instead of failing with `invalid hex digit` (eliminates `6× invalid hex digit`).
  - `render_page_to_pixmap`, `render_page_to_rgba`, and `render_page_tile_impl` (`raster.blood`): rejected zero, negative, or oversized (`> 1,000,000 pt`) page dimensions and clamped scaled pixel dimensions to `1..=4,096` (and tile dimensions to `1..=16,384`; fixes `arena_out_of_memory` in `cairo-10209-1.pdf`).

## [0.13.3] - 2026-12-26

### Fixed
- **100% `pymupdf/PyMuPDF` test corpus (`198 / 198`, `0` errors, `0` timeouts, `0` crashes):**
  - Wrapped `/Indexed` palette lookup table `decode_stream_raw` in `colorspace.blood` with graceful `try/catch` for truncated FlateDecode streams.
  - Wrapped Image XObject `get_stream_bytes` in `raster.blood` with graceful `try/catch` so corrupt image streams do not abort page rendering.

## [0.13.2] - 2026-12-26

### Added
- **Pure-Blood FIPS 180-4 SHA-384 / SHA-512 & FIPS 197 AES-128-CBC encrypt (`crypto.blood`):** Implemented exact **ISO 32000-2 §7.6.4.3.4 Algorithm 2.B** inside `compute_hash_r6` (64× `K1` expansion, AES-128-CBC encryption, `E[0..16] mod 3` dispatch to SHA-256/384/512), fixing all 3 `AESV3` (V5/R6) empty-password PDFs in the `mozilla/pdf.js` corpus (`1,110 / 1,116` = **`99.5%` valid unencrypted corpus pass rate**, **`0` crashes**).

### Fixed
- **256-entry shading color LUT (`shading.blood`):** Precomputed axial/radial color LUT before pixel loops instead of re-evaluating PDF functions per pixel (~10×+ speedup on multi-shading PDFs).
- **Transparency group fast path (`raster.blood`):** Restricted offscreen `group_pm` allocation to non-opaque groups (`fill_alpha < 0.999`) and clipped the composite loop to `fgs.clip`; skipped eagerly cloning large `parent_xobjs` (`> 2,048` entries).
- **Broken `/Pages` & null `/Contents` recovery (`syntax.blood`):** Added direct xref `/Type /Page` scan fallback inside `get_page_refs` when `/Root -> /Pages` yields 0 pages (or `/Pages` is missing), and returned `[]` on `PdfObj.Null` in `get_page_contents`.

## [0.13.1] - 2026-12-26

### Fixed
- **Full `mozilla/pdf.js` corpus hardening (1,077 → 1,102 / 1,116 valid unencrypted PDFs = `98.7%`, `0` crashes):**
  - Guarded `parse_xref_table_at` and `ensure_xref_len` against negative / >500,000 xref subsection bounds (eliminates the sole arena OOM crash).
  - Implemented ISO 32000-1 §7.3.10 null fallback in `get_object` for free, out-of-range, and out-of-bounds-offset indirect references, plus empty-page-tree `repair_xref` fallback in `load_pdf`.
  - Added malformed dictionary recovery (skipping stray tokens before `/`) and cyclic page-tree termination (`depth > 64`).
  - Made `decode_ascii_hex` tolerate stray non-hex bytes (matching MuPDF/pdf.js).
  - Wrapped optional `/ToUnicode`, `/CIDToGIDMap`, font streams (`FontFile`/`FontFile2`/`FontFile3`), `/Contents [...]` array parts, and corrupt Form XObject streams in graceful `try/catch` (eliminates all `expected stream` failures).
  - Added AES-256-CBC zero-IV `/UE` key unwrapping and direct `file_key` stream decryption for V5 (`AESV3`) in `crypto.blood`.
  - Wired auto-decryption for encrypted `/ObjStm` compressed object streams in `syntax.blood` (fixing `AESV2` encrypted PDFs).
  - Capped extreme poster page renders at a `4,096 px` max side inside `render_page_to_pixmap` to prevent runaway memory/timeouts.
  - Fixed `LenderKilled` borrow error on `args[i]` in `bench_cli.blood`.

### Added
- **Offline corpus triage runner (`scripts/run_corpus.py`):** Per-PDF timeout runner with error bucketing and optional MuPDF `--diff`.

## [0.13.0] - 2026-12-26

### Added
- **Toolkit module (`toolkit.blood`):** Added `downsample_rgb_box` (2D box-filter RGB downsampling), `redact_content_ops` (token-level text/image strip + blackout box), `dedup_form_field_name` (AcroForm merge deduplication), and `validate_pdfa_basic` (PDF/A-1b/2b rule checks for `/Encrypt`, trailer `/ID`, header version, and `/OutputIntents`).
- **`mutool draw`-compatible CLI flags (`bench_cli.blood`):** Added `-o <out.png>`, `-r <dpi>`, and `-p <page>` alongside legacy positional args (`<input.pdf> [out.png] [dpi]`).
- **Fonts, encodings & hinting (`ttf.blood`, `cff.blood`, `encoding.blood`, `raster.blood`):**
  - `ttf_find_table` (`fpgm`/`prep`/`cvt `), `ttf_glyph_instructions` (`glyf` simple-glyph bytecode extractor wired into `glyph_cache_get_or_load`), and `ttf_hint_apply_to_glyph`.
  - Safe `return` (`11`) and `callsubr`/`callgsubr` (`10`/`29`) handling in `decode_type2_charstring`.
  - Exact Adobe AFM ASCII width tables (`std14_afm_width`) for Helvetica, Times-Roman, and Courier.
  - `symbol_to_cp`, `zapf_to_cp`, `extract_encoding_differences`, and `apply_encoding_differences`.
  - `has_type3_charproc` and recursive `render_type3_charproc`.
- **Content, color & compositing (`content.blood`, `colorspace.blood`, `mesh_shading.blood`, `raster.blood`):**
  - `normalize_inline_image_key` and `parse_inline_image_block` (`BI ... ID <binary> EI`).
  - Upgraded `cmyk_to_rgb` to Adobe's **US Web Coated SWOP** polynomial approximation (rich near-black for 100% K).
  - `eval_icc_trc_gamma` and `eval_icc_matrix_rgb` (3×3 ICC color matrix).
  - `render_type5_lattice_mesh` dispatching Type 5 lattice grids through `fill_gouraud_triangle`.
  - `apply_form_smask_luminosity` modulating alpha by luminance via `blend_group_composite`.
  - `compile_page_display_list` and `DisplayList` cache (`display_lists`, `session_push_display_list`, `session_replay_display_list`) on `PdfSession`.
- **Codecs, text & security (`decode_img.blood`, `jbig2_jpx.blood`, `text.blood`, `syntax.blood`, `crypto.blood`, `writer.blood`):**
  - `JpegSof2Scan`, `parse_progressive_jpeg_scans`, `jpeg_sof2_accumulate_block`, and `decode_ccitt_g3_2d` wired for `K > 0`.
  - `decode_jbig2_text_region`.
  - `dehyphenate_text` and `extract_page_text_clean`.
  - Central `ParseLimits` (`default_parse_limits`, `check_stream_limit`) enforced in `decode_flate`.
  - Constant-time `verify_pdf_v5_password` (ISO 32000-2 Algorithm 11 `/U[0..32]` check) and `writer_put_obj_encrypted`.
- **Unit tests (`lib.blood`):** Added 16 new tests covering all additions (**`71/71` passing** on Blood `0.0.23`).

### Changed
- Updated `README.md` roadmap to remove stale already-shipped items.

## [0.12.0] - 2026-12-26

### Added
- **JPX Tier-2 & JBIG2 symbol/refinement codecs (`jbig2_jpx.blood`):**
  - Added `JpxBitReader`, `JpxTagTree` (`tag_tree_new`, `tag_tree_decode`), and `jpx_decode_tile_blocks`, wired into `decode_jpx_image` for multi-code-block images.
  - Added `Jbig2Symbol`, `decode_jbig2_symbol_dict`, `decode_jbig2_refinement_region` (Templates 0/1), and `jbig2_blit_symbol` (OR/AND/XOR/REPLACE), wired into `decode_jbig2_image` for symbol dict (`seg_type == 0`) and refinement (`seg_type == 40/42`) segments.
- **Complex text layout (`shaping.blood`):** Added `ctl_is_rtl`, `bidi_class_of`, `bidi_reorder_visual`, Arabic contextual joining & presentation form shaping (`shape_arabic_presentation_forms`), Indic pre-base matra reordering (`reorder_indic_prebase_matras`), and `shape_codepoints_ctl` wired into `draw_text_bytes`.
- **TrueType bytecode hinting VM (`tt_hint.blood`):** Added `TtHintVm`, `tt_vm_new`, `tt_vm_exec` (push/stack, arithmetic/26.6 rounding, storage/CVT, `IF`/`ELSE`/`EIF`, `SVTCA`, `MDAP`/`MIAP`/`MDRP`/`MIRP`, `IUP[0/1]`), and `tt_apply_instructions` wired into `draw_text_bytes`.
- **Transparency groups & active render wiring (`raster.blood`, `crypto.blood`):**
  - Form XObject `/Group << /S /Transparency >>` renders to an offscreen group pixmap and composites via `blend_group_composite`.
  - Wired `blend_chan_linear` into `blend_pixel_clipped`, `apply_line_joins` into `S`/`s` strokes, `is_progressive_jpeg` into `DCTDecode`, and `derive_pdf_v5_file_key` / `compute_hash_r6` into `parse_security_handler` (`v >= 5`).
- **API tightening & lint cleanup:**
  - Tightened 39 internal helpers from `pub fn` to `fn`.
  - Reduced `blood lint` advice from **16 → 1**, `silent_catch` warnings from **6 → 0**, `unwired_export` warnings from **64 → 31**, and total warnings from **82 → 41**.
  - Added `@derive(Copy)` to 6 small structs (`BitReader`, `JpegComp`, `Jbig2Segment`, `JpxHeader`, `MqContext`, `TilingPatternInfo`), removed 5 `needless_clone` sites, pre-reserved `decode_ascii85` and `ensure_xref_len`, dropped unused `fails` on `apply_png_predictor`, and replaced `remove(0)` in `asset_cache_put`.
  - Replaced catch-all `_` catches with explicit `std.compress.deflate.Error`, `std.NotFound`, and `std.Malformed` matches.
- **Unit tests (`lib.blood`):** Added 4 new tests covering JPX tag trees/multi-block tiles, JBIG2 symbol dict/refinement/blit, bidi/Arabic/Indic shaping, and the TrueType hinting VM (**`55/55` passing** on Blood `0.0.23`).

### Fixed
- **JP2 `/SMask` handling (`raster.blood`):** Dispatched `/Filter /JPXDecode` `/SMask` streams to `decode_jpx_image` with graceful `try/catch` fallback instead of aborting page renders on unsupported mask filters.
- **GitHub Pages WASM deployment:** Switched Pages `build_type` from `legacy` branch deploy to `workflow` so built-in `pages-build-deployment` can no longer overwrite `pageblood.wasm` (verified live HTTP `200 OK`, `application/wasm`).

## [0.11.0] - 2026-12-26

### Added
- **JBIG2 & JPEG 2000 codecs (`jbig2_jpx.blood`):**
  - Full stateful ITU-T T.88 / ISO/IEC 14492 Annex E MQ arithmetic decoder (`MqContext`, `mq_context_new`, 47-entry `mq_nmps`/`mq_nlps`/`mq_switch` tables, `mq_decode_cx`).
  - JBIG2 arithmetic generic region decoder (`decode_jbig2_generic_arith`, Templates 0–3 + TPGDON) wired into `decode_jbig2_image`.
  - JPEG 2000 Reversible & Irreversible Color Transforms (`jpx_rct_inverse`, `jpx_ict_inverse`), CDF 9/7 irreversible 1D lifting inverse DWT (`jpx_idwt_97_1d`), and EBCOT Tier-1 code-block bitplane decoder (`jpx_ebcot_decode_block`).
- **Visual parity (`raster.blood`):** Added `blend_chan_linear` (gamma-2.0 linear-space alpha blending), `clip_mask_intersect` (nested non-rectangular `W`/`W*` clip mask intersection), and `apply_line_joins` (round `j=1` and bevel `j=2` joins).
- **Session asset caching (`raster.blood`):** Wired bounded `AssetCache` (8 MB) into `PdfSession` (`open_session`, `open_session_with_password`) with `session_cache_asset` and `session_get_asset`.
- **Transparency groups & blend compositing (`blend.blood`):** Added `blend_group_composite` (ISO 32000-1 §11.3.5) with soft-mask modulation across all blend modes.
- **R6 security & form updates (`crypto.blood`, `writer.blood`):** Added `compute_hash_r6` (ISO 32000-2 §7.6.4.3.4 Algorithm 2.B iterative SHA-256 derivation) and `writer_update_form_field` (escaped `/AcroForm` `/FT /Tx` field updates).
- **Unit tests (`lib.blood`):** Added 9 new tests covering all 5 parity tracks (`49/49` passing on Blood `0.0.23`).

## [0.10.0] - 2026-12-26

### Added
- **End-to-end password-aware rendering (`syntax.blood`, `crypto.blood`, `web/wasm.blood`):** Added `password: str` to `PdfDoc`, routed `get_stream_bytes` and `get_page_contents` through `doc.password`, and exported `pb_unlock_check`, `pb_outlines_json_pw`, `pb_links_json_pw`, `pb_text_spans_json_pw`, and `pb_render_page_into_pw` for browser-side decryption and rendering.
- **Browser viewer Web Worker & continuous scroll (`docs/worker.js`, `docs/index.html`):** Moved `pageblood.wasm` execution off the main UI thread into a dedicated Web Worker with zero-copy transferable `ImageData` buffers, added continuous multi-page scroll (`IntersectionObserver` lazy rendering with `Scroll`/`Single` toggle), and added an interactive password modal.
- **Desktop GUI `--password` support (`pageblood-gui/main.blood`):** Added `--password <pw>` CLI flag handling wired into `open_session_with_password` with clear status/error guidance.
- **PDF 1.7 V5 SHA-256 key derivation (`crypto.blood`):** Added `derive_pdf_v5_file_key`.
- **Shading, font & cache upgrades (`shading.blood`, `raster.blood`):** Wired `/ShadingType 4` dispatch to `render_type4_mesh_bytes`, added `type1_bytes` dispatch in `draw_text_bytes`, and added bounded `AssetCache` (`asset_cache_new`/`get`/`put`).
- **Unit tests (`lib.blood`):** Added `pdf v5 sha256 key derivation` and `asset cache bounded eviction` (40/40 passing on Blood `0.0.23`).

## [0.9.0] - 2026-12-26

### Added
- **Type 1 (`FontFile`) decoder (`type1.blood`):** Pure-Blood eexec & charstring decryptor (`type1_decrypt`, `type1_decrypt_eexec`, `type1_decrypt_charstring`) and `decode_type1_charstring`.
- **SHA-256 (`crypto.blood`):** Pure-Blood FIPS 180-4 `sha256_digest` for PDF 1.7 V5/R5/R6 AES-256 security handlers.
- **Non-rectangular clip masks & line caps (`raster.blood`):** `ClipMask`, `clip_mask_from_path`, `clip_mask_apply` (8-bit analytic coverage mask), and `apply_line_caps` (`J = 2` square caps).
- **WASM encryption detection (`web/wasm.blood`):** Added `pb_is_encrypted` export.
- **Color & codec advances (`colorspace.blood`, `decode_img.blood`, `jbig2_jpx.blood`):** `tint_transform_linear`, `decode_ccitt_g3_2d`, and 2D separable 5-3 reversible inverse DWT (`jpx_idwt_53_2d`).
- **CI differential pixel-diff (`.github/workflows/pdfjs-corpus.yml`):** Added informational MuPDF pixel-diff reporting to `$GITHUB_STEP_SUMMARY`.
- **Unit tests (`lib.blood`):** Added 6 new tests (`sha256 known vector abc`, `type1 decrypt and charstring`, `clip mask non rect triangle`, `line cap square extends endpoints`, `jpx idwt 5-3 2d`, `tint transform linear`); `blood test` passes 36/36 on Blood `0.0.23`.

## [0.8.0] - 2026-12-26

### Added
- **Unified analytic 256-level AA (`raster.blood`):** Extended single-pass trapezoid `area` + `cover` rasterizer to even-odd (`f*`) fills using triangle-wave modulo-2 folding, removing the remaining 8× vertical supersampling loop (~110 lines removed).
- **CFF (`FontFile3`) rendering hookup (`raster.blood`):** Loaded `/FontFile3` Type 2 charstrings into `FontEntry` (`cff_bytes`, `cff_cs_off`) and rendered real glyph outlines inside `draw_text_bytes` with PDF `/Widths` advances and vector stroke fallback.
- **Incremental PDF writer (`writer.blood`):** Pure-Blood ISO 32000-1 §7.5.6 updater (`IncrementalWriter`, `writer_new`, `writer_put_obj`, `writer_finish`) appending modified objects, a new `xref` section, and a chained `/Prev` trailer.
- **Mesh shading & tiling pattern helpers (`mesh_shading.blood`):** Added `fill_gouraud_triangle` (barycentric RGB interpolation for Shading Types 4/5/6/7) and `parse_tiling_pattern_info` for `/PatternType 1`.
- **Unit tests (`lib.blood`):** Added `even odd analytic aa donut hole`, `incremental pdf writer roundtrip`, and `gouraud triangle shading` (30/30 passing on Blood `0.0.23`).

## [0.7.0] - 2026-12-26

### Added
- **Analytic 256-level signed-area AA (`raster.blood`):** Single-pass trapezoid `area` + `cover` rasterizer for non-zero winding fills (replacing vertical supersampling with continuous exact pixel coverage).
- **Image XObject `/SMask` compositing (`raster.blood`):** `draw_image_with_smask` decodes and multiplies grayscale soft masks per pixel when drawing RGB/mask images.
- **Display-list IR (`display_list.blood`):** `DrawCmd`, `DisplayList`, `replay_display_list` (with early bbox culling), and `fill_span_u8` fast horizontal blitter.
- **Real embedded font metrics (`text.blood`, `raster.blood`):** `FontMetrics`, `load_font_metrics` (Simple `/Widths` + `/FirstChar` and CID `/W` ranges), and `font_metrics_lookup` wired into both text-span extraction and glyph rendering.
- **Differential visual regression oracle (`scripts/diff_mupdf.py`):** Compares rendered PNGs pixel-by-pixel against MuPDF (`MAE` and tolerance match percentage).

### Fixed
- **Indirect `/DescendantFonts` resolution (`raster.blood`):** Resolved indirect xref references for `Type0` `/DescendantFonts` arrays so embedded TrueType fonts load reliably instead of falling back to vector stroke glyphs.
- Replaced personal local test PDF references in `lib.blood` with a public document; `blood test` passes 27/27.

## [0.6.0] - 2026-12-26

### Added
- **Browser WebAssembly viewer (`web/`, `docs/index.html`, `.github/workflows/pages.yml`):** Pure-Blood `pageblood.wasm` (~359 KB) running 100% client-side with zero uploads, plus drag-and-drop, Prev/Next, Zoom −/+, and a transparent selectable HTML text layer (`pb_text_spans_json`).
- **End-to-end text selection API (`text.blood`):** CTM tracking (`q`/`Q`/`cm`) in `extract_page_text_spans`, character-level bounding boxes (`TextChar`, `extract_page_text_chars`), case-insensitive `search_page_text`, `hit_test_text_spans`, and top-down `extract_page_text_spans_json`.
- **CFF / Type 2 charstring decoder (`cff.blood`):** `parse_cff_index`, `cff_index_item`, `cff_find_charstrings_offset`, and `decode_type2_charstring` supporting `rmoveto`/`hmoveto`/`vmoveto`/`rlineto`/`hlineto`/`vlineto`/`rrcurveto`/`endchar`.
- **Dashed strokes, clip & `/SMask` helpers (`raster.blood`):** `dash_segments` wired into `S`/`s`, `point_in_poly_even_odd`, `smask_ref` parsing in `ExtGState`, and `apply_smask_alpha`.
- **Unit tests (`lib.blood`):** Added coverage for CFF Type 2 charstrings, dashed segments & polygon clipping, `/SMask` alpha compositing, text search/hit-testing, `TextChar`, and JSON span export (26/26 passing on Blood `0.0.23`).

### Changed
- **Performance (`decode_img.blood`, `raster.blood`):** Replaced 1,024 `approx_cos()` calls per 8×8 JPEG block in `idct_8x8` with a precomputed 64-entry cosine table + DC-only row/column fast paths; optimized `fill_rect_fast` with hoisted RGBA8/RGB8 loops and fixed-point integer alpha blending (`>> 8`).
- **CI & toolchain:** Upgraded to Blood `0.0.23`, fixed `pages.yml` to install from the direct Linux release tarball, and bumped `pdfjs-corpus.yml` and `release.yml` to `0.0.23`.
- **Documentation (`README.md`):** Reorganized with badges, live viewer link, capability matrix, quick-start snippets, and module architecture table.

## [0.5.0] - 2026-12-25

### Added
- **Color spaces (`colorspace.blood`):** `ColorSpace` enum (`DeviceGray`, `DeviceRGB`, `DeviceCMYK`, `CalGray`, `CalRGB`, `Lab`, `ICCBased`, `Indexed`, `Separation`, `DeviceN`), `parse_colorspace`, `cs_eval_color`, and `expand_indexed_image` wired into `execute_xobject`.
- **Standard encodings & vector fallback font (`encoding.blood`, `stroke_font.blood`):** `winansi_to_cp`, `macroman_to_cp`, `decode_encoded_bytes`, `is_standard14_font`, and `std14_fallback_box`. Added pure-Blood ASCII vector stroke glyphs (`stroke_font_glyph`) wired into `draw_text_bytes` so Standard-14, Type 1, and CFF (`FontFile3`) fonts render readable text without embedded TrueType outlines.
- **Annotation `/AP` rendering (`raster.blood`):** `render_page_annotations` renders `/Annots` normal appearance (`/N`) Form XObjects transformed into `/Rect` via `/BBox` and `/AS` appearance state.
- **Blend modes (`blend.blood`, `raster.blood`):** All 16 PDF blend modes (`Normal` through `Luminosity`), stored in `GsEntry` / `GState` via `/BM`, and composited through `blend_pixel_bm` / `fill_rect_bm` (preserving `fill_rect_fast` for `Normal`).
- **Shadings & dash state (`shading.blood`, `raster.blood`):** `eval_pdf_function` (Type 0 sampled, Type 2 exponential, Type 3 stitching), `render_shading` (Type 2 axial, Type 3 radial), `load_shadings_from_dict`, and `sh` operator dispatch in page and Form XObject content streams. Added `dash_on`/`dash_off`/`dash_phase` state and `d` operator parsing.
- **Encryption & session helpers (`crypto.blood`, `raster.blood`):** Pure-Blood MD5, RC4 (40/128-bit), FIPS-197 **AES-128/256 CBC** decryption with PKCS#7 unpadding, Rev 2/3/4 key derivation, `parse_security_handler`, `decrypt_object_bytes`, `load_pdf_with_password`, `decrypt_and_decode_stream`, and `open_session_with_password` (wired into `pageblood-gui`).
- **JBIG2 & JPEG2000 foundations (`jbig2_jpx.blood`, `raster.blood`):** `parse_jbig2_segments`, `decode_jbig2_image` (with `/JBIG2Globals` and MMR→CCITT G4 bridge), `parse_jpx_header`, `decode_jpx_image`, ITU-T T.88 MQ arithmetic decoder core (`MqDecoder`, `mq_new`, `mq_decode_bit`), and 1D 5-3 reversible inverse DWT (`jpx_idwt_53_1d`).
- **Structured text spans & script detection (`text.blood`):** `TextSpan` struct, `extract_page_text_spans` returning text runs with `(x, y, width, height, font_size)` bounding boxes, and Unicode detectors `is_rtl_codepoint`, `is_indic_codepoint`, and `has_rtl_text`.
- **Unit tests (`lib.blood`):** Added unit tests covering `Indexed` color spaces, `WinAnsi`/`MacRoman` encodings, blend modes, MD5/RC4, JPX headers, MQ init & 5-3 IDWT, vector stroke glyphs, RTL/Indic detection, and text spans.

### Fixed
- Fixed `u32` addition overflow trap in `md5_digest` (`crypto.blood`) using wrapping 32-bit addition (`u32_wadd`).
- Updated hardcoded test output paths in `lib.blood` to match the repository location.

## [0.4.0] - 2026-12-25

### Added
- **Direct RGBA8 rendering (`raster.blood`):** `Pixmap.channels` (`3` RGB8 / `4` RGBA8), `pixmap_white_rgba`, `render_page_tile_to_rgba`, `render_page_to_rgba`, and `session_render_tile_rgba` to eliminate RGB→RGBA conversion copies for GPU viewers.
- **Fallback XRef repair (`syntax.blood`):** `repair_xref` scans raw PDF bytes for `N G obj` definitions and `/Type /Catalog` when `startxref` is missing or broken.
- **TrueType `cmap` Format 12 (`ttf.blood`):** non-BMP Unicode codepoint lookup alongside Format 4.
- **Standard-14 font metrics helper (`ttf.blood`):** `std14_approx_advance` for Courier/Times/Helvetica width estimation.
- **Form XObject `/BBox` clipping (`raster.blood`):** intersects Form XObject `/BBox` transformed into viewport space with the active clip rect.
- **Simple TrueType `/ToUnicode` → `cmap` mapping (`raster.blood`):** fixed Georgian/Cyrillic/Greek subset TrueType rendering.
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
- Unit & integration tests for CCITT G4 decoding, clipping paths, and tile rendering.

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
- Verified end-to-end rendering and text extraction on digital and CID TrueType PDFs.

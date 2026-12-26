/* pageblood-c — stable C ABI header matching capi/capi.blood. */
#ifndef PAGEBLOOD_H
#define PAGEBLOOD_H

#include <stdint.h>
#include <stddef.h>

#ifdef __cplusplus
extern "C" {
#endif

/* Returns page count >= 0, or -1 on PdfError. */
int32_t pb_c_page_count(const uint8_t *pdf_bytes, size_t pdf_len);

/* Returns 1 if encrypted, 0 if unencrypted, or -1 on PdfError. */
int32_t pb_c_is_encrypted(const uint8_t *pdf_bytes, size_t pdf_len);

/* Writes [width_pt, height_pt] into out_wh[0..2]. Returns 0 on success, <0 on error. */
int32_t pb_c_page_size_pt(const uint8_t *pdf_bytes, size_t pdf_len, uint32_t page_index, double *out_wh, size_t out_len);

/* Renders page to tightly-packed RGBA8 bytes. Returns byte count written, -(needed) if buffer too small, or -1 on error. */
int32_t pb_c_render_page_rgba(const uint8_t *pdf_bytes, size_t pdf_len, uint32_t page_index, double dpi, uint8_t *out_rgba, size_t out_len);

/* Extracts cleaned UTF-8 text. Returns byte count written, -(needed) if buffer too small, or -1 on error. */
int32_t pb_c_extract_text(const uint8_t *pdf_bytes, size_t pdf_len, uint32_t page_index, uint8_t *out_utf8, size_t out_len);

/* Exports document outlines as UTF-8 JSON. Returns byte count written, -(needed) if buffer too small, or -1 on error. */
int32_t pb_c_outlines_json(const uint8_t *pdf_bytes, size_t pdf_len, uint8_t *out_utf8, size_t out_len);

#ifdef __cplusplus
}
#endif

#endif /* PAGEBLOOD_H */

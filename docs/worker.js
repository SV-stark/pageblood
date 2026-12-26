// Dedicated Web Worker running pageblood.wasm off the main UI thread.
let wasm = null;
let pdfBytes = null;
let currentPassword = '';

function withBytes(bytes, fn) {
  const e = wasm.exports;
  const ptr = e.blood_alloc(bytes.length, 16) >>> 0;
  if (!ptr) throw new Error('WASM OOM allocating buffer');
  try {
    new Uint8Array(e.memory.buffer, ptr, bytes.length).set(bytes);
    return fn(ptr, bytes.length);
  } finally {
    e.blood_free(ptr, bytes.length);
  }
}

function withPassword(fn) {
  const e = wasm.exports;
  const pwBytes = new TextEncoder().encode(currentPassword || '');
  const pwPtr = pwBytes.length > 0 ? (e.blood_alloc(pwBytes.length, 1) >>> 0) : 0;
  if (pwBytes.length > 0) {
    new Uint8Array(e.memory.buffer, pwPtr, pwBytes.length).set(pwBytes);
  }
  try {
    return fn(pwPtr, pwBytes.length);
  } finally {
    if (pwPtr) e.blood_free(pwPtr, pwBytes.length);
  }
}

function callJsonExport(fnName, pdfPtr, pdfLen, extraArgs, pwPtr, pwLen) {
  const e = wasm.exports;
  const usePw = pwLen > 0 && typeof e[fnName + '_pw'] === 'function';
  const target = usePw ? (fnName + '_pw') : fnName;
  if (typeof e[target] !== 'function') return null;
  let cap = 64 * 1024;
  let bufPtr = e.blood_alloc(cap, 1) >>> 0;
  try {
    let n = usePw
      ? e[target](pdfPtr, pdfLen, pwPtr, pwLen, ...extraArgs, bufPtr, cap)
      : e[target](pdfPtr, pdfLen, ...extraArgs, bufPtr, cap);
    if (n < -1) {
      e.blood_free(bufPtr, cap);
      cap = -n;
      bufPtr = e.blood_alloc(cap, 1) >>> 0;
      n = usePw
        ? e[target](pdfPtr, pdfLen, pwPtr, pwLen, ...extraArgs, bufPtr, cap)
        : e[target](pdfPtr, pdfLen, ...extraArgs, bufPtr, cap);
    }
    if (n <= 0) return null;
    const jsonBytes = new Uint8Array(e.memory.buffer, bufPtr, n).slice();
    return JSON.parse(new TextDecoder().decode(jsonBytes));
  } catch (_) {
    return null;
  } finally {
    e.blood_free(bufPtr, cap);
  }
}

self.onmessage = async (ev) => {
  const msg = ev.data;
  try {
    if (msg.type === 'init') {
      const res = await fetch('./pageblood.wasm');
      if (!res.ok) throw new Error(`HTTP ${res.status} fetching pageblood.wasm`);
      const { instance } = await WebAssembly.instantiateStreaming(res, {});
      wasm = instance;
      if (typeof wasm.exports.__wasm_call_ctors === 'function') wasm.exports.__wasm_call_ctors();
      self.postMessage({ type: 'ready' });
    } else if (msg.type === 'load') {
      pdfBytes = new Uint8Array(msg.bytes);
      currentPassword = '';
      const result = withBytes(pdfBytes, (ptr, len) => {
        const enc = typeof wasm.exports.pb_is_encrypted === 'function'
          ? wasm.exports.pb_is_encrypted(ptr, len) : 0;
        const pageCount = wasm.exports.pb_page_count(ptr, len);
        const outlines = pageCount > 0 ? callJsonExport('pb_outlines_json', ptr, len, [], 0, 0) : [];
        return { enc, pageCount, outlines };
      });
      self.postMessage({ type: 'loaded', ...result });
    } else if (msg.type === 'unlock') {
      if (!wasm || !pdfBytes) return;
      const pw = msg.password || '';
      const pwBytes = new TextEncoder().encode(pw);
      const result = withBytes(pdfBytes, (pdfPtr, pdfLen) => {
        const e = wasm.exports;
        const pwPtr = pwBytes.length > 0 ? (e.blood_alloc(pwBytes.length, 1) >>> 0) : 0;
        if (pwBytes.length > 0) {
          new Uint8Array(e.memory.buffer, pwPtr, pwBytes.length).set(pwBytes);
        }
        try {
          const code = typeof e.pb_unlock_check === 'function'
            ? e.pb_unlock_check(pdfPtr, pdfLen, pwPtr, pwBytes.length) : -1;
          if (code > 0) {
            currentPassword = pw;
            const outlines = callJsonExport('pb_outlines_json', pdfPtr, pdfLen, [], pwPtr, pwBytes.length) || [];
            return { ok: true, pageCount: code, outlines };
          }
          return { ok: false, code };
        } finally {
          if (pwPtr) e.blood_free(pwPtr, pwBytes.length);
        }
      });
      self.postMessage({ type: 'unlocked', ...result });
    } else if (msg.type === 'render') {
      if (!wasm || !pdfBytes) return;
      const { pageIndex, dpi, reqId } = msg;
      const t0 = performance.now();
      const e = wasm.exports;
      withBytes(pdfBytes, (pdfPtr, pdfLen) => {
        withPassword((pwPtr, pwLen) => {
          const dimsPtr = e.blood_alloc(8, 4) >>> 0;
          let cap = Math.max(4 * 1024 * 1024, Math.ceil((dpi / 72) * (dpi / 72) * 800 * 1100 * 4));
          let outPtr = e.blood_alloc(cap, 16) >>> 0;
          const usePw = pwLen > 0 && typeof e.pb_render_page_into_pw === 'function';
          try {
            let n = usePw
              ? e.pb_render_page_into_pw(pdfPtr, pdfLen, pwPtr, pwLen, pageIndex, dpi, outPtr, cap, dimsPtr, 2)
              : e.pb_render_page_into(pdfPtr, pdfLen, pageIndex, dpi, outPtr, cap, dimsPtr, 2);
            if (n < -1) {
              e.blood_free(outPtr, cap);
              cap = -n;
              outPtr = e.blood_alloc(cap, 16) >>> 0;
              n = usePw
                ? e.pb_render_page_into_pw(pdfPtr, pdfLen, pwPtr, pwLen, pageIndex, dpi, outPtr, cap, dimsPtr, 2)
                : e.pb_render_page_into(pdfPtr, pdfLen, pageIndex, dpi, outPtr, cap, dimsPtr, 2);
            }
            if (n <= 0) {
              self.postMessage({ type: 'rendered', reqId, pageIndex, ok: false, code: n });
              return;
            }
            const dims = new Uint32Array(e.memory.buffer, dimsPtr, 2);
            const w = dims[0], h = dims[1];
            const rgba = new Uint8ClampedArray(e.memory.buffer, outPtr, w * h * 4).slice();
            const spans = callJsonExport('pb_text_spans_json', pdfPtr, pdfLen, [pageIndex], pwPtr, pwLen) || [];
            const links = callJsonExport('pb_links_json', pdfPtr, pdfLen, [pageIndex], pwPtr, pwLen) || [];
            const ms = Math.round(performance.now() - t0);
            self.postMessage(
              { type: 'rendered', reqId, pageIndex, ok: true, w, h, dpi, ms, rgba, spans, links },
              [rgba.buffer],
            );
          } finally {
            e.blood_free(outPtr, cap);
            e.blood_free(dimsPtr, 8);
          }
        });
      });
    }
  } catch (err) {
    self.postMessage({ type: 'error', message: err.message || String(err) });
  }
};

/* custo do quadro em vários pontos da ilha: node tests/perf.mjs [qualidade] [w] [h]
   Sem placa de vídeo o tempo é do rasterizador por software: serve para comparar versões, não para prever fps. */
import { serve, launch } from './shot.mjs'; const [,, q = 'media', W = 390, H = 844] = process.argv, s = await serve(), b = await launch(), p = await b.newPage({ viewport: { width: +W, height: +H } }); const err = []; p.on('pageerror', (e) => err.push(e.message)); const t0 = Date.now();
await p.goto(`http://localhost:${s.address().port}/index.html?teste=1&q=${q}`); await p.waitForFunction('window.ok', null, { timeout: 120000 }); const load = Date.now() - t0; await p.click('[data-a=sel]'); await p.click('[data-a=start]');
const R = await p.evaluate(async () => {
  const v = G.view(), gl = v.r.getContext(), px = new Uint8Array(4), fin = () => gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px), out = []; v.adapt = () => {}; const { world } = await import('./js/core/world.js'); const hubs = world().hubs, i = v.r.info; i.autoReset = false;
  for (let r = 0; r < 16; r += 1) { const u = G.me(); u.x = hubs[r].x; u.z = hubs[r].z; u.hp = 9999; u.path = null; for (let k = 0; k < 3; k++) advance(1 / 30); fin(); let c = 0; const d = v.draw; let t = performance.now(); v.draw = () => {}; for (let k = 0; k < 4; k++) advance(1 / 30); c = (performance.now() - t) / 4; v.draw = d; i.reset(); t = performance.now(); for (let k = 0; k < 4; k++) { v.draw(); fin(); } out.push([(performance.now() - t) / 4, i.render.triangles / 4, i.render.calls / 4, c]); }
  return out;
});
const m = (k) => R.reduce((a, r) => a + r[k], 0) / R.length, mx = (k) => Math.max(...R.map((r) => r[k])); console.log(q, `carga ${load} ms | desenho ${m(0).toFixed(0)} (pior ${mx(0).toFixed(0)}) ms | tri ${(m(1) / 1e3).toFixed(0)}k (pior ${(mx(1) / 1e3).toFixed(0)}k) | chamadas ${m(2).toFixed(0)} | cpu ${m(3).toFixed(2)} ms`, err.join(' ')); await b.close(); s.close();

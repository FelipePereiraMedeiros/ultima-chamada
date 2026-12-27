/* Roda dentro do jogo (assar.mjs o chama): desenha as folhas que antes eram montadas a cada abertura.
   icones(view): os 114 itens; caras(view): os dez retratos; vultos(view): a silhueta de campeões e criaturas. */
import * as THREE from '../../js/vendor/three.module.min.js';
import { ITEMS } from '../../js/core/data.js';
import { HEROES } from '../../js/core/moves.js';
import { itemGeo } from '../../js/render/items3d.js';
import { animate } from '../../js/render/anim.js';
import { retrata, usaLuz } from '../../js/real/luz.js';
import { V3, C, SH, VP } from '../../js/real/mat.js';
import { novoEf } from '../../js/real/assets.js';
import { armaMat } from '../../js/real/vivos.js';
import { FERAS } from '../../js/real/campeoes.js';

/* estúdio neutro */
let EST = null; export function estudio(r) {
  const s = new THREE.Scene(), cx = (x, y, z, w, h, c, k) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: c.multiplyScalar(k), side: 2 })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); }; s.background = C(0.05, 0.05, 0.065); cx(-4, 4, 4, 4, 4, C(1, 0.86, 0.7), 9); cx(5, 1, -3, 3, 6, C(0.5, 0.68, 1), 6); cx(4, 0, 5, 1.5, 5, C(1, 0.95, 0.9), 2.2); cx(0, -5, 0, 9, 9, C(0.5, 0.38, 0.3), 0.35); return retrata(r, s, new Set(s.children), new V3(), 1);
}
/* desenha a cena num quadro w x h e devolve um canvas */
function tira(r, sc, cam, w, h) {
  const rt = new THREE.WebGLRenderTarget(w, h, { samples: 4, colorSpace: THREE.SRGBColorSpace }), b = new Uint8Array(w * h * 4), cv = document.createElement('canvas'); r.setRenderTarget(rt); r.setClearColor(0, 0); r.clear(); r.render(sc, cam); r.readRenderTargetPixels(rt, 0, 0, w, h, b); r.setRenderTarget(null); rt.dispose();
  cv.width = w; cv.height = h; const x = cv.getContext('2d'), im = x.createImageData(w, h); for (let j = 0; j < h; j++) im.data.set(b.subarray((h - 1 - j) * w * 4, (h - j) * w * 4), j * w * 4); x.putImageData(im, 0, 0); return cv;
}
const luzEstudio = (r, sc, k) => { EST ||= estudio(r); usaLuz(sc, EST, k); if (k < 1) SH.value.forEach((v) => v.multiplyScalar(0.95)); VP.value.forEach((v) => v.set(0, -1e4, 0)); };

/* ---------- itens ---------- */
const RARO = [null, '110,214,130', '86,170,255', '190,120,255', '255,178,50'];
/* giro de cada tipo no quadro; `f` corta a haste e enche o ícone com a cabeça da arma */
const POSE = { espada: [0.12, 1.12, 0.78], adaga: [0.12, 1.12, 0.78], machado: [0.1, 1.2, 0.62, 0.92], martelo: [0.15, 1.12, 0.78, 0.72], cajado: [0.55, 0.0, 0.0, 0.5], lanca: [0.12, 1.2, 0.78, 0.72], arco: [-0.8, 0, -0.62] };
/* folha de ícones: devolve { id: [coluna, linha] } e o canvas */
export function icones(view, size = 144, cols = 12) {
  const renderer = view.r;
  const ids = Object.keys(ITEMS), rows = Math.ceil(ids.length / cols), cv = document.createElement('canvas'), map = {}, R = Math.round(size * 1.5); cv.width = cols * size; cv.height = rows * size;
  const ctx = cv.getContext('2d'), sc = new THREE.Scene(), cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 30), rt = new THREE.WebGLRenderTarget(R, R, { samples: 4, colorSpace: THREE.SRGBColorSpace });
  sc.add(new THREE.HemisphereLight(0xe4ecff, 0x6a5648, 1.75)); const d = new THREE.DirectionalLight(0xfff0dc, 2.7), b = new THREE.DirectionalLight(0x8ab4ff, 1.5); d.position.set(-2, 3, 4); b.position.set(3, 1, -2.5); sc.add(d, b);
  luzEstudio(renderer, sc, 1.5); const mat = armaMat(novoEf(), false), buf = new Uint8Array(R * R * 4), img = new ImageData(R, R), tmp = document.createElement('canvas'); tmp.width = tmp.height = R; const tc = tmp.getContext('2d'), v = new THREE.Vector3(), M = new THREE.Matrix4(), g = new THREE.Group(), A = new THREE.Mesh(undefined, mat); g.add(A); sc.add(g); g.rotation.order = 'ZXY'; cam.position.z = 12; ctx.imageSmoothingQuality = 'high';
  for (let i = 0; i < ids.length; i++) {
    const id = ids[i], it = ITEMS[id], geo = itemGeo(id), arma = it.t === 'arma', p = arma ? POSE[it.wt] : [0.32, -0.32, 0]; A.geometry = geo; g.position.set(0, 0, 0); g.scale.setScalar(1);
    if (it.wt === 'cajado') { g.rotation.order = 'ZXY'; g.rotation.set(0, 0, 0); g.quaternion.setFromEuler(new THREE.Euler(0, 0, -0.78)).multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(-Math.PI / 2 + 0.25, 0, 0))).multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(0, 0, Math.PI))); } else { g.rotation.order = 'ZXY'; g.rotation.set(p[0], p[1], p[2]); }
    g.updateMatrix(); M.copy(g.matrix); /* enquadra pelo que se vê, e não pela esfera em volta */
    const P = geo.attributes.position, zm = p[3] ? geo.boundingBox.max.z - p[3] : -1e9, e = [1e9, -1e9, 1e9, -1e9]; for (let j = 0; j < P.count; j += 2) { if (P.getZ(j) < zm && p[3]) continue; v.fromBufferAttribute(P, j).applyMatrix4(M); e[0] = Math.min(e[0], v.x); e[1] = Math.max(e[1], v.x); e[2] = Math.min(e[2], v.y); e[3] = Math.max(e[3], v.y); }
    const w = Math.max(e[1] - e[0], e[3] - e[2]), k = 1.76 / w; g.scale.setScalar(k); g.position.set((-(e[0] + e[1]) / 2) * k, (-(e[2] + e[3]) / 2) * k, 0);
    renderer.setRenderTarget(rt); renderer.setClearColor(0, 0); renderer.clear(); renderer.render(sc, cam); renderer.readRenderTargetPixels(rt, 0, 0, R, R, buf); renderer.setRenderTarget(null);
    const n = R * 4; for (let y = 0; y < R; y++) img.data.set(buf.subarray((R - 1 - y) * n, (R - y) * n), y * n); tc.putImageData(img, 0, 0);
    const c = i % cols, r = Math.floor(i / cols), x = c * size, y = r * size, h = size / 2; ctx.save(); ctx.beginPath(); ctx.rect(x, y, size, size); ctx.clip();
    if (RARO[it.r]) { const q = ctx.createRadialGradient(x + h, y + h, 0, x + h, y + h, h); q.addColorStop(0, `rgba(${RARO[it.r]},${0.3 + it.r * 0.07})`); q.addColorStop(0.6, `rgba(${RARO[it.r]},${0.1 + it.r * 0.03})`); q.addColorStop(1, `rgba(${RARO[it.r]},0)`); ctx.fillStyle = q; ctx.fillRect(x, y, size, size); if (it.r > 3) { ctx.translate(x + h, y + h); ctx.fillStyle = `rgba(${RARO[4]},.16)`; for (let a = 0; a < 10; a++) { ctx.rotate(Math.PI / 5); ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(-size * 0.055, -h); ctx.lineTo(size * 0.055, -h); ctx.fill(); } ctx.setTransform(1, 0, 0, 1, 0, 0); } }
    ctx.shadowColor = 'rgba(0,0,0,.55)'; ctx.shadowBlur = size * 0.05; ctx.shadowOffsetY = size * 0.025; ctx.drawImage(tmp, x, y, size, size); ctx.restore(); map[id] = [c, r];
  }
  rt.dispose(); return { png: cv.toDataURL('image/png'), mapa: { map, cols, rows } };
}
/* ---------- retratos ---------- */
/* de que distância fotografar: quem tem coroa, galhada ou serpentes pede mais espaço */
const FOCO = { criatura: 1.62, mumia: 1.72, dracula: 1.66, lobisomem: 1.85, sereia: 1.72, helsing: 1.72, fantasma: 1.5, medusa: 1.85, morgana: 1.95, noiva: 1.85 };
export function caras(view, S = 256) {
  const f = document.createElement('canvas'), x = f.getContext('2d'); f.width = S * 5; f.height = S * 2;
  HEROES.forEach(({ key }, i) => {
    const sc = new THREE.Scene(), c = view.corpo(key), cam = new THREE.PerspectiveCamera(22, 1, 0.1, 20); sc.add(c.g); c.g.rotation.y = -0.3; animate(c, 1, { v: 0, time: 1 }); c.somb.visible = false; luzEstudio(view.r, sc, 0.8);
    const a = new THREE.DirectionalLight(0xffcf9c, 4.4), b = new THREE.DirectionalLight(0x86a8ff, 3.4); a.position.set(-3, 2.2, 2.2); b.position.set(3, 1.6, -2.4); sc.add(a, b); c.g.updateMatrixWorld(true); const lg = FOCO[key], yy = new V3().setFromMatrixPosition(c.bones.head.matrixWorld).y + 0.075 + (lg - 1.5) * 0.09; cam.position.set(0, yy + 0.12, lg); cam.lookAt(0, yy - 0.02, 0);
    x.drawImage(tira(view.r, sc, cam, S, S), (i % 5) * S, ((i / 5) | 0) * S); c.free();
  }); return { png: f.toDataURL('image/png') };
}
/* ---------- vultos ---------- */
export function vultos(view, W = 128, H = 160, cols = 5) {
  const ids = [...HEROES.map((h) => h.key), ...FERAS], lins = Math.ceil(ids.length / cols), f = document.createElement('canvas'), x = f.getContext('2d', { willReadFrequently: true }), quem = {}; f.width = W * cols; f.height = H * lins;
  ids.forEach((id, i) => {
    const sc = new THREE.Scene(), c = view.corpo(id); sc.add(c.g); animate(c, 1, { v: 0, time: 1, wt: 'espada' }); c.somb.visible = false; c.g.updateMatrixWorld(true); luzEstudio(view.r, sc, 1);
    /* primeiro mede, depois enche o quadro */
    let L = 6, A = 7.5, cam, cv, e; for (let v = 0; v < 2; v++) { cam = new THREE.OrthographicCamera(-L / 2, L / 2, A, 0, -10, 20); cam.position.z = 5; cv = tira(view.r, sc, cam, W * (v ? 1 : 4), H * (v ? 1 : 4)); if (v) break; const w = cv.width, h = cv.height, d = cv.getContext('2d').getImageData(0, 0, w, h).data; e = [0, h]; for (let q = 0; q < w * h; q++) if (d[q * 4 + 3] > 60) { e[0] = Math.max(e[0], Math.abs((q % w) - w / 2)); e[1] = Math.min(e[1], (q / w) | 0); } A = (1 - e[1] / h) * A * 1.06; L = (e[0] / w) * L * 2 * 1.08; if (L / A < W / H) L = (A * W) / H; else A = (L * H) / W; }
    x.filter = 'blur(1.1px)'; x.drawImage(cv, (i % cols) * W, ((i / cols) | 0) * H); quem[id] = [i, +L.toFixed(2), +A.toFixed(2)]; c.free();
  }); const im = x.getImageData(0, 0, f.width, f.height); for (let q = 0; q < im.data.length; q += 4) im.data[q] = im.data[q + 1] = im.data[q + 2] = 0; x.putImageData(im, 0, 0); return { png: f.toDataURL('image/png'), mapa: { cols, lins, quem } };
}

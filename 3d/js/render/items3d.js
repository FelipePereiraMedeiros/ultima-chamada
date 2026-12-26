/* Porta de entrada dos itens: malha pronta de cada um, arma na mão, item solto e a folha de ícones da interface. */
import * as THREE from '../vendor/three.module.min.js';
import { ITEMS } from '../core/data.js';
import { ItemKit, itemMatOf, freeItemMat } from './itemkit.js';
import { WEAPON, BRILHO } from './weapons3d.js';
import { GOOD } from './goods3d.js';
import { outlineMat } from './materials.js';
export { itemMatOf };

/* material dos itens soltos quando a região é realista (null: o desenho antigo, com contorno) */
export const ESTILO = { mat: null, foto: null };
const cache = {};
export function itemGeo(id) { if (cache[id]) return cache[id]; const k = new ItemKit(); (WEAPON[id] || GOOD[id])(k); return (cache[id] = k.build()); }
export const weaponGeo = itemGeo;
export const glowOf = (id) => BRILHO[id] || 0;
/* arma para a mão de alguém: divide brilho e transparência com o material do dono */
export function makeWeapon(id, mat, line) {
  const g = new THREE.Group(), geo = itemGeo(id), m = new THREE.Mesh(geo, itemMatOf(mat)); m.castShadow = true; g.add(m);
  if (line) g.add(new THREE.Mesh(geo, line)); g.scale.setScalar(1.12); return g;
}
/* item solto: centrado, com raio 0.5; armas de haste vêm inteiras */
let free = null, freeLine = null;
export function makeItem(id) {
  if (!free) { free = freeItemMat(); free.color.setScalar(1.35); free.userData.u.uTint.value.setRGB(0.035, 0.03, 0.028); } freeLine = freeLine || outlineMat(0.011); const geo = itemGeo(id), g = new THREE.Group(), s = geo.boundingSphere; g.add(new THREE.Mesh(geo, ESTILO.mat || free)); if (!ESTILO.mat) g.add(new THREE.Mesh(geo, freeLine));
  for (const m of g.children) { m.position.copy(s.center).multiplyScalar(-1); m.castShadow = m.material !== freeLine; } const o = new THREE.Group(); g.scale.setScalar(0.5 / s.radius); o.add(g); o.userData.id = id; return o;
}

/* ---------- ícones ---------- */
const RARO = [null, '110,214,130', '86,170,255', '190,120,255', '255,178,50'];
/* giro de cada tipo no quadro; `f` corta a haste e enche o ícone com a cabeça da arma */
const POSE = { espada: [0.12, 1.12, 0.78], adaga: [0.12, 1.12, 0.78], machado: [0.1, 1.2, 0.62, 0.92], martelo: [0.15, 1.12, 0.78, 0.72], cajado: [0.55, 0.0, 0.0, 0.5], lanca: [0.12, 1.2, 0.78, 0.72], arco: [-0.8, 0, -0.62] };
/* folha de ícones: devolve { id: [coluna, linha] } e o canvas */
export function* iconSheet(renderer, size = 144, cols = 12) {
  const ids = Object.keys(ITEMS), rows = Math.ceil(ids.length / cols), cv = document.createElement('canvas'), map = {}, R = Math.round(size * 1.5); cv.width = cols * size; cv.height = rows * size;
  const ctx = cv.getContext('2d'), sc = new THREE.Scene(), cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 30), rt = new THREE.WebGLRenderTarget(R, R, { samples: 4, colorSpace: THREE.SRGBColorSpace });
  sc.add(new THREE.HemisphereLight(0xe4ecff, 0x6a5648, 1.75)); const d = new THREE.DirectionalLight(0xfff0dc, 2.7), b = new THREE.DirectionalLight(0x8ab4ff, 1.5); d.position.set(-2, 3, 4); b.position.set(3, 1, -2.5); sc.add(d, b);
  if (ESTILO.foto) { sc.environment = ESTILO.foto.env; sc.environmentIntensity = 1.5; } const mat = freeItemMat(), line = outlineMat(0.013), buf = new Uint8Array(R * R * 4), img = new ImageData(R, R), tmp = document.createElement('canvas'); tmp.width = tmp.height = R; const tc = tmp.getContext('2d'), v = new THREE.Vector3(), M = new THREE.Matrix4(), g = new THREE.Group(), A = new THREE.Mesh(undefined, mat), B = new THREE.Mesh(undefined, line); g.add(A, B); sc.add(g); g.rotation.order = 'ZXY'; cam.position.z = 12; ctx.imageSmoothingQuality = 'high';
  for (let i = 0; i < ids.length; i++) {
    const id = ids[i], it = ITEMS[id], geo = itemGeo(id), arma = it.t === 'arma', p = arma ? POSE[it.wt] : [0.32, -0.32, 0]; A.geometry = B.geometry = geo; g.position.set(0, 0, 0); g.scale.setScalar(1);
    if (it.wt === 'cajado') { g.rotation.order = 'ZXY'; g.rotation.set(0, 0, 0); g.quaternion.setFromEuler(new THREE.Euler(0, 0, -0.78)).multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(-Math.PI / 2 + 0.25, 0, 0))).multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(0, 0, Math.PI))); } else { g.rotation.order = 'ZXY'; g.rotation.set(p[0], p[1], p[2]); }
    g.updateMatrix(); M.copy(g.matrix); /* enquadra pelo que se vê, e não pela esfera em volta */
    const P = geo.attributes.position, zm = p[3] ? geo.boundingBox.max.z - p[3] : -1e9, e = [1e9, -1e9, 1e9, -1e9]; for (let j = 0; j < P.count; j += 2) { if (P.getZ(j) < zm && p[3]) continue; v.fromBufferAttribute(P, j).applyMatrix4(M); e[0] = Math.min(e[0], v.x); e[1] = Math.max(e[1], v.x); e[2] = Math.min(e[2], v.y); e[3] = Math.max(e[3], v.y); }
    const w = Math.max(e[1] - e[0], e[3] - e[2]), k = 1.76 / w; g.scale.setScalar(k); g.position.set((-(e[0] + e[1]) / 2) * k, (-(e[2] + e[3]) / 2) * k, 0); line.userData.u.uW.value = 0.026 / k;
    renderer.setRenderTarget(rt); renderer.setClearColor(0, 0); renderer.clear(); renderer.render(sc, cam); renderer.readRenderTargetPixels(rt, 0, 0, R, R, buf); renderer.setRenderTarget(null);
    const n = R * 4; for (let y = 0; y < R; y++) img.data.set(buf.subarray((R - 1 - y) * n, (R - y) * n), y * n); tc.putImageData(img, 0, 0);
    const c = i % cols, r = Math.floor(i / cols), x = c * size, y = r * size, h = size / 2; ctx.save(); ctx.beginPath(); ctx.rect(x, y, size, size); ctx.clip();
    if (RARO[it.r]) { const q = ctx.createRadialGradient(x + h, y + h, 0, x + h, y + h, h); q.addColorStop(0, `rgba(${RARO[it.r]},${0.3 + it.r * 0.07})`); q.addColorStop(0.6, `rgba(${RARO[it.r]},${0.1 + it.r * 0.03})`); q.addColorStop(1, `rgba(${RARO[it.r]},0)`); ctx.fillStyle = q; ctx.fillRect(x, y, size, size); if (it.r > 3) { ctx.translate(x + h, y + h); ctx.fillStyle = `rgba(${RARO[4]},.16)`; for (let a = 0; a < 10; a++) { ctx.rotate(Math.PI / 5); ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(-size * 0.055, -h); ctx.lineTo(size * 0.055, -h); ctx.fill(); } ctx.setTransform(1, 0, 0, 1, 0, 0); } }
    ctx.shadowColor = 'rgba(0,0,0,.55)'; ctx.shadowBlur = size * 0.05; ctx.shadowOffsetY = size * 0.025; ctx.drawImage(tmp, x, y, size, size); ctx.restore(); map[id] = [c, r]; if (i % 6 === 5) yield i / ids.length;
  }
  rt.dispose(); return { canvas: cv, map, cols, rows, size };
}

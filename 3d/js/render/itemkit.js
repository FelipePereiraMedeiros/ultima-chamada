/* Oficina dos itens: a mesma do resto, com o tipo de superfície guardado em cada vértice (metal, madeira, couro...),
   mais as peças que as armas usam: lâmina com gume e sulco, cabo enrolado, torneado, runas, penas. */
import * as THREE from '../vendor/three.module.min.js';
import { Kit, box, tor, lathe, gem, plate, tube, thickness } from './kit.js';
import { surf } from './sculpt.js';
import { charMat, itemMat } from './materials.js';
export * from './kit.js';
export { surf } from './sculpt.js';

/* superfícies que o material sabe desenhar; `ax` diz para onde corre o veio (0 z, 1 y, 2 x) */
export const M = { liso: 0, metal: 1, ferro: 2, madeira: 3, couro: 4, pano: 5, osso: 6, pedra: 7, vidro: 8, gema: 9, comida: 10, ferrugem: 11, escama: 12 };
export const TAU = Math.PI * 2, OURO = 0xe2a43a, ACO = 0xb6bfcc, PRATA = 0xe2e9f4, BREU = 0x2c2832, PAU = 0x7a5232, SOLA = 0x5c3a26, LATAO = 0xb88a48, FE = 0x6c727e, MARFIM = 0xeadfc2;
export const lerp = (a, b, t) => a + (b - a) * t, S = Math.sin, C = Math.cos, rnd = (i) => { const v = S(i * 127.1 + 311.7) * 43758.5453; return v - Math.floor(v); };

export class ItemKit extends Kit {
  constructor() { super(); this.srf = []; }
  surface(geo, c, o) { const v = (o.m || 0) + (o.ax || 0) * 0.25, n = geo.attributes.position.count; for (let i = 0; i < n; i++) this.srf.push(v); }
  /* peça fina ganha contorno fino; o que brilha não ganha nenhum */
  add(geo, c, o = {}) { const s = Array.isArray(o.s) ? Math.cbrt(Math.abs(o.s[0] * o.s[1] * o.s[2])) : o.s ?? 1, w = o.ol ?? (o.glow > 0.8 ? 0 : Math.min(1, Math.max(0.16, (thickness(geo) * s) / 0.12))); return super.add(geo, c, { ao: 0.12, ...o, ol: () => w }); }
  build() { const g = super.build(true); g.setAttribute('srf', new THREE.Float32BufferAttribute(this.srf, 1)); return g; }
}

/* material dos itens que divide brilho, fantasma e tinta com o material do dono */
export function itemMatOf(mat) { if (!mat.userData.item) { const m = (mat.userData.item = itemMat(mat.userData.u)); if (!m.userData.novo) m.color = mat.color; mat.addEventListener('dispose', () => m.dispose()); } return mat.userData.item; }
export const freeItemMat = () => itemMatOf(charMat());

/* ---------- peças de arma: tudo ao longo de +z, gume para -y ---------- */
const SEC = { losango: [[0, 1], [1, 0.0], [0, -1]], chanfro: [[0, 1], [1, 0.56], [1, -0.56], [0, -1]], sulco: [[0, 1], [0.94, 0.56], [1, 0.27], [0.35, 0.09], [0.35, -0.09], [1, -0.27], [0.94, -0.56], [0, -1]], sabre: [[0.6, 1], [1, 0.62], [0.92, -0.2], [0, -1]], foice: [[0.7, 1], [1, 0.7], [0.5, 0.35], [0.7, -0.1], [0, -1]] };
const fn = (f) => (typeof f === 'function' ? f : () => f);
/* c(t) -> [z, y] é a linha central; up e dn são as meias larguras; as faixas do gume recebem outra cor */
export function blade(k, c, up, dn, th, cor, gume, o = {}) {
  up = fn(up); dn = fn(dn); th = fn(th); const n = o.n || 20, Q = SEC[o.sec || 'chanfro'], G = [[[], []], [[], []]], back = Q[0][0] > 0;
  const at = (t) => { const a = c(Math.max(0, t - 0.004)), b = c(Math.min(1, t + 0.004)), p = c(t); let z = b[0] - a[0], y = b[1] - a[1]; const l = Math.hypot(z, y) || 1; z /= l; y /= l; return [p, [-y, z]]; };
  const R = Array.from({ length: n + 1 }, (_, i) => { const t = i / n, [p, N] = at(t), U = up(t), D = dn(t), T = th(t); return (e, s) => { const h = e[1] > 0 ? e[1] * U : e[1] * D; return [s * e[0] * T, p[1] + N[1] * h, p[0] + N[0] * h]; }; });
  const strip = (g, f0, f1, flip) => { const b = g[0].length / 3; for (let i = 0; i <= n; i++) g[0].push(...f0(R[i]), ...f1(R[i])); for (let i = 0; i < n; i++) { const a = b + i * 2, q = a + 1, r = a + 2, d = a + 3; flip ? g[1].push(a, q, r, q, d, r) : g[1].push(a, r, q, q, r, d); } };
  for (const s of [1, -1]) for (let j = 0; j < Q.length - 1; j++) strip(G[Math.abs(Q[j][1]) === 1 && Q[j][0] === 0 || Q[j + 1][1] === -1 ? 1 : 0], (r) => r(Q[j], s), (r) => r(Q[j + 1], s), s < 0);
  if (back) strip(G[0], (r) => r(Q[0], 1), (r) => r(Q[0], -1), true);
  G.forEach(([p, ix], i) => { if (!ix.length) return; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setIndex(ix); g.computeVertexNormals(); k.add(g, i ? gume : cor, { m: M.metal, ao: 0, ol: o.ol ?? 0.6, ...(i ? o.g || {} : o.b || {}) }); });
}
/* fio que acompanha a lâmina, deslocado `d` do centro */
export const fio = (k, c, d, t0, t1, r, cor, o = {}) => { d = fn(d); const pts = Array.from({ length: 9 }, (_, i) => { const t = lerp(t0, t1, i / 8), a = c(Math.max(0, t - 0.01)), b = c(Math.min(1, t + 0.01)), p = c(t), l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [o.x || 0, p[1] + ((b[0] - a[0]) / l) * d(t), p[0] - ((b[1] - a[1]) / l) * d(t)]; }); k.add(tube(pts, r, 5, 2), cor, { glow: 1.8, ao: 0, ...o }); };
export const reta = (z0, L, curva = 0, p = 2) => (t) => [z0 + L * t, curva * t ** p];
/* largura com ponta: cheia até p, depois fecha */
export const ponta = (w, p = 0.8, f = 0.85, e = 1.5) => (t) => (t < p ? w * lerp(1, f, t / p) : w * f * (1 - ((t - p) / (1 - p)) ** e));
export const torno = (k, pts, cor, m = M.metal, o = {}, n = 16) => k.add(lathe(pts, n), cor, { r: [Math.PI / 2, 0, 0], m, ao: 0, ...o });
export const anel = (k, z, r, cor, o = {}, g = 0.3) => k.add(tor(r, r * g, 14, 6), cor, { p: [0, 0, z], m: M.metal, ao: 0, ...o });
/* cabo com tira enrolada */
export const cabo = (k, z0, z1, r, cor, o = {}) => { const v = o.voltas ?? Math.round((z1 - z0) / 0.026), h = o.alto ?? 0.13; k.add(surf((u, t) => { const a = u * TAU, w = (t * v + u) % 1, q = r * (1 + (o.barriga ?? 0.1) * S(t * Math.PI)) * (1 + h * S(w * Math.PI)); return [C(a) * q * (o.chato ?? 0.86), S(a) * q, lerp(z0, z1, t)]; }, 10, v * 4), cor, { m: M.couro, ao: 0, ...o }); };
/* haste levemente torta */
export const haste = (k, z0, z1, r, cor, o = {}) => { const n = 12, j = o.torto || 0; k.add(tube(Array.from({ length: n + 1 }, (_, i) => { const t = i / n; return [S(t * 7 + 1) * j, C(t * 5) * j, lerp(z0, z1, t)]; }), Array.from({ length: 7 }, (_, i) => r * (1 + (o.nos || 0) * (rnd(i + (o.sem || 1)) - 0.4))), 9, 2), cor, { m: M.madeira, ao: 0, ...o }); };
export const bl = (k, pts, cor, d = 0.024, o = {}) => k.add(plate(pts, d, o.bev ?? 0.007), cor, { r: [0, -Math.PI / 2, 0], m: M.metal, ao: 0.05, ...o });
/* espelhos: para os dois lados em y, em x, ou n vezes em volta do eixo */
export const cimaBaixo = (k, f) => { for (const s of [-1, 1]) k.at(0, 0, 0, 0, [1, s, 1], () => f(s)); };
export const lados = (k, f) => { for (const s of [-1, 1]) k.at(0, 0, 0, 0, [s, 1, 1], () => f(s)); };
export const volta = (k, n, z, f, a0 = 0) => { for (let i = 0; i < n; i++) k.at(0, 0, z, 0, 1, () => f(i), 0, a0 + (i / n) * TAU); };
/* runas em baixo relevo que brilham, nas duas faces */
export const runas = (k, c, n, t0, t1, x, cor, s = 1, o = {}) => { for (let i = 0; i < n; i++) { const [z, y] = c(lerp(t0, t1, n > 1 ? i / (n - 1) : 0)); for (const q of [-1, 1]) k.at(q * x, y, z, 0, s, () => { const b = (w, h, py, pz, r) => k.add(box(0.006, h, w), cor, { p: [0, py, pz], r: [r, 0, 0], glow: 1.9, ao: 0, m: 0, ...o }); b(0.006, 0.05, 0, 0, 0); if (i % 3 === 0) { b(0.006, 0.026, 0.012, 0.011, 0.9); b(0.006, 0.026, -0.008, 0.011, 0.9); } else if (i % 3 === 1) { b(0.006, 0.03, 0, 0, 0.9); b(0.006, 0.03, 0, 0, -0.9); } else { b(0.006, 0.03, 0.012, 0.01, -0.8); b(0.006, 0.03, -0.012, -0.01, -0.8); } }); } };
export const PENA = [[0, 0.004], [0.05, 0.026], [0.13, 0.03], [0.2, 0.012], [0.22, 0], [0.14, -0.016], [0.04, -0.014]];
/* asa: penas abertas em leque a partir de (y, z) */
export const asa = (k, y, z, n, cor, o = {}) => { for (let i = 0; i < n; i++) k.at(o.x || 0, y, z, 0, (o.s || 1) * (1 - i * (o.cai ?? 0.14)), () => bl(k, PENA, i % 2 ? o.cor2 ?? cor : cor, 0.01, { bev: 0.004, m: o.m ?? M.metal, glow: o.glow || 0, ol: 0.4 }), -(o.a0 ?? 0.5) - i * (o.da ?? 0.32)); };
export const joia = (k, p, r, cor, o = {}) => { k.add(gem(r, r * 2, 8), cor, { p, m: M.gema, glow: 0.7, ao: 0, ...o }); };

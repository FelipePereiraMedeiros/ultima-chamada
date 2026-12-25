/* Os dez amaldiçoados e as nove criaturas: malhas com esqueleto, montadas por código.
   Convenção: o modelo olha para +z, y é para cima, a mão direita fica em -x. Coordenadas em metros, na pose de repouso. */
import * as THREE from '../vendor/three.module.min.js';
import { Kit, box, cyl, cylf, sph, dome, tor, lathe, gem, rock, plate, tube } from './kit.js';
import { charMat, outlineMat } from './materials.js';
import { smooth, clamp } from '../core/util.js';

/* ---------- esqueletos: nome, pai, posição de repouso ---------- */
export const HUMAN = [
  ['root', null, 0, 0, 0], ['hips', 'root', 0, 0.93, 0], ['chest', 'hips', 0, 1.14, 0], ['head', 'chest', 0, 1.49, 0.01],
  ['uaR', 'chest', -0.25, 1.4, 0], ['faR', 'uaR', -0.33, 1.13, 0], ['haR', 'faR', -0.385, 0.86, 0.02], ['uaL', 'chest', 0.25, 1.4, 0], ['faL', 'uaL', 0.33, 1.13, 0], ['haL', 'faL', 0.385, 0.86, 0.02],
  ['ulR', 'hips', -0.115, 0.9, 0], ['llR', 'ulR', -0.125, 0.49, 0.01], ['ulL', 'hips', 0.115, 0.9, 0], ['llL', 'ulL', 0.125, 0.49, 0.01],
  ['cA', 'chest', 0, 1.36, -0.15], ['cB', 'cA', 0, 0.95, -0.22], ['cC', 'cB', 0, 0.55, -0.27], ['xA', 'hips', 0, 0.95, -0.12], ['xB', 'xA', 0, 0.8, -0.4], ['xC', 'xB', 0, 0.7, -0.7],
];
export const BEAST = [
  ['root', null, 0, 0, 0], ['hips', 'root', 0, 0.62, -0.35], ['chest', 'hips', 0, 0.68, 0.2], ['head', 'chest', 0, 0.86, 0.55], ['jaw', 'head', 0, 0.78, 0.66],
  ['fR', 'chest', -0.17, 0.62, 0.32], ['fR2', 'fR', -0.18, 0.34, 0.34], ['fL', 'chest', 0.17, 0.62, 0.32], ['fL2', 'fL', 0.18, 0.34, 0.34],
  ['bR', 'hips', -0.16, 0.6, -0.42], ['bR2', 'bR', -0.17, 0.34, -0.5], ['bL', 'hips', 0.16, 0.6, -0.42], ['bL2', 'bL', 0.17, 0.34, -0.5], ['xA', 'hips', 0, 0.7, -0.62], ['xB', 'xA', 0, 0.74, -0.9],
];
const legs8 = []; for (let i = 0; i < 4; i++) for (const s of [-1, 1]) { const a = (0.45 + i * 0.75) * s, n = (s < 0 ? 'R' : 'L') + i; legs8.push(['l' + n, 'hips', Math.sin(a) * 0.3, 0.55, Math.cos(a) * 0.3], ['m' + n, 'l' + n, Math.sin(a) * 0.82, 0.98, Math.cos(a) * 0.82]); }
export const SPIDER = [['root', null, 0, 0, 0], ['hips', 'root', 0, 0.55, 0], ['chest', 'hips', 0, 0.62, -0.25], ['head', 'hips', 0, 0.55, 0.3], ...legs8];
const spine = [[0, 0.7, -0.9], [0, 0.95, 0], [0, 1.9, 0.75], [0, 2.75, 0.85], [0, 3.35, 1.25]];
export const SERPENT = [
  ['root', null, 0, 0, 0], ['hips', 'root', ...spine[0]], ['s1', 'hips', ...spine[1]], ['s2', 's1', ...spine[2]], ['s3', 's2', ...spine[3]], ['head', 's3', ...spine[4]], ['jaw', 'head', 0, 3.2, 1.4],
  ['t1', 'hips', 0.2, 0.55, -1.7], ['t2', 't1', 0.9, 0.45, -2.6], ['t3', 't2', 1.8, 0.35, -3.0], ['wR', 's1', -0.6, 1.7, 0.2], ['wR2', 'wR', -1.9, 2.5, -0.1], ['wL', 's1', 0.6, 1.7, 0.2], ['wL2', 'wL', 1.9, 2.5, -0.1],
];

/* ---------- pesos ---------- */
const armW = (s) => (x, y) => ['ua' + s, 'fa' + s, smooth(1.2, 1.06, y)];
const legW = (s) => (x, y) => ['ul' + s, 'll' + s, smooth(0.57, 0.41, y)];
const torW = (x, y) => ['hips', 'chest', smooth(0.98, 1.18, y)];
const skirtW = (f = 0.75) => (x, y) => ['hips', x < 0 ? 'ulR' : 'ulL', clamp((0.98 - y) / 0.6, 0, 1) * f * smooth(0, 0.1, Math.abs(x))];
const capeW = (x, y) => (y > 1.15 ? ['chest', 'cA', smooth(1.42, 1.15, y)] : y > 0.75 ? ['cA', 'cB', smooth(1.1, 0.8, y)] : ['cB', 'cC', smooth(0.75, 0.4, y)]);
const R_ = -1, sides = [[-1, 'R'], [1, 'L']];

/* ---------- corpo humano base ---------- */
function body(k, o) {
  const { skin, top, bottom = 0x2a2226, boot = 0x1c1614, glove = null, bulk = 1, arm = 1, waist = 0.15, chest = 0.215, sleeve = true, legR = 1, neck = 0.07, head = 1 } = o;
  const c = chest * bulk, w = waist * bulk;
  k.add(lathe([[0.001, 0.86], [w * 1.02, 0.86], [w * 1.12, 0.95], [w, 1.06], [c * 0.94, 1.22], [c, 1.34], [c * 0.86, 1.42], [neck * 1.4, 1.475], [neck, 1.5], [0.001, 1.5]], 14), top, { s: [1.12, 1, 0.78], bone: torW, ao: 0.35 });
  k.add(cyl(neck * 0.95, neck * 1.05, 0.12, 10), skin, { p: [0, 1.5, 0.005], bone: 'head' });
  k.add(sph(0.195 * head, 16, 12), skin, { p: [0, 1.67, 0.01], s: [0.92, 1.06, 0.98], bone: 'head', ao: 0.25 });
  k.add(sph(0.12 * head, 12, 8), skin, { p: [0, 1.585, 0.06], s: [0.95, 0.75, 0.95], bone: 'head', ao: 0.3 });
  for (const [s, n] of sides) {
    k.add(tube([[s * 0.235, 1.405, 0], [s * 0.3, 1.27, -0.005], [s * 0.335, 1.12, -0.005], [s * 0.365, 0.98, 0.01], [s * 0.383, 0.885, 0.02]], [0.088 * arm * bulk, 0.08 * arm, 0.066 * arm, 0.06 * arm, 0.05 * arm], 9, 2), sleeve ? top : skin, { bone: armW(n), ao: 0.2 });
    k.add(sph(0.06 * arm, 9, 7), glove ?? skin, { p: [s * 0.392, 0.835, 0.03], s: [0.8, 1.15, 0.95], bone: 'ha' + n, ao: 0.2 });
    k.add(sph(0.026 * arm, 6, 5), glove ?? skin, { p: [s * 0.36, 0.845, 0.075], s: [0.9, 1.5, 0.9], bone: 'ha' + n, ao: 0 });
    if (legR) {
      k.add(tube([[s * 0.105, 0.94, 0], [s * 0.118, 0.7, 0.01], [s * 0.125, 0.48, 0.015], [s * 0.128, 0.28, -0.005], [s * 0.13, 0.1, 0]], [0.112 * legR * bulk, 0.1 * legR, 0.076 * legR, 0.07 * legR, 0.058 * legR], 9, 2), bottom, { bone: legW(n), ao: 0.2 });
      k.add(cyl(0.083 * legR, 0.072 * legR, 0.26, 10), boot, { p: [s * 0.129, 0.2, 0], bone: 'll' + n });
      k.add(sph(0.085, 10, 7), boot, { p: [s * 0.13, 0.055, 0.055], s: [0.88, 0.68, 1.55], bone: 'll' + n, ao: 0.4 });
    }
  }
}
const eyes = (k, c, o = {}) => { for (const [s] of sides) { k.add(sph(0.036, 9, 7), o.white ?? 0xf4efe6, { p: [s * (o.x ?? 0.073), o.y ?? 1.672, (o.z ?? 0.168)], s: [1, 1.02, 0.55], bone: 'head', ao: 0, glow: o.wglow || 0 }); k.add(sph(0.021, 8, 6), c, { p: [s * (o.x ?? 0.073) * 0.98, (o.y ?? 1.672) - 0.002, (o.z ?? 0.168) + 0.014], s: [1, 1.15, 0.55], bone: 'head', ao: 0, glow: o.glow || 0 }); } };
const brows = (k, c, tilt = 0.25, o = {}) => { for (const [s] of sides) k.add(box(0.078, 0.02, 0.026, 0.006), c, { p: [s * 0.075, o.y ?? 1.722, o.z ?? 0.182], r: [0, s * 0.28, s * tilt], bone: 'head', ao: 0 }); };
const nose = (k, c, l = 1) => k.add(sph(0.026, 7, 6), c, { p: [0, 1.628, 0.2], s: [0.75, 1.2 * l, 1], bone: 'head', ao: 0 });
const mouth = (k, c, w = 0.07, y = 1.575) => k.add(box(w, 0.012, 0.02, 0.004), c, { p: [0, y, 0.166], bone: 'head', ao: 0 });
const skirt = (k, c, pts, o = {}) => k.add(lathe(pts, o.n || 18), c, { s: [1.06, 1, 0.92], bone: skirtW(o.f), ao: 0.45, top: o.top, ...o.x });
/* capa: largura em cima e embaixo, comprimento, afastamento */
function cape(k, c, lining, { w0 = 0.26, w1 = 0.42, y0 = 1.44, y1 = 0.14, z0 = -0.11, z1 = -0.34, ruff = 0.035, wrap = 0.55, jag = 0 } = {}) {
  k.cloth((u, v) => { const a = (u - 0.5) * 2, w = w0 + (w1 - w0) * v, cut = jag ? Math.abs(((u * jag) % 1) - 0.5) * 0.22 : 0; const y = y0 + (y1 - y0) * v * (1 - (v > 0.8 ? cut * (v - 0.8) * 5 : 0)); return [a * w, y, z0 + (z1 - z0) * v ** 0.8 + a * a * (0.13 * wrap + 0.06 * v) + Math.sin(u * 19) * ruff * v]; }, c, lining, { bone: capeW, ao: 0.4 }, 14, 9);
}

/* ---------- campeões ---------- */
const HERO = {
  criatura(k) {
    const sk = 0xd6c296, coat = 0x4a3b44, hair = 0x18141a;
    body(k, { skin: sk, top: 0x6b5a4a, bottom: 0x3a3436, boot: 0x241c1a, bulk: 1.28, arm: 1.32, legR: 1.2, neck: 0.1, sleeve: true });
    k.add(lathe([[0.215, 0.74], [0.235, 0.9], [0.225, 1.06], [0.285, 1.26], [0.295, 1.38], [0.18, 1.46]], 14), coat, { s: [1.13, 1, 0.86], bone: (x, y) => (y < 0.95 ? skirtW(0.4)(x, y) : torW(x, y)), ao: 0.4 });
    k.add(box(0.13, 0.5, 0.05, 0.01), 0x8b7358, { p: [0, 1.17, 0.215], r: [-0.12, 0, 0], bone: 'chest', ao: 0.2 });
    for (const [s] of sides) k.add(plate([[0, 0], [0.12, 0.03], [0.09, 0.24], [0, 0.3]], 0.03), 0x372a33, { p: [s * 0.03, 1.13, 0.235], r: [-0.14, s * 0.35, 0], s: [s, 1, 1], bone: 'chest' });
    // cabeça de retalhos: dois tons de pele, cabelo comprido e escorrido, como no romance
    k.add(sph(0.2, 14, 10), sk, { p: [0, 1.67, 0.005], s: [0.98, 1.08, 1.0], bone: 'head' }); k.add(sph(0.135, 12, 8), 0xc9b48a, { p: [0, 1.575, 0.055], s: [1.08, 0.78, 0.98], bone: 'head', ao: 0.2 });
    k.add(new THREE.SphereGeometry(0.205, 10, 8, 1.2, 1.5, 0.5, 1.1), 0xa9b0a0, { p: [0, 1.672, 0.008], s: [0.99, 1.08, 1.01], bone: 'head', ao: 0 });
    k.add(dome(0.222, 16, 9, 1.75), hair, { p: [0, 1.7, -0.03], r: [-0.3, 0, 0], bone: 'head', ao: 0, top: 0x34303c });
    for (const [s] of sides) for (let i = 0; i < 4; i++) k.add(tube([[s * (0.13 + i * 0.022), 1.8 - i * 0.02, 0.1 - i * 0.07], [s * (0.215 + i * 0.008), 1.62, 0.1 - i * 0.08], [s * 0.225, 1.44, 0.08 - i * 0.075], [s * (0.19 + i * 0.02), 1.28 - (i % 2) * 0.06, 0.12 - i * 0.09]], [0.045, 0.055, 0.045, 0.008], 6, 3), i % 2 ? 0x28242e : hair, { bone: (x, y) => ['head', 'chest', smooth(1.52, 1.36, y)], ao: 0 });
    k.add(tube([[0.0, 1.88, 0.06], [-0.1, 1.83, 0.17], [-0.16, 1.7, 0.18]], [0.03, 0.04, 0.008], 6, 3), hair, { bone: 'head', ao: 0 });
    eyes(k, 0xffe27a, { white: 0x3a3428, y: 1.69, z: 0.172, glow: 0.9 }); brows(k, hair, -0.22, { y: 1.74, z: 0.192 }); nose(k, 0xc2ab80, 1.25); mouth(k, 0x2a2024, 0.1, 1.572);
    k.add(tube([[0.02, 1.86, 0.14], [0.035, 1.75, 0.198], [0.03, 1.63, 0.2], [0.075, 1.53, 0.165]], 0.0075, 5, 4), 0x5a2f3a, { bone: 'head', ao: 0 }); for (let i = 0; i < 6; i++) k.add(box(0.045, 0.009, 0.012), 0x5a2f3a, { p: [0.032 + (i === 5 ? 0.03 : 0), 1.8 - i * 0.052, 0.182 + (i > 0 && i < 4 ? 0.018 : 0)], r: [0, 0, 0.2], bone: 'head', ao: 0 });
    // bobinas de cobre nas omoplatas
    for (const [s] of sides) { k.add(cyl(0.035, 0.05, 0.34, 8), 0x5a4a44, { p: [s * 0.19, 1.5, -0.19], r: [-0.45, 0, -s * 0.32], bone: 'chest' }); for (let i = 0; i < 4; i++) k.add(tor(0.05, 0.014, 10, 5), 0xd98a48, { p: [s * (0.17 + i * 0.018), 1.44 + i * 0.05, -0.165 - i * 0.026], r: [1.12, 0, 0], bone: 'chest', ao: 0 }); k.add(sph(0.052, 9, 7), 0x9fe6ff, { p: [s * 0.25, 1.67, -0.28], bone: 'chest', glow: 1.5, ao: 0 }); }
    for (const [s, n] of sides) { k.add(sph(0.13, 10, 8), 0x5a4650, { p: [s * 0.27, 1.4, 0], s: [1, 0.85, 1.05], bone: 'ua' + n }); k.add(cyl(0.088, 0.094, 0.08, 10), 0x8a6a48, { p: [s * 0.375, 0.93, 0.015], bone: 'fa' + n }); k.add(box(0.1, 0.012, 0.012), 0x2c2026, { p: [s * 0.345, 1.08, 0.09], bone: 'fa' + n }); k.add(sph(0.088, 9, 7), sk, { p: [s * 0.395, 0.82, 0.03], bone: 'ha' + n }); }
    k.add(box(0.1, 0.1, 0.02, 0.006), 0x7a5a3a, { p: [0.13, 1.24, 0.222], r: [-0.1, 0.35, 0.2], bone: 'chest' });
    k.add(tor(0.21, 0.028, 18, 6), 0x5b4028, { p: [0, 0.965, 0], r: [1.57, 0, 0], s: [1.12, 0.92, 1], bone: 'hips' }); k.add(box(0.085, 0.075, 0.04, 0.012), 0xc98a4a, { p: [0, 0.965, 0.2], bone: 'hips' });
  },
  mumia(k) {
    const w = 0xe6d9b8, w2 = 0xc4b088, gold = 0xe8b13c, teal = 0x1c7f86;
    body(k, { skin: w, top: w, bottom: w2, boot: w2, glove: w, bulk: 0.94, waist: 0.13 });
    for (let i = 0; i < 6; i++) k.add(tor(0.125 + Math.sin(i * 0.8 + 0.6) * 0.05, 0.019, 16, 5), i % 2 ? w2 : 0xf0e6ca, { p: [0, 1.0 + i * 0.066, 0], r: [1.57 + (i % 2 ? 0.16 : -0.13), 0, 0], s: [1.2, 0.9, 1], bone: torW, ao: 0 });
    for (const [s, n] of sides) { for (let i = 0; i < 5; i++) k.add(tor(0.068 - i * 0.004, 0.012, 10, 4), i % 2 ? w2 : 0xf0e6ca, { p: [s * (0.29 + i * 0.022), 1.28 - i * 0.09, 0], r: [1.57, s * 0.25 + (i % 2) * 0.3, 0], bone: armW(n), ao: 0 }); k.add(cyl(0.07, 0.066, 0.08, 10), gold, { p: [s * 0.377, 0.93, 0.015], bone: 'fa' + n }); k.add(cyl(0.085, 0.08, 0.05, 10), gold, { p: [s * 0.3, 1.25, 0], r: [0, 0, s * 0.25], bone: 'ua' + n }); k.add(cloth1(s), w2, { bone: 'fa' + n, ao: 0 }); }
    skirt(k, 0xf3ead2, [[0.145, 1.0], [0.175, 0.9], [0.235, 0.55], [0.285, 0.14], [0.27, 0.12]], { top: 0xe6d9b8 });
    k.add(box(0.13, 0.72, 0.03, 0.01), teal, { p: [0, 0.6, 0.235], r: [-0.13, 0, 0], bone: skirtW(0.3), ao: 0.2 }); for (let i = 0; i < 5; i++) k.add(box(0.135, 0.035, 0.036, 0.008), gold, { p: [0, 0.87 - i * 0.135, 0.205 + i * 0.018], r: [-0.13, 0, 0], bone: skirtW(0.3), ao: 0 });
    k.add(tor(0.158, 0.026, 18, 6), gold, { p: [0, 0.985, 0], r: [1.57, 0, 0], s: [1.1, 0.9, 1], bone: 'hips' });
    k.add(lathe([[0.085, 1.5], [0.15, 1.47], [0.235, 1.4], [0.25, 1.36], [0.235, 1.355]], 18), gold, { s: [1.12, 1, 0.92], bone: 'chest', ao: 0 }); k.add(lathe([[0.12, 1.495], [0.19, 1.445], [0.2, 1.43]], 18), teal, { s: [1.14, 1.01, 0.95], bone: 'chest', ao: 0 });
    // toucado real
    k.add(dome(0.225, 16, 8, 1.7), gold, { p: [0, 1.7, -0.02], s: [1, 1.02, 1.02], bone: 'head', ao: 0.1 });
    for (let i = 0; i < 5; i++) k.add(tor(0.222 - i * 0.012, 0.012, 18, 4, 3.6), teal, { p: [0, 1.76 + i * 0.035, -0.02], r: [1.57, 0, 2.86], s: [1 - i * 0.12, 1 - i * 0.12, 1], bone: 'head', ao: 0 });
    for (const [s] of sides) for (let i = 0; i < 6; i++) k.add(box(0.098, 0.068, 0.075, 0.014), i % 2 ? teal : gold, { p: [s * (0.195 - (i > 3 ? 0.012 * (i - 3) : 0)), 1.7 - i * 0.063, 0.03 + i * 0.008], r: [0, 0, s * 0.1], bone: i < 3 ? 'head' : 'chest', ao: 0 });
    k.add(tube([[0, 1.8, 0.19], [0, 1.86, 0.25], [0, 1.93, 0.215], [0, 1.95, 0.255]], [0.018, 0.026, 0.02, 0.012], 7, 3), gold, { bone: 'head', glow: 0.15 }); k.add(box(0.32, 0.034, 0.05, 0.01), gold, { p: [0, 1.775, 0.17], bone: 'head', ao: 0 });
    k.add(box(0.3, 0.045, 0.05, 0.01), w2, { p: [0, 1.62, 0.158], r: [0, 0, 0.12], bone: 'head', ao: 0 }); k.add(box(0.27, 0.04, 0.05, 0.01), w, { p: [0, 1.575, 0.145], r: [0, 0, -0.1], bone: 'head', ao: 0 }); k.add(box(0.3, 0.035, 0.05, 0.01), w, { p: [0, 1.73, 0.17], r: [0, 0, -0.06], bone: 'head', ao: 0 });
    k.add(box(0.27, 0.06, 0.03, 0.008), 0x2a2018, { p: [0, 1.676, 0.165], bone: 'head', ao: 0 }); eyes(k, 0x55f2e0, { white: 0x1f8f8a, y: 1.678, z: 0.172, glow: 1.6, wglow: 0.5 });
  },
  dracula(k) {
    const sk = 0xe9dcd8, blk = 0x1d1722, red = 0xa3172d;
    body(k, { skin: sk, top: blk, bottom: 0x15111a, boot: 0x0e0b10, glove: 0xe9dcd8, bulk: 0.97 });
    k.add(lathe([[0.155, 0.9], [0.16, 1.0], [0.15, 1.08], [0.205, 1.24], [0.213, 1.34], [0.13, 1.45]], 14), red, { p: [0, 0, 0.012], s: [1.0, 1, 0.8], bone: torW });
    for (const [s] of sides) k.add(plate([[0, 0], [0.13, 0.02], [0.17, 0.42], [0.05, 0.46]], 0.03), blk, { p: [s * 0.045, 0.98, 0.158], r: [-0.06, s * 0.42, 0], s: [s, 1, 1], bone: torW });
    for (let i = 0; i < 4; i++) k.add(sph(0.015, 6, 5), 0xe9b949, { p: [0, 1.04 + i * 0.075, 0.168 + (i > 1 ? 0.012 : 0)], bone: torW, ao: 0 });
    k.add(sph(0.06, 8, 6), 0xf6f1ee, { p: [0, 1.435, 0.13], s: [1, 0.9, 0.7], bone: 'chest', ao: 0 }); k.add(plate([[-0.05, 0], [0.05, 0], [0.07, -0.13], [0, -0.17], [-0.07, -0.13]], 0.02), 0xf6f1ee, { p: [0, 1.42, 0.17], r: [-0.12, 0, 0], bone: 'chest', ao: 0 }); k.add(gem(0.028, 0.06, 6), 0xff2f4c, { p: [0, 1.415, 0.2], bone: 'chest', glow: 0.6 });
    cape(k, 0x211a29, 0xb01a33, { w0: 0.31, w1: 0.62, y1: 0.08, z1: -0.42, wrap: 1.25, jag: 7 });
    // gola alta
    k.cloth((u, v) => { const a = (u - 0.5) * 4.1, r = 0.16 + v * 0.17; return [Math.sin(a) * r * 1.05, 1.41 + v * (0.3 - Math.abs(u - 0.5) * 0.1), -Math.cos(a) * r * 0.95 - 0.0]; }, 0x211a29, 0xb01a33, { bone: 'chest', ao: 0.2 }, 14, 3);
    const hr = 0xd9d4de; k.add(dome(0.212, 16, 9, 1.8), hr, { p: [0, 1.695, -0.03], r: [-0.3, 0, 0], s: [0.97, 1.04, 1.02], bone: 'head', ao: 0, top: 0xf4f0f6 });
    for (let i = 0; i < 7; i++) { const a = -1.5 + i * 0.5; k.add(tube([[Math.sin(a) * 0.17, 1.76, -Math.cos(a) * 0.15 - 0.03], [Math.sin(a) * 0.215, 1.56, -Math.cos(a) * 0.17 - 0.04], [Math.sin(a) * 0.2, 1.33, -0.2], [Math.sin(a) * 0.17, 1.12 - (i % 2) * 0.05, -0.25]], [0.055, 0.06, 0.05, 0.01], 7, 3), i % 2 ? 0xc2bccb : hr, { bone: (x, y) => ['head', 'cA', smooth(1.5, 1.2, y)], ao: 0 }); }
    for (const [s] of sides) { k.add(tube([[s * 0.012, 1.606, 0.198], [s * 0.06, 1.598, 0.188], [s * 0.115, 1.55, 0.14], [s * 0.125, 1.47, 0.12]], [0.014, 0.02, 0.013, 0.003], 6, 3), hr, { bone: 'head', ao: 0 }); k.add(sph(0.115, 11, 8), 0x7d2433, { p: [s * 0.265, 1.42, 0], s: [1.05, 0.72, 1.1], bone: s < 0 ? 'uaR' : 'uaL', top: 0xc04a4a }); k.add(tor(0.105, 0.014, 14, 5), 0xe0b04a, { p: [s * 0.29, 1.385, 0], r: [1.57, s * 0.35, 0], bone: s < 0 ? 'uaR' : 'uaL', ao: 0 }); }
    k.add(tor(0.185, 0.02, 20, 5), 0xe0b04a, { p: [0, 1.79, -0.0], r: [1.38, 0, 0], bone: 'head', ao: 0 }); for (let i = 0; i < 5; i++) k.add(gem(0.022, 0.1 - Math.abs(i - 2) * 0.018, 4), i === 2 ? 0xff2f4c : 0xe0b04a, { p: [Math.sin((i - 2) * 0.45) * 0.185, 1.82, Math.cos((i - 2) * 0.45) * 0.18], bone: 'head', ao: 0, glow: i === 2 ? 0.7 : 0 });
    eyes(k, 0xe0203c, { glow: 1.1 }); brows(k, 0xc2bccb, 0.42); nose(k, 0xdccbc8, 1.25); mouth(k, 0x7a1226, 0.075); for (const [s] of sides) { k.add(gem(0.01, 0.045, 4), 0xffffff, { p: [s * 0.026, 1.57, 0.176], r: [3.14, 0, 0], bone: 'head', ao: 0 }); k.add(plate([[0, -0.03], [0.05, 0.05], [0, 0.05]], 0.02), sk, { p: [s * 0.18, 1.66, 0], s: [s, 1, 1], bone: 'head' }); }
    for (const [s, n] of sides) k.add(cyl(0.066, 0.075, 0.06, 10), red, { p: [s * 0.378, 0.92, 0.015], bone: 'fa' + n });
  },
  lobisomem(k) {
    const f = 0x6a5648, f2 = 0x8f7a64, dk = 0x3d3029;
    body(k, { skin: f, top: f, bottom: 0x3b4350, boot: 0x4a3b32, bulk: 1.16, arm: 1.22, waist: 0.14, chest: 0.24, sleeve: false, neck: 0.1 });
    k.add(sph(0.17, 10, 8), f2, { p: [0, 1.25, 0.09], s: [1.05, 1.15, 0.72], bone: 'chest', ao: 0.1 });
    // juba
    for (let i = 0; i < 16; i++) { const a = (i / 16) * 6.283, y = 1.42 + Math.cos(a) * -0.05; k.add(gem(0.085, 0.27, 4), i % 2 ? dk : f2, { p: [Math.sin(a) * 0.235, y + 0.05, Math.cos(a) * 0.17 - 0.02], r: [Math.cos(a) * 2.2, 0, -Math.sin(a) * 2.2], bone: 'chest', ao: 0 }); }
    for (let i = 0; i < 5; i++) k.add(gem(0.07, 0.26, 4), dk, { p: [0, 1.4 - i * 0.1, -0.14 - Math.sin(i) * 0.02], r: [-2.1, 0, 0], bone: 'chest', ao: 0 });
    // cabeça de lobo
    k.add(sph(0.185, 14, 10), f, { p: [0, 1.67, 0.0], s: [1.02, 0.95, 1.05], bone: 'head' }); k.add(tube([[0, 1.64, 0.1], [0, 1.62, 0.23], [0, 1.6, 0.345]], [0.115, 0.085, 0.052], 9, 3), f2, { bone: 'head', ao: 0.2 }); k.add(sph(0.032, 8, 6), 0x15100f, { p: [0, 1.625, 0.385], bone: 'head', ao: 0 });
    k.add(tube([[0, 1.575, 0.1], [0, 1.55, 0.2], [0, 1.545, 0.31]], [0.07, 0.055, 0.035], 8, 2), dk, { bone: 'head' }); for (const [s] of sides) { k.add(gem(0.013, 0.055, 4), 0xfff6e2, { p: [s * 0.036, 1.592, 0.33], r: [3.14, 0, 0], bone: 'head', ao: 0 }); k.add(gem(0.055, 0.2, 4), f, { p: [s * 0.12, 1.83, -0.03], r: [-0.25, 0, -s * 0.32], s: [1, 1, 0.6], bone: 'head', ao: 0 }); k.add(gem(0.032, 0.13, 4), 0xc98d80, { p: [s * 0.118, 1.835, 0.0], r: [-0.25, 0, -s * 0.32], s: [1, 1, 0.5], bone: 'head', ao: 0 }); for (let i = 0; i < 3; i++) k.add(gem(0.045, 0.16, 4), i % 2 ? f2 : dk, { p: [s * 0.16, 1.62 - i * 0.03, 0.02 - i * 0.05], r: [-1.2, 0, -s * (1.9 + i * 0.2)], bone: 'head', ao: 0 }); }
    eyes(k, 0xffc02e, { white: 0x2a1a10, y: 1.705, z: 0.148, x: 0.078, glow: 1.5 }); brows(k, dk, 0.5, { y: 1.75, z: 0.158 });
    for (const [s, n] of sides) { k.add(cyl(0.078, 0.078, 0.06, 10), 0x6f7480, { p: [s * 0.372, 0.94, 0.012], bone: 'fa' + n }); k.add(tor(0.028, 0.009, 8, 4), 0x9aa0ac, { p: [s * 0.4, 0.89, -0.05], bone: 'fa' + n }); k.add(tor(0.028, 0.009, 8, 4), 0x9aa0ac, { p: [s * 0.4, 0.845, -0.06], r: [0, 1.57, 0], bone: 'fa' + n }); for (let i = 0; i < 3; i++) k.add(gem(0.013, 0.09, 4), 0xf2ead8, { p: [s * (0.375 + i * 0.018), 0.79, 0.07 - i * 0.03], r: [2.7, 0, 0], bone: 'ha' + n, ao: 0 }); k.add(gem(0.05, 0.14, 4), dk, { p: [s * 0.365, 1.1, -0.05], r: [-2.4, 0, 0], bone: 'fa' + n, ao: 0 }); }
    k.add(lathe([[0.155, 0.99], [0.185, 0.9], [0.2, 0.78]], 12), 0x39414e, { s: [1.05, 1, 0.9], bone: skirtW(0.6) }); k.add(tor(0.165, 0.022, 14, 5), 0x7a4a2a, { p: [0, 0.98, 0], r: [1.57, 0, 0], s: [1.08, 0.88, 1], bone: 'hips' });
    k.add(tube([[0, 0.95, -0.12], [0, 0.88, -0.32], [0, 0.72, -0.52], [0, 0.66, -0.76]], [0.05, 0.09, 0.1, 0.015], 8, 3), f, { bone: (x, y, z) => (z > -0.4 ? ['xA', 'xB', smooth(-0.2, -0.4, z)] : ['xB', 'xC', smooth(-0.45, -0.7, z)]) });
  },
  sereia(k) {
    const sk = 0xbfe0d2, sc = 0x1f8f92, sc2 = 0x46c7b0, hair = 0x175a6e;
    body(k, { skin: sk, top: sc, bottom: sc, boot: sc, bulk: 0.86, waist: 0.12, chest: 0.2, arm: 0.86, sleeve: false, legR: 0.9, neck: 0.056 });
    k.add(lathe([[0.17, 1.33], [0.125, 1.41], [0.06, 1.475], [0.055, 1.5]], 14), sk, { s: [1.12, 1, 0.8], bone: 'chest', ao: 0 });
    for (const [s] of sides) k.add(sph(0.075, 10, 7), sc2, { p: [s * 0.075, 1.3, 0.1], s: [1.05, 0.95, 0.72], bone: 'chest', ao: 0.1, top: 0x9ae8cf });
    skirt(k, sc, [[0.115, 1.06], [0.155, 0.92], [0.165, 0.75], [0.14, 0.45], [0.17, 0.25], [0.3, 0.09], [0.29, 0.06]], { top: sc2, f: 0.6 });
    for (let j = 0; j < 5; j++) for (let i = 0; i < 9; i++) { const a = (i + (j % 2) * 0.5) * 0.698, r = [0.158, 0.167, 0.162, 0.152, 0.145][j]; k.add(sph(0.036, 6, 4), j % 2 ? sc2 : 0x2fa9a4, { p: [Math.sin(a) * r * 1.07, 0.9 - j * 0.1, Math.cos(a) * r * 0.93], s: [1, 1.1, 0.45], r: [0, a, 0], bone: skirtW(0.6), ao: 0.1 }); }
    for (const [s] of sides) k.cloth((u, v) => [s * (0.05 + v * 0.42 + u * 0.06), 0.16 - u * 0.12 + v * v * 0.1, -0.1 - v * 0.26 - u * 0.16], sc2, sc, { bone: (x, y, z) => ['hips', s < 0 ? 'ulR' : 'ulL', 0.5], ao: 0, top: 0xc4f5e0 }, 3, 6);
    // cabelo longo
    k.add(dome(0.222, 16, 9, 1.9), hair, { p: [0, 1.69, -0.03], r: [-0.25, 0, 0], bone: 'head', ao: 0, top: 0x2c91a0 });
    for (let i = 0; i < 9; i++) { const a = -1.9 + i * 0.475, r = 0.18; k.add(tube([[Math.sin(a) * r, 1.7, -Math.cos(a) * r - 0.02], [Math.sin(a) * 0.235, 1.45, -Math.cos(a) * 0.2 - 0.04], [Math.sin(a) * 0.21, 1.15, -0.17 - Math.cos(a) * 0.08], [Math.sin(a) * 0.29, 0.85 - (i % 2) * 0.07, -0.24]], [0.062, 0.075, 0.06, 0.012], 7, 3), i % 2 ? hair : 0x237f91, { bone: (x, y) => (y > 1.5 ? ['head'] : ['head', 'cA', smooth(1.5, 1.2, y)]), ao: 0.1 }); }
    for (const [s] of sides) { k.add(plate([[0, -0.05], [0.13, 0.03], [0.09, 0.05], [0.14, 0.12], [0.07, 0.11], [0.07, 0.17], [0, 0.06]], 0.016), sc2, { p: [s * 0.17, 1.66, 0], r: [0, s * 0.5, 0], s: [s, 1, 1], bone: 'head', ao: 0, glow: 0.12 }); k.add(tube([[s * 0.22, 1.52, 0.1], [s * 0.15, 1.42, 0.14], [s * 0.18, 1.2, 0.15]], [0.045, 0.045, 0.01], 6, 3), 0x237f91, { bone: 'head', ao: 0 }); }
    for (let i = 0; i < 7; i++) { const a = (i - 3) * 0.3; k.add(gem(0.02, 0.12 + (3 - Math.abs(i - 3)) * 0.035, 5), i % 2 ? 0xff8f86 : 0xffc4b0, { p: [Math.sin(a) * 0.19, 1.8, Math.cos(a) * 0.17 - 0.01], r: [0.12, 0, -a * 0.5], bone: 'head', ao: 0 }); }
    eyes(k, 0x0f6f8a, { glow: 0.3 }); brows(k, hair, -0.1); nose(k, 0xb0d3c5, 0.8); mouth(k, 0xd6667a, 0.055); k.add(tor(0.095, 0.014, 14, 5), 0xf4f0e2, { p: [0, 1.46, 0.02], r: [1.35, 0, 0], bone: 'chest', ao: 0 });
    for (const [s, n] of sides) { k.add(plate([[0, 0], [0.1, 0.07], [0.02, 0.2]], 0.012), sc2, { p: [s * 0.365, 0.94, -0.04], r: [0, s * 1.3, 0], s: [s, 1, 1], bone: 'fa' + n, ao: 0 }); k.add(cyl(0.056, 0.053, 0.05, 9), 0xffc4b0, { p: [s * 0.375, 0.93, 0.015], bone: 'fa' + n }); }
  },
  helsing(k) {
    const coat = 0x7a4c2c, dk = 0x4a2c1c, sk = 0xe3b795;
    body(k, { skin: sk, top: 0x55606a, bottom: 0x3a3230, boot: 0x2a1c14, glove: 0x3a241a, bulk: 1.04 });
    k.add(lathe([[0.31, 0.22], [0.27, 0.5], [0.205, 0.86], [0.175, 1.02], [0.225, 1.24], [0.238, 1.36], [0.16, 1.455]], 18), coat, { s: [1.1, 1, 0.9], bone: (x, y) => (y < 0.95 ? skirtW(0.7)(x, y) : torW(x, y)), ao: 0.45 });
    k.add(box(0.13, 0.86, 0.05, 0.01), 0x3a3230, { p: [0, 0.6, 0.235], r: [-0.13, 0, 0], bone: skirtW(0.3), ao: 0.3 }); k.add(box(0.15, 0.4, 0.05, 0.012), 0x55606a, { p: [0, 1.2, 0.193], r: [0.05, 0, 0], bone: 'chest', ao: 0.1 });
    for (const [s, n] of sides) { k.add(plate([[0, 0], [0.12, -0.02], [0.15, 0.24], [0.02, 0.3]], 0.03), dk, { p: [s * 0.06, 1.14, 0.205], r: [-0.02, s * 0.4, 0], s: [s, 1, 1], bone: 'chest' }); k.add(lathe([[0.06, 1.45], [0.16, 1.43], [0.2, 1.36], [0.19, 1.3]], 10), coat, { p: [s * 0.12, 0.03, 0], s: [0.95, 1, 1], bone: 'chest', ao: 0.1 }); k.add(cyl(0.074, 0.08, 0.1, 10), dk, { p: [s * 0.373, 0.93, 0.015], bone: 'fa' + n }); }
    k.add(tube([[-0.22, 1.42, 0.08], [-0.05, 1.25, 0.23], [0.12, 1.08, 0.2], [0.2, 0.98, 0.06]], 0.026, 6, 3), dk, { bone: torW, ao: 0 }); for (let i = 0; i < 5; i++) k.add(cyl(0.014, 0.014, 0.085, 6), 0xd9dde4, { p: [-0.13 + i * 0.062, 1.34 - i * 0.062, 0.215 - Math.abs(i - 2) * 0.012], r: [0.1, 0, -0.75], bone: torW, ao: 0, top: 0xffffff });
    k.add(tor(0.19, 0.03, 18, 6), dk, { p: [0, 1.0, 0], r: [1.57, 0, 0], s: [1.08, 0.9, 1], bone: 'hips' }); k.add(box(0.08, 0.07, 0.03, 0.01), 0xd9b04c, { p: [0, 1.0, 0.195], bone: 'hips' }); for (const [s] of sides) k.add(box(0.08, 0.1, 0.07, 0.015), dk, { p: [s * 0.19, 0.92, 0.09], r: [0, s * 0.8, 0], bone: 'hips' });
    k.add(tor(0.105, 0.05, 14, 7), 0xb3282d, { p: [0, 1.475, 0.015], r: [1.45, 0, 0], bone: 'chest', ao: 0.1 }); k.cloth((u, v) => [0.1 + u * 0.12 + v * 0.05, 1.47 - v * 0.52, -0.16 - v * 0.14 + Math.sin(v * 5) * 0.02], 0xb3282d, 0x8a1c22, { bone: capeW, ao: 0 }, 2, 6);
    // chapéu
    k.add(lathe([[0.001, 1.8], [0.21, 1.775], [0.37, 1.74], [0.385, 1.752], [0.215, 1.805], [0.19, 1.83], [0.172, 1.97], [0.12, 2.0], [0.001, 1.985]], 22), 0x4a2f1e, { s: [1, 1, 1.02], r: [0.05, 0, 0.03], bone: 'head', ao: 0.2 }); k.add(cyl(0.192, 0.2, 0.05, 20), 0xb3282d, { p: [0, 1.838, 0.09 * 0], r: [0.05, 0, 0.03], bone: 'head', ao: 0 }); k.add(plate([[0, 0], [0.05, 0.03], [0.07, 0.2], [0.0, 0.14]], 0.01), 0xe9e4d6, { p: [-0.2, 1.84, -0.02], r: [-0.4, 0, 0.35], bone: 'head', ao: 0 });
    k.add(sph(0.15, 12, 8), 0x9a8878, { p: [0, 1.565, 0.055], s: [1.03, 0.82, 0.98], bone: 'head', ao: 0.1 }); k.add(gem(0.09, 0.13, 6), 0x9a8878, { p: [0, 1.5, 0.12], r: [2.9, 0, 0], bone: 'head', ao: 0 }); k.add(sph(0.12, 10, 7), 0x8a7868, { p: [0, 1.64, -0.11], s: [1.45, 1.1, 0.8], bone: 'head' });
    k.add(box(0.13, 0.03, 0.04, 0.012), 0xb0a090, { p: [0, 1.6, 0.185], bone: 'head', ao: 0 }); eyes(k, 0x3b6ea8); brows(k, 0x8a7868, 0.28); nose(k, 0xd9a582, 1.3);
  },
  fantasma(k) {
    const blk = 0x23202e, sk = 0xeccfb8, wh = 0xf5f1e8;
    body(k, { skin: sk, top: blk, bottom: 0x1a1822, boot: 0x0d0c12, glove: wh, bulk: 0.93, waist: 0.125 });
    k.add(box(0.15, 0.42, 0.05, 0.012), wh, { p: [0, 1.2, 0.152], r: [0.05, 0, 0], bone: torW, ao: 0.1 }); k.add(lathe([[0.135, 0.93], [0.138, 1.05], [0.17, 1.17]], 14), 0x6f1d34, { p: [0, 0, 0.016], s: [1.06, 1, 0.82], bone: torW, ao: 0.2 });
    for (const [s, n] of sides) { k.add(plate([[0, 0], [0.12, -0.02], [0.15, 0.27], [0.02, 0.33]], 0.028), 0x35304a, { p: [s * 0.05, 1.11, 0.165], r: [-0.02, s * 0.45, 0], s: [s, 1, 1], bone: 'chest' }); k.cloth((u, v) => [s * (0.03 + u * 0.12), 0.98 - v * 0.62, -0.13 - v * 0.09 - u * 0.0], blk, 0x3a3450, { bone: skirtW(0.6), ao: 0.2 }, 2, 5); k.add(cyl(0.062, 0.066, 0.035, 10), wh, { p: [s * 0.38, 0.905, 0.018], bone: 'fa' + n, ao: 0 }); }
    for (const [s] of sides) k.add(gem(0.035, 0.09, 4), wh, { p: [s * 0.045, 1.465, 0.12], r: [0, 0, s * 1.57], bone: 'chest', ao: 0 });
    cape(k, 0x2b2540, 0x7d1c3a, { w0: 0.29, w1: 0.46, y1: 0.5, z1: -0.34, wrap: 1 }); k.add(tor(0.2, 0.024, 16, 5, 3.8), 0xe0b04a, { p: [0, 1.435, -0.0], r: [1.5, 0, -0.33 + 3.14], bone: 'chest', ao: 0 });
    k.add(sph(0.045, 8, 6), 0xd62843, { p: [0.12, 1.33, 0.19], bone: 'chest', ao: 0 }); k.add(tor(0.028, 0.013, 8, 5), 0xa81a33, { p: [0.12, 1.335, 0.222], bone: 'chest', ao: 0 }); k.add(gem(0.02, 0.06, 4), 0x3c7a4a, { p: [0.12, 1.28, 0.19], r: [2.8, 0, 0.4], bone: 'chest', ao: 0 });
    k.add(dome(0.212, 16, 9, 1.75), 0x2a1d1c, { p: [0, 1.695, -0.025], r: [-0.2, 0, 0], s: [0.96, 1.04, 1.03], bone: 'head', ao: 0, top: 0x4a3230 }); for (let i = 0; i < 4; i++) k.add(tube([[0.02 + i * 0.045, 1.87 - i * 0.012, 0.08], [0.06 + i * 0.045, 1.9 - i * 0.02, -0.03], [0.08 + i * 0.04, 1.8, -0.17]], [0.03, 0.042, 0.015], 6, 3), 0x3a2826, { bone: 'head', ao: 0 }); k.add(sph(0.11, 10, 7), 0x2a1d1c, { p: [0, 1.62, -0.13], s: [1.25, 1.2, 0.7], bone: 'head' });
    eyes(k, 0x4a7a3a); nose(k, 0xe0bfa8, 1.1); mouth(k, 0x9a5a50, 0.07); brows(k, 0x2a1d1c, 0.2);
    // máscara inteira de marfim, com filetes de ouro e uma rachadura acesa
    k.add(sph(0.2, 16, 12), wh, { p: [0, 1.662, 0.022], s: [0.9, 1.05, 0.98], bone: 'head', ao: 0.12 }); k.add(gem(0.03, 0.1, 4), wh, { p: [0, 1.625, 0.205], r: [0.35, 0.78, 0], bone: 'head', ao: 0 });
    for (const [s] of sides) { k.add(sph(0.046, 10, 7), 0x0d0b12, { p: [s * 0.074, 1.682, 0.188], s: [1.15, 0.72, 0.5], r: [0, 0, s * 0.3], bone: 'head', ao: 0 }); k.add(sph(0.017, 7, 5), 0x9fe07a, { p: [s * 0.072, 1.682, 0.212], bone: 'head', ao: 0, glow: 1.7 }); k.add(tube([[s * 0.02, 1.735, 0.212], [s * 0.08, 1.752, 0.198], [s * 0.14, 1.72, 0.15], [s * 0.165, 1.65, 0.1]], [0.006, 0.011, 0.009, 0.003], 5, 4), 0xe0b04a, { bone: 'head', ao: 0 }); k.add(tube([[s * 0.13, 1.62, 0.152], [s * 0.09, 1.56, 0.17], [s * 0.05, 1.575, 0.198]], [0.003, 0.009, 0.004], 5, 3), 0xe0b04a, { bone: 'head', ao: 0 }); }
    k.add(tube([[0.05, 1.83, 0.14], [0.075, 1.77, 0.182], [0.055, 1.74, 0.2]], 0.006, 4, 3), 0x9fe07a, { bone: 'head', ao: 0, glow: 1.2 }); k.add(box(0.06, 0.01, 0.02), 0x3a2a2a, { p: [0, 1.558, 0.186], bone: 'head', ao: 0 });
  },
  medusa(k) {
    const sk = 0x9cc48c, wh = 0xf0ead8, br = 0xc98a3a, sn = 0x3f8f4e;
    body(k, { skin: sk, top: wh, bottom: sk, boot: br, bulk: 0.92, waist: 0.128, arm: 0.92, sleeve: false, neck: 0.06 });
    k.add(lathe([[0.135, 1.02], [0.15, 1.08], [0.195, 1.22], [0.205, 1.33], [0.18, 1.38]], 14), br, { s: [1.13, 1, 0.84], bone: torW, top: 0xe8b85c }); for (const [s] of sides) k.add(sph(0.078, 10, 7), 0xe0a850, { p: [s * 0.08, 1.29, 0.108], s: [1, 0.95, 0.7], bone: 'chest', ao: 0.1 });
    skirt(k, wh, [[0.14, 1.03], [0.175, 0.9], [0.24, 0.55], [0.275, 0.2], [0.262, 0.18]], { top: 0xfffaf0, n: 24 }); for (let i = 0; i < 16; i++) { const a = (i / 16) * 6.283; k.add(box(0.022, 0.74, 0.02), 0xd8cfb8, { p: [Math.sin(a) * 0.222, 0.57, Math.cos(a) * 0.195], r: [0.135 * -Math.cos(a), a * 0, 0.135 * Math.sin(a)], bone: skirtW(), ao: 0.2 }); }
    for (let i = 0; i < 9; i++) { const a = -1.4 + i * 0.35; k.add(plate([[-0.035, 0], [0.035, 0], [0.04, -0.2], [0, -0.26], [-0.04, -0.2]], 0.014), i % 2 ? 0x9a5a28 : br, { p: [Math.sin(a) * 0.175, 0.97, Math.cos(a) * 0.16], r: [-0.14, a, 0], bone: skirtW(0.6), ao: 0.2 }); }
    k.add(tor(0.155, 0.024, 18, 6), 0xe8b85c, { p: [0, 1.0, 0], r: [1.57, 0, 0], s: [1.08, 0.9, 1], bone: 'hips' }); k.add(cyl(0.05, 0.05, 0.03, 12), 0xffd77a, { p: [0, 1.0, 0.15], r: [1.57, 0, 0], bone: 'hips' });
    for (const [s, n] of sides) { k.add(sph(0.1, 10, 7), br, { p: [s * 0.255, 1.41, 0], s: [1, 0.72, 1.05], bone: 'ua' + n, top: 0xffd77a }); k.add(tube([[s * 0.32, 1.12, 0.06], [s * 0.41, 1.07, 0.0], [s * 0.35, 1.03, -0.05], [s * 0.31, 0.98, 0.03], [s * 0.42, 0.94, 0.03]], [0.014, 0.018, 0.018, 0.018, 0.012], 6, 3), 0xe8b85c, { bone: 'fa' + n, ao: 0 }); }
    k.cloth((u, v) => [-0.12 + u * 0.3 + v * 0.05, 1.42 - v * 1.05, -0.15 - v * 0.12 + Math.sin(u * 9) * 0.018], 0x2f7f86, 0x1f5a64, { bone: capeW, ao: 0.2 }, 6, 7);
    // serpentes
    k.add(dome(0.205, 14, 8, 1.8), sn, { p: [0, 1.69, -0.025], r: [-0.22, 0, 0], bone: 'head', ao: 0 });
    for (let i = 0; i < 13; i++) { const a = -2.55 + i * 0.425, l = 0.2 + ((i * 7) % 5) * 0.028, up = 0.12 + ((i * 3) % 4) * 0.05, x = Math.sin(a), z = -Math.cos(a) * -1; const c = i % 3 === 0 ? 0x62b85a : i % 3 === 1 ? sn : 0x2f7a55, P = [[x * 0.13, 1.78, z * 0.12 - 0.03], [x * 0.24, 1.83 + up * 0.4, z * 0.2 - 0.03], [x * (0.2 + l * 0.5), 1.74 + up, z * (0.18 + l * 0.4) - 0.03], [x * (0.22 + l), 1.8 + up, z * (0.2 + l) - 0.02]]; if (Math.abs(a) < 0.5) { P[3][1] += 0.1; P[2][1] += 0.09; P[1][1] += 0.04; } k.add(tube(P, [0.042, 0.036, 0.03, 0.026], 7, 4), c, { bone: 'head', ao: 0 }); const e = P[3]; k.add(sph(0.04, 8, 6), c, { p: e, s: [1, 0.72, 1.35], r: [0, Math.atan2(x, z), 0], bone: 'head', ao: 0, top: 0x9ae07a }); for (const s of [-1, 1]) k.add(sph(0.009, 5, 4), 0xffd23a, { p: [e[0] + z * s * 0.024 + x * 0.025, e[1] + 0.02, e[2] - x * s * 0.024 + z * 0.025], bone: 'head', ao: 0, glow: 1.2 }); }
    eyes(k, 0xffe14a, { white: 0x3a3a10, glow: 1.6 }); brows(k, 0x2f6a45, 0.3); nose(k, 0x8fb880, 0.85); mouth(k, 0x7a3a4a, 0.06); k.add(tor(0.19, 0.016, 20, 5, 3.3), 0xffd77a, { p: [0, 1.77, 0.0], r: [1.5, 0, -0.08], bone: 'head', ao: 0 });
  },
  morgana(k) {
    const sk = 0xe8cdbf, g = 0x1f5a48, g2 = 0x2f8a63, blk = 0x1a1520;
    body(k, { skin: sk, top: g, bottom: blk, boot: blk, bulk: 0.88, waist: 0.12, arm: 0.88, neck: 0.055 });
    skirt(k, g, [[0.128, 1.05], [0.165, 0.92], [0.24, 0.55], [0.35, 0.1], [0.335, 0.07]], { top: g2, n: 22 }); k.add(box(0.14, 0.9, 0.04, 0.01), blk, { p: [0, 0.56, 0.245], r: [-0.22, 0, 0], bone: skirtW(0.3), ao: 0.2 }); for (let i = 0; i < 4; i++) k.add(gem(0.03, 0.07, 4), 0xd9b04c, { p: [0, 0.86 - i * 0.19, 0.205 + i * 0.042], r: [-0.22, 0, 0], bone: skirtW(0.3), ao: 0, glow: 0.2 });
    for (const [s, n] of sides) { k.add(lathe([[0.055, 1.16], [0.075, 1.05], [0.125, 0.84], [0.115, 0.83]], 12), g2, { p: [s * 0.36, 0, 0.0], bone: 'fa' + n, ao: 0.3 }); }
    // manto de penas
    for (let r = 0; r < 3; r++) for (let i = 0; i < 13; i++) { const a = -2.5 + (i + (r % 2) * 0.5) * 0.4, R = 0.16 + r * 0.055; k.add(plate([[-0.035, 0], [0.035, 0], [0.04, -0.13], [0, -0.21], [-0.04, -0.13]], 0.012), (i + r) % 2 ? 0x2b2438 : 0x1c1826, { p: [Math.sin(a) * R * 1.25, 1.47 - r * 0.055, -Math.cos(a) * R], r: [0, Math.PI - a, 0].map((v, q) => (q === 0 ? 0.95 - r * 0.18 : v)), bone: 'chest', ao: 0, top: 0x4a4066 }); }
    cape(k, 0x231d30, 0x2f8a63, { w0: 0.24, w1: 0.44, y1: 0.12, z1: -0.42, jag: 6, wrap: 0.7 });
    k.add(dome(0.22, 16, 9, 1.95), blk, { p: [0, 1.69, -0.03], r: [-0.22, 0, 0], bone: 'head', ao: 0, top: 0x3a3048 }); for (const [s] of sides) for (let i = 0; i < 3; i++) k.add(tube([[s * (0.15 + i * 0.02), 1.72, 0.09 - i * 0.08], [s * (0.22 + i * 0.02), 1.5, 0.08 - i * 0.09], [s * 0.17, 1.28, 0.13 - i * 0.12], [s * 0.21, 1.08, 0.14 - i * 0.13]], [0.05, 0.06, 0.05, 0.01], 7, 3), i % 2 ? 0x2a2236 : blk, { bone: (x, y) => ['head', 'chest', smooth(1.5, 1.3, y)], ao: 0 });
    // coroa de galhada
    k.add(tor(0.2, 0.017, 20, 5), 0xd9b04c, { p: [0, 1.785, -0.005], r: [1.42, 0, 0], bone: 'head', ao: 0 }); for (const [s] of sides) { k.add(tube([[s * 0.13, 1.82, 0.02], [s * 0.24, 1.98, -0.02], [s * 0.22, 2.16, -0.05], [s * 0.3, 2.3, -0.02]], [0.024, 0.021, 0.016, 0.005], 6, 3), 0x3a2f38, { bone: 'head', ao: 0 }); k.add(tube([[s * 0.24, 1.99, -0.02], [s * 0.35, 2.05, 0.02], [s * 0.38, 2.15, 0.03]], [0.016, 0.012, 0.004], 5, 3), 0x3a2f38, { bone: 'head', ao: 0 }); k.add(tube([[s * 0.22, 2.12, -0.05], [s * 0.13, 2.22, -0.04]], [0.013, 0.004], 5, 3), 0x3a2f38, { bone: 'head', ao: 0 }); } k.add(gem(0.034, 0.085, 6), 0x5cffb0, { p: [0, 1.8, 0.2], bone: 'head', ao: 0, glow: 1.4 });
    eyes(k, 0x35d98a, { glow: 0.9 }); brows(k, blk, 0.35); nose(k, 0xdcbdae, 0.85); mouth(k, 0x5a1c3a, 0.06); k.add(tor(0.145, 0.02, 16, 5), 0xd9b04c, { p: [0, 1.03, 0], r: [1.57, 0, 0], s: [1.08, 0.9, 1], bone: 'hips' });
  },
  noiva(k) {
    const sk = 0xdcd2c8, wh = 0xf2ead8, wh2 = 0xd8c8a8, hair = 0x5a2436;
    body(k, { skin: sk, top: wh, bottom: wh2, boot: wh2, bulk: 0.86, waist: 0.115, arm: 0.84, sleeve: false, neck: 0.054 });
    k.add(lathe([[0.12, 1.02], [0.125, 1.08], [0.178, 1.24], [0.186, 1.33], [0.17, 1.36]], 14), wh, { s: [1.13, 1, 0.84], bone: torW }); for (let i = 0; i < 4; i++) k.add(box(0.1, 0.01, 0.01), 0x9a7a5a, { p: [0, 1.08 + i * 0.05, 0.135 + i * 0.008], r: [0, 0, i % 2 ? 0.5 : -0.5], bone: torW, ao: 0 });
    for (let j = 0; j < 3; j++) skirt(k, j % 2 ? wh2 : wh, [[0.12 + j * 0.055, 1.02 - j * 0.24], [0.22 + j * 0.06, 0.82 - j * 0.25], [0.31 + j * 0.055, 0.6 - j * 0.25], [0.29 + j * 0.055, 0.585 - j * 0.25]], { n: 24, f: 0.6, x: { ao: 0.35 } });
    for (let j = 0; j < 3; j++) for (let i = 0; i < 14; i++) { const a = (i / 14) * 6.283 + j * 0.2, r = 0.305 + j * 0.055; k.add(gem(0.045, 0.1, 4), j % 2 ? wh2 : 0xffffff, { p: [Math.sin(a) * r * 1.06, 0.6 - j * 0.25, Math.cos(a) * r * 0.92], r: [3.14, a, 0], s: [1.2, 1, 0.4], bone: skirtW(0.6), ao: 0 }); }
    k.add(tor(0.13, 0.03, 16, 6), 0x7d2438, { p: [0, 1.02, 0], r: [1.57, 0, 0], s: [1.08, 0.9, 1], bone: 'hips' }); k.add(sph(0.05, 8, 6), 0x9a2a40, { p: [0.1, 1.02, 0.11], bone: 'hips', ao: 0 });
    for (const [s, n] of sides) { k.add(sph(0.1, 10, 8), wh, { p: [s * 0.25, 1.37, 0], s: [1, 0.85, 1], bone: 'ua' + n }); k.add(cyl(0.05, 0.056, 0.2, 10), wh2, { p: [s * 0.368, 0.99, 0.01], r: [0, 0, s * 0.18], bone: 'fa' + n }); }
    k.add(dome(0.215, 16, 9, 1.9), hair, { p: [0, 1.69, -0.028], r: [-0.22, 0, 0], bone: 'head', ao: 0, top: 0x7d3a4c }); for (const [s] of sides) k.add(tube([[s * 0.17, 1.72, 0.07], [s * 0.215, 1.52, 0.07], [s * 0.18, 1.32, 0.12], [s * 0.2, 1.14, 0.13]], [0.05, 0.055, 0.045, 0.01], 7, 3), hair, { bone: (x, y) => ['head', 'chest', smooth(1.5, 1.3, y)], ao: 0 });
    // véu
    k.cloth((u, v) => { const a = (u - 0.5) * 3.5, r = 0.215 + v * 0.16 + Math.sin(u * 26) * 0.012 * v; return [Math.sin(a) * r * (1 + v * 0.15), 1.86 - v * 1.3 - (1 - Math.cos(a)) * 0.05 * (1 - v), -Math.cos(a) * r * (0.92 + v * 0.35) - 0.0]; }, 0xf4ecdc, 0xe2d6bf, { bone: (x, y) => (y > 1.55 ? ['head'] : y > 1.2 ? ['head', 'cA', smooth(1.55, 1.2, y)] : capeW(x, y)), ao: 0.05, glow: 0.12 }, 18, 9);
    // coroa de velas, ainda acesas
    k.add(tor(0.205, 0.02, 22, 5), 0x8a7a4a, { p: [0, 1.79, -0.01], r: [1.45, 0, 0], bone: 'head', ao: 0 });
    for (let i = 0; i < 7; i++) { const a = (i - 3) * 0.5, X = Math.sin(a) * 0.205, Z = Math.cos(a) * 0.2 - 0.015, h = 0.15 - Math.abs(i - 3) * 0.014; k.add(cyl(0.018, 0.022, h, 7), 0xfaf0d2, { p: [X, 1.8 + h / 2, Z], bone: 'head', ao: 0.1 }); k.add(gem(0.02, 0.085, 6), 0xffb347, { p: [X, 1.83 + h, Z], bone: 'head', ao: 0, glow: 2.4 }); k.add(sph(0.03, 7, 5), i % 2 ? 0x7d2438 : 0xb04a5c, { p: [Math.sin(a + 0.25) * 0.22, 1.79, Math.cos(a + 0.25) * 0.21 - 0.015], bone: 'head', ao: 0 }); }
    eyes(k, 0xffc85a, { white: 0x4a3438, glow: 1.3 }); brows(k, hair, -0.32); nose(k, 0xcdbfb2, 0.75); mouth(k, 0x7d2438, 0.055);
  },
};
/* ponta solta de faixa da múmia */
function cloth1(s) { const pos = [], idx = []; for (let i = 0; i <= 4; i++) { const y = 0.95 - i * 0.055, z = -0.06 - i * 0.035; pos.push(s * 0.36, y, z, s * 0.41, y, z); if (i < 4) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2, a, a + 2, a + 1, a + 1, a + 2, a + 3); } } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); return g; }
const SCALE = { criatura: 1.17, lobisomem: 1.09, sereia: 0.98, helsing: 1.02, medusa: 1.0, morgana: 0.98, noiva: 0.98, mumia: 1, dracula: 1.05, fantasma: 1.02 };

/* ---------- criaturas ---------- */
const beastLeg = (a, b) => (x, y) => [a, b, smooth(0.42, 0.28, y)];
const MONSTER = {
  lobo: [BEAST, 1.15, (k) => {
    const f = 0x3a2b30, e = 0xff6a2a;
    k.add(tube([[0, 0.66, -0.55], [0, 0.68, -0.2], [0, 0.7, 0.15], [0, 0.78, 0.42]], [0.15, 0.17, 0.225, 0.15], 11, 4), f, { bone: (x, y, z) => ['hips', 'chest', smooth(-0.25, 0.1, z)] });
    for (let i = 0; i < 9; i++) k.add(gem(0.06, 0.2 + (i > 5 ? 0.06 : 0), 4), i % 2 ? 0x241a1e : 0x4a363c, { p: [0, 0.82 + (i > 5 ? 0.06 : 0), -0.5 + i * 0.12], r: [-0.8, 0, 0], bone: i < 4 ? 'hips' : 'chest', ao: 0 });
    for (const s of [-1, 1]) for (let i = 0; i < 3; i++) k.add(box(0.015, 0.14, 0.03), e, { p: [s * (0.17 + i * 0.012), 0.68, -0.18 + i * 0.13], r: [0.4, 0, s * 0.15], bone: i < 1 ? 'hips' : 'chest', glow: 1.8, ao: 0 });
    k.add(sph(0.165, 12, 9), f, { p: [0, 0.92, 0.58], s: [1, 0.92, 1.1], bone: 'head' }); k.add(tube([[0, 0.92, 0.66], [0, 0.9, 0.8], [0, 0.88, 0.92]], [0.1, 0.075, 0.05], 8, 2), 0x4a363c, { bone: 'head' }); k.add(tube([[0, 0.83, 0.64], [0, 0.8, 0.78], [0, 0.8, 0.88]], [0.06, 0.05, 0.03], 7, 2), 0x241a1e, { bone: 'jaw' }); k.add(sph(0.045, 7, 5), e, { p: [0, 0.845, 0.76], s: [1, 0.5, 2], bone: 'jaw', glow: 1.5 });
    for (const s of [-1, 1]) { k.add(gem(0.05, 0.19, 4), f, { p: [s * 0.1, 1.05, 0.54], r: [-0.35, 0, -s * 0.25], bone: 'head', ao: 0 }); k.add(sph(0.03, 7, 5), 0xffd23a, { p: [s * 0.075, 0.96, 0.715], bone: 'head', glow: 2, ao: 0 }); k.add(gem(0.016, 0.07, 4), 0xf4ead2, { p: [s * 0.04, 0.86, 0.9], r: [3.14, 0, 0], bone: 'head', ao: 0 }); }
    for (const [s, n] of sides) { k.add(tube([[s * 0.16, 0.66, 0.3], [s * 0.18, 0.36, 0.35], [s * 0.18, 0.06, 0.32]], [0.1, 0.06, 0.045], 8, 3), f, { bone: beastLeg('f' + n, 'f' + n + '2') }); k.add(sph(0.065, 8, 5), 0x241a1e, { p: [s * 0.18, 0.045, 0.37], s: [1, 0.65, 1.4], bone: 'f' + n + '2' }); k.add(tube([[s * 0.14, 0.64, -0.42], [s * 0.17, 0.38, -0.36], [s * 0.17, 0.28, -0.52], [s * 0.17, 0.06, -0.48]], [0.13, 0.075, 0.05, 0.04], 8, 3), f, { bone: beastLeg('b' + n, 'b' + n + '2') }); k.add(sph(0.065, 8, 5), 0x241a1e, { p: [s * 0.17, 0.045, -0.43], s: [1, 0.65, 1.4], bone: 'b' + n + '2' }); }
    k.add(tube([[0, 0.7, -0.6], [0, 0.76, -0.8], [0, 0.7, -1.05]], [0.06, 0.06, 0.01], 7, 3), f, { bone: (x, y, z) => ['xA', 'xB', smooth(-0.75, -0.95, z)] }); k.add(gem(0.05, 0.16, 4), e, { p: [0, 0.71, -1.0], r: [-1.6, 0, 0], bone: 'xB', glow: 1.6, ao: 0 });
  }],
  goblin: [HUMAN, 0.92, (k) => {
    body(k, { skin: 0xb98f78, top: 0x5a4a38, bottom: 0x3a332c, boot: 0x241c16, glove: 0x2c241e, bulk: 0.98 });
    k.add(lathe([[0.25, 0.62], [0.2, 0.9], [0.19, 1.05], [0.225, 1.3], [0.15, 1.45]], 12), 0x6a5a3e, { s: [1.1, 1, 0.88], bone: (x, y) => (y < 0.95 ? skirtW(0.6)(x, y) : torW(x, y)) }); k.add(tor(0.2, 0.022, 14, 5), 0x3a2a1c, { p: [0, 0.98, 0], r: [1.57, 0, 0], s: [1.08, 0.9, 1], bone: 'hips' });
    k.add(lathe([[0.17, 1.44], [0.225, 1.55], [0.235, 1.72], [0.17, 1.9], [0.05, 1.99], [0.001, 2.0]], 14), 0x4a4a36, { p: [0, 0, -0.035], bone: 'head', ao: 0.3 }); k.add(sph(0.165, 12, 9), 0x12100e, { p: [0, 1.67, 0.05], bone: 'head', ao: 0 }); eyes(k, 0xffd06a, { white: 0xffb03a, y: 1.68, z: 0.2, glow: 1.6, wglow: 1.2 });
    k.add(sph(0.18, 10, 8), 0x7a6a4a, { p: [0.05, 1.18, -0.27], s: [1, 1.15, 0.85], bone: 'chest' }); k.add(cyl(0.05, 0.07, 0.07, 8), 0x7a6a4a, { p: [0.05, 1.4, -0.24], bone: 'chest' }); k.add(cyl(0.05, 0.05, 0.03, 9), 0xe8b85c, { p: [-0.06, 1.3, -0.4], r: [1.2, 0, 0.3], bone: 'chest', ao: 0 });
    // pá
    k.add(cyl(0.022, 0.022, 1.25, 7), 0x7a5a3a, { p: [-0.39, 0.86, 0.25], r: [1.35, 0, 0], bone: 'haR' }); k.add(plate([[-0.1, 0], [0.1, 0], [0.1, 0.2], [0, 0.3], [-0.1, 0.2]], 0.025), 0x9aa0a8, { p: [-0.39, 0.99, 0.84], r: [1.35, 0, 0], bone: 'haR' });
    k.add(box(0.09, 0.13, 0.09, 0.02), 0x3a3230, { p: [0.4, 0.7, 0.03], bone: 'haL' }); k.add(box(0.065, 0.085, 0.1), 0xffc05a, { p: [0.4, 0.7, 0.03], bone: 'haL', glow: 2, ao: 0 });
  }],
  aranha: [SPIDER, 1.25, (k) => {
    const c = 0x3a3148, c2 = 0x5a4a70;
    k.add(sph(0.3, 12, 9), c, { p: [0, 0.55, 0.05], s: [1, 0.72, 1.05], bone: 'hips' }); k.add(sph(0.46, 14, 11), c, { p: [0, 0.76, -0.55], s: [1, 0.86, 1.15], bone: 'chest', top: c2 }); for (let i = 0; i < 4; i++) k.add(gem(0.09 - i * 0.012, 0.09, 4), 0x9af07a, { p: [0, 1.14 - i * 0.035 - (i === 0 ? 0.03 : 0), -0.3 - i * 0.18], r: [-0.3 - i * 0.2, 0.78, 0], s: [1, 0.4, 1], bone: 'chest', glow: 1.1, ao: 0 });
    for (let i = 0; i < 10; i++) k.add(gem(0.03, 0.2, 3), c2, { p: [Math.sin(i * 2.4) * 0.33, 0.95 - (i % 3) * 0.05, -0.55 + Math.cos(i * 2.4) * 0.35], r: [Math.cos(i * 2.4) * 0.7, 0, -Math.sin(i * 2.4) * 0.7], bone: 'chest', ao: 0 });
    k.add(sph(0.2, 11, 8), c2, { p: [0, 0.55, 0.36], bone: 'head' }); for (let i = 0; i < 6; i++) k.add(sph(0.03 + (i < 2 ? 0.014 : 0), 7, 5), 0xc6ff6a, { p: [(i % 2 ? 1 : -1) * (0.05 + Math.floor(i / 2) * 0.045), 0.6 + Math.floor(i / 2) * 0.035, 0.53 - Math.floor(i / 2) * 0.025], bone: 'head', glow: 2, ao: 0 }); for (const s of [-1, 1]) k.add(tube([[s * 0.07, 0.47, 0.5], [s * 0.1, 0.36, 0.58], [s * 0.04, 0.27, 0.6]], [0.04, 0.03, 0.006], 6, 3), 0x1c1624, { bone: 'head' });
    for (let i = 0; i < 4; i++) for (const s of [-1, 1]) { const a = (0.45 + i * 0.75) * s, n = (s < 0 ? 'R' : 'L') + i, X = Math.sin(a), Z = Math.cos(a); k.add(tube([[X * 0.24, 0.55, Z * 0.24], [X * 0.55, 0.88, Z * 0.55], [X * 0.82, 0.98, Z * 0.82]], [0.065, 0.055, 0.05], 7, 3), c, { bone: 'l' + n }); k.add(tube([[X * 0.82, 0.98, Z * 0.82], [X * 1.08, 0.62, Z * 1.08], [X * 1.24, 0.0, Z * 1.24]], [0.055, 0.04, 0.012], 7, 3), c, { bone: 'm' + n, top: c2 }); }
  }],
  esqueleto: [HUMAN, 1.03, (k) => {
    const b = 0xe6dcc0, d = 0x8a7f66;
    k.add(sph(0.19, 14, 10), b, { p: [0, 1.7, 0], s: [0.95, 1, 1.05], bone: 'head' }); k.add(box(0.19, 0.11, 0.16, 0.03), b, { p: [0, 1.565, 0.06], bone: 'head' }); for (const s of [-1, 1]) { k.add(sph(0.052, 9, 7), 0x120d10, { p: [s * 0.072, 1.69, 0.16], s: [1, 1.1, 0.6], bone: 'head', ao: 0 }); k.add(sph(0.02, 6, 5), 0x7af0ff, { p: [s * 0.072, 1.69, 0.185], bone: 'head', glow: 2.2, ao: 0 }); } k.add(plate([[-0.02, 0], [0.02, 0], [0, 0.05]], 0.02), 0x120d10, { p: [0, 1.62, 0.185], bone: 'head', ao: 0 }); for (let i = 0; i < 5; i++) k.add(box(0.026, 0.035, 0.02), 0xfff8e4, { p: [-0.064 + i * 0.032, 1.572, 0.142], bone: 'head', ao: 0.2 });
    k.add(tube([[0, 0.92, 0], [0, 1.15, -0.03], [0, 1.5, 0]], 0.036, 7, 4), d, { bone: torW }); for (let i = 0; i < 4; i++) k.add(tor(0.165 - i * 0.012, 0.02, 16, 5), b, { p: [0, 1.38 - i * 0.075, 0.01], r: [1.4, 0, 0], s: [1.08, 0.8, 1], bone: 'chest', ao: 0 }); k.add(box(0.26, 0.09, 0.14, 0.03), b, { p: [0, 0.93, 0], bone: 'hips' }); k.add(box(0.4, 0.04, 0.06, 0.012), b, { p: [0, 1.42, 0], bone: 'chest' });
    for (const [s, n] of sides) { k.add(tube([[s * 0.24, 1.4, 0], [s * 0.33, 1.14, 0], [s * 0.383, 0.87, 0.02]], [0.036, 0.028, 0.026], 7, 4), b, { bone: armW(n) }); k.add(sph(0.046, 7, 5), b, { p: [s * 0.33, 1.13, 0], bone: 'fa' + n }); k.add(sph(0.05, 7, 5), b, { p: [s * 0.39, 0.83, 0.03], bone: 'ha' + n }); k.add(tube([[s * 0.11, 0.92, 0], [s * 0.125, 0.5, 0.01], [s * 0.13, 0.08, 0]], [0.042, 0.034, 0.03], 7, 5), b, { bone: legW(n) }); k.add(sph(0.052, 7, 5), b, { p: [s * 0.125, 0.49, 0.02], bone: 'll' + n }); k.add(box(0.09, 0.05, 0.2, 0.02), d, { p: [s * 0.13, 0.035, 0.05], bone: 'll' + n }); k.add(sph(0.1, 9, 7), 0x6a5648, { p: [s * 0.25, 1.42, 0], s: [1, 0.7, 1], bone: 'ua' + n }); }
    k.cloth((u, v) => [(u - 0.5) * 0.36, 0.98 - v * 0.55 * (0.75 + 0.25 * Math.abs(Math.sin(u * 9))), 0.1 + v * 0.05], 0x6a2f36, 0x4a2026, { bone: skirtW(0.5) }, 7, 3); k.add(lathe([[0.001, 1.92], [0.12, 1.9], [0.2, 1.79], [0.215, 1.74], [0.2, 1.74]], 12), 0x6f6a66, { bone: 'head' });
    k.add(cyl(0.02, 0.02, 0.16, 6), 0x4a3428, { p: [-0.39, 0.84, 0.04], r: [1.4, 0, 0], bone: 'haR' }); k.add(box(0.15, 0.03, 0.03), 0x8a7a50, { p: [-0.39, 0.855, 0.12], bone: 'haR' }); k.add(plate([[-0.035, 0], [0.035, 0], [0.03, 0.62], [0, 0.72], [-0.03, 0.62]], 0.018), 0xa8a49a, { p: [-0.39, 0.86, 0.13], r: [1.4, 0, 0], bone: 'haR' });
  }],
  ogro: [HUMAN, 1.38, (k) => {
    const st = 0x7c8090, d = 0x565a6a;
    body(k, { skin: st, top: st, bottom: d, boot: d, bulk: 1.3, arm: 1.4, legR: 1.2, sleeve: false, neck: 0.11 });
    k.add(box(0.44, 0.26, 0.2, 0.06), 0x8e92a2, { p: [0, 1.3, 0.13], bone: 'chest' }); for (const [s, n] of sides) { k.add(rock(3), st, { p: [s * 0.3, 1.45, 0], s: 0.15, bone: 'ua' + n }); k.add(rock(5), d, { p: [s * 0.36, 1.02, 0.01], s: [0.11, 0.17, 0.11], bone: 'fa' + n }); for (let i = 0; i < 3; i++) k.add(gem(0.022, 0.13, 4), 0x2a2c36, { p: [s * (0.36 + i * 0.03), 0.77, 0.08 - i * 0.03], r: [2.7, 0, 0], bone: 'ha' + n, ao: 0 }); k.add(tube([[s * 0.1, 1.83, 0.02], [s * 0.22, 1.98, 0], [s * 0.2, 2.13, 0.08]], [0.05, 0.038, 0.006], 7, 3), 0x3a3c48, { bone: 'head' }); k.add(plate([[0, 0], [0.12, 0.09], [0.02, 0.08]], 0.02), st, { p: [s * 0.17, 1.66, 0], s: [s, 1, 1], bone: 'head' });
      k.add(plate([[0, 0], [0.24, 0.5], [0.72, 0.72], [0.66, 0.42], [0.74, 0.16], [0.5, 0.12], [0.44, -0.14], [0.2, -0.02]], 0.035, 0.015), 0x4a4e5e, { p: [s * 0.06, 1.28, -0.2], r: [0, s * 0.45, 0], s: [s, 1, 1], bone: 'cA', top: 0x7a7e90 }); }
    k.add(box(0.3, 0.13, 0.2, 0.04), st, { p: [0, 1.6, 0.1], bone: 'head' }); k.add(box(0.33, 0.07, 0.1, 0.02), d, { p: [0, 1.74, 0.14], bone: 'head' }); eyes(k, 0xff7a3a, { white: 0x2a1a14, y: 1.69, z: 0.175, glow: 2 }); for (const s of [-1, 1]) k.add(gem(0.02, 0.09, 4), 0xe4dcc8, { p: [s * 0.08, 1.6, 0.21], bone: 'head', ao: 0 });
    for (let i = 0; i < 6; i++) k.add(sph(0.06, 6, 4), 0x5f7a4a, { p: [Math.sin(i * 2.1) * 0.24, 1.15 + (i % 3) * 0.13, Math.cos(i * 2.1) * 0.2], s: [1, 0.6, 1], bone: 'chest', ao: 0 }); k.add(tube([[0, 0.92, -0.14], [0, 0.6, -0.42], [0, 0.35, -0.75]], [0.09, 0.055, 0.02], 7, 3), d, { bone: (x, y, z) => ['xA', 'xB', smooth(-0.2, -0.5, z)] }); k.add(gem(0.08, 0.16, 4), d, { p: [0, 0.34, -0.8], r: [-1.9, 0, 0], bone: 'xC' });
  }],
  espectro: [HUMAN, 1.12, (k) => {
    const c = 0x7fa6c0, d = 0x4a6c8a;
    k.add(lathe([[0.001, 1.98], [0.1, 1.95], [0.2, 1.82], [0.225, 1.66], [0.2, 1.52], [0.26, 1.4], [0.27, 1.2], [0.2, 1.0], [0.24, 0.75], [0.3, 0.5]], 16), c, { bone: (x, y) => (y > 1.5 ? ['chest', 'head', smooth(1.45, 1.6, y)] : y > 0.95 ? torW(x, y) : ['hips', 'xA', smooth(0.95, 0.5, y)]), glow: 0.1, top: 0xc2dcea });
    k.cloth((u, v) => { const a = u * 6.283, r = 0.29 + v * 0.1 + Math.sin(a * 5) * 0.04 * v; return [Math.sin(a) * r, 0.52 - v * (0.36 + 0.16 * Math.sin(a * 4 + 1)), Math.cos(a) * r - v * 0.16]; }, d, 0x2f4a62, { bone: () => ['xA', 'xB', 0.4], glow: 0.35 }, 22, 4);
    k.add(sph(0.15, 12, 9), 0x0a1018, { p: [0, 1.7, 0.095], s: [0.95, 1.1, 0.8], bone: 'head', ao: 0 }); for (const s of [-1, 1]) k.add(sph(0.032, 8, 6), 0xd4fbff, { p: [s * 0.06, 1.73, 0.21], s: [1, 1.4, 0.5], bone: 'head', glow: 2.5, ao: 0 }); k.add(sph(0.035, 8, 6), 0x7ac8e0, { p: [0, 1.62, 0.205], s: [0.8, 1.6, 0.4], bone: 'head', glow: 1, ao: 0 });
    for (const [s, n] of sides) { k.add(tube([[s * 0.2, 1.38, 0], [s * 0.33, 1.13, 0.02], [s * 0.38, 0.9, 0.04]], [0.1, 0.1, 0.13], 9, 3), c, { bone: armW(n), glow: 0.3 }); for (let i = 0; i < 4; i++) k.add(tube([[s * (0.34 + i * 0.028), 0.88, 0.07 - i * 0.02], [s * (0.34 + i * 0.03), 0.76, 0.1 - i * 0.02], [s * (0.345 + i * 0.03), 0.66, 0.06 - i * 0.015]], [0.017, 0.013, 0.004], 5, 2), 0xdff4fa, { bone: 'ha' + n, glow: 0.7, ao: 0 }); }
    for (let i = 0; i < 5; i++) k.add(tor(0.05, 0.012, 9, 4), 0x6a7480, { p: [Math.sin(i * 0.9 - 1.8) * 0.25, 1.28 - Math.cos(i * 0.9 - 1.8) * 0.1, 0.25], r: [0, i * 0.8, i], bone: 'chest', ao: 0 });
  }],
  troll: [HUMAN, 1.42, (k) => {
    const c = 0x4f6a4a, d = 0x34473a, l = 0x7a9a5a;
    k.add(sph(0.42, 14, 11), c, { p: [0, 1.12, -0.02], s: [1.05, 1.05, 0.95], bone: torW, top: l }); k.add(rock(2, 2), d, { p: [0, 1.38, -0.2], s: [0.42, 0.3, 0.32], bone: 'chest' }); k.add(sph(0.2, 12, 9), c, { p: [0, 1.5, 0.22], s: [1.15, 0.9, 1], bone: 'head' }); k.add(box(0.26, 0.05, 0.06, 0.02), d, { p: [0, 1.6, 0.36], bone: 'head' });
    k.add(sph(0.13, 10, 7), 0x1a1410, { p: [0, 1.42, 0.33], s: [1.15, 0.5, 0.8], bone: 'head', ao: 0 }); for (let i = 0; i < 5; i++) k.add(gem(0.02, 0.07, 4), 0xe6dcb0, { p: [-0.09 + i * 0.045, 1.38, 0.42], bone: 'head', ao: 0 }); eyes(k, 0xeaff5a, { white: 0x8aa03a, y: 1.545, z: 0.385, x: 0.09, glow: 1.8, wglow: 0.8 });
    for (const [s, n] of sides) { k.add(tube([[s * 0.32, 1.38, 0], [s * 0.42, 1.08, 0.04], [s * 0.42, 0.72, 0.1]], [0.17, 0.14, 0.17], 10, 3), c, { bone: armW(n), top: l }); k.add(sph(0.17, 10, 7), d, { p: [s * 0.42, 0.68, 0.12], bone: 'ha' + n }); k.add(tube([[s * 0.17, 0.86, 0], [s * 0.19, 0.45, 0.03], [s * 0.2, 0.08, 0]], [0.2, 0.16, 0.18], 10, 3), d, { bone: legW(n) }); k.add(sph(0.18, 9, 6), d, { p: [s * 0.2, 0.08, 0.08], s: [1, 0.55, 1.2], bone: 'll' + n }); k.add(tube([[s * 0.28, 1.5, -0.12], [s * 0.42, 1.76, -0.2], [s * 0.36, 1.96, -0.12]], [0.05, 0.035, 0.01], 6, 3), 0xd9cfae, { bone: 'chest' }); }
    for (let i = 0; i < 12; i++) { const a = i * 2.4; k.add(sph(0.05 + (i % 3) * 0.02, 7, 5), i % 2 ? 0xb6e05a : l, { p: [Math.sin(a) * 0.4, 0.85 + (i % 5) * 0.13, Math.cos(a) * 0.36], bone: torW, glow: i % 2 ? 0.8 : 0, ao: 0 }); } for (let i = 0; i < 7; i++) k.add(tube([[-0.3 + i * 0.1, 0.92, 0.33 - Math.abs(i - 3) * 0.05], [-0.3 + i * 0.1, 0.72 - (i % 3) * 0.08, 0.37 - Math.abs(i - 3) * 0.05]], [0.03, 0.008], 5, 2), 0x5a7a3a, { bone: 'hips', ao: 0 });
    for (let i = 0; i < 3; i++) k.add(cylf(0.06, 0.11, 0.09, 7), 0x9a6a5a, { p: [-0.12 + i * 0.14, 1.66 - (i % 2) * 0.05, -0.24], bone: 'chest', ao: 0 });
  }],
  golem: [HUMAN, 1.62, (k) => {
    const s1 = 0xb59a6a, s2 = 0x8a7048, g = 0xe8b13c, t = 0x3af0d8;
    k.add(box(0.62, 0.5, 0.42, 0.07), s1, { p: [0, 1.24, 0], bone: 'chest' }); k.add(box(0.42, 0.24, 0.32, 0.05), s2, { p: [0, 0.93, 0], bone: 'hips' }); k.add(plate([[-0.2, 0], [0.2, 0], [0.15, -0.36], [-0.15, -0.36]], 0.05), g, { p: [0, 0.92, 0.17], bone: 'hips' });
    k.add(box(0.3, 0.34, 0.3, 0.06), s1, { p: [0, 1.68, 0.02], bone: 'head' }); k.add(box(0.4, 0.42, 0.2, 0.05), g, { p: [0, 1.68, -0.08], bone: 'head' }); for (let i = 0; i < 4; i++) k.add(box(0.42, 0.035, 0.21, 0.01), 0x1c6f86, { p: [0, 1.54 + i * 0.09, -0.08], bone: 'head', ao: 0 }); for (const [s] of sides) { k.add(box(0.075, 0.03, 0.02), t, { p: [s * 0.075, 1.72, 0.172], bone: 'head', glow: 2.4, ao: 0 }); } k.add(box(0.05, 0.16, 0.05, 0.015), g, { p: [0, 1.5, 0.15], bone: 'head' }); k.add(box(0.06, 0.09, 0.05, 0.01), s2, { p: [0, 1.66, 0.18], bone: 'head' });
    k.add(cyl(0.1, 0.1, 0.05, 14), t, { p: [0, 1.27, 0.21], r: [1.57, 0, 0], bone: 'chest', glow: 1.8, ao: 0 }); k.add(tor(0.13, 0.025, 16, 6), g, { p: [0, 1.27, 0.215], bone: 'chest', ao: 0 }); for (const s of [-1, 1]) for (let i = 0; i < 3; i++) k.add(box(0.035, 0.06, 0.02), t, { p: [s * 0.23, 1.36 - i * 0.1, 0.212], bone: 'chest', glow: 1.2, ao: 0 });
    for (const [s, n] of sides) { k.add(box(0.27, 0.24, 0.32, 0.06), g, { p: [s * 0.42, 1.42, 0], bone: 'ua' + n }); k.add(box(0.19, 0.3, 0.22, 0.04), s2, { p: [s * 0.42, 1.2, 0], bone: 'ua' + n }); k.add(box(0.25, 0.36, 0.27, 0.05), s1, { p: [s * 0.44, 0.92, 0.02], bone: 'fa' + n }); k.add(box(0.27, 0.05, 0.29, 0.01), g, { p: [s * 0.44, 1.04, 0.02], bone: 'fa' + n }); k.add(box(0.23, 0.2, 0.25, 0.05), s2, { p: [s * 0.44, 0.68, 0.04], bone: 'ha' + n }); k.add(box(0.23, 0.38, 0.26, 0.05), s2, { p: [s * 0.16, 0.7, 0], bone: 'ul' + n }); k.add(box(0.27, 0.46, 0.3, 0.05), s1, { p: [s * 0.17, 0.27, 0.01], bone: 'll' + n }); k.add(box(0.28, 0.12, 0.42, 0.03), s2, { p: [s * 0.17, 0.06, 0.06], bone: 'll' + n }); k.add(box(0.28, 0.04, 0.31), g, { p: [s * 0.17, 0.44, 0.01], bone: 'll' + n }); }
  }],
  wyrm: [SERPENT, 1.12, (k) => {
    const c = 0x3b3358, d = 0x262038, b = 0xa89a8a, e = 0xc06aff;
    const seg = (names, a, bb) => (x, y, z) => { const p = [x, y, z]; let bi = 0, bd = 1e9; names.forEach((n, i) => { const q = SERPENT.find((r) => r[0] === n), dd = (q[2] - p[0]) ** 2 + (q[3] - p[1]) ** 2 + (q[4] - p[2]) ** 2; if (dd < bd) { bd = dd; bi = i; } }); const n2 = names[Math.min(names.length - 1, bi + 1)]; return [names[bi], n2, 0.25]; };
    const neck = [[0, 0.6, -1.3], [0, 0.72, -0.8], [0, 1.0, 0.05], [0, 1.95, 0.72], [0, 2.75, 0.85], [0, 3.3, 1.2]], W = seg(['hips', 's1', 's2', 's3', 'head']);
    k.add(tube(neck, [0.62, 0.74, 0.68, 0.46, 0.36, 0.33], 14, 5), c, { bone: W, ao: 0.4, top: 0x5a4f86 }); k.add(tube(neck.map(([x, y, z]) => [x, y - 0.1, z + 0.2]), [0.45, 0.6, 0.55, 0.36, 0.27, 0.2], 10, 5), b, { bone: W });
    k.add(tube([[0, 0.6, -1.2], [0.2, 0.52, -1.9], [0.9, 0.42, -2.6], [1.8, 0.33, -3.0], [2.7, 0.22, -2.7]], [0.62, 0.46, 0.32, 0.18, 0.04], 11, 4), c, { bone: seg(['hips', 't1', 't2', 't3']) }); k.add(gem(0.2, 0.5, 4), d, { p: [2.7, 0.22, -2.7], r: [0, 0, -1.7], s: [1, 1, 0.4], bone: 't3', ao: 0 });
    for (let i = 0; i < 15; i++) { const t = i / 14, q = new THREE.CatmullRomCurve3(neck.map((p) => new THREE.Vector3(...p))), p = q.getPoint(t), tn = q.getTangent(t), r = [0.62, 0.74, 0.68, 0.46, 0.36, 0.33, 0.33][Math.floor(t * 5)] * (1 - ((t * 5) % 1)) + [0.74, 0.68, 0.46, 0.36, 0.33, 0.33, 0.33][Math.floor(t * 5)] * ((t * 5) % 1) - 0.06; const up = new THREE.Vector3(1, 0, 0).cross(tn).normalize().multiplyScalar(-1); k.add(gem(0.1, 0.42 - Math.abs(t - 0.5) * 0.2, 4), d, { p: [p.x, p.y + up.y * r, p.z + up.z * r], r: [Math.atan2(up.z, up.y) - 0.35, 0, 0], s: [0.5, 1, 1], bone: W, ao: 0, top: e }); }
    // cabeça
    k.add(sph(0.4, 14, 10), c, { p: [0, 3.4, 1.35], s: [0.95, 0.8, 1.1], bone: 'head' }); k.add(tube([[0, 3.4, 1.5], [0, 3.36, 1.95], [0, 3.3, 2.35]], [0.34, 0.26, 0.17], 10, 3), c, { bone: 'head', s: [1, 1, 1] }); k.add(tube([[0, 3.18, 1.4], [0, 3.08, 1.85], [0, 3.08, 2.2]], [0.27, 0.2, 0.12], 9, 3), d, { bone: 'jaw' }); k.add(sph(0.16, 8, 6), e, { p: [0, 3.2, 1.8], s: [1, 0.5, 2.2], bone: 'jaw', glow: 1.6, ao: 0 });
    for (const [s, n] of sides) {
      k.add(sph(0.085, 9, 7), 0xffe06a, { p: [s * 0.25, 3.52, 1.72], bone: 'head', glow: 2.2, ao: 0 }); k.add(box(0.24, 0.08, 0.3, 0.03), d, { p: [s * 0.25, 3.62, 1.7], r: [0.2, 0, s * -0.35], bone: 'head' }); k.add(tube([[s * 0.24, 3.62, 1.2], [s * 0.42, 3.98, 0.8], [s * 0.38, 4.35, 0.75]], [0.13, 0.09, 0.012], 8, 4), b, { bone: 'head' }); k.add(tube([[s * 0.34, 3.35, 1.2], [s * 0.6, 3.42, 0.85], [s * 0.72, 3.62, 0.7]], [0.09, 0.06, 0.01], 7, 3), b, { bone: 'head' });
      for (let i = 0; i < 4; i++) { k.add(gem(0.035, 0.17, 4), 0xf4ecd6, { p: [s * (0.2 - i * 0.02), 3.18, 1.75 + i * 0.17], r: [3.14, 0, 0], bone: 'head', ao: 0 }); k.add(gem(0.03, 0.13, 4), 0xf4ecd6, { p: [s * (0.17 - i * 0.015), 3.13, 1.75 + i * 0.14], bone: 'jaw', ao: 0 }); }
      k.add(tube([[s * 0.4, 1.5, 0.1], [s * 1.2, 2.3, -0.05], [s * 1.9, 2.5, -0.1]], [0.13, 0.1, 0.07], 8, 3), d, { bone: 'w' + n }); k.cloth((u, v) => [s * (0.4 + v * 1.5), 1.5 + v * 1.0 + (1 - Math.abs(v * 2 - 1)) * 0.3 - u * (0.9 + v * 0.7), 0.05 - u * 0.65 - v * 0.15], 0x6a4a86, 0x4a3468, { bone: 'w' + n, ao: 0, top: 0x9a6ac0 }, 4, 6);
      k.add(tube([[s * 1.9, 2.5, -0.1], [s * 2.7, 2.0, -0.4], [s * 3.1, 1.1, -0.7]], [0.07, 0.05, 0.01], 7, 3), d, { bone: 'w' + n + '2' }); k.cloth((u, v) => { const q = Math.abs(((v * 2) % 1) - 0.5) * 0.4; return [s * (1.9 + v * 1.2 * (1 - u * 0.25)), 2.5 - v * v * 1.35 - u * (1.6 - v * 1.2 - q * 0.6), -0.1 - v * 0.6 - u * 0.6 * (1 - v * 0.5)]; }, 0x6a4a86, 0x4a3468, { bone: 'w' + n + '2', ao: 0, top: 0x9a6ac0 }, 4, 8);
      k.add(tube([[s * 0.5, 0.95, 0.1], [s * 0.95, 0.6, 0.35], [s * 1.0, 0.08, 0.6]], [0.3, 0.19, 0.13], 9, 3), c, { bone: 'hips' }); for (let i = 0; i < 3; i++) k.add(gem(0.05, 0.28, 4), b, { p: [s * (0.88 + i * 0.12), 0.08, 0.72], r: [1.7, (i - 1) * 0.4, 0], bone: 'hips', ao: 0 }); k.add(tube([[s * 0.45, 0.8, -1.1], [s * 0.95, 0.75, -0.9], [s * 0.95, 0.08, -0.95]], [0.34, 0.24, 0.14], 9, 3), c, { bone: 'hips' });
    }
    for (let i = 0; i < 8; i++) k.add(box(0.05, 0.22, 0.03), e, { p: [(i % 2 ? 1 : -1) * (0.62 - Math.abs(i - 4) * 0.02), 0.95 + (i % 3) * 0.12, -1.1 + i * 0.17], r: [0.4, 0, 0], bone: 'hips', glow: 1.8, ao: 0 });
  }],
};

/* ---------- montagem do esqueleto e da malha ---------- */
const geos = {};
function geoFor(id, mon) {
  if (geos[id]) return geos[id];
  const def = mon ? MONSTER[id][0] : HUMAN, k = new Kit();
  k.bones = {}; def.forEach((b, i) => (k.bones[b[0]] = i));
  (mon ? MONSTER[id][2] : HERO[id])(k);
  return (geos[id] = { geo: k.build(true), def, scale: mon ? MONSTER[id][1] : SCALE[id] || 1 });
}
export function makeChar(id, mon = false, outline = true) {
  const { geo, def, scale } = geoFor(id, mon), bones = {}, list = [];
  for (const [n, p, x, y, z] of def) { const b = new THREE.Bone(); b.name = n; const q = p ? def.find((d) => d[0] === p) : null; b.position.set(x - (q ? q[2] : 0), y - (q ? q[3] : 0), z - (q ? q[4] : 0)); b.userData.rest = b.position.clone(); if (p) bones[p].add(b); bones[n] = b; list.push(b); }
  const mat = charMat(), mesh = new THREE.SkinnedMesh(geo, mat), g = new THREE.Group(), inner = new THREE.Group();
  inner.add(bones.root); inner.updateMatrixWorld(true);
  const sk = new THREE.Skeleton(list);
  mesh.bind(sk, new THREE.Matrix4()); mesh.castShadow = true; mesh.receiveShadow = true; mesh.frustumCulled = false; inner.add(mesh);
  let line = null;
  if (outline) { const om = outlineMat(0.013 / Math.sqrt(scale)); line = new THREE.SkinnedMesh(geo, om); line.bind(sk, new THREE.Matrix4()); line.frustumCulled = false; inner.add(line); }
  inner.scale.setScalar(scale); g.add(inner);
  return { g, inner, bones, mesh, line, mat, u: mat.userData.u, lu: line && line.material.userData.u, scale, kind: def === HUMAN ? 'human' : def === BEAST ? 'beast' : def === SPIDER ? 'spider' : 'serpent', id, pose: {}, free: () => { mat.dispose(); line && line.material.dispose(); sk.dispose(); } };
}
export const HERO_KEYS = Object.keys(HERO), MON_KEYS = Object.keys(MONSTER);

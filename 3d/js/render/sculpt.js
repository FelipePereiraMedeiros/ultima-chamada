/* Escultura de personagens: superfícies contínuas de alta densidade em vez de peças soltas.
   Rosto, tronco, membros, mãos e tecidos são funções de (ângulo, altura), então roupa e armadura
   podem ser cortadas por cima do corpo com exatidão. A densidade da malha segue o nível de detalhe (D). */
import * as THREE from '../vendor/three.module.min.js';
import * as K from './kit.js';
import { armW, legW, torW, skirtW, capeW, sides } from './rigs.js';
import { smooth, clamp, lerp, TAU } from '../core/util.js';

const S = Math.sin, C = Math.cos, V3 = THREE.Vector3, PI = Math.PI;
let D = 1;
export const setDetail = (d) => { D = d; };
export const detail = () => D;
export const q = (n, lo = 4) => Math.max(3, Math.round(Math.max(lo * Math.min(1, D * 2.2), n * D)));
/* formas básicas com densidade ajustada */
export const sph = (r, n = 14, m = 10) => K.sph(r, q(n, 6), q(m, 5)), cyl = (a, b, h, n = 14, o) => K.cyl(a, b, h, q(n, 6), o), dome = (r, n = 18, m = 9, a) => K.dome(r, q(n, 8), q(m, 4), a), tor = (R, r, n = 20, m = 7, arc) => K.tor(R, r, q(n, 8), q(m, 4), arc);
export const lathe = (p, n = 20) => K.lathe(p, q(n, 8)), tube = (p, r, n = 8, sub = 4, c) => K.tube(p, r, q(n, 5), q(sub, 2), c), { box, gem, plate, rock } = K;
const hash = (i) => { const v = Math.sin(i * 127.1 + 311.7) * 43758.5453; return v - Math.floor(v); };
export const rnd = hash;
const bump = (v, c, w) => Math.exp(-(((v - c) / w) ** 2));

/* superfície f(u,v) -> [x,y,z]; fechada em u por padrão; a face vira sozinha para fora do eixo */
export function surf(f, nu, nv, { closed = true, flip = false, out = null } = {}) {
  const pos = [], idx = [], n = closed ? nu : nu + 1;
  for (let j = 0; j <= nv; j++) for (let i = 0; i < n; i++) pos.push(...f(i / nu, j / nv));
  for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = j * n + i, b = j * n + ((i + 1) % n), c = a + n, d = b + n; idx.push(a, b, c, b, d, c); }
  let s = 0; const cx = [], P = (i) => [pos[i * 3], pos[i * 3 + 1], pos[i * 3 + 2]];
  for (let j = 0; j <= nv; j++) { const c = out ? out(j / nv) : [0, 0, 0]; if (!out) { for (let i = 0; i < n; i++) { const p = P(j * n + i); c[0] += p[0] / n; c[1] += p[1] / n; c[2] += p[2] / n; } } cx.push(c); }
  for (let t = 0; t < idx.length; t += 3) { const a = P(idx[t]), b = P(idx[t + 1]), c = P(idx[t + 2]), o = cx[Math.floor(idx[t] / n)], ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2]; s += (uy * vz - uz * vy) * (a[0] - o[0]) + (uz * vx - ux * vz) * (a[1] - o[1]) + (ux * vy - uy * vx) * (a[2] - o[2]); }
  if (s < 0 !== flip) for (let t = 0; t < idx.length; t += 3) { const k = idx[t + 1]; idx[t + 1] = idx[t + 2]; idx[t + 2] = k; }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); return g;
}
/* interpolação suave de um perfil [[y, valor], ...] crescente em y */
export const prof = (p) => (y) => { if (y <= p[0][0]) return p[0][1]; for (let i = 1; i < p.length; i++) if (y <= p[i][0]) { const a = p[Math.max(0, i - 2)], b = p[i - 1], c = p[i], d = p[Math.min(p.length - 1, i + 1)], t = (y - b[0]) / (c[0] - b[0]), m0 = ((c[1] - a[1]) / (c[0] - a[0] || 1)) * (c[0] - b[0]), m1 = ((d[1] - b[1]) / (d[0] - b[0] || 1)) * (c[0] - b[0]), t2 = t * t, t3 = t2 * t; return (2 * t3 - 3 * t2 + 1) * b[1] + (t3 - 2 * t2 + t) * m0 + (-2 * t3 + 3 * t2) * c[1] + (t3 - t2) * m1; } return p[p.length - 1][1]; };

/* membro: curva central com raio r(t, a); a=0 olha para a frente (+z) */
export function limbFn(pts, r) {
  const cv = new THREE.CatmullRomCurve3(pts.map((p) => new V3(...p))), c = new V3(), tn = new V3(), n = new V3(), b = new V3();
  return (t, a, off = 0) => { const T = clamp(t, 0, 1); cv.getPoint(T, c); cv.getTangent(T, tn); n.set(0, 0, 1); if (Math.abs(tn.z) > 0.92) n.set(0, 1, 0); n.addScaledVector(tn, -n.dot(tn)).normalize(); b.crossVectors(tn, n); const R = r(T, a) + off, x = C(a) * R, y = S(a) * R; return [c.x + n.x * x + b.x * y, c.y + n.y * x + b.y * y, c.z + n.z * x + b.z * y]; };
}
const lin = (a) => (t) => { const f = t * (a.length - 1), i = Math.min(a.length - 2, Math.floor(f)), k = f - i, s = k * k * (3 - 2 * k); return a[i] + (a[i + 1] - a[i]) * s; };
export function limb(pts, rad, nu = 12, nv = 16, mod = null) { const R = Array.isArray(rad) ? lin(rad) : typeof rad === 'number' ? () => rad : rad, f = limbFn(pts, mod ? (t, a) => R(t) * mod(t, a) : (t) => R(t)); return surf((u, v) => { const e = v <= 0 ? 0 : v >= 1 ? 1 : (v * (nv + 2) - 1) / nv; if (v <= 0 || v >= 1) { const p = f(e, 0), o = f(e, PI); return [(p[0] + o[0]) / 2, (p[1] + o[1]) / 2, (p[2] + o[2]) / 2]; } return f(clamp(e, 0, 1), u * TAU); }, q(nu, 5), q(nv, 4) + 2); }
/* mecha: tubo achatado e com sulcos, que lê como cabelo */
export const lock = (pts, rad, n = 12, sub = 14, groove = 0.1, seed = 0) => limb(pts, rad, n, sub, (t, a) => (1 + groove * C(a * 5 + seed + t * 2)) * (0.78 + 0.3 * Math.abs(S(a))));
/* cordão ao longo de um caminho fechado ou aberto */
export const trim = (f, n, r, m = 6) => K.tube(Array.from({ length: q(n, 8) + 1 }, (_, i) => f(i / q(n, 8))), r, q(m, 4), 1);

/* ---------- cabeça ---------- */
const HC = [0, 1.665, 0.005];
export function head(k, o) {
  const { skin, lip = null, jaw = 1, chin = 1, nose = 1, noseW = 1, brow = 1, cheek = 1, gaunt = 0, age = 0, fem = false, blush = 0.25, stubble = null, tone = null, w = 1, lipFull = 1 } = o;
  const rx = 0.171 * w, ry = 0.2, rz = 0.184, g1 = (x, y, a, b, s, t) => Math.exp(-(((x - a) / s) ** 2) - (((y - b) / t) ** 2)), g2 = (x, y, a, b, s, t) => g1(x, y, a, b, s, t) + g1(x, y, -a, b, s, t);
  const point = (a, ph) => {
    const sx = S(ph) * S(a), sy = C(ph), sz = S(ph) * C(a), low = smooth(0.1, -0.88, sy), fr = smooth(0.1, 0.6, sz);
    let x = sx * rx * (1 - (low * (fem ? 0.36 : 0.25)) / jaw), y = sy * ry * (sy < 0 ? 1 + 0.05 * chin : 1), z = sz * (sz < 0 ? rz * 1.05 : rz);
    x -= Math.sign(x) * 0.007 * bump(y, 0.055, 0.035) * smooth(0.5, 0.9, Math.abs(sx)); z += low * fr * 0.016 * chin;
    let d = -0.021 * g2(x, y, 0.066, 0.012, 0.034, 0.025) + 0.011 * brow * g2(x, y, 0.058, 0.046, 0.05, 0.013) + 0.024 * g1(x, y, 0, 0.0, 0.013 * noseW, 0.042) + 0.047 * nose * g1(x, y, 0, -0.037, 0.0185 * noseW, 0.021) + 0.017 * g2(x, y, 0.021 * noseW, -0.047, 0.012, 0.011) - 0.008 * g1(x, y, 0, -0.062, 0.03, 0.006);
    d += 0.011 * cheek * g2(x, y, 0.092, -0.026, 0.032, 0.024) - 0.012 * gaunt * g2(x, y, 0.088, -0.08, 0.028, 0.034) + 0.006 * g2(x, y, 0.05, -0.05, 0.03, 0.03) - 0.005 * age * (g2(x, y, 0.05, -0.066, 0.008, 0.028) + g2(x, y, 0.07, -0.018, 0.03, 0.006) + g1(x, y, 0, 0.078, 0.06, 0.005) + g1(x, y, 0, 0.094, 0.055, 0.005));
    d += lipFull * (0.0115 * g2(x, y, 0.012, -0.083, 0.02, 0.0075) + 0.0135 * g1(x, y, 0, -0.1015, 0.027, 0.0085)) - 0.011 * g1(x, y, 0, -0.0915, 0.036, 0.0042) - 0.006 * g1(x, y, 0, -0.118, 0.03, 0.008) + 0.014 * chin * g1(x, y, 0, -0.15, 0.032, 0.022);
    return [x + HC[0], y + HC[1], z + d * fr + HC[2]];
  };
  const nr = [q(8, 4), q(19, 8), q(22, 8), q(9, 4), q(4, 3)], ph = [0, 1.2, 1.86, 2.2, 2.6, PI], rows = []; for (let s = 0; s < 5; s++) for (let i = 0; i < nr[s]; i++) rows.push(ph[s] + ((ph[s + 1] - ph[s]) * i) / nr[s]); rows.push(PI);
  const nu = q(54, 24), ang = (u) => { const t = u * 2 - 1; return Math.sign(t) * Math.abs(t) ** 1.5 * PI; }, nv = rows.length - 1, geo = surf((u, v) => point(ang(u), rows[Math.round(v * nv)]), nu, nv, { out: () => HC });
  const L = new THREE.Color(lip ?? skin), B = new THREE.Color(o.blushC ?? 0xd06a58), Sb = new THREE.Color(stubble ?? 0), Tn = new THREE.Color(tone ? tone.c : 0), Sh = new THREE.Color(o.shade ?? 0x6a3a40);
  const mix = (c, b, t) => { c[0] += (b.r - c[0]) * t; c[1] += (b.g - c[1]) * t; c[2] += (b.b - c[2]) * t; };
  k.add(geo, skin, { bone: 'head', ao: 0.18, ol: (x, y, z) => 1 - 0.95 * smooth(0.06, 0.12, z), paint: (X, Y, Z, c) => { const x = X, y = Y - HC[1], f = smooth(0.05, 0.13, Z); if (tone) mix(c, Tn, tone.f(x, y, Z) * 0.95); if (stubble != null) mix(c, Sb, 0.42 * f * smooth(-0.045, -0.085, y) * (1 - g1(x, y, 0, -0.092, 0.04, 0.02))); mix(c, B, blush * f * g2(x, y, 0.088, -0.042, 0.034, 0.024)); mix(c, B, blush * 0.6 * f * g1(x, y, 0, -0.04, 0.016, 0.014)); mix(c, Sh, (o.shadeA ?? 0.3) * f * g2(x, y, 0.066, 0.014, 0.036, 0.022)); if (lip != null) mix(c, L, f * clamp((g2(x, y, 0.011, -0.0835, 0.017, 0.0062) + g1(x, y, 0, -0.101, 0.024, 0.0076)) * 1.6 - 0.35, 0, 1)); mix(c, Sh, 0.22 * f * g2(x, y, 0.02 * noseW, -0.03, 0.006, 0.024)); mix(c, Sh, 0.55 * f * g1(x, y, 0, -0.0915, 0.034, 0.0035)); mix(c, Sh, 0.45 * f * g2(x, y, 0.012, -0.055, 0.006, 0.005)); } });
  /* altura do rosto em (x, y), para assentar olhos, sobrancelhas e adornos */
  const z = (x, y) => { y -= HC[1]; let a = Math.asin(clamp(x / rx, -0.95, 0.95)), p = Math.acos(clamp(y / ry, -0.95, 0.95)); for (let i = 0; i < 7; i++) { const c = point(a, p); a += clamp((x - c[0]) * 4.5, -0.2, 0.2); p -= clamp((y - (c[1] - HC[1])) * 4, -0.2, 0.2); } return point(a, p)[2]; };
  return { z, point };
}
export function eyes(k, H, o = {}) {
  const { iris = 0x4a3a2a, white = 0xf4efe6, glow = 0, wglow = 0, open = 1, lid = 0xc09a84, lash = 0x1c1418, tilt = 0, r = 0.0335, x = 0.066, y = 1.678, slit = false, lashes = false } = o;
  for (const [s] of sides) {
    const cz = H.z(s * x, y) - r * 0.5, eu = 0.5 * open, el = 0.5 * open, R = r * 1.1;
    k.add(sph(r, 16, 12), white, { p: [s * x, y, cz], bone: 'head', ao: 0, glow: wglow });
    const cap = (a, m) => new THREE.SphereGeometry(r * m, q(18, 10), q(5, 3), 0, TAU, 0, a), aim = { p: [s * x, y, cz], r: [H_ - 0.03, 0, -s * 0.05], bone: 'head', ao: 0 };
    k.add(cap(0.66, 1.012), 0x1a1216, aim); k.add(cap(0.59, 1.024), iris, { ...aim, glow }); if (slit) k.add(sph(r * 0.5, 10, 7), 0x0c0a08, { p: [s * x, y, cz + r * 0.94], s: [0.22, 0.95, 0.2], bone: 'head', ao: 0 }); else if (glow < 1) k.add(cap(0.3, 1.036), 0x0e0a0c, aim); k.add(sph(r * 0.17, 8, 6), 0xffffff, { p: [s * x - 0.009, y + 0.011, cz + r * 0.99], bone: 'head', glow: 1.2, ao: 0 });
    k.add(new THREE.SphereGeometry(R, q(18, 10), q(8, 4), 0, TAU, 0, H_ - eu), lid, { p: [s * x, y, cz], r: [0, 0, s * tilt], bone: 'head', ao: 0 }); k.add(new THREE.SphereGeometry(R * 0.99, q(18, 10), q(7, 4), 0, TAU, H_ + el, H_ - el), lid, { p: [s * x, y, cz], r: [0, 0, s * tilt * 0.4], bone: 'head', ao: 0 });
    k.at(s * x, y, cz, 0, 1, () => k.add(tor(R * 1.01 * C(eu), lashes ? 0.0042 : 0.0032, 18, 5, PI), lash, { p: [0, R * 1.01 * S(eu), 0], r: [H_, 0, 0], bone: 'head', ao: 0 }), 0, s * tilt);
    if (lashes) for (let i = 0; i < 4; i++) { const a = s * (0.55 + i * 0.22); k.add(gem(0.0045, 0.028, 4), lash, { p: [s * x + S(a) * R * C(eu), y + R * S(eu), cz + C(a) * R * C(eu)], dir: [S(a) * 1.1, 0.75, C(a) * 0.6], bone: 'head', ao: 0 }); }
  }
}
const H_ = PI / 2;
export function brows(k, H, c, o = {}) { const { tilt = 0.25, y = 1.727, th = 0.0105, len = 1, arch = 0.008 } = o; for (const [s] of sides) { const P = [0, 0.33, 0.66, 1].map((t) => { const x = 0.022 + t * 0.09 * len, Y = y + (t - 0.4) * tilt * 0.09 + S(t * PI) * arch; return [s * x, Y, H.z(s * x, Y) + 0.004]; }); k.add(limb(P, [th * 0.8, th, th * 0.85, th * 0.2], 8, 12, (t, a) => 1 + 0.14 * S(t * 55 + a * 2)), c, { bone: 'head', ao: 0 }); } }
export function ears(k, c, o = {}) { const { long = 0, y = 1.66, x = 0.166 } = o; for (const [s] of sides) { const f = (u, v) => { const a = u * TAU, r = S(v * PI) ** 0.8, up = Math.max(0, C(a)); return [s * (x + 0.02 + (v - 0.5) * 0.03 + 0.016 * S(a) * -1 * r * 0.4), y + C(a) * r * (0.043 + long * up * up), -0.004 + S(a) * r * 0.028 - long * up * 0.3 * r]; }; k.add(surf(f, q(16, 8), q(10, 5)), c, { bone: 'head', ao: 0.15 }); k.add(tube([[s * (x + 0.036), y - 0.02, 0.012], [s * (x + 0.038), y + 0.022, 0.012], [s * (x + 0.036), y + 0.034 + long * 0.5, -0.012 - long * 0.15], [s * (x + 0.034), y + 0.012, -0.024]], [0.004, 0.006, 0.006, 0.004], 6, 4), c, { bone: 'head', ao: 0 }); } }
/* couro cabeludo com fios: cobre do ângulo `back` para trás e desce até `lowY` */
export function scalp(k, c, o = {}) { const { r = 0.021, hair = 1.735, nape = 1.57, top = null, part = 0, groove = 0.012, wave = 0 } = o; const f = (u, v) => { const a = u * TAU, fr = (C(a) + 1) / 2, y1 = lerp(nape, hair - 0.028 * Math.abs(S(a * 1.0)) * (1 - fr) + (o.peak || 0) * Math.exp(-((a > PI ? a - TAU : a) ** 2) * 30) * -1, smooth(0.12, 0.8, fr)), ph1 = Math.acos(clamp((y1 - HC[1]) / 0.205, -0.98, 0.98)), ph = v * ph1, gr = 1 + groove * C(a * 34 + S(v * 9) * wave) * smooth(0, 0.3, v) - part * Math.exp(-(((S(ph) * S(a) * 0.19 - 0.03) / 0.008) ** 2)) * (C(a) > 0 ? 0.03 : 0); return [S(ph) * S(a) * (0.172 + r) * gr, HC[1] + C(ph) * (0.202 + r) * gr, S(ph) * C(a) * ((C(a) < 0 ? 0.196 : 0.186) + r * 0.7) * gr + 0.003]; }; k.add(surf(f, q(68, 26), q(20, 9), { out: () => HC }), c, { bone: 'head', ao: 0, top }); }

/* ---------- corpo ---------- */
export function person(k, o) {
  const { skin, top, bottom = 0x2a2226, boot = 0x1c1614, sole = 0x0e0a0a, glove = null, bulk = 1, arm = 1, waist = 0.15, chest = 0.215, sleeve = true, legs = true, legR = 1, neck = 0.066, fem = false, muscle = 0, bust = 1, wr = 1, bootTop = 0.34, boots = true, lace = null, nails = null } = o, Bt = new THREE.Color(bottom);
  const c = chest * bulk, w = waist * bulk, R = prof([[0.79, 0.03], [0.82, w * 0.62], [0.87, w * (fem ? 1.12 : 1.02)], [0.95, w * (fem ? 1.17 : 1.12)], [1.06, w], [1.14, w * 1.1], [1.22, c * 0.93], [1.33, c], [1.405, c * 0.9], [1.445, c * 0.6], [1.475, neck * 1.5], [1.52, neck * 1.05]]);
  /* ponto do tronco no ângulo a e altura y, afastado de `off` */
  const T = (a, y, off = 0, clean = false) => {
    let r = R(y), x = S(a), z = C(a), zz = 0.78; const X = x * r * 1.12;
    let d = 0; if (z > 0) { d += fem ? bust * 0.05 * bulk * Math.exp(-(((Math.abs(X) - 0.078) / 0.05) ** 2) - (((y - 1.295) / 0.048) ** 2)) : 0.018 * bulk * Math.exp(-(((Math.abs(X) - 0.085) / 0.062) ** 2) - (((y - 1.31) / 0.05) ** 2)); if (muscle) { d -= muscle * 0.012 * Math.exp(-((X / 0.012) ** 2)) * smooth(1.0, 1.06, y) * smooth(1.4, 1.34, y); d -= muscle * 0.009 * (bump(y, 1.03, 0.008) + bump(y, 1.095, 0.008) + bump(y, 1.16, 0.008)) * Math.exp(-((X / 0.08) ** 2)); } d += 0.006 * Math.exp(-(((Math.abs(X) - 0.07) / 0.06) ** 2) - (((y - 1.43) / 0.01) ** 2)); } else { d += 0.012 * Math.exp(-(((Math.abs(X) - 0.1) / 0.05) ** 2) - (((y - 1.31) / 0.06) ** 2)) - 0.012 * Math.exp(-((X / 0.018) ** 2)) * smooth(0.95, 1.05, y); if (y < 0.98) d += 0.022 * smooth(1.0, 0.88, y) * Math.exp(-(((Math.abs(X) - 0.07) / 0.06) ** 2)); }
    if (!clean && sleeve) r *= 1 + wr * (0.012 * S(a * 7 + y * 40) * bump(y, 1.07, 0.05) + 0.008 * S(a * 11 - y * 60) * bump(y, 1.17, 0.05));
    r += off; return [x * r * 1.12, y, z * (r * zz + d + off * 0.22)];
  };
  k.add(surf((u, v) => (v === 0 ? [0, 0.785, 0] : v === 1 ? [0, 1.525, 0] : T(u * TAU, lerp(0.77, 1.52, v))), q(44, 16), q(36, 14)), top, { bone: torW, ao: 0.25, paint: (x, y, z, c) => { if (y < 0.94) { c[0] = Bt.r; c[1] = Bt.g; c[2] = Bt.b; } else if (o.torsoPaint) o.torsoPaint(x, y, z, c); } });
  k.add(limb([[0, 1.44, -0.012], [0, 1.5, 0.002], [0, 1.57, 0.012]], [neck * 1.18, neck, neck * 1.08], 20, 8, (t, a) => 1 + 0.05 * Math.exp(-(((Math.abs(a > PI ? a - TAU : a) - 0.55) / 0.16) ** 2)) * (1 - t) + (fem ? 0 : 0.09 * Math.exp(-((a > PI ? a - TAU : a) ** 2) / 0.03) * bump(t, 0.55, 0.2))), skin, { bone: 'head', ao: 0.25 });
  const arms = {}, lg = {};
  for (const [s, n] of sides) {
    const aP = [[s * 0.215, 1.402, -0.004], [s * 0.285, 1.31, -0.006], [s * 0.318, 1.2, -0.007], [s * 0.336, 1.115, -0.005], [s * 0.357, 1.02, 0.006], [s * 0.377, 0.92, 0.017], [s * 0.383, 0.885, 0.019]], base = lin([0.086 * bulk, 0.086 * bulk ** 0.5, 0.073, 0.062, 0.0645, 0.051, 0.044].map((v) => v * arm));
    const mus = (t, a) => 1 + (sleeve ? 0.35 : 1) * (0.1 * bump(t, 0.36, 0.12) * C(a) + 0.08 * bump(t, 0.12, 0.1) + 0.09 * bump(t, 0.66, 0.1) * S(a) * s * -1 + (fem ? 0 : 0.05 * bump(t, 0.4, 0.1) * -C(a))) + (sleeve ? wr * (0.045 * S(t * 70 + S(a) * 1.6) * bump(t, 0.52, 0.12) + 0.03 * S(t * 55 + a * 2) * bump(t, 0.86, 0.09) + 0.022 * S(t * 34 + a) * bump(t, 0.22, 0.12)) : 0);
    const cap = (t) => (t < 0.13 ? Math.sqrt(1 - (1 - t / 0.13) ** 2 * 0.86) : 1), f = (arms[n] = limbFn(aP, (t, a) => base(t) * cap(t) * mus(t, a))); f.pts = aP;
    k.add(surf((u, v) => (v === 0 ? [s * 0.205, 1.41, -0.004] : v === 1 ? [s * 0.384, 0.88, 0.02] : f(((v * 38 - 1) / 36) ** 1.15, u * TAU)), q(20, 9), q(30, 12)), sleeve ? top : skin, { bone: armW(n), ao: 0.18, paint: o.armPaint });
    hand(k, s, n, glove ?? skin, arm, nails);
    if (legs) {
      const lP = [[s * 0.1, 0.95, 0], [s * 0.113, 0.8, 0.004], [s * 0.12, 0.64, 0.012], [s * 0.125, 0.5, 0.018], [s * 0.127, 0.38, 0.0], [s * 0.129, 0.24, -0.008], [s * 0.13, 0.11, 0.0]], lb = lin([0.105 * bulk, 0.112 * bulk ** 0.5, 0.093, 0.077, 0.08, 0.066, 0.055].map((v) => v * legR));
      const lf = (lg[n] = limbFn(lP, (t, a) => lb(t) * (o.skirted ? 0.52 + 0.48 * smooth(0.62, 0.92, t) : 1) * (1 + 0.07 * bump(t, 0.68, 0.1) * -C(a) + 0.05 * bump(t, 0.5, 0.06) * C(a) + wr * (0.035 * S(t * 66 + S(a) * 1.4) * bump(t, 0.52, 0.1) + 0.03 * S(t * 60 + a * 2) * bump(t, 0.72, 0.05) + 0.018 * S(t * 40 + a * 3) * bump(t, 0.12, 0.1)))));
      k.add(surf((u, v) => (v === 0 ? [s * 0.09, 0.95, 0] : v === 1 ? [s * 0.13, 0.1, 0] : lf((v * 34 - 1) / 32, u * TAU)), q(20, 9), q(28, 12)), bottom, { bone: legW(n), ao: 0.2, paint: o.legPaint }); if (boots) boot3(k, s, n, { c: boot, sole, r: legR, top: bootTop, lace, trim: o.bootTrim });
    }
  }
  return { T, R, arms, legs: lg, c, w };
}
/* mão fechada em torno do eixo z (o cabo da arma passa por dentro) */
export function hand(k, s, n, c, z = 1, nails = null) {
  k.at(s * 0.385, 0.858, 0.021, 0, 1.12 * z ** 0.6, () => {
    const b = { bone: 'ha' + n, ao: 0.12 };
    k.add(surf((u, v) => { const a = u * TAU, t = v * PI, w = S(t) ** 0.55, x = C(a), y = S(a), e = (p, m) => Math.sign(p) * Math.abs(p) ** 0.72 * m; return [s * (0.004 + e(x, 0.0235) * w), 0.012 + e(y, 0.034 + 0.006 * C(t)) * w, -C(t) * 0.043]; }, q(16, 8), q(10, 6)), c, b);
    for (let i = 0; i < 4; i++) { const Z = 0.034 - i * 0.0225, m = [0.96, 1.06, 1, 0.85][i], r = [0.0122, 0.0128, 0.0122, 0.0108][i]; k.add(limb([[s * 0.017, 0.031, Z], [s * 0.035 * m, 0.008, Z], [s * 0.034 * m, -0.021, Z * 0.97], [s * 0.012, -0.041 * m, Z * 0.94], [-s * 0.012, -0.036 * m, Z * 0.92], [-s * 0.02, -0.02, Z * 0.92]], [r, r * 1.06, r * 0.95, r, r * 0.9, r * 0.72], 9, 13, (t) => 1 + 0.1 * bump(t, 0.24, 0.05) + 0.08 * bump(t, 0.55, 0.05)), c, b); k.add(sph(r * 1.06, 8, 6), c, { ...b, p: [s * 0.0285, 0.024, Z] }); if (nails != null) k.add(gem(0.0075, 0.045, 5), nails, { ...b, p: [-s * 0.02, -0.02, Z * 0.92], dir: [-s * 0.4, 1, 0.1], ao: 0 }); }
    k.add(limb([[-s * 0.012, 0.03, 0.018], [-s * 0.031, 0.014, 0.04], [-s * 0.024, -0.012, 0.05], [s * 0.004, -0.028, 0.046]], [0.0155, 0.0145, 0.0128, 0.0088], 9, 10, (t) => 1 + 0.09 * bump(t, 0.6, 0.08)), c, b);
  });
}
export function boot3(k, s, n, { c, sole = 0x0e0a0a, r = 1, top = 0.34, lace = null, trim: tr = null }) {
  const b = { bone: 'll' + n, ao: 0.3 }, x0 = s * 0.13;
  k.add(limb([[x0, top, -0.004], [x0, 0.22, -0.008], [x0, 0.1, 0.0], [x0, 0.055, 0.012]], [0.088 * r, 0.079 * r, 0.068 * r, 0.06 * r], 20, 16, (t, a) => 1 + 0.035 * S(t * 34 + C(a) * 1.8) * bump(t, 0.62, 0.2) + 0.05 * -C(a) * bump(t, 0.15, 0.2)), c, b);
  k.add(surf((u, v) => { const a = u * TAU, z = lerp(-0.072, 0.178, v), t = v, W = (0.046 + 0.02 * bump(t, 0.68, 0.22) - 0.006 * bump(t, 0.35, 0.1)) * Math.min(1, S(clamp(t, 0.001, 0.999) * PI) ** 0.38 * 1.05), H = lerp(0.112, 0.05, smooth(0.25, 0.85, t)) * Math.min(1, S(clamp(t, 0.001, 0.999) * PI) ** 0.3), y = S(a); return [x0 + C(a) * W * r + s * 0.008 * t, 0.024 + (y > 0 ? y ** 0.85 * H : y * 0.012), z]; }, q(20, 9), q(20, 9)), c, b);
  k.add(surf((u, v) => { const a = u * TAU, t = (1 - C(a)) / 2, side = S(a), W = 0.05 + 0.02 * bump(t, 0.68, 0.22) - 0.006 * bump(t, 0.35, 0.1); const m = v === 0 || v === 1 ? 0 : 1; return [x0 + Math.sign(side) * Math.abs(side) ** 0.55 * W * r * m + s * 0.008 * t, v < 0.5 ? 0.002 : 0.026, m ? lerp(-0.078, 0.186, t) : 0.05]; }, q(26, 12), 3), sole, { ...b, ao: 0 }); k.add(box(0.088 * r, 0.02, 0.07, 0.005), sole, { ...b, p: [x0, 0.004, -0.042], ao: 0 });
  k.add(tor(0.089 * r, 0.0095, 22, 6), tr ?? c, { ...b, p: [x0, top, -0.004], r: [H_, 0, 0], ao: 0 });
  if (lace != null) for (let i = 0; i < 5; i++) { const y = 0.12 + i * ((top - 0.16) / 5), z = 0.07 * r + 0.006 - i * 0.0; for (const d of [-1, 1]) k.add(tube([[x0 - d * 0.026, y, z], [x0, y + 0.014, z + 0.011], [x0 + d * 0.026, y + 0.028, z]], 0.0042, 5, 3), lace, { ...b, ao: 0 }); }
}

/* ---------- roupa sobre o corpo ---------- */
/* recorte do tronco: de a0 a a1 (radianos, 0 = frente), de y0 a y1 */
export function panel(k, P, c, a0, a1, y0, y1, off = 0.014, o = {}) {
  const A = typeof a0 === 'function' ? a0 : () => a0, B = typeof a1 === 'function' ? a1 : () => a1, Y0 = typeof y0 === 'function' ? y0 : () => y0, Y1 = typeof y1 === 'function' ? y1 : () => y1;
  const f = (u, v) => { const y = lerp(Y0(u), Y1(u), v), a = lerp(A(v), B(v), u); return P.T(a, y, off + (o.puff || 0) * S(v * PI), true); };
  k.add(surf(f, q(o.nu || 26, 6), q(o.nv || 20, 5), { closed: false, out: (v) => [0, lerp(Y0(0.5), Y1(0.5), v), 0] }), c, { bone: o.bone || torW, ao: o.ao ?? 0.2, paint: o.paint, top: o.top, glow: o.glow });
  if (o.trim != null) { const r = o.tr || 0.006, e = { bone: o.bone || torW, ao: 0, glow: o.tglow || 0 }; k.add(trim((t) => f(0, t), 14, r), o.trim, e); k.add(trim((t) => f(1, t), 14, r), o.trim, e); if (!o.sidesOnly) { k.add(trim((t) => f(t, 0), 22, r), o.trim, e); k.add(trim((t) => f(t, 1), 22, r), o.trim, e); } }
  return f;
}
/* faixa em volta do tronco, inclinada */
export const wrap = (k, P, c, y, h, tilt = 0, phase = 0, off = 0.007, o = {}) => k.add(surf((u, v) => { const a = u * TAU, p = [[0, 0], [0.08, 1], [0.5, 1.25], [0.92, 1], [1, 0]][Math.round(v * 4)]; return P.T(a, y + tilt * S(a + phase) + (p[0] - 0.5) * h, off * p[1], true); }, q(40, 16), 4), c, { bone: torW, ao: 0, ...o });
export const cuff = (k, f, bone, c, t0, t1, off = 0.008, o = {}) => k.add(surf((u, v) => { const p = [[0, 0], [0.06, 1], [0.94, 1], [1, 0]][Math.round(v * 3)], a = u * TAU; return f(lerp(t0, t1, p[0]) + (o.tilt || 0) * S(a), a, off * p[1] + (o.flare || 0) * p[0]); }, q(22, 10), 3), c, { bone, ao: 0.05, ...o });
/* saia com pregas: perfil [[y, raio], ...], n pregas com profundidade amp crescente até a barra */
export function skirt(k, c, p, o = {}) {
  const R = prof(p.slice().sort((a, b) => a[0] - b[0])), y1 = Math.max(...p.map((e) => e[0])), y0 = Math.min(...p.map((e) => e[0])), { n = 14, amp = 0.05, f = 0.75, a0 = 0, a1 = TAU, sx = 1.06, sz = 0.92, hem = 0, seed = 0 } = o, full = a1 - a0 > 6.2, V = new THREE.Color(o.valley ?? c).multiplyScalar(o.valley ? 1 : 0.55);
  const fold = (a, t) => (C(a * n + seed + 0.8 * S(a * 3 + seed) + t * 0.7) * 0.75 + C(a * n * 0.5 + seed * 2) * 0.25) * smooth(0.02, 0.6, t);
  const F = (a, y, off = 0) => { const t = (y1 - y) / (y1 - y0 || 1), r = R(y) * (1 + amp * fold(a, t)) + off; return [S(a) * r * sx, y + (hem ? hem * S(a * n) * smooth(0.8, 1, t) : 0), C(a) * r * sz]; };
  const g = (inn) => surf((u, v) => F(lerp(a0, a1, u), lerp(y1, y0, v), inn ? -0.007 : 0), q(o.nu || n * 6, 24), q(o.nv || 22, 7), { closed: full, flip: inn, out: (v) => [0, lerp(y1, y0, v), 0] });
  const pt = (x, y, z, col) => { const a = Math.atan2(x / sx, z / sz), t = (y1 - y) / (y1 - y0 || 1), d = clamp(-fold(a, t), 0, 1) * Math.min(1, amp * 14); col[0] += (V.r - col[0]) * d * 0.6; col[1] += (V.g - col[1]) * d * 0.6; col[2] += (V.b - col[2]) * d * 0.6; if (o.paint) o.paint(x, y, z, col, a, t); };
  k.add(g(false), c, { bone: o.bone || skirtW(f), ao: o.ao ?? 0.3, top: o.top, paint: pt }); if (o.inner !== false) k.add(g(true), o.lining ?? c, { bone: o.bone || skirtW(f), ao: 0.5, cloth: true });
  if (o.trim != null) k.add(trim((t) => F(lerp(a0, a1, t), y0 + (o.ty || 0), 0.002), n * 6, o.tr || 0.008), o.trim, { bone: o.bone || skirtW(f), ao: 0 }); if (!full && o.edge != null) for (const a of [a0, a1]) k.add(trim((t) => F(a, lerp(y1, y0, t), 0.003), 18, o.tr || 0.007), o.edge, { bone: o.bone || skirtW(f), ao: 0 });
  return F;
}
/* capa com dobras fundas, forro e barra */
export function cape(k, c, lining, o = {}) {
  const { w0 = 0.26, w1 = 0.42, y0 = 1.44, y1 = 0.14, z0 = -0.11, z1 = -0.34, folds = 5, depth = 0.05, wrap: wp = 0.55, jag = 0 } = o;
  const F = (u, v, off = 0) => { const a = (u - 0.5) * 2, w = w0 + (w1 - w0) * v, cut = jag ? Math.abs(((u * jag) % 1) - 0.5) * 0.26 * smooth(0.72, 1, v) : 0, y = y0 + (y1 - y0) * v * (1 - cut); return [a * w, y, z0 + (z1 - z0) * v ** 0.8 + a * a * (0.13 * wp + 0.06 * v) + depth * smooth(0, 0.5, v) * (C(a * PI * folds) * 0.8 + 0.3 * C(a * PI * folds * 2 + v * 3)) - off]; };
  const g = (b) => surf((u, v) => F(u, v, b ? 0 : 0.006), q(o.nu || folds * 10, 14), q(26, 9), { closed: false, out: (v) => [0, lerp(y0, y1, v), b ? -9 : 9] }), dk = (x, y, z, col) => { const a = x / (w0 + (w1 - w0) * clamp((y0 - y) / (y0 - y1), 0, 1)), d = clamp(-C(a * PI * folds) * 0.5 + 0.2, 0, 1) * smooth(y0, y0 - 0.5, y); col[0] *= 1 - d * 0.4; col[1] *= 1 - d * 0.4; col[2] *= 1 - d * 0.4; };
  k.add(g(false), c, { bone: capeW, ao: 0.35, top: o.top, paint: dk }); k.add(g(true), lining, { bone: capeW, ao: 0.35, cloth: true, paint: dk });
  if (o.trim != null) { const r = o.tr || 0.009, e = { bone: capeW, ao: 0 }; k.add(trim((t) => F(t, 1), folds * 10, r), o.trim, e); k.add(trim((t) => F(0, t), 22, r), o.trim, e); k.add(trim((t) => F(1, t), 22, r), o.trim, e); }
  return F;
}
export function belt(k, P, c, y, h = 0.05, o = {}) { const off = o.off ?? 0.016; wrap(k, P, c, y, h, 0, 0, off); if (o.edge != null) for (const s of [-1, 1]) wrap(k, P, o.edge, y + s * h * 0.42, h * 0.13, 0, 0, off * 1.18); if (o.buckle != null) { const p = P.T(o.at || 0, y, off + 0.012, true); k.at(p[0], p[1], p[2], o.at || 0, 1, () => { k.add(tor(h * 0.62, h * 0.11, 4, 6), o.buckle, { r: [0, 0, PI / 4], s: [1.15, 0.95, 1], bone: 'hips', ao: 0 }); k.add(box(h * 0.13, h * 0.95, h * 0.14, 0.003), o.buckle, { p: [0, 0, 0.006], bone: 'hips', ao: 0 }); }); } if (o.holes) for (let i = 0; i < 5; i++) { const p = P.T(0.34 + i * 0.1, y, off + 0.008, true); k.add(sph(0.0045, 6, 5), 0x120c0a, { p, bone: 'hips', ao: 0 }); } }
export function stitches(k, f, n, c, len = 0.03, bone = 'chest', r = 0.0032) { for (let i = 0; i < n; i++) { const t = (i + 0.5) / n, p = f(t), z = f(Math.min(1, t + 0.02)), dx = z[0] - p[0], dy = z[1] - p[1], dz = z[2] - p[2], l = Math.hypot(dx, dy, dz) || 1; const side = [-dy / l, dx / l, 0]; k.add(cyl(r, r, len, 5), c, { p, dir: [side[0] + (hash(i) - 0.5) * 0.35, side[1], 0.0001], bone, ao: 0 }); } k.add(trim(f, n * 2, r * 0.8, 5), c, { bone, ao: 0 }); }
export const button = (k, p, c, r = 0.013, bone = 'chest', d = [0, 0, 1]) => { k.add(cyl(r, r, 0.007, 14), c, { p, dir: d, bone, ao: 0 }); k.add(tor(r * 0.82, r * 0.2, 14, 5), c, { p: [p[0] + d[0] * 0.004, p[1] + d[1] * 0.004, p[2] + d[2] * 0.004], bone, ao: 0 }); };
/* tufos de pelo ou penas espalhados por uma função i -> {p, d, l, r, c} */
export function tufts(k, n, f, bone, sides_ = 4) { n = q(n, Math.round(n * 0.45)); for (let i = 0; i < n; i++) { const t = f(i / n, i); if (t) k.add(gem(1, 1, sides_), t.c, { p: t.p, dir: t.d, s: [t.r, t.l, t.r * (t.flat || 1)], bone: t.b || bone, ao: 0.35, top: t.t }); } }
export { S, C, PI, TAU, lerp, clamp, smooth, bump };

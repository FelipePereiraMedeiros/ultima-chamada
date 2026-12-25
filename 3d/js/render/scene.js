/* Palco: relevo, mar, grama, construções, fogo, luz, névoa e céu. */
import * as THREE from '../vendor/three.module.min.js';
import { world, height, coast, regionAt, center, PIT, N } from '../core/world.js';
import { noise, fbm, smooth, clamp, lerp, rngOf, TAU } from '../core/util.js';
import * as FM from './kit.js';
import { EnvKit } from './kit.js';
import { U, patch, envMat, leafMat, leafDepth } from './materials.js';
import { PROP, BOX, matOf } from './props.js';
import { makeTextures } from './texgen.js';
import { buildCover } from './cover.js';

/* cor base, cor alternada, textura [grama, terra, pedra, areia], densidade de grama, cor da grama */
const PAL = [
  [0xcdb88c, 0xa8987a, [0, 0.1, 0.1, 0.8], 0.1, 0x9aa86a], [0x7a8a50, 0x8a7a54, [0.6, 0.4, 0, 0], 0.8, 0x8aa858], [0x8a8450, 0x7e6a74, [0.8, 0.2, 0, 0], 1.5, 0xa89058], [0x7e8c6c, 0x86869a, [0.4, 0, 0.6, 0], 0.5, 0x7a9468],
  [0x94784e, 0x7c8a4a, [0.35, 0.65, 0, 0], 0.5, 0x94a050], [0x4e7048, 0x5a5e3c, [0.7, 0.3, 0, 0], 1.2, 0x5a8a50], [0x62965e, 0x7aa05a, [0.9, 0.1, 0, 0], 1.3, 0x7ab860], [0x968c82, 0x8a7460, [0, 0.4, 0.6, 0], 0.06, 0x8a8a5a],
  [0x56684a, 0x44503c, [0.5, 0.5, 0, 0], 1.0, 0x7a9a4c], [0xa0a468, 0xc0b698, [0.5, 0, 0.5, 0], 0.5, 0xa8b060], [0x6c6c74, 0x6e6052, [0, 0.35, 0.65, 0], 0.08, 0x6a7a54], [0x7aac66, 0x94ac68, [0.95, 0.05, 0, 0], 1.4, 0x8aca6a],
  [0x64746a, 0x6e645e, [0.5, 0.5, 0, 0], 0.7, 0x7a8a72], [0x7e747a, 0x6a5e5a, [0, 0.3, 0.7, 0], 0.15, 0x8a7a72], [0xdcba80, 0xc89e66, [0, 0, 0.05, 0.95], 0.02, 0xa8a05a], [0x544c5a, 0x66505e, [0, 0.4, 0.6, 0], 0.04, 0x6a4a7a],
];

/* ruído repetível para mar e névoa (o canal G é o que importa) */
function detailTex(S = 128) {
  const d = new Uint8Array(S * S * 4), n = (x, y, p) => { const xi = Math.floor(x), yi = Math.floor(y), f = x - xi, g = y - yi, h = (a, b) => { a = ((a % p) + p) % p; b = ((b % p) + p) % p; let q = Math.imul(a + 17, 374761393) + Math.imul(b + 31, 668265263) + p * 77; q = Math.imul(q ^ (q >>> 13), 1274126177); return ((q ^ (q >>> 16)) >>> 0) / 4294967296; }; const u = f * f * (3 - 2 * f), v = g * g * (3 - 2 * g); return lerp(lerp(h(xi, yi), h(xi + 1, yi), u), lerp(h(xi, yi + 1), h(xi + 1, yi + 1), u), v); };
  const G = 9, pts = []; const o = { rs: 5 }, R = rngOf(o); for (let j = 0; j < G; j++) for (let i = 0; i < G; i++) pts.push([(i + 0.15 + R() * 0.7) / G, (j + 0.15 + R() * 0.7) / G, R()]);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const u = x / S, v = y / S, k = (y * S + x) * 4;
    const w = n(u * 6, v * 6, 6) * 0.06; const g = n(u * 64 + w * 40, v * 20, 0x7fffffff) * 0 + n(u * 64, v * 16 + Math.sin(u * TAU * 3) * 0.6, 16) * 0.5 + n(u * 32, v * 32, 32) * 0.5;
    const e = n(u * 8, v * 8, 8) * 0.45 + n(u * 24, v * 24, 24) * 0.35 + n(u * 64, v * 64, 64) * 0.2;
    let a = 9, b = 9, id = 0; const ci = Math.floor(u * G), cj = Math.floor(v * G);
    for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) { const p = pts[((cj + j + G) % G) * G + ((ci + i + G) % G)]; let dx = Math.abs(p[0] - u), dy = Math.abs(p[1] - v); if (dx > 0.5) dx = 1 - dx; if (dy > 0.5) dy = 1 - dy; const q = Math.hypot(dx, dy) * G; if (q < a) { b = a; a = q; id = p[2]; } else if (q < b) b = q; }
    const s = smooth(0.03, 0.2, b - a) * (0.62 + id * 0.3) + n(u * 48, v * 48, 48) * 0.12;
    const ar = 0.5 + 0.17 * Math.sin((v * 14 + n(u * 5, v * 5, 5) * 1.6) * TAU) + n(u * 64, v * 64, 64) * 0.2;
    d[k] = g * 255; d[k + 1] = e * 255; d[k + 2] = clamp(s, 0, 1) * 255; d[k + 3] = clamp(ar, 0, 1) * 255;
  }
  const t = new THREE.DataTexture(d, S, S, THREE.RGBAFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t;
}

/* musgo (até 0.45) ou areia (0.5 a 0.95) sobre pedras e telhas de cada região */
const MUSGO = [0.6, 0.2, 0.3, 0.32, 0.12, 0.42, 0.4, 0.55, 0.42, 0.24, 0.1, 0.28, 0.36, 0.12, 0.85, 0];
export function buildStage(scene, Q, renderer) {
  const W = world(), stage = { lights: [], flames: [], smokes: [], parts: [] }, X = makeTextures(renderer, Q.tex || 512); EnvKit.folhas = Q.leaf ?? 1; U.tA.value = X.matA; U.tB.value = X.matB; U.tLeaf.value = X.folha;
  /* ---------- relevo ---------- */
  const n1 = N + 1, hh = new Float32Array(n1 * n1), H2 = N / 2;
  for (let j = 0; j <= N; j++) for (let i = 0; i <= N; i++) hh[j * n1 + i] = height(i - H2, j - H2);
  const hAt = (i, j) => hh[clamp(j, 0, N) * n1 + clamp(i, 0, N)];
  const ground = (x, z) => { const fx = clamp(x + H2, 0, N - 0.001), fz = clamp(z + H2, 0, N - 0.001), i = Math.floor(fx), j = Math.floor(fz), u = fx - i, v = fz - j; return lerp(lerp(hAt(i, j), hAt(i + 1, j), u), lerp(hAt(i, j + 1), hAt(i + 1, j + 1), u), v); };
  stage.ground = ground;
  const pal = PAL.map((p) => [new THREE.Color(p[0]), new THREE.Color(p[1]), p[2]]), road = new THREE.Color(0xa88c64), wet = new THREE.Color(0x6a5e4c), rockC = new THREE.Color(0x847c78);
  const det = detailTex(), OFF = [[0, 0], [3.2, 1], [-3, 1.6], [1, -3.2], [-1.4, -2.8], [0.6, 3.4]];
  /* sombra de contato: escurece o chão junto de tudo que tem corpo */
  const SS = N * 2, sd = new Uint8Array(SS * SS).fill(255); for (const c of W.cols) { const R = (c.r || c.R) + 1.5, i0 = Math.max(0, Math.floor((c.x - R + H2) * 2)), i1 = Math.min(SS - 1, Math.ceil((c.x + R + H2) * 2)), j0 = Math.max(0, Math.floor((c.z - R + H2) * 2)), j1 = Math.min(SS - 1, Math.ceil((c.z + R + H2) * 2)); for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const dx = (i + 0.5) / 2 - H2 - c.x, dz = (j + 0.5) / 2 - H2 - c.z; let g; if (c.r) g = Math.hypot(dx, dz) - c.r; else { const lx = Math.abs(dx * c.cs - dz * c.sn) - c.w, lz = Math.abs(dx * c.sn + dz * c.cs) - c.d; g = Math.hypot(Math.max(lx, 0), Math.max(lz, 0)) + Math.min(Math.max(lx, lz), 0); } const v = 255 * smooth(-0.5, 1.35, g), k = j * SS + i; if (v < sd[k]) sd[k] = v; } }
  const tShade = new THREE.DataTexture(sd, SS, SS, THREE.RedFormat); tShade.minFilter = tShade.magFilter = THREE.LinearFilter; tShade.unpackAlignment = 1; tShade.needsUpdate = true;
  const terrMat = patch(new THREE.MeshLambertMaterial({ vertexColors: true }), {
    key: 'terr', extraU: { tGnd: { value: X.chao }, tS: { value: tShade } }, vHead: 'attribute vec4 splat; varying vec4 vS;', vMain: 'vS = splat;',
    fHead: 'uniform sampler2D tGnd,tS; varying vec4 vS;',
    /* cada camada disputa o lugar pela própria altura: pedra aparece entre a grama, areia entra nas juntas */
    fMain: `{ vec2 q = vW.xz*0.19; vec4 a = texture2D(tGnd,q), b = texture2D(tGnd,q.yx*0.23+0.37); vec4 h = vS*1.35+(a-0.5)*0.75*step(0.015,vS); float mx = max(max(h.x,h.y),max(h.z,h.w)); vec4 w = max(h-mx+0.2,0.0); w /= w.x+w.y+w.z+w.w; float d = dot(w,a), m = dot(w,b);
      diffuseColor.rgb *= (0.4+d*1.16)*(0.8+m*0.42); diffuseColor.rgb *= mix(vec3(0.9,0.96,1.12),vec3(1.09,1.03,0.88),smoothstep(0.2,0.8,d)); diffuseColor.rgb *= mix(vec3(1.0),vec3(0.9,1.08,0.86),w.x*0.6);
      ${Q.bump > 1 ? 'float e = 0.004; float dx = dot(w,texture2D(tGnd,q+vec2(e,0.0)))-d, dz = dot(w,texture2D(tGnd,q+vec2(0.0,e)))-d; normal = normalize(normal - (viewMatrix*vec4(dx,0.0,dz,0.0)).xyz*0.7);' : ''}
      diffuseColor.rgb *= 0.42+0.58*texture2D(tS,vW.xz/208.0+0.5).r; ${Q.bump ? 'float cl = texture2D(tGnd,vW.xz*0.0042+uTime*0.0011).g; diffuseColor.rgb *= 1.0-0.22*smoothstep(0.46,0.6,cl);' : ''} }`,
    fEnd: '{ float g = texture2D(tMist, vW.xz/208.0+0.5).g; outgoingLight = mix(outgoingLight, outgoingLight*vec3(1.25,0.7,0.95)+vec3(0.05,0.0,0.03), g*(0.45+0.25*sin(uTime*2.4+vW.x*0.12+vW.z*0.1))); }',
  });
  const CH = 4, cs = N / CH;
  for (let cj = 0; cj < CH; cj++) for (let ci = 0; ci < CH; ci++) {
    const m = cs + 1, pos = new Float32Array(m * m * 3), nor = new Float32Array(m * m * 3), col = new Float32Array(m * m * 3), spl = new Float32Array(m * m * 4), idx = [], c = new THREE.Color(), t = new THREE.Color();
    for (let j = 0; j < m; j++) for (let i = 0; i < m; i++) {
      const gi = ci * cs + i, gj = cj * cs + j, x = gi - H2, z = gj - H2, k = j * m + i, h = hAt(gi, gj);
      pos.set([x, h, z], k * 3); const nx = hAt(gi - 1, gj) - hAt(gi + 1, gj), nz = hAt(gi, gj - 1) - hAt(gi, gj + 1), l = Math.hypot(nx, 2, nz); nor.set([nx / l, 2 / l, nz / l], k * 3);
      c.setRGB(0, 0, 0); const s = [0, 0, 0, 0], alt = smooth(0.4, 0.66, fbm(x * 0.09 + 5, z * 0.09));
      for (const [ox, oz] of OFF) { const p = pal[regionAt(x + ox, z + oz)]; t.copy(p[0]).lerp(p[1], alt); c.r += t.r / 6; c.g += t.g / 6; c.b += t.b / 6; for (let q = 0; q < 4; q++) s[q] += p[2][q] / 6; }
      const rd = smooth(2.3, 0.9, W.roadAt(x, z) + (noise(x * 0.5, z * 0.5) - 0.5) * 1.4); if (rd > 0) { c.lerp(t.copy(road).lerp(c, 0.35), rd * 0.85); for (let q = 0; q < 4; q++) s[q] = lerp(s[q], q === 1 ? 1 : 0, rd * 0.85); }
      const sl = smooth(0.35, 0.9, Math.hypot(nx, nz) * 0.5); if (sl > 0) { c.lerp(rockC, sl * 0.8); for (let q = 0; q < 4; q++) s[q] = lerp(s[q], q === 2 ? 1 : 0, sl); }
      const w = smooth(0.35, -0.15, h); c.lerp(wet, w * 0.75); s[3] = lerp(s[3], 1, w * 0.5); s[0] *= 1 - w; if (h < -1.5) c.multiplyScalar(0.55); if (Math.hypot(x - PIT.x, z - PIT.z) < PIT.r + 2 && h < 0) { c.setHex(0x2a1c38); if (h < -4) c.setHex(0x7a2ab0); }
      c.multiplyScalar(0.9 + (noise(x * 0.8, z * 0.8) - 0.5) * 0.16);
      col.set([c.r, c.g, c.b], k * 3); const S = s[0] + s[1] + s[2] + s[3] || 1; spl.set(s.map((q) => q / S), k * 4);
      if (i < cs && j < cs) idx.push(k, k + m, k + 1, k + 1, k + m, k + m + 1);
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.setAttribute('splat', new THREE.BufferAttribute(spl, 4)); g.setIndex(idx); g.computeBoundingSphere();
    const mesh = new THREE.Mesh(g, terrMat); mesh.receiveShadow = true; mesh.renderOrder = 0.5; scene.add(mesh); // depois das construções: o que está coberto não é pintado
  }
  /* ---------- objetos: blocos de 26 m, para a câmera descartar o que está fora do quadro ---------- */
  const R = rngOf({ rs: 4242 }), CB = 8, bs = N / CB, blk = new Map(), slot = (x, z) => { const k = clamp(Math.floor((x + H2) / bs), 0, CB - 1) + clamp(Math.floor((z + H2) / bs), 0, CB - 1) * CB; if (!blk.has(k)) blk.set(k, new EnvKit({ mat: matOf })); return blk.get(k); };
  for (const p of W.props) { let h = ground(p.x, p.z); if (p.k === 'navio') h = Math.max(0.1, h) - 0.2; if (['pier', 'arco', 'barco'].includes(p.k)) h = Math.max(h, -0.12); if (p.k === 'arco') h = -0.3; const k = slot(p.x, p.z); k.opt = { mat: matOf, musgo: MUSGO[p.reg] }; if (p.k === 'barco' && ground(p.x, p.z) < 0) k.part(p.x, h, p.z, (q) => { q.opt = k.opt; q.at(0, 0, 0, p.rot, p.s, () => PROP.barco(q, R)); }, { e: 'z', amp: 0.05, v: 1.3, bob: 0.06 }); else k.at(p.x, h, p.z, p.rot, p.s, () => PROP[p.k](k, R)); }
  /* enfeites sem corpo: samambaias, juncos, vitórias-régias */
  { const free = (x, z) => { const c = W.nav.cell(x, z); return c >= 0 && !W.nav.blocked[c] && W.roadAt(x, z) > 2.2; }, spread = (n, f) => { for (let i = 0, t = 0; i < n && t < n * 40; t++) { const x = (R() - 0.5) * (N - 12), z = (R() - 0.5) * (N - 12); if (f(x, z, ground(x, z), regionAt(x, z))) i++; } };
    spread(190, (x, z, h, g) => { if (![5, 6, 8, 11, 12, 3].includes(g) || h < 0.1 || !free(x, z) || coast(x, z) > 0.95) return 0; const k = slot(x, z), s = 0.55 + R() * 0.5, n = 7; k.at(x, h, z, R() * 6, s, () => { for (let i = 0; i < n; i++) k.frond(0, 0.04, 0, (i / n) * TAU + R() * 0.3, 0.95 + R() * 0.3, 0.5, -0.75 - R() * 0.4, 0x3a6a3a, g === 8 ? 0x9ac05a : 0x86bc6a, 0.05); }); return 1; });
    spread(130, (x, z, h) => { if (h < -0.34 || h > 0.04 || Math.max(Math.abs(x), Math.abs(z)) > 88 || coast(x, z) > 0.86) return 0; const k = slot(x, z); for (let i = 0; i < 6; i++) { const X = x + (R() - 0.5) * 0.7, Z = z + (R() - 0.5) * 0.7, y = 0.9 + R() * 0.7; k.add(FM.cyl(0.012, 0.022, y, 4), 0x6a8a4a, { p: [X, h + y / 2, Z], r: [(R() - 0.5) * 0.16, 0, (R() - 0.5) * 0.16], sway: 0.06, ao: 0.4, top: 0xa8b870 }); if (i % 2) k.add(FM.cyl(0.036, 0.036, 0.2, 6), 0x6a4228, { p: [X, h + y, Z], sway: 0.06, swayAll: true, ao: 0 }); } for (let i = 0; i < 4; i++) k.frond(x, h, z, R() * 6, 1.1, 0.16, -2.2, 0x5a7a40, 0x9ab868, 0.06); return 1; });
    spread(90, (x, z, h) => { if (h > -0.3 || Math.max(Math.abs(x), Math.abs(z)) > 84 || coast(x, z) > 0.8 || Math.hypot(x - PIT.x, z - PIT.z) < PIT.r + 4) return 0; const k = slot(x, z); for (let i = 0; i < 3; i++) { const X = x + (R() - 0.5) * 1.3, Z = z + (R() - 0.5) * 1.3, s = 0.2 + R() * 0.24, a = R() * 6; k.add(FM.sheet((u, v) => { const t = a + 0.25 + u * 5.8; return [Math.sin(t) * v * s, 0.012 + 0.03 * v * v, Math.cos(t) * v * s]; }, 12, 2), 0x4e8a4a, { p: [X, -0.02, Z], top: 0x8ac06a, ao: 0 }); if (i === 0 && R() < 0.5) for (let q = 0; q < 8; q++) k.add(FM.gem(0.035, 0.17, 4), q % 2 ? 0xf8d8e8 : 0xf0a8c8, { p: [X, 0.03, Z], r: [Math.cos(q * 0.785) * 0.75, 0, -Math.sin(q * 0.785) * 0.75], ao: 0 }); } return 1; }); }
  for (const k of blk.values()) {
    if (k.idx.length) { const m = new THREE.Mesh(k.build(), envMat); m.castShadow = m.receiveShadow = true; m.matrixAutoUpdate = false; scene.add(m); }
    const L = k.buildLeaves(); if (L) { const m = new THREE.Mesh(L, leafMat); m.receiveShadow = true; m.castShadow = Q.leafShadow === true; m.renderOrder = 0.2; m.customDepthMaterial = leafDepth; m.matrixAutoUpdate = false; scene.add(m); }
    for (const p of k.parts) { const m = new THREE.Mesh(p.kit.build(), envMat); m.castShadow = m.receiveShadow = true; m.matrixAutoUpdate = false; scene.add(m); p.m.decompose(m.position, m.quaternion, m.scale); m.updateMatrix(); stage.parts.push({ m, M: p.m, a: p.anim, x: p.m.elements[12], z: p.m.elements[14] }); }
    stage.lights.push(...k.lights); for (const f of k.flames) (f.s < 0 ? stage.smokes : stage.flames).push(f);
  }
  stage.lights.push({ x: PIT.x, y: 0.5, z: PIT.z, color: 0xa040ff, power: 2.2, dist: 18 });

  /* ---------- grama ---------- */
  const blade = (hgt, wd, n, spread) => { const p = [], nn = [], f = [], c = []; for (let i = 0; i < n; i++) { const a = i * 2.4, x = Math.sin(a) * spread * (i / n), z = Math.cos(a) * spread * (i / n), b = a + 1, lx = Math.sin(b) * 0.16 * hgt * 2, lz = Math.cos(b) * 0.16 * hgt * 2, wx = Math.cos(b) * wd, wz = -Math.sin(b) * wd, h = hgt * (0.7 + ((i * 7) % 5) * 0.12); const V = [[x - wx, 0, z - wz], [x + wx, 0, z + wz], [x + lx * 0.4 - wx * 0.6, h * 0.6, z + lz * 0.4 - wz * 0.6], [x + lx * 0.4 + wx * 0.6, h * 0.6, z + lz * 0.4 + wz * 0.6], [x + lx, h, z + lz]]; for (const q of [0, 1, 2, 1, 3, 2, 2, 3, 4]) { p.push(...V[q]); nn.push(0, 1, 0); f.push(0, V[q][1] * 0.22); const l = 0.5 + 0.62 * (V[q][1] / h); c.push(l, l, l); } } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nn, 3)); g.setAttribute('fxa', new THREE.Float32BufferAttribute(f, 2)); g.setAttribute('color', new THREE.Float32BufferAttribute(c, 3)); return g; };
  const grassMat = patch(new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }), { wind: true, key: 'grass', fMain: 'normal = normalize((viewMatrix*vec4(0.0,1.0,0.0,0.0)).xyz);', vHead: 'uniform vec3 uHero;', vMain: '{ vec4 w1 = modelMatrix*instanceMatrix*vec4(0.0,0.0,0.0,1.0); vec2 d = w1.xz-uHero.xz; float l = length(d); float b = smoothstep(1.5,0.2,l)*position.y; transformed.xz += normalize(d+0.001)*b*0.9; transformed.y -= b*0.5; }' });
  const M = new THREE.Matrix4(), q = new THREE.Quaternion(), UP = new THREE.Vector3(0, 1, 0), col = new THREE.Color();
  const tall = blade(1.75, 0.075, 9, 0.5);
  /* mato alto: esconde quem entra */
  for (const b of W.bushes) { const n = 26, im = new THREE.InstancedMesh(tall, grassMat, n), gc = new THREE.Color(PAL[b.reg][4]).multiplyScalar(0.92); for (let i = 0; i < n; i++) { const a = i * 2.4, d = Math.sqrt(i / n) * b.r, x = b.x + Math.sin(a) * d, z = b.z + Math.cos(a) * d, s = 0.8 + R() * 0.4; M.compose(new THREE.Vector3(x, ground(x, z) - 0.05, z), q.setFromAxisAngle(UP, R() * TAU), new THREE.Vector3(s, s, s)); im.setMatrixAt(i, M); col.copy(gc).multiplyScalar(0.8 + R() * 0.4); im.setColorAt(i, col); } im.castShadow = Q.shadow > 1024; im.receiveShadow = true; im.renderOrder = 0.6; im.computeBoundingSphere(); scene.add(im); }
  const hf = new Uint16Array(n1 * n1); for (let i = 0; i < hh.length; i++) hf[i] = THREE.DataUtils.toHalfFloat(hh[i]); const tHf = new THREE.DataTexture(hf, n1, n1, THREE.RedFormat, THREE.HalfFloatType); tHf.minFilter = tHf.magFilter = THREE.LinearFilter; tHf.unpackAlignment = 2; tHf.needsUpdate = true;
  stage.cover = buildCover(scene, Q, { W, pal: PAL, OFF, ground, tH: tHf, tShade, U });

  /* ---------- mar ---------- */
  const hd = new Uint8Array(n1 * n1); for (let i = 0; i < hh.length; i++) hd[i] = clamp((hh[i] + 4) * 32, 0, 255);
  const tH = new THREE.DataTexture(hd, n1, n1, THREE.RedFormat); tH.minFilter = tH.magFilter = THREE.LinearFilter; tH.unpackAlignment = 1; tH.needsUpdate = true;
  const seaU = { ...U, tH: { value: tH }, tDet: { value: det }, tGnd: { value: X.chao }, uDeep: { value: new THREE.Color(0x14505e) }, uShal: { value: new THREE.Color(0x4fb0a4) }, uSky: { value: new THREE.Color(0xffb890) }, uPit: { value: new THREE.Vector3(PIT.x, PIT.z, PIT.r + 1) }, uFogC: { value: new THREE.Color() } };
  const sea = new THREE.Mesh(new THREE.PlaneGeometry(900, 900).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({ uniforms: seaU, transparent: true, vertexShader: 'varying vec3 vW; void main(){ vec4 w = modelMatrix*vec4(position,1.0); vW = w.xyz; gl_Position = projectionMatrix*viewMatrix*w; }',
    fragmentShader: `varying vec3 vW; uniform float uTime; uniform sampler2D tH,tDet,tMist,tGnd; uniform vec3 uDeep,uShal,uSky,uPit,uMistCol,uFogC;
    void main(){ if (distance(vW.xz,uPit.xy) < uPit.z) discard; vec2 uv = vW.xz/208.0+0.5; float inside = step(0.0,uv.x)*step(uv.x,1.0)*step(0.0,uv.y)*step(uv.y,1.0); float h = mix(-4.0, texture2D(tH,uv).r*8.0-4.0, inside); float dep = -h;
    vec2 q = vW.xz*0.055; float n = texture2D(tDet,q+uTime*0.012).g + texture2D(tDet,q*1.7-uTime*0.016).g; float n2 = texture2D(tDet,q*3.1+vec2(uTime*0.03,-uTime*0.02)).g; vec2 wq = vW.xz*0.07+vec2(n,n2)*0.16;
    /* fios de luz: juntas das mesmas lajes do chão, onduladas em duas direções */
    float c1 = texture2D(tGnd,wq+uTime*0.008).b, c2 = texture2D(tGnd,wq.yx*1.31-uTime*0.011).b; float ca = smoothstep(0.42,0.12,c1)*0.6+smoothstep(0.42,0.12,c2)*0.5+smoothstep(0.3,0.0,c1+c2-0.35)*0.5;
    vec3 c = mix(uShal,uDeep,smoothstep(0.1,2.6,dep+n*0.5-0.5)); c *= 0.86+0.24*n; c += uSky*ca*mix(0.2,0.06,smoothstep(0.4,2.4,dep)); vec3 V = normalize(cameraPosition-vW); float fr = pow(1.0-max(V.y,0.0),3.0); c = mix(c,uSky,clamp(fr*0.62+0.03,0.0,0.85)); c += uSky*smoothstep(0.93,1.0,n2*0.55+n*0.32+0.12)*0.5;
    float sw = sin(dep*6.5-uTime*1.3+n*3.4); float foam = smoothstep(0.14,0.03,dep+(n2-0.5)*0.14)+smoothstep(0.86,0.97,sw)*smoothstep(1.0,0.2,dep)*smoothstep(0.4,0.62,n2+c1*0.35)*0.5; c = mix(c,vec3(0.94,0.97,0.94),clamp(foam,0.0,1.0)*0.8*inside);
    float a = mix(0.62,0.96,smoothstep(0.0,1.4,dep)); float mv = texture2D(tMist,uv).r*inside; c = mix(c,uMistCol,mv*0.7); float dist = distance(vW,cameraPosition); c = mix(c,uFogC,smoothstep(90.0,330.0,dist)); gl_FragColor = vec4(c,a);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
    }` })); sea.position.y = -0.04; sea.renderOrder = 1; scene.add(sea);

  /* o plano do mar só entra em cena quando há água por perto */
  const wet8 = new Uint8Array(26 * 26); for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) if (hh[j * n1 + i] < 0.05) wet8[(j >> 3) * 26 + (i >> 3)] = 1; const seaNear = (x, z) => { const a = Math.floor((x + H2) / 8), b = Math.floor((z + H2) / 8); for (let j = b - 4; j <= b + 2; j++) for (let i = a - 3; i <= a + 3; i++) if (i < 0 || j < 0 || i > 25 || j > 25 || wet8[j * 26 + i]) return true; return false; };

  /* ---------- névoa ---------- */
  const MS = 72, md = new Uint8Array(MS * MS * 4), tM = new THREE.DataTexture(md, MS, MS, THREE.RGBAFormat); tM.minFilter = tM.magFilter = THREE.LinearFilter; tM.needsUpdate = true; U.tMist.value = tM;
  const mw = []; for (let j = 0; j < MS; j++) for (let i = 0; i < MS; i++) { const x = ((i + 0.5) / MS - 0.5) * N, z = ((j + 0.5) / MS - 0.5) * N; mw.push([regionAt(x, z), regionAt(x + 2, z + 1), regionAt(x - 1.5, z + 2), regionAt(x + 1, z - 2.2), regionAt(x - 2, z - 1)]); }
  const lvl = new Float32Array(16), doom = new Float32Array(16); let ringR = 999, dirty = true;
  stage.setMist = (areas, ring, dt) => {
    for (let i = 0; i < 16; i++) { const a = areas[i] === 2 ? 1 : 0, b = areas[i] === 1 ? 1 : 0; if (Math.abs(lvl[i] - a) > 0.004 || Math.abs(doom[i] - b) > 0.004) { const k = dt < 0 ? 1 : Math.min(1, dt * 0.8); lvl[i] += clamp(a - lvl[i], -k * 0.5, k * 0.5) + (dt < 0 ? (a - lvl[i]) * 0.5 : 0); doom[i] += (b - doom[i]) * (dt < 0 ? 1 : Math.min(1, dt * 2)); dirty = true; } }
    if (ring) { ringR = ring.r; dirty = true; } else if (ringR !== 999) { ringR = 999; dirty = true; }
    if (!dirty) return; dirty = false;
    for (let j = 0, k = 0; j < MS; j++) for (let i = 0; i < MS; i++, k++) { let v = 0, d = 0; for (const r of mw[k]) { v += lvl[r]; d += doom[r]; } v /= 5; d /= 5; if (ring) { const x = ((i + 0.5) / MS - 0.5) * N, z = ((j + 0.5) / MS - 0.5) * N; v = Math.max(v, smooth(ring.r - 0.5, ring.r + 3.5, Math.hypot(x - ring.x, z - ring.z))); } md[k * 4] = v * 255; md[k * 4 + 1] = d * 255; }
    tM.needsUpdate = true;
  };
  const mistU = { ...U, tDet: { value: det }, uLit: { value: new THREE.Color(0xffffff) } };
  for (let i = 0; i < Q.mist; i++) { const y = 0.75 + i * (3.8 / Q.mist), m = new THREE.Mesh(new THREE.PlaneGeometry(250, 250).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({ uniforms: { ...mistU, uL: { value: i / Q.mist } }, transparent: true, depthWrite: false, vertexShader: 'varying vec3 vW; void main(){ vec4 w = modelMatrix*vec4(position,1.0); vW = w.xyz; gl_Position = projectionMatrix*viewMatrix*w; }', fragmentShader: `varying vec3 vW; uniform float uTime,uL; uniform sampler2D tMist,tDet; uniform vec3 uMistCol,uLit; void main(){ vec2 uv = vW.xz/208.0+0.5; float mv = texture2D(tMist,clamp(uv,0.0,1.0)).r; float o = smoothstep(0.985,1.03,max(abs(uv.x-0.5),abs(uv.y-0.5))*2.0); if (mv < 0.02) discard; vec2 q = vW.xz*0.018; float n = texture2D(tDet,q+vec2(uTime*0.006,uL*0.37)).g*0.6 + texture2D(tDet,q*2.3-vec2(uTime*0.009,uL)).g*0.4; float a = smoothstep(0.28+uL*0.22,0.72,n)*smoothstep(0.0,0.7,mv)*(1.0-o); gl_FragColor = vec4(uMistCol*uLit*(0.85+0.5*uL)*(0.75+n*0.6), a*${(0.66 - Q.mist * 0.03).toFixed(2)});
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
    }` })); m.position.y = y; m.renderOrder = 6 + i; m.frustumCulled = false; scene.add(m); (stage.mistMeshes = stage.mistMeshes || []).push(m); }

  /* ---------- fogo e clarões ---------- */
  const quad = new THREE.PlaneGeometry(1, 1), inst = (n, list, vs, fs, opt = {}) => { const g = new THREE.InstancedBufferGeometry(); g.index = quad.index; g.attributes.position = quad.attributes.position; g.attributes.uv = quad.attributes.uv; const a = new Float32Array(n * 4), b = new Float32Array(n * 3); list.forEach((f, i) => { a.set([f.x, f.y, f.z, f.s ?? f.dist], i * 4); const c = new THREE.Color(f.color); b.set([c.r, c.g, c.b], i * 3); }); g.setAttribute('aP', new THREE.InstancedBufferAttribute(a, 4)); g.setAttribute('aC', new THREE.InstancedBufferAttribute(b, 3)); g.instanceCount = list.length; const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: U, vertexShader: vs, fragmentShader: fs, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, ...opt })); m.frustumCulled = false; scene.add(m); return m; };
  const FV = 'attribute vec4 aP; attribute vec3 aC; varying vec3 vC; varying vec2 vU; varying float vS; varying vec3 vP; void main(){ vC = aC; vU = uv; vS = fract(aP.x*1.37+aP.z*2.11); vP = aP.xyz;';
  inst(stage.flames.length, stage.flames, FV + ' vec4 v = viewMatrix*vec4(aP.xyz+vec3(0.0,aP.w*0.55,0.0),1.0); v.xy += position.xy*vec2(aP.w*0.95,aP.w*1.7); gl_Position = projectionMatrix*v; }',
    `varying vec3 vC,vP; varying vec2 vU; varying float vS; uniform float uTime; uniform sampler2D tMist; float n(vec2 p){ return sin(p.x*3.1+vS*9.0)*cos(p.y*2.7)*0.5+0.5; } void main(){ vec2 p = vU*2.0-1.0; float t = uTime*3.2+vS*20.0; p.x += (sin(vU.y*5.0-t*1.7)*0.16+sin(vU.y*9.0-t*2.6)*0.08)*vU.y; float w = 0.62*(1.0-vU.y)*sqrt(vU.y+0.12)*1.75; float d = abs(p.x)/max(w,0.02); float a = smoothstep(1.0,0.35,d)*smoothstep(0.0,0.1,vU.y); float core = smoothstep(0.75,0.0,d+vU.y*0.7); vec3 c = mix(vC, vec3(1.0,0.95,0.75), core); gl_FragColor = vec4(c*a*1.35,a);
    #include <colorspace_fragment>
    }`).renderOrder = 4;
  const glowU = 'varying vec3 vC; varying vec2 vU; varying float vS; uniform float uTime,uNight; void main(){ float d = length(vU-0.5)*2.0; float a = pow(max(0.0,1.0-d),2.2)*(0.88+0.12*sin(uTime*7.0+vS*30.0));';
  inst(stage.lights.length, stage.lights, FV + ' vec4 v = viewMatrix*vec4(aP.xyz,1.0); v.xy += position.xy*aP.w*0.42; gl_Position = projectionMatrix*v; }', glowU + ' gl_FragColor = vec4(vC*a*(0.16+0.22*uNight),a); }').renderOrder = 5;
  { // mancha de luz no chão, encostada no relevo
    const pos = [], uv = [], cl = [], idx = []; for (const l of stage.lights) { const b = pos.length / 3, c = new THREE.Color(l.color), n = 6, r = l.dist * 0.62; for (let j = 0; j <= n; j++) for (let i = 0; i <= n; i++) { const x = l.x + (i / n - 0.5) * 2 * r, z = l.z + (j / n - 0.5) * 2 * r; pos.push(x, Math.max(ground(x, z), 0) + 0.09, z); uv.push(i / n, j / n); cl.push(c.r * l.power, c.g * l.power, c.b * l.power); if (i < n && j < n) { const k = b + j * (n + 1) + i; idx.push(k, k + n + 1, k + 1, k + 1, k + n + 1, k + n + 2); } } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute('aC', new THREE.Float32BufferAttribute(cl, 3)); g.setIndex(idx);
    const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: U, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, vertexShader: 'attribute vec3 aC; varying vec3 vC; varying vec2 vU; varying float vS; void main(){ vC = aC; vU = uv; vS = fract(position.x*0.013); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }', fragmentShader: glowU + ' gl_FragColor = vec4(vC*a*(0.2+0.34*uNight),a); }' })); m.renderOrder = 2; m.frustumCulled = false; scene.add(m);
  }
  stage.points = []; for (let i = 0; i < Q.lights; i++) { const l = new THREE.PointLight(0xffffff, 0, 10, 1.6); scene.add(l); stage.points.push(l); }

  /* ---------- recipientes ---------- */
  const boxGeo = (k, op) => { const q = new EnvKit({ mat: matOf }); BOX[k](q, op); return q.build(); }, kinds = {}, CAP = 90;
  for (const k in BOX) for (const op of [0, 1]) { const im = new THREE.InstancedMesh(boxGeo(k, op), envMat, k === 'reliquia' ? 4 : CAP); im.castShadow = im.receiveShadow = true; im.frustumCulled = false; im.count = 0; scene.add(im); kinds[k + op] = im; }
  stage.syncBoxes = (S) => { for (const k in kinds) kinds[k].count = 0; for (const b of S.boxes) { if (b.k === 'espolio' && b.open && !b.items.length) continue; const im = kinds[b.k + (b.open && (!b.items.length || b.k !== 'espolio') ? 1 : 0)]; if (im.count >= im.instanceMatrix.count) continue; M.compose(new THREE.Vector3(b.x, ground(b.x, b.z) - 0.03, b.z), q.setFromAxisAngle(UP, b.rot), new THREE.Vector3(1, 1, 1)); im.setMatrixAt(im.count++, M); } for (const k in kinds) kinds[k].instanceMatrix.needsUpdate = true; };

  /* ---------- luz e céu ---------- */
  const sun = new THREE.DirectionalLight(0xffffff, 2), hemi = new THREE.HemisphereLight(0xffffff, 0x444444, 1), rim = new THREE.DirectionalLight(0x8899ff, 0.5);
  sun.castShadow = Q.shadow > 0; if (Q.shadow) { sun.shadow.mapSize.set(Q.shadow, Q.shadow); const c = sun.shadow.camera; c.left = c.bottom = -Q.shR; c.right = c.top = Q.shR; c.near = 1; c.far = 110; sun.shadow.bias = -0.0008; sun.shadow.normalBias = 0.045; sun.shadow.radius = 2.5; }
  scene.add(sun, sun.target, hemi, rim); stage.sun = sun; scene.fog = new THREE.Fog(0x445566, 60, 210); stage.shR = Q.shR;
  const skyU = { a: { value: new THREE.Color() }, b: { value: new THREE.Color() }, c: { value: new THREE.Color() }, uTime: U.uTime, uNight: U.uNight };
  const sky = new THREE.Mesh(new THREE.SphereGeometry(400, 24, 16), new THREE.ShaderMaterial({ uniforms: skyU, side: THREE.BackSide, depthWrite: false, fog: false, vertexShader: 'varying vec3 vD; void main(){ vD = position; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }', fragmentShader: `varying vec3 vD; uniform vec3 a,b,c; uniform float uTime,uNight; float h(vec3 p){ return fract(sin(dot(p,vec3(12.99,78.23,37.72)))*43758.5); } void main(){ vec3 d = normalize(vD); float y = d.y; vec3 k = mix(a,b,smoothstep(-0.02,0.22,y)); k = mix(k,c,smoothstep(0.18,0.75,y)); vec3 m = normalize(vec3(-0.36,0.23,-0.9)); float md = distance(d,m); k += vec3(1.0,0.93,0.82)*smoothstep(0.052,0.049,md)*(0.92-0.14*smoothstep(0.02,0.0,distance(d,m+vec3(0.03,0.02,0.0))-0.02)); k += vec3(0.75,0.7,0.85)*exp(-md*5.0)*0.35; vec3 g = floor(d*150.0); float s = step(0.9972,h(g)); k += s*smoothstep(0.1,0.4,y)*(0.4+0.6*sin(uTime*2.0+h(g+1.0)*40.0))*vec3(0.9,0.9,1.0)*(0.35+0.65*uNight); gl_FragColor = vec4(k,1.0);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
    }` })); sky.renderOrder = 0.9; sky.frustumCulled = false; scene.add(sky); stage.sky = sky;
  const L = (a, b) => [new THREE.Color(a), new THREE.Color(b)], K = { sun: L(0xffc490, 0x9dbcff), sky: L(0xa8acf0, 0x6f86d8), gnd: L(0x8a6a58, 0x4a4668), rim: L(0x7a7aff, 0x5aa0ff), fog: L(0xb08a92, 0x37436e), hi: L(0x5a5a96, 0x1a2350), top: L(0x2c3566, 0x0c1230), mist: L(0xb0a0b4, 0x8c90b8), deep: L(0x1a5a68, 0x122e52), shal: L(0x58b4a4, 0x3a7a94), seaS: L(0xffb890, 0x8aa8e8), rimc: L(0xffb48a, 0x9ab8ff) };
  const set = (c, k, t) => c.copy(K[k][0]).lerp(K[k][1], t);
  /* t: 0 crepúsculo, 1 noite */
  stage.setTime = (t) => { set(sun.color, 'sun', t); sun.intensity = lerp(2.7, 2.0, t); set(hemi.color, 'sky', t); set(hemi.groundColor, 'gnd', t); hemi.intensity = lerp(1.35, 1.3, t); set(rim.color, 'rim', t); rim.intensity = lerp(0.7, 0.8, t); set(scene.fog.color, 'fog', t); set(skyU.a.value, 'fog', t); set(skyU.b.value, 'hi', t); set(skyU.c.value, 'top', t); set(U.uMistCol.value, 'mist', t); set(seaU.uDeep.value, 'deep', t); set(seaU.uShal.value, 'shal', t); set(seaU.uSky.value, 'seaS', t); seaU.uFogC.value.copy(scene.fog.color); set(U.uRim.value, 'rimc', t); U.uNight.value = t; };
  stage.setTime(0);
  const tmp = new THREE.Vector3();
  const eul = new THREE.Euler(), mr = new THREE.Matrix4(), qq = new THREE.Quaternion(), one = new THREE.Vector3(1, 1, 1);
  /* peças móveis: pás do moinho, roda-gigante, carga do guindaste, barcos */
  const move = (fx, fz, t) => { for (const p of stage.parts) { if (Math.hypot(p.x - fx, p.z - fz) > 46) continue; const a = p.a; if (a.orb) { const w = a.a - t * a.v; tmp.set(Math.sin(w) * a.orb, Math.cos(w) * a.orb, 0); eul.set(0, 0, Math.sin(t * 1.4 + a.a) * 0.08); } else { const v = a.amp ? Math.sin(t * a.v + p.x) * a.amp : t * a.v; eul.set(a.e === 'x' ? v : 0, a.e === 'y' ? v : 0, a.e === 'z' ? v : 0); tmp.set(0, a.bob ? Math.sin(t * a.v * 0.8 + p.z) * a.bob : 0, 0); } p.m.matrix.multiplyMatrices(p.M, mr.compose(tmp, qq.setFromEuler(eul), one)); p.m.matrixWorldNeedsUpdate = true; } };
  stage.update = (fx, fz, time, port, menu) => {
    U.uTime.value = time; move(fx, fz, time); { let mv = ringR < 900; for (let i = 0; i < 16 && !mv; i++) if (lvl[i] > 0.02) { const c = center(i); mv = Math.abs(c.x - fx) < 58 && Math.abs(c.z - fz) < 62; } for (const m of stage.mistMeshes || []) m.visible = mv; sea.visible = !!menu || seaNear(fx, fz); stage.sky.visible = !!menu; } stage.cover(fx, fz, port, menu); const sx = fx, sz = fz, st = (stage.shR * 2) / Math.max(1, Q.shadow || 1024) * 8;
    const px = Math.round(sx / st) * st, pz = Math.round(sz / st) * st; sun.target.position.set(px, 0, pz); sun.position.set(px - 24, 40, pz + 17); rim.position.set(20, 16, -26);
    if (stage.points.length) { const near = stage.lights.map((l) => [Math.hypot(l.x - fx, l.z - fz) - l.power * 2, l]).sort((a, b) => a[0] - b[0]); stage.points.forEach((p, i) => { const e = near[i]; if (!e || e[0] > 24) { p.intensity = 0; return; } const l = e[1]; p.position.set(l.x, l.y + 0.4, l.z); p.color.setHex(l.color); p.distance = l.dist * 1.25; p.intensity = l.power * (5 + 9 * U.uNight.value) * smooth(24, 15, e[0]) * (0.92 + 0.08 * Math.sin(time * 9 + l.x)); }); }
  };
  return stage;
}

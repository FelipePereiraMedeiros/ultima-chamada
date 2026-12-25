/* Efeitos: partículas calculadas na placa de vídeo, marcas no chão que seguem o relevo, arcos de golpe, raios e colunas de luz. */
import * as THREE from '../vendor/three.module.min.js';
import { clamp, TAU } from '../core/util.js';
import { U } from './materials.js';
import { Kit } from './kit.js';
import { PROP } from './props.js';

export const FXC = {
  raio: [0xaeeaff, 0x4aa8ff], areia: [0xf6d898, 0xd09a4a], sangue: [0xff5068, 0xb01030], garra: [0xffc070, 0xff5a2a], som: [0xa8f6e6, 0x3ac8b8], mare: [0x9aeaff, 0x2a90c8], prata: [0xf4f8ff, 0x8ab4ff], luz: [0xfff4b0, 0xffb830], sombra: [0xc09aff, 0x5a34a8], lustre: [0xffe8b0, 0xe0a83a], pedra: [0xe4e0d0, 0x9a958a],
  fogo: [0xb8ffc0, 0x28d880], eclipse: [0xffb050, 0x6a2a9a], veu: [0xfff4e0, 0xe0b890], morcego: [0xff4a60, 0x3a1a3a], aco: [0xffffff, 0xb8c8e0], runa: [0xd0b4ff, 0x8a5aff], benta: [0xc8f0ff, 0x5ab8ff], lodo: [0xc8f86a, 0x5a8a2a], brasa: [0xffc060, 0xff5a1a],
  espada: [0xffffff, 0xb8c8e0], machado: [0xffffff, 0xb8c8e0], martelo: [0xfff0d0, 0xc8a878], adaga: [0xffffff, 0xc0b0e0], lanca: [0xffffff, 0xa8d0e8], arco: [0xfff0c8, 0xe0b070], cajado: [0xd8c0ff, 0x8a5aff], aranha: [0xf0ffe0, 0x9ae06a], espectro: [0xc8f0ff, 0x5aa8d8], troll: [0xc8f86a, 0x5a8a2a], perigo: [0xff6a50, 0xe02020],
};
const col = new THREE.Color();

export function makeFx(scene, ground, Q) {
  /* ---------- partículas ---------- */
  const N = Q.parts, g = new THREE.BufferGeometry(), A = (n, k) => { const a = new THREE.BufferAttribute(new Float32Array(N * k), k); a.setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, a); return a; };
  const P = A('position', 3), V = A('aV', 3), C = A('aC', 4), D = A('aD', 4); let head = 0, dirty = false; D.array.fill(-99);
  const uS = { value: 600 }, pm = new THREE.ShaderMaterial({ uniforms: { uTime: U.uTime, uS }, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
    vertexShader: 'attribute vec3 aV; attribute vec4 aC,aD; varying vec4 vC; uniform float uTime,uS; void main(){ float t = uTime-aD.x, k = t/aD.y; if (k<0.0||k>1.0){ gl_Position = vec4(2.0,2.0,2.0,1.0); gl_PointSize = 0.0; return; } float dr = (1.0-exp(-t*3.0))/3.0; vec3 p = position + aV*mix(t,dr,0.7); p.y += aD.w*t*t*0.5; vec4 v = viewMatrix*vec4(p,1.0); gl_Position = projectionMatrix*v; gl_PointSize = min(90.0, aD.z*(1.0-k*0.7)*uS/-v.z); float a = smoothstep(1.0,0.5,k)*smoothstep(0.0,0.06,k); vC = vec4(aC.rgb*a,a*aC.a); }',
    fragmentShader: 'varying vec4 vC; void main(){ float d = length(gl_PointCoord-0.5)*2.0; float a = smoothstep(1.0,0.25,d); gl_FragColor = vC*a;\n#include <colorspace_fragment>\n}' });
  const pts = new THREE.Points(g, pm); pts.frustumCulled = false; pts.renderOrder = 12; scene.add(pts);
  /* burst(n, pos, {c, v, up, r, size, life, grav, solid, dir, spread}) */
  function burst(n, x, y, z, o = {}) {
    n = Math.ceil(n * Q.fx); const t = U.uTime.value;
    for (let i = 0; i < n; i++) {
      const k = head; head = (head + 1) % N; const a = o.dir != null ? o.dir + (Math.random() - 0.5) * (o.spread ?? 1) : Math.random() * TAU, sp = (o.v ?? 3) * (0.4 + Math.random() * 0.6), r = (o.r ?? 0.2) * Math.sqrt(Math.random()), b = Math.random() * TAU;
      P.setXYZ(k, x + Math.sin(b) * r, y + (Math.random() - 0.3) * (o.h ?? 0.3), z + Math.cos(b) * r); V.setXYZ(k, Math.sin(a) * sp, (o.up ?? 2) * (0.3 + Math.random()), Math.cos(a) * sp);
      col.set(Array.isArray(o.c) ? o.c[Math.random() < 0.5 ? 0 : 1] : o.c ?? 0xffffff); C.setXYZW(k, col.r, col.g, col.b, o.solid ?? 0.15); D.setXYZW(k, t + Math.random() * (o.delay ?? 0.03), (o.life ?? 0.6) * (0.6 + Math.random() * 0.6), (o.size ?? 0.22) * (0.6 + Math.random() * 0.7), o.grav ?? -6);
    }
    dirty = true;
  }

  /* ---------- marcas no chão (setores e discos que seguem o relevo) ---------- */
  const SA = 30, SR = 5, decals = [];
  const dIdx = []; for (let j = 0; j < SR; j++) for (let i = 0; i < SA; i++) { const a = j * (SA + 1) + i; dIdx.push(a, a + SA + 1, a + 1, a + 1, a + SA + 1, a + SA + 2); }
  const DV = 'attribute vec2 uvd; varying vec2 vU,vP; void main(){ vU = uvd; vP = position.xz; gl_Position = projectionMatrix*viewMatrix*vec4(position,1.0); }';
  const DF = `varying vec2 vU,vP; uniform vec3 c1,c2; uniform float p,a,mode,seed,full; uniform float uTime; float h(vec2 q){ return fract(sin(dot(q,vec2(12.9,78.2)))*43758.5); } float n(vec2 q){ vec2 i=floor(q),f=fract(q); f=f*f*(3.0-2.0*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
    void main(){ float r = vU.x, w = vU.y; float edge = smoothstep(0.90,0.96,r)*smoothstep(1.0,0.975,r); float side = full > 0.5 ? 0.0 : smoothstep(0.035,0.012,min(w,1.0-w)*max(r,0.15)); float o = 0.0; vec3 c = c1;
      if (mode < 0.5) { float fill = step(r,p); o = 0.14 + fill*0.2 + max(edge,side)*0.8 + smoothstep(0.05,0.0,abs(r-p))*0.5; c = mix(c2,c1,edge+side+fill*0.35); }          // aviso
      else if (mode < 1.5) { float k = smoothstep(0.22,0.0,abs(r-p)) ; o = k*(1.0-p)*1.3 + smoothstep(p,0.0,r)*(1.0-p)*0.35; c = mix(c2,c1,k); }                                    // onda
      else if (mode < 2.5) { float q = n(vP*1.3+vec2(seed,uTime*0.7))*0.6+n(vP*3.1-vec2(uTime*0.9,seed))*0.4; o = (0.07+0.36*smoothstep(0.45,0.78,q))*smoothstep(1.0,0.9,r)+edge*0.7; c = mix(c2,c1,q); }   // zona
      else { float s = smoothstep(p-0.55,p,r)*smoothstep(p+0.04,p,r); o = s*(1.0-p*0.6)*(0.4+0.3*n(vec2(w*22.0,seed)))*smoothstep(0.0,0.06,min(w,1.0-w)+full); c = mix(c2,c1,s); }                              // leque
      o *= a; if (o < 0.01) discard; gl_FragColor = vec4(c*o,o*0.45);
      #include <colorspace_fragment>
      }`;
  for (let i = 0; i < 30; i++) {
    const q = new THREE.BufferGeometry(), n = (SA + 1) * (SR + 1); q.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3).setUsage(THREE.DynamicDrawUsage)); q.setAttribute('uvd', new THREE.BufferAttribute(new Float32Array(n * 2), 2)); q.setIndex(dIdx);
    const m = new THREE.Mesh(q, new THREE.ShaderMaterial({ uniforms: { c1: { value: new THREE.Color() }, c2: { value: new THREE.Color() }, p: { value: 0 }, a: { value: 1 }, mode: { value: 0 }, seed: { value: 0 }, full: { value: 1 }, uTime: U.uTime }, vertexShader: DV, fragmentShader: DF, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -8 }));
    m.frustumCulled = false; m.visible = false; m.renderOrder = 3; scene.add(m); decals.push({ m, u: m.material.uniforms, end: 0, t0: 0 });
  }
  /* mode: aviso 0, onda 1, zona 2, leque 3 */
  function decal(o) {
    let d = decals.find((q) => !q.m.visible) || decals.reduce((a, b) => (a.t0 < b.t0 && !a.hold ? a : b)); const pa = d.m.geometry.attributes.position, uv = d.m.geometry.attributes.uvd, arc = o.arc ?? TAU, full = arc >= 6.2;
    d.shape = (x, z, ang) => { let k = 0; for (let j = 0; j <= SR; j++) for (let i = 0; i <= SA; i++, k++) { const r = (j / SR) * o.r, a = ang - arc / 2 + (i / SA) * arc, X = x + Math.sin(a) * r, Z = z + Math.cos(a) * r; pa.setXYZ(k, X, Math.max(ground(X, Z), -0.02) + 0.07 + (o.lift || 0), Z); uv.setXY(k, j / SR, i / SA); } pa.needsUpdate = uv.needsUpdate = true; };
    d.shape(o.x, o.z, o.ang || 0); const c = FXC[o.fx] || o.c || FXC.aco; d.u.c1.value.set(c[0]); d.u.c2.value.set(c[1]); d.u.mode.value = o.mode || 0; d.u.seed.value = Math.random() * 50; d.u.full.value = full ? 1 : 0; d.u.p.value = 0; d.u.a.value = o.a ?? 1;
    d.t0 = U.uTime.value; d.end = d.t0 + o.dur; d.dur = o.dur; d.mode = o.mode || 0; d.a = o.a ?? 1; d.follow = o.follow || null; d.hold = o.hold || null; d.m.visible = true; return d;
  }

  /* ---------- arcos de golpe no ar ---------- */
  const arcs = []; { const pos = [], uv = [], idx = [], n = 22; for (let i = 0; i <= n; i++) { const a = i / n; pos.push(0, 0, 0, 0, 0, 0); uv.push(0, a, 1, a); if (i < n) { const k = i * 2; idx.push(k, k + 1, k + 2, k + 2, k + 1, k + 3); } }
    for (let q = 0; q < 14; q++) { const gg = new THREE.BufferGeometry(); gg.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); gg.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); gg.setIndex(idx); const m = new THREE.Mesh(gg, new THREE.ShaderMaterial({ uniforms: { c1: { value: new THREE.Color() }, c2: { value: new THREE.Color() }, p: { value: 0 }, dir: { value: 1 } }, vertexShader: 'varying vec2 vU; void main(){ vU = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }', fragmentShader: 'varying vec2 vU; uniform vec3 c1,c2; uniform float p,dir; void main(){ float w = dir > 0.0 ? vU.y : 1.0-vU.y; float hd = p*1.7; float t = smoothstep(hd-0.85,hd,w)*step(w,hd); float r = smoothstep(0.0,0.75,vU.x)*smoothstep(1.0,0.9,vU.x); float a = t*r*smoothstep(1.0,0.45,p); gl_FragColor = vec4(mix(c2,c1,t*vU.x)*a*1.1,a*0.35);\n#include <colorspace_fragment>\n}', transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor })); m.visible = false; m.frustumCulled = false; m.renderOrder = 11; scene.add(m); arcs.push({ m, t0: 0, dur: 0.2 }); } }
  function slash(x, y, z, ang, r, arc, o = {}) {
    const d = arcs.find((q) => !q.m.visible) || arcs[0], pa = d.m.geometry.attributes.position, n = 22, ri = r * (o.inner ?? 0.42), tilt = o.tilt || 0;
    for (let i = 0; i <= n; i++) { const a = -arc / 2 + (i / n) * arc, s = Math.sin(a), c = Math.cos(a); if (o.vert) { pa.setXYZ(i * 2, 0, -s * ri, c * ri); pa.setXYZ(i * 2 + 1, 0, -s * r, c * r); } else { pa.setXYZ(i * 2, s * ri, s * ri * tilt, c * ri); pa.setXYZ(i * 2 + 1, s * r, s * r * tilt, c * r); } } pa.needsUpdate = true;
    const c = FXC[o.fx] || (o.glow ? [0xffffff, o.glow] : FXC.aco); d.m.material.uniforms.c1.value.set(c[0]); d.m.material.uniforms.c2.value.set(c[1]); d.m.material.uniforms.dir.value = o.rev ? -1 : 1; d.m.position.set(x, y, z); d.m.rotation.y = ang; d.t0 = U.uTime.value + (o.delay || 0); d.dur = o.dur || 0.22; d.m.visible = true; d.m.material.uniforms.p.value = 0;
  }

  /* ---------- raios ---------- */
  const bolts = []; for (let i = 0; i < 8; i++) { const gg = new THREE.BufferGeometry(); gg.setAttribute('position', new THREE.BufferAttribute(new Float32Array(9 * 2 * 3), 3)); const ix = []; for (let k = 0; k < 8; k++) ix.push(k * 2, k * 2 + 1, k * 2 + 2, k * 2 + 2, k * 2 + 1, k * 2 + 3); gg.setIndex(ix); const m = new THREE.Mesh(gg, new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, fog: false })); m.visible = false; m.frustumCulled = false; m.renderOrder = 13; scene.add(m); bolts.push({ m, t0: 0 }); }
  function bolt(x0, y0, z0, x1, y1, z1, c = 0xaeeaff, w = 0.055) { const b = bolts.find((q) => !q.m.visible) || bolts[0], pa = b.m.geometry.attributes.position; for (let i = 0; i <= 8; i++) { const t = i / 8, j = (i && i < 8 ? 1 : 0) * 0.45, X = x0 + (x1 - x0) * t + (Math.random() - 0.5) * j, Y = y0 + (y1 - y0) * t + (Math.random() - 0.5) * j, Z = z0 + (z1 - z0) * t + (Math.random() - 0.5) * j, k = w * (1 - t * 0.5); pa.setXYZ(i * 2, X - k, Y, Z); pa.setXYZ(i * 2 + 1, X + k, Y, Z); } pa.needsUpdate = true; b.m.material.color.set(c); b.t0 = U.uTime.value; b.m.visible = true; }

  /* ---------- coluna de luz (relíquia, subida de nível) ---------- */
  const beamG = new THREE.CylinderGeometry(1, 1, 1, 20, 1, true); beamG.translate(0, 0.5, 0);
  const mkBeam = () => { const m = new THREE.Mesh(beamG, new THREE.ShaderMaterial({ uniforms: { c: { value: new THREE.Color(0xffc050) }, a: { value: 1 }, uTime: U.uTime }, vertexShader: 'varying vec2 vU; varying float vF; void main(){ vU = uv; vec4 v = modelViewMatrix*vec4(position,1.0); vec3 n = normalize(normalMatrix*normal); vF = abs(dot(normalize(-v.xyz),n)); gl_Position = projectionMatrix*v; }', fragmentShader: 'varying vec2 vU; varying float vF; uniform vec3 c; uniform float a,uTime; void main(){ float s = 0.7+0.3*sin(vU.x*40.0+uTime*2.0)*sin(vU.x*23.0-uTime*1.3); float o = pow(1.0-vU.y,1.6)*vF*vF*s*a; gl_FragColor = vec4(c*o,o*0.1);\n#include <colorspace_fragment>\n}', transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending })); m.renderOrder = 10; m.visible = false; m.frustumCulled = false; scene.add(m); return m; };
  const beams = [mkBeam(), mkBeam(), mkBeam()].map((m) => ({ m, end: 0 }));
  function pillar(x, z, c, dur, r = 0.9, h = 7) { const b = beams.find((q) => q !== beams[0] && !q.m.visible) || beams[1]; b.m.material.uniforms.c.value.set(c); b.m.position.set(x, ground(x, z), z); b.m.scale.set(r, h, r); b.t0 = U.uTime.value; b.end = b.t0 + dur; b.m.visible = true; }
  function relic(r) { const b = beams[0]; b.m.visible = !!r; if (r) { b.m.material.uniforms.c.value.set(0xffb840); b.m.material.uniforms.a.value = 0.85; b.m.position.set(r.x, ground(r.x, r.z), r.z); b.m.scale.set(1.0, 26, 1.0); } }

  /* ---------- lustre que cai ---------- */
  const lk = new Kit(); PROP.lustre(lk, Math.random); const lus = new THREE.Mesh(lk.build(), new THREE.MeshLambertMaterial({ vertexColors: true, emissive: 0x6a4a1a })); lus.visible = false; lus.castShadow = true; lus.frustumCulled = false; scene.add(lus); const drop = { t0: 0, dur: 1, x: 0, z: 0 };
  function chandelier(x, z, dur) { Object.assign(drop, { t0: U.uTime.value, dur, x, z }); lus.visible = true; lus.scale.setScalar(1.5); }

  /* ---------- ambiente: partículas em volta da câmera conforme a região ---------- */
  const AMB = { 1: [0xffb060, 0.5, -0.1], 2: [0xd8b0d8, 0.35, 0], 5: [0xc8ff8a, 0.7, 0], 6: [0xc0f0ff, 0.5, 0], 8: [0x9affc0, 0.9, 0.05], 11: [0xffd0dc, 0.8, -0.4], 12: [0x9affc8, 0.45, 0.1], 13: [0xffd890, 0.5, -0.1], 14: [0xf0d8a0, 0.6, 0], 15: [0xc080ff, 1, 0.35], 10: [0x9ae0ff, 0.5, 0.2] };
  let ambT = 0;
  function ambient(x, z, reg, dt) { const a = AMB[reg]; if (!a) return; ambT += dt * 9 * a[1] * Q.fx; while (ambT > 1) { ambT--; const X = x + (Math.random() - 0.5) * 22, Z = z + (Math.random() - 0.5) * 20; burst(1, X, ground(X, Z) + 0.4 + Math.random() * 2.5, Z, { c: a[0], v: 0.5, up: a[2] < 0 ? -0.35 : 0.3, size: 0.1, life: 3.2, grav: a[2] * 0.2, delay: 0 }); } }

  function update(dt) {
    const t = U.uTime.value; if (dirty) { P.needsUpdate = V.needsUpdate = C.needsUpdate = D.needsUpdate = true; dirty = false; }
    for (const d of decals) { if (!d.m.visible) continue; const q = d.hold ? d.hold() : t < d.end; if (!q) { d.m.visible = false; d.hold = d.follow = null; continue; } if (d.follow) { const f = d.follow(); if (f) d.shape(f.x, f.z, f.ang || 0); } const k = d.hold ? Math.min(1, t - d.t0) : clamp((t - d.t0) / d.dur, 0, 1); d.u.p.value = d.mode === 1 || d.mode === 3 ? 1 - (1 - k) ** 2 : k; if (d.mode === 2) d.u.a.value = d.a * Math.min(1, (t - d.t0) * 4) * (d.hold ? 1 : Math.min(1, (d.end - t) * 3)); }
    for (const d of arcs) if (d.m.visible) { const k = (t - d.t0) / d.dur; if (k > 1) d.m.visible = false; else d.m.material.uniforms.p.value = clamp(k, 0, 1); }
    for (const b of bolts) if (b.m.visible) { const k = (t - b.t0) / 0.16; if (k > 1) b.m.visible = false; else b.m.material.opacity = 1 - k * k; }
    for (let i = 1; i < beams.length; i++) { const b = beams[i]; if (!b.m.visible) continue; const k = (t - b.t0) / (b.end - b.t0); if (k > 1) b.m.visible = false; else b.m.material.uniforms.a.value = Math.sin(Math.min(1, k * 1.4 + 0.1) * 3.14) * 1.3; }
    if (lus.visible) { const k = (t - drop.t0) / drop.dur; const gy = ground(drop.x, drop.z); if (k < 1) { lus.position.set(drop.x, gy + 13 * (1 - k * k), drop.z); lus.rotation.set(k * 0.2, k * 0.6, 0); } else if (k < 2.2) { lus.position.y = gy - 0.1 - Math.max(0, k - 1.7) * 2.5; } else lus.visible = false; }
  }
  const clear = () => { for (const d of decals) { d.m.visible = false; d.hold = d.follow = null; } for (const d of arcs) d.m.visible = false; relic(null); lus.visible = false; };
  return { burst, decal, slash, bolt, pillar, relic, chandelier, ambient, update, clear, setScale: (v) => (uS.value = v) };
}

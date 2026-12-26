/* Efeitos: partículas calculadas na placa de vídeo, marcas no chão que seguem o relevo, arcos de golpe, raios e colunas de luz. */
import * as THREE from '../vendor/three.module.min.js';
import { clamp, TAU } from '../core/util.js';
import { U } from './materials.js';
import { Kit } from './kit.js';
import { PROP } from './props.js';
import { folha, FIG, COL, LIN } from './atlas.js';
import { FL } from '../real/mat.js';

export const FXC = {
  raio: [0xaeeaff, 0x4aa8ff], areia: [0xf6d898, 0xd09a4a], sangue: [0xff5068, 0xb01030], garra: [0xffc070, 0xff5a2a], som: [0xa8f6e6, 0x3ac8b8], mare: [0x9aeaff, 0x2a90c8], prata: [0xf4f8ff, 0x8ab4ff], luz: [0xfff4b0, 0xffb830], sombra: [0xc09aff, 0x5a34a8], lustre: [0xffe8b0, 0xe0a83a], pedra: [0xe4e0d0, 0x9a958a],
  fogo: [0xb8ffc0, 0x28d880], eclipse: [0xffb050, 0x6a2a9a], veu: [0xfff4e0, 0xe0b890], morcego: [0xff4a60, 0x3a1a3a], aco: [0xffffff, 0xb8c8e0], runa: [0xd0b4ff, 0x8a5aff], benta: [0xc8f0ff, 0x5ab8ff], lodo: [0xc8f86a, 0x5a8a2a], brasa: [0xffc060, 0xff5a1a],
  espada: [0xffffff, 0xb8c8e0], machado: [0xffffff, 0xb8c8e0], martelo: [0xfff0d0, 0xc8a878], adaga: [0xffffff, 0xc0b0e0], lanca: [0xffffff, 0xa8d0e8], arco: [0xfff0c8, 0xe0b070], cajado: [0xd8c0ff, 0x8a5aff], aranha: [0xf0ffe0, 0x9ae06a], espectro: [0xc8f0ff, 0x5aa8d8], troll: [0xc8f86a, 0x5a8a2a], perigo: [0xff6a50, 0xe02020],
};
const col = new THREE.Color();

export function makeFx(scene, ground, Q, real, cam) {
  /* ---------- partículas ----------
     cada uma tem figura (folha), giro, crescimento e redemoinho; `solid` vai de luz pura (0) a matéria iluminada pela tocha (1) */
  const N = Q.parts, g = new THREE.BufferGeometry(), A = (n, k) => { const a = new THREE.BufferAttribute(new Float32Array(N * k), k); a.setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, a); return a; };
  const P = A('position', 3), V = A('aV', 3), C = A('aC', 4), D = A('aD', 4), S = A('aS', 4), G = A('aG', 2); let head = 0, novas = 0; D.array.fill(-99);
  const uS = { value: 600 }, uLz = { value: real ? 0.42 : 1 }, pm = new THREE.ShaderMaterial({ uniforms: { uTime: U.uTime, uS, uLz, tF: { value: folha() } }, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
    vertexShader: `attribute vec3 aV; attribute vec4 aC,aD,aS; attribute vec2 aG; varying vec4 vC; varying vec4 vR; uniform float uTime,uS,uLz;
      void main(){ float t = uTime-aD.x, k = t/aD.y; if (k<0.0||k>1.0){ gl_Position = vec4(2.0,2.0,2.0,1.0); gl_PointSize = 0.0; return; } float dr = (1.0-exp(-t*3.0))/3.0; vec3 p = position + aV*mix(t,dr,0.7); p.y += aD.w*t*t*0.5;
        if (aG.y != 0.0) { float w = t*4.0+aD.x*37.0+aS.y*3.0; p += vec3(sin(w),0.4*sin(w*1.3+1.0),cos(w*0.9))*aG.y*min(1.0,t*3.0); } if (aS.w > 2.5) p.y = max(p.y,position.y-0.25);
        vec4 v = viewMatrix*vec4(p,1.0); gl_Position = projectionMatrix*v; float cel = aS.x, ro = aS.y+aS.z*t; if (aS.w > 0.5 && aS.w < 1.5 || aS.w > 2.5) { vec3 ve = aV*mix(1.0,exp(-t*3.0),0.7); ve.y += aD.w*t; vec4 q = projectionMatrix*viewMatrix*vec4(p+ve*0.02,1.0); vec2 e = q.xy/q.w-gl_Position.xy/gl_Position.w; e.x *= projectionMatrix[1][1]/projectionMatrix[0][0]; ro = atan(-e.y,e.x+1e-5); } else if (aS.w > 1.5) cel += step(0.5,fract(t*9.0+aS.y));
        float s = aD.z*mix(1.0,aG.x,k); gl_PointSize = min(uS*(aC.a > 0.95 ? 0.13 : 0.42),s*uS/-v.z); float a = smoothstep(1.0,0.55,k)*smoothstep(0.0,0.05,k)*smoothstep(0.12,0.4,-v.z); float lz = uLz*(0.80+2.1/(1.0+v.z*v.z*0.10)); vC = vec4(aC.rgb*mix(1.0,lz,aC.a),aC.a)*a; vR = vec4(cos(ro),sin(ro),mod(cel,8.0),floor(cel/8.0)); }`,
    fragmentShader: `varying vec4 vC,vR; uniform sampler2D tF; void main(){ vec2 q = gl_PointCoord-0.5; q = vec2(q.x*vR.x+q.y*vR.y,-q.x*vR.y+q.y*vR.x)+0.5; if (q.x < 0.004 || q.y < 0.004 || q.x > 0.996 || q.y > 0.996) discard; vec4 f = texture2D(tF,(vR.zw+q)*vec2(${1 / COL},${1 / LIN})); if (f.a < 0.01) discard; gl_FragColor = vec4(vC.rgb*f.r*f.a,vC.a*f.a);
      #include <colorspace_fragment>
      }` });
  const pts = new THREE.Points(g, pm); pts.frustumCulled = false; pts.renderOrder = 12; scene.add(pts);
  /* uma partícula: posição, velocidade e o resto em o */
  function part(x, y, z, vx, vy, vz, o) { const lg = o.size > 0.05 && cam ? Math.min(1.9, Math.max(1, Math.hypot(x - cam.position.x, z - cam.position.z) / 6)) : 1; /* de longe, um pouco maior: precisa ser lido na tela do celular */
    const k = head; head = (head + 1) % N; novas++; const f = Array.isArray(o.s) ? o.s[(Math.random() * o.s.length) | 0] : o.s, i = o.i ?? 1; P.setXYZ(k, x, y, z); V.setXYZ(k, vx, vy, vz); col.set(Array.isArray(o.c) ? o.c[(Math.random() * o.c.length) | 0] : o.c ?? 0xffffff); C.setXYZW(k, col.r * i, col.g * i, col.b * i, o.solid ?? 0.15);
    D.setXYZW(k, U.uTime.value + (o.t ?? 0) + Math.random() * (o.delay ?? 0.03), (o.life ?? 0.6) * (0.6 + Math.random() * 0.6), (o.size ?? 0.22) * lg * (0.6 + Math.random() * 0.7), o.grav ?? -6); S.setXYZW(k, FIG[f] ?? 0, o.reto ? (o.rot ?? 0) + (Math.random() - 0.5) * 0.5 : Math.random() * TAU, (o.gira ?? 0) * (Math.random() - 0.5) * 2, o.modo ?? 0); G.setXY(k, o.cresce ?? 0.3, o.vento ?? 0);
  }
  /* burst(n, pos, {s figura, c, i força da luz, v, up, r, h, size, life, grav, solid, dir, spread, gira, cresce, vento, modo: 1 alinhada ao voo, 2 bate asas, 3 anda no chão}) */
  function burst(n, x, y, z, o = {}) {
    n = n * Q.fx; n = Math.floor(n) + (Math.random() < n % 1 ? 1 : 0);
    for (let i = 0; i < n; i++) { const a = o.dir != null ? o.dir + (Math.random() - 0.5) * (o.spread ?? 1) : Math.random() * TAU, sp = (o.v ?? 3) * (0.4 + Math.random() * 0.6), r = (o.r ?? 0.2) * Math.sqrt(Math.random()), b = o.fora ? a : Math.random() * TAU; part(x + Math.sin(b) * r, y + (Math.random() - 0.3) * (o.h ?? 0.3), z + Math.cos(b) * r, Math.sin(a) * sp, (o.up ?? 2) * (0.3 + Math.random()), Math.cos(a) * sp, o); }
  }

  /* ---------- marcas no chão (setores e discos que seguem o relevo) ---------- */
  const SA = 30, SR = 5, decals = [];
  const dIdx = []; for (let j = 0; j < SR; j++) for (let i = 0; i < SA; i++) { const a = j * (SA + 1) + i; dIdx.push(a, a + SA + 1, a + 1, a + 1, a + SA + 1, a + SA + 2); }
  const DV = 'attribute vec2 uvd; varying vec2 vU,vP; void main(){ vU = uvd; vP = position.xz; gl_Position = projectionMatrix*viewMatrix*vec4(position,1.0); }';
  const DF = `varying vec2 vU,vP; uniform vec3 c1,c2; uniform float p,a,mode,seed,full,uB,uR; uniform float uTime; float h(vec2 q){ return fract(sin(dot(q,vec2(12.9,78.2)))*43758.5); } float n(vec2 q){ vec2 i=floor(q),f=fract(q); f=f*f*(3.0-2.0*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
    void main(){ float r = vU.x, w = vU.y; float edge = smoothstep(0.90,0.96,r)*smoothstep(1.0,0.975,r); float side = full > 0.5 ? 0.0 : smoothstep(0.035,0.012,min(w,1.0-w)*max(r,0.15)); float o = 0.0; vec3 c = c1;
      if (mode < 0.5) { float fill = step(r,p); o = 0.14 + fill*0.2 + max(edge,side)*0.8 + smoothstep(0.05,0.0,abs(r-p))*0.5; c = mix(c2,c1,edge+side+fill*0.35); }          // aviso
      else if (mode < 1.5) { float k = smoothstep(0.22,0.0,abs(r-p)) ; o = k*(1.0-p)*1.3 + smoothstep(p,0.0,r)*(1.0-p)*0.35; c = mix(c2,c1,k); }                                    // onda
      else if (mode < 2.5) { float q = n(vP*1.3+vec2(seed,uTime*0.7))*0.6+n(vP*3.1-vec2(uTime*0.9,seed))*0.4; o = (0.07+0.36*smoothstep(0.45,0.78,q))*smoothstep(1.0,0.9,r)+edge*0.7; c = mix(c2,c1,q); }   // zona
      else if (mode < 3.5) { float s = smoothstep(p-0.55,p,r)*smoothstep(p+0.04,p,r); o = s*(1.0-p*0.6)*(0.4+0.3*n(vec2(w*22.0,seed)))*smoothstep(0.0,0.06,min(w,1.0-w)+full); c = mix(c2,c1,s); }                              // leque
      else { float f = smoothstep(0.0,0.06,p)*smoothstep(1.0,0.72,p), al = 0.0; vec3 e = vec3(0.0);
        if (mode < 4.5) { float s = 0.0, br = 0.0; for (int i = 0; i < 3; i++) { float m = 5.0+float(i)*4.0, u = w*m, id = floor(u), l = 0.55+0.45*h(vec2(id,seed+float(i))), d = abs(fract(u)-0.5-((n(vec2(r*uR*2.2,id*7.0+seed))-0.5)*0.55+(n(vec2(r*uR*7.0,id*5.0+seed))-0.5)*0.22))/m*r*6.2832*(full > 0.5 ? 1.0 : 0.25), wd = (0.055+0.012*uR)/uR*(1.0-r/l)*(1.0-float(i)*0.25)*(0.5+n(vP*3.0+seed)); if (r < l && r < p*9.0) { s = max(s,smoothstep(wd,wd*0.3,d)); br = max(br,smoothstep(wd*1.5,0.0,d)); } } al = s*0.9; e = c1*(s*1.6+br*0.3)*uB*pow(1.0-p,13.0)*smoothstep(0.85,0.0,r); }                    // rachaduras
        else if (mode < 5.5) { float g = w*24.0+uTime*0.5, id = floor(g), u = fract(g), v = (r-0.72)/0.17; float an = smoothstep(0.016,0.0,abs(r-0.95))+smoothstep(0.012,0.0,abs(r-0.69))+smoothstep(0.02,0.0,abs(r-0.36))*0.8; float gl = 0.0; if (v > 0.0 && v < 1.0 && u > 0.18 && u < 0.82) { vec2 q = floor(vec2((u-0.18)/0.64*3.0,v*5.0)); gl = step(0.45,h(q+vec2(id*3.0+seed,id))); } float st = 0.0; for (int i = 0; i < 3; i++) { float an2 = 6.2832*w+float(i)*2.0944-uTime*0.3; st = max(st,smoothstep(0.018,0.0,abs(r*cos(an2)-0.345))*step(r,0.69)); } float k = max(max(an,gl*0.8),st); e = mix(c2,c1,k)*k*1.5*uB+c2*0.12*uB*smoothstep(1.0,0.2,r); al = k*0.2; }                                                 // círculo de runas
        else if (mode < 6.5) { float q = n(vP*2.3+seed)*0.6+n(vP*6.7+seed)*0.4, m = (0.9-r)-(q-0.35)*1.15; al = smoothstep(0.0,0.05,m)*0.88; float hi = smoothstep(0.10,0.0,abs(m-0.09))*0.25+smoothstep(0.62,0.78,n(vP*5.0+seed*2.0))*0.2; e = (mix(c2,c1,hi*0.9)*(0.5+hi*1.5))*al*uB; }                                                             // poça ou respingo
        else { float q = n(vP*2.0+seed)*0.6+n(vP*5.5+seed)*0.4, m = (0.95-r)-(q-0.4)*0.9; al = smoothstep(0.0,0.35,m)*0.85; float br = smoothstep(0.62,0.8,n(vP*17.0+vec2(seed,uTime*0.4))*0.65+n(vP*5.0+seed)*0.35)*smoothstep(0.0,0.2,m); e = c1*(br*1.7+smoothstep(0.07,0.0,abs(m-0.04))*0.7*n(vP*9.0+seed))*uB*(1.0-p)*(1.0-p); }                                              // queimado
        al *= f*a; e *= f*a; if (al+e.r+e.g+e.b < 0.01) discard; gl_FragColor = vec4(e,al);
        #include <colorspace_fragment>
        return; }
      o *= a; if (o < 0.01) discard; gl_FragColor = vec4(c*o,o*0.45);
      #include <colorspace_fragment>
      }`;
  for (let i = 0; i < 30; i++) {
    const q = new THREE.BufferGeometry(), n = (SA + 1) * (SR + 1); q.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3).setUsage(THREE.DynamicDrawUsage)); q.setAttribute('uvd', new THREE.BufferAttribute(new Float32Array(n * 2), 2)); q.setIndex(dIdx);
    const m = new THREE.Mesh(q, new THREE.ShaderMaterial({ uniforms: { c1: { value: new THREE.Color() }, c2: { value: new THREE.Color() }, p: { value: 0 }, a: { value: 1 }, mode: { value: 0 }, seed: { value: 0 }, full: { value: 1 }, uB: { value: 1 }, uR: { value: 1 }, uTime: U.uTime }, vertexShader: DV, fragmentShader: DF, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -8 }));
    m.frustumCulled = false; m.visible = false; m.renderOrder = 3; scene.add(m); decals.push({ m, u: m.material.uniforms, end: 0, t0: 0 });
  }
  /* mode: aviso 0, onda 1, zona 2, leque 3, rachadura 4, runas 5, poça 6, queimado 7; luz: força do brilho */
  function decal(o) {
    let d = decals.find((q) => !q.m.visible) || decals.reduce((a, b) => (a.t0 < b.t0 && !a.hold ? a : b)); const pa = d.m.geometry.attributes.position, uv = d.m.geometry.attributes.uvd, arc = o.arc ?? TAU, full = arc >= 6.2;
    d.shape = (x, z, ang) => { let k = 0; for (let j = 0; j <= SR; j++) for (let i = 0; i <= SA; i++, k++) { const r = (j / SR) * o.r, a = ang - arc / 2 + (i / SA) * arc, X = x + Math.sin(a) * r, Z = z + Math.cos(a) * r; pa.setXYZ(k, X, Math.max(ground(X, Z), -0.02) + 0.07 + (o.lift || 0), Z); uv.setXY(k, j / SR, i / SA); } pa.needsUpdate = uv.needsUpdate = true; };
    d.shape(o.x, o.z, o.ang || 0); const c = o.c || FXC[o.fx] || FXC.aco; d.u.c1.value.set(c[0]); d.u.c2.value.set(c[1]); d.u.mode.value = o.mode || 0; d.u.seed.value = Math.random() * 50; d.u.full.value = full ? 1 : 0; d.u.p.value = 0; d.u.a.value = o.a ?? 1; d.u.uB.value = o.luz ?? 1; d.u.uR.value = o.r;
    d.t0 = U.uTime.value; d.end = d.t0 + o.dur; d.dur = o.dur; d.mode = o.mode || 0; d.a = o.a ?? 1; d.follow = o.follow || null; d.hold = o.hold || null; d.m.visible = true; return d;
  }

  /* ---------- arcos de golpe no ar ---------- */
  const arcs = []; { const pos = [], uv = [], idx = [], n = 22; for (let i = 0; i <= n; i++) { const a = i / n; pos.push(0, 0, 0, 0, 0, 0); uv.push(0, a, 1, a); if (i < n) { const k = i * 2; idx.push(k, k + 1, k + 2, k + 2, k + 1, k + 3); } }
    for (let q = 0; q < 14; q++) { const gg = new THREE.BufferGeometry(); gg.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); gg.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); gg.setIndex(idx); const m = new THREE.Mesh(gg, new THREE.ShaderMaterial({ uniforms: { c1: { value: new THREE.Color() }, c2: { value: new THREE.Color() }, p: { value: 0 }, dir: { value: 1 }, es: { value: 0 }, lz: { value: 1 }, sd: { value: 0 } }, vertexShader: 'varying vec2 vU; void main(){ vU = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }', fragmentShader: `varying vec2 vU; uniform vec3 c1,c2; uniform float p,dir,es,lz,sd; float h(vec2 q){ return fract(sin(dot(q,vec2(12.9,78.2)))*43758.5); } float n(vec2 q){ vec2 i=floor(q),f=fract(q); f=f*f*(3.0-2.0*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
        void main(){ float w = dir > 0.0 ? vU.y : 1.0-vU.y, r = vU.x, hd = p*1.7, t = smoothstep(hd-0.8,hd,w)*step(w,hd), f = smoothstep(1.0,0.5,p), k = 0.0, al = 0.0; vec3 c = c1; float po = smoothstep(0.0,0.18,vU.y)*smoothstep(1.0,0.82,vU.y);
          if (es < 0.5) { float g = smoothstep(0.90,0.965,r)*smoothstep(1.0,0.985,r), b = pow(r,2.6)*smoothstep(1.0,0.96,r)*(0.35+0.75*n(vec2(r*34.0,w*2.5+sd))); k = t*po*(g*1.5+b*0.5); al = t*po*b*0.35; c = mix(c2,c1,g+b*0.3); }                         // lâmina
          else if (es < 1.5) { float u = r*3.0, l = abs(fract(u)-0.5), id = floor(u), q = t*smoothstep(0.0,0.22,w-id*0.05)*smoothstep(1.0,0.75,w+id*0.05), g = smoothstep(0.27*q+0.01,0.0,l+0.06*(n(vec2(w*14.0,id+sd))-0.5)); k = g*q*1.7; al = g*q*0.8; c = mix(c2,c1,g*g); }   // três garras
          else if (es < 2.5) { float b = smoothstep(0.0,0.6,r)*smoothstep(1.0,0.93,r)*(0.25+n(vec2(r*12.0,w*5.0+sd))), g = smoothstep(0.86,0.95,r)*smoothstep(1.0,0.96,r); k = t*po*(b*0.45+g*1.1); al = t*po*b*0.45; c = mix(c2,c1,g); }                        // golpe pesado, arrasta poeira
          else if (es < 3.5) { float z = smoothstep(0.0,0.5,r)*smoothstep(1.0,0.5,r); k = z*po*f*0.8*(0.6+0.4*sin(w*70.0+sd)); al = 0.0; c = mix(c2,c1,z); t = 1.0; }                                                                                        // onda de som
          else { float z = smoothstep(0.5,0.0,abs(vU.y-0.5))*smoothstep(p*1.5-0.7,p*1.5,r)*step(r,p*1.5); k = z*1.8; al = z*0.3; c = mix(c2,c1,z); }                                                                                                     // estocada
          k *= f*lz; al *= f; if (k+al < 0.004) discard; gl_FragColor = vec4(c*k,al);
        #include <colorspace_fragment>
        }`, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor })); m.visible = false; m.frustumCulled = false; m.renderOrder = 11; scene.add(m); arcs.push({ m, t0: 0, dur: 0.2 }); } }
  function slash(x, y, z, ang, r, arc, o = {}) {
    const d = arcs.find((q) => !q.m.visible) || arcs[0], pa = d.m.geometry.attributes.position, n = 22, ri = r * (o.inner ?? 0.42), tilt = o.tilt || 0;
    for (let i = 0; i <= n; i++) { const a = -arc / 2 + (i / n) * arc, s = Math.sin(a), c = Math.cos(a); if (o.vert) { pa.setXYZ(i * 2, 0, -s * ri, c * ri); pa.setXYZ(i * 2 + 1, 0, -s * r, c * r); } else { pa.setXYZ(i * 2, s * ri, s * ri * tilt, c * ri); pa.setXYZ(i * 2 + 1, s * r, s * r * tilt, c * r); } } pa.needsUpdate = true;
    const c = o.c || FXC[o.fx] || (o.glow ? [0xffffff, o.glow] : FXC.aco); d.m.material.uniforms.c1.value.set(c[0]); d.m.material.uniforms.c2.value.set(c[1]); const un = d.m.material.uniforms; un.dir.value = o.rev ? -1 : 1; un.es.value = o.es || 0; un.lz.value = (o.luz ?? 1) * (real ? 1 : 0.9); un.sd.value = Math.random() * 40; d.m.position.set(x, y, z); d.m.rotation.y = ang; d.t0 = U.uTime.value + (o.delay || 0); d.dur = o.dur || 0.22; d.m.visible = true; d.m.material.uniforms.p.value = 0;
  }

  /* ---------- fitas de luz: raios que tremem e ramificam, riscos de projétil, feixes ----------
     tudo numa malha só; cada trecho vira de frente para a câmera na placa de vídeo */
  const NF = 420, fg = new THREE.BufferGeometry(), fa = (n, k) => { const a = new THREE.BufferAttribute(new Float32Array(NF * 4 * k), k); a.setUsage(THREE.DynamicDrawUsage); fg.setAttribute(n, a); return a; }, fA = fa('position', 3), fB = fa('b', 3), fC = fa('c', 3), fL = fa('l', 4); { const ix = []; for (let i = 0; i < NF; i++) { const k = i * 4; ix.push(k, k + 1, k + 2, k + 2, k + 1, k + 3); } fg.setIndex(ix); }
  const fm = new THREE.Mesh(fg, new THREE.ShaderMaterial({ vertexShader: 'attribute vec3 b,c; attribute vec4 l; varying vec3 vC; varying float vS; void main(){ vec4 A = viewMatrix*vec4(position,1.0), B = viewMatrix*vec4(b,1.0); vec3 p = mix(A.xyz,B.xyz,l.y), d = B.xyz-A.xyz, s = normalize(cross(d,p)+vec3(1e-6)); float w = max(min(l.z,-p.z*0.020),-p.z*0.0024); p += s*l.x*w; vS = l.x; vC = c*l.w; gl_Position = projectionMatrix*vec4(p,1.0); }', fragmentShader: 'varying vec3 vC; varying float vS; void main(){ float d = abs(vS), k = exp(-d*d*5.0)*0.35+smoothstep(0.32,0.05,d); gl_FragColor = vec4(vC*k,0.0);\n#include <colorspace_fragment>\n}', transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor })); fm.frustumCulled = false; fm.renderOrder = 13; fm.visible = false; scene.add(fm);
  let nf = 0; const cf = new THREE.Color(), trecho = (x0, y0, z0, x1, y1, z1, w, c, i0, i1 = i0) => { if (nf >= NF) return; cf.set(c); for (let q = 0; q < 4; q++) { const k = nf * 4 + q, e = q >> 1; fA.setXYZ(k, x0, y0, z0); fB.setXYZ(k, x1, y1, z1); fC.setXYZ(k, cf.r, cf.g, cf.b); fL.setXYZW(k, q & 1 ? 1 : -1, e, w, e ? i1 : i0); } nf++; };
  const raios = [], riscos = [];
  /* raio elétrico entre dois pontos; o caminho muda várias vezes enquanto dura */
  function bolt(x0, y0, z0, x1, y1, z1, c = 0xaeeaff, w = 0.05, o = {}) { if (raios.length > 13) raios.shift(); raios.push({ a: [x0, y0, z0], b: [x1, y1, z1], c, w, t0: U.uTime.value + (o.t || 0), dur: o.dur || 0.26, j: o.j ?? 0.34, i: o.i ?? 3.2, ram: o.ram ?? 2, n: -1, p: [] }); }
  const quebra = (a, b, j, n = 9) => { const L = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), q = [a]; let ox = 0, oy = 0, oz = 0; for (let i = 1; i < n; i++) { const t = i / n, k = j * Math.min(1, L * 0.35) * Math.sin(t * Math.PI) ** 0.5; ox = ox * 0.45 + (Math.random() - 0.5) * k; oy = oy * 0.45 + (Math.random() - 0.5) * k; oz = oz * 0.45 + (Math.random() - 0.5) * k; q.push([a[0] + (b[0] - a[0]) * t + ox, a[1] + (b[1] - a[1]) * t + oy, a[2] + (b[2] - a[2]) * t + oz]); } q.push(b); return q; };
  /* risco reto que se apaga: rastro de flecha, feixe do olhar, fio de sangue */
  function risco(a, b, c, w = 0.03, dur = 0.2, o = {}) { if (riscos.length > 40) riscos.shift(); riscos.push({ a: [a.x, a.y, a.z], b: [b.x, b.y, b.z], c, w, t0: U.uTime.value + (o.t || 0), dur, i: o.i ?? 1.5, corre: o.corre || 0 }); }
  /* clarão: uma luz só, que ilumina paredes e gente nos materiais realistas; a mais forte manda */
  const cl = { i: 0, t0: 0, dur: 1, p: new THREE.Vector3(), c: new THREE.Color() }; function clarao(x, y, z, c, i = 20, dur = 0.35, t = 0) { const ag = U.uTime.value, k = (ag - cl.t0) / cl.dur; if (k < 1 && cl.i * (1 - Math.max(0, k)) > i) return; cl.p.set(x, y, z); cl.c.set(c); cl.i = i; cl.t0 = ag + t; cl.dur = dur; }
  function fitas(t) {
    const n0 = nf; nf = 0; for (let i = raios.length - 1; i >= 0; i--) { const r = raios[i], k = (t - r.t0) / r.dur; if (k > 1) { raios.splice(i, 1); continue; } if (k < 0) continue; const f = Math.floor(k * r.dur * 24); if (f !== r.n) { r.n = f; r.p = [quebra(r.a, r.b, r.j * 2)]; for (let q = 0; q < r.ram; q++) { const m = r.p[0][2 + ((Math.random() * 5) | 0)], L = Math.hypot(r.b[0] - r.a[0], r.b[1] - r.a[1], r.b[2] - r.a[2]) * 0.3; r.p.push(quebra(m, [m[0] + (Math.random() - 0.5) * L * 1.6 + (r.b[0] - r.a[0]) * 0.18, m[1] + (Math.random() - 0.6) * L, m[2] + (Math.random() - 0.5) * L * 1.6 + (r.b[2] - r.a[2]) * 0.18], r.j * 1.4, 5)); } } const br = r.i * (1 - k * k) * (0.65 + 0.35 * Math.sin(t * 90 + i)); r.p.forEach((p, q) => { for (let s = 0; s < p.length - 1; s++) trecho(...p[s], ...p[s + 1], r.w * (q ? 1.6 : 3) * (q ? 1 - s / p.length : 1), r.c, br * (q ? 0.5 : 1)); }); }
    for (let i = riscos.length - 1; i >= 0; i--) { const r = riscos[i], k = (t - r.t0) / r.dur; if (k > 1) { riscos.splice(i, 1); continue; } if (k < 0) continue; const s = r.corre ? Math.min(1, k * 1.6) : 1, m = r.corre ? Math.max(0, k * 1.6 - r.corre) : 0, L = (q) => [0, 1, 2].map((e) => r.a[e] + (r.b[e] - r.a[e]) * q); if (s > m) trecho(...L(m), ...L(s), r.w * 3, r.c, r.i * (1 - k) * 0.15, r.i * (1 - k)); }
    fm.visible = nf > 0; if (nf || n0) { fg.setDrawRange(0, nf * 6); for (const a of [fA, fB, fC, fL]) { a.addUpdateRange(0, nf * 4 * a.itemSize); a.needsUpdate = true; } }
    const k = (t - cl.t0) / cl.dur; if (k >= 0 && k < 1) { FL.p.copy(cl.p); const q = cl.i * (1 - k) ** 1.6 * Math.min(1, k * 12 + 0.3); FL.c.value.set(cl.c.r * q, cl.c.g * q, cl.c.b * q); } else FL.c.value.set(0, 0, 0);
  }

  /* ---------- coluna de luz (relíquia, subida de nível) ---------- */
  const beamG = new THREE.CylinderGeometry(1, 1, 1, 20, 1, true); beamG.translate(0, 0.5, 0);
  const mkBeam = () => { const m = new THREE.Mesh(beamG, new THREE.ShaderMaterial({ uniforms: { c: { value: new THREE.Color(0xffc050) }, a: { value: 1 }, uTime: U.uTime }, vertexShader: 'varying vec2 vU; varying float vF; void main(){ vU = uv; vec4 v = modelViewMatrix*vec4(position,1.0); vec3 n = normalize(normalMatrix*normal); vF = abs(dot(normalize(-v.xyz),n)); gl_Position = projectionMatrix*v; }', fragmentShader: 'varying vec2 vU; varying float vF; uniform vec3 c; uniform float a,uTime; void main(){ float s = 0.7+0.3*sin(vU.x*40.0+uTime*2.0)*sin(vU.x*23.0-uTime*1.3); float o = pow(1.0-vU.y,1.6)*vF*vF*s*a; gl_FragColor = vec4(c*o,o*0.1);\n#include <colorspace_fragment>\n}', transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending })); m.renderOrder = 10; m.visible = false; m.frustumCulled = false; scene.add(m); return m; };
  const beams = [mkBeam(), mkBeam(), mkBeam()].map((m) => ({ m, end: 0 }));
  function pillar(x, z, c, dur, r = 0.9, h = 7) { const b = beams.find((q) => q !== beams[0] && !q.m.visible) || beams[1]; b.m.material.uniforms.c.value.set(c); b.m.position.set(x, ground(x, z), z); b.m.scale.set(r, h, r); b.t0 = U.uTime.value; b.end = b.t0 + dur; b.m.visible = true; }
  function relic(r) { const b = beams[0]; b.m.visible = !!r; if (r) { b.m.material.uniforms.c.value.set(0xffb840); b.m.material.uniforms.a.value = 0.85; b.m.position.set(r.x, ground(r.x, r.z), r.z); b.m.scale.set(1.0, 26, 1.0); } }

  /* ---------- lustre que cai ---------- */
  const lk = new Kit(); PROP.lustre(lk, Math.random); const lus = new THREE.Mesh(lk.build(), new THREE.MeshLambertMaterial({ vertexColors: true, emissive: 0x6a4a1a })); lus.visible = false; lus.castShadow = true; lus.frustumCulled = false; scene.add(lus); const drop = { t0: 0, dur: 1, x: 0, z: 0 };
  let esL = 1.5; const lustreReal = (geo, mats) => { lus.geometry = geo; lus.material = mats; esL = 1.3; };
  function chandelier(x, z, dur) { Object.assign(drop, { t0: U.uTime.value, dur, x, z }); lus.visible = true; lus.scale.setScalar(esL); }

  /* ---------- ambiente: partículas em volta da câmera conforme a região ---------- */
  const AMB = { 1: [0xffb060, 0.5, -0.1], 2: [0xd8b0d8, 0.35, 0], 5: [0xc8ff8a, 0.7, 0], 6: [0xc0f0ff, 0.5, 0], 8: [0x9affc0, 0.9, 0.05], 11: [0xffd0dc, 0.8, -0.4], 12: [0x9affc8, 0.45, 0.1], 13: [0xffd890, 0.5, -0.1], 14: [0xf0d8a0, 0.6, 0], 15: [0xc080ff, 1, 0.35], 10: [0x9ae0ff, 0.5, 0.2] };
  let ambT = 0;
  function ambient(x, z, reg, dt) { const a = AMB[reg]; if (!a) return; ambT += dt * 9 * a[1] * Q.fx; while (ambT > 1) { ambT--; const X = x + (Math.random() - 0.5) * 22, Z = z + (Math.random() - 0.5) * 20; burst(1, X, ground(X, Z) + 0.4 + Math.random() * 2.5, Z, { c: a[0], v: 0.5, up: a[2] < 0 ? -0.35 : 0.3, size: 0.1, life: 3.2, grav: a[2] * 0.2, delay: 0 }); } }

  function update(dt) {
    const t = U.uTime.value; if (novas) { /* só sobe para a placa o trecho novo do anel */ const n = Math.min(novas, N), a = (head - n + N) % N; for (const q of [P, V, C, D, S, G]) { if (a + n <= N) q.addUpdateRange(a * q.itemSize, n * q.itemSize); else { q.addUpdateRange(a * q.itemSize, (N - a) * q.itemSize); q.addUpdateRange(0, (a + n - N) * q.itemSize); } q.needsUpdate = true; } novas = 0; } fitas(t);
    for (const d of decals) { if (!d.m.visible) continue; const q = d.hold ? d.hold() : t < d.end; if (!q) { d.m.visible = false; d.hold = d.follow = null; continue; } if (d.follow) { const f = d.follow(); if (f) d.shape(f.x, f.z, f.ang || 0); } const k = d.hold ? Math.min(1, t - d.t0) : clamp((t - d.t0) / d.dur, 0, 1); d.u.p.value = d.mode === 1 || d.mode === 3 ? 1 - (1 - k) ** 2 : k; if (d.mode === 2) d.u.a.value = d.a * Math.min(1, (t - d.t0) * 4) * (d.hold ? 1 : Math.min(1, (d.end - t) * 3)); }
    for (const d of arcs) if (d.m.visible) { const k = (t - d.t0) / d.dur; if (k > 1) d.m.visible = false; else d.m.material.uniforms.p.value = clamp(k, 0, 1); }
    for (let i = 1; i < beams.length; i++) { const b = beams[i]; if (!b.m.visible) continue; const k = (t - b.t0) / (b.end - b.t0); if (k > 1) b.m.visible = false; else b.m.material.uniforms.a.value = Math.sin(Math.min(1, k * 1.4 + 0.1) * 3.14) * 1.3; }
    if (lus.visible) { const k = (t - drop.t0) / drop.dur; const gy = ground(drop.x, drop.z); const q = (t - drop.t0) - drop.dur; if (k < 1) { lus.position.set(drop.x, gy + 5.5 * (1 - k * k), drop.z); lus.rotation.set(k * 0.12, k * 0.5, 0); } else if (q < 1.9) { lus.position.y = gy - 0.12 + Math.exp(-q * 9) * Math.abs(Math.sin(q * 22)) * 0.14 - Math.max(0, q - 1.4) * 4; lus.rotation.x = 0.12 + 0.1 * (1 - Math.exp(-q * 14)); } else lus.visible = false; }
  }
  const clear = () => { for (const d of decals) { d.m.visible = false; d.hold = d.follow = null; } for (const d of arcs) d.m.visible = false; relic(null); lus.visible = false; raios.length = riscos.length = 0; cl.dur = 0.001; FL.c.value.set(0, 0, 0); };
  return { lustreReal, part, burst, decal, slash, bolt, risco, clarao, pillar, relic, chandelier, ambient, update, clear, setScale: (v) => (uS.value = v) };
}

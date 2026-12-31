/* Os dez campeões e as nove criaturas como bonecos de stop-motion: massa, feltro, gaze, couro, madeira, metal gasto. Só o rosto tem textura;
   cada vértice traz a cor pintada e o número do material, e o relevo sai de contas. Um material só veste o boneco inteiro,
   e a mesma mão serve ao corpo e à primeira pessoa. */
import * as THREE from '../vendor/three.module.min.js';
import { mat, C, V3 } from './mat.js';
import { ler, imagem, abre, novoEf } from './assets.js';
import { armaMat } from './vivos.js';
/* quem segura quem no esqueleto humano; bicho, aranha e serpente trazem o seu no arquivo */
export const PAIH = { root: null, hips: 'root', chest: 'hips', head: 'chest', uaR: 'chest', faR: 'uaR', haR: 'faR', uaL: 'chest', faL: 'uaL', haL: 'faL', ulR: 'hips', llR: 'ulR', ulL: 'hips', llL: 'ulL', cA: 'chest', cB: 'cA', cC: 'cB', xA: 'hips', xB: 'xA', xC: 'xB' };
/* das mais comuns às mais raras */
export const FERAS = ['esqueleto', 'goblin', 'lobo', 'aranha', 'ogro', 'golem', 'wyrm', 'espectro', 'troll'];
/* 0 massa, 1 feltro, 2 gaze, 3 couro, 4 madeira, 5 metal, 6 lã de cabelo, 7 gema, 8 conta de vidro, 9 pelo de feltro, 10 porcelana, 11 escama, 12 seda, 13 brasa, 14 pena, 15 feltro listrado */
const COR = `{ int id = int(vS+0.5); if (id > 19) id -= 20; vec3 p = vOb; float he = 0.0, g = n3(p*38.0), f = n3(p*170.0+3.0), m = n3(p*11.0+9.0); vec3 k = diffuseColor.rgb; float ru = 0.8; k *= 0.80+0.40*m;
  if (id == 0) { float w = n3(p*vec3(26.0,34.0,26.0)+1.7), d = smoothstep(0.52,0.70,n3(p*17.0+5.0)), s = sin((p.y+0.35*w*0.05+0.3*p.x)*5200.0+w*22.0)*0.5+0.5; float lon = smoothstep(0.55,0.2,fwidth(p.y*5200.0)*0.16); he = g*0.0016+f*0.0003+s*d*0.00016*lon; k *= 0.90+0.20*f; ru = 0.80-0.08*g+0.12*f; }
  else if (id == 1 || id == 9) { float h = n3(p*vec3(430.0,300.0,430.0)), q = n3(vec3(p.xz*230.0,p.y*70.0)); he = id == 9 ? q*0.0022+h*0.0005 : h*0.0006+f*0.0009; k *= (id == 9 ? 0.55+0.62*q : 0.70+0.34*f)+0.24*h; float b_ = 1.0-saturate(dot(normalize(vNormal),normalize(vViewPosition))); k += (k*0.9+0.010)*b_*b_*(0.5+h); ru = 0.98; }
  else if (id == 2) { vec2 u = vec2(p.x+p.z*0.8,p.y)*1500.0; float l = smoothstep(2.6,0.6,max(fwidth(u.x),fwidth(u.y))), t = sin(u.x)*sin(u.y)*l; he = t*0.00035+f*0.0004+g*0.0012; k *= (0.86+0.16*t)*(0.72+0.40*g); k = mix(k,k*vec3(0.66,0.52,0.38),smoothstep(0.55,0.85,m)*0.7); ru = 0.96; }
  else if (id == 3) { float a = abs(n3(p*62.0)-0.5)*2.0, r = smoothstep(0.07,0.0,a)*smoothstep(0.4,0.65,m); he = f*0.0006+g*0.0016-r*0.0010; k *= (0.72+0.5*g)*(1.0-0.35*r); k = mix(k,k*1.45+0.006,smoothstep(0.62,0.85,g)*0.5); ru = 0.68+0.22*f; }
  else if (id == 4) { float v = n3(vec3(p.x*190.0,p.y*16.0,p.z*190.0)), l = smoothstep(0.60,0.70,n3(p*52.0+2.0)); he = v*0.0008-l*0.0006; k *= 0.62+0.62*v; k = mix(k,vec3(dot(k,vec3(0.3,0.5,0.2)))*vec3(0.62,0.42,0.27),l*0.7); ru = 0.70+0.18*v; }
  else if (id == 5) { float o = smoothstep(0.42,0.72,m*0.45+g*0.55); metalnessFactor = 0.95-0.55*o; he = g*0.0013+f*0.0003; k = mix(k*(0.85+0.35*f),k*vec3(0.20,0.17,0.13),o*0.75)*mix(0.35,1.0,smoothstep(0.25,0.8,vAo)); ru = 0.46+0.16*f+0.28*o; }
  else if (id == 6) { float v = n3(vec3(p.x*330.0,p.y*36.0,p.z*330.0)), w = n3(vec3(p.x*120.0,p.y*14.0,p.z*120.0)); he = v*0.0009+w*0.0012; k *= 0.42+0.62*v+0.42*w; ru = 0.80+0.14*v; }
  else if (id == 7) { vec3 vv = normalize(vViewPosition), no_ = normalize(vNormal); ru = 0.07; totalEmissiveRadiance += gema(k*0.75,p,refract(-vv,no_,0.64),max(0.0,dot(no_,vv)),30.0); k *= 0.4; }
  else if (id == 8) { ru = 0.24; k *= 0.95+0.1*f; }
  else if (id == 10) { float a = abs(n3(p*23.0+4.0)-0.5), b = abs(n3(p*41.0)-0.5), tr = smoothstep(0.018,0.004,min(a,b*1.4))*smoothstep(0.45,0.7,m); he = g*0.0006-tr*0.0006; k *= (0.92+0.08*f)*(1.0-0.62*tr); k = mix(k,k*vec3(0.62,0.50,0.38),smoothstep(0.75,0.35,vAo)*0.7); ru = 0.56+0.12*g+0.2*tr; }
  else if (id == 11) { vec2 u = vDet, c = floor(u); u.x += mod(c.y,2.0)*0.5; vec2 q = fract(u)-vec2(0.5,1.0); float d = length(q*vec2(1.0,0.78)), l = smoothstep(0.9,0.3,max(fwidth(vDet.x),fwidth(vDet.y))); he = (smoothstep(0.62,0.40,d)*0.0022+(1.0-d)*0.0016)*l; float sh = fract(sin(dot(floor(u),vec2(12.9,78.2)))*43758.5); k *= mix(1.0,(0.45+0.75*smoothstep(0.62,0.35,d))*(0.70+0.6*sh),l); ru = 0.62+0.2*sh; metalnessFactor = 0.25; }
  else if (id == 12) { float v = n3(vec3(p.x*420.0,p.y*22.0,p.z*420.0)); he = v*0.0004+g*0.0008; float b_ = 1.0-saturate(dot(normalize(vNormal),normalize(vViewPosition))); k *= (0.90+0.14*v)*(1.0+0.5*b_*b_); ru = 0.72+0.15*v; }
  else if (id == 13) { ru = 0.3; totalEmissiveRadiance += k*uBrasa; }
  else if (id == 14) { float v = sin(vDet.x*60.0+vDet.y*70.0)*0.5+0.5; he = v*0.0006+f*0.0003; k *= 0.55+0.45*v+0.2*f; ru = 0.8; }
  else if (id == 15) { float h = n3(p*vec3(430.0,300.0,430.0)), y = p.y*30.0+n3(p*9.0)*1.7+n3(p*31.0)*0.35, t = abs(fract(y)-0.5), l = smoothstep(0.9,0.3,fwidth(y)); he = h*0.0006+f*0.0009; k *= mix(0.62,mix(0.26,1.15,smoothstep(0.21,0.25,t)),l)*(0.72+0.34*f+0.2*h); ru = 0.96; }
  { /* luz de recorte: fria e só na borda */ float b_ = 1.0-saturate(dot(normalize(vNormal),normalize(vViewPosition))); b_ *= b_*b_; k += (k*0.8+0.012)*vec3(0.75,0.95,1.25)*b_*uRec*vAo; totalEmissiveRadiance += (k*0.8+0.035)*vec3(0.50,0.78,1.20)*b_*uRec*vAo; } diffuseColor.rgb = k; roughnessFactor = clamp(ru,0.05,1.0); gHe = he; }`;
const RELEVO = `if (gHe != 0.0) { vec3 px = dFdx(-vViewPosition), py = dFdy(-vViewPosition), r1 = cross(py,normal), r2 = cross(normal,px); float de = dot(px,r1), ab_ = max(abs(de),1e-9); vec3 gr = sign(de)*(dFdx(gHe)*r1+dFdy(gHe)*r2)*0.85; /* no contorno, onde a face quase some, o relevo não pode virar a normal */ gr *= min(1.0,0.8*ab_/(length(gr)+1e-12)); normal = normalize(ab_*normal-gr); }`;
/* rosto: cor e relevo gravados em textura (vértices com material + 20); no resto do corpo só contas */
const TEX = { cabeca: 'uniform sampler2D tC,tNo; float gRo = 0.0;', cor: 'gRo = step(19.5,vS); if (gRo > 0.5) diffuseColor.rgb = texture2D(tC,vDet).rgb; vec3 kB = diffuseColor.rgb;', fim: ' if (gRo > 0.5) diffuseColor.rgb = mix(kB,diffuseColor.rgb,0.45)*1.12;', extra: 'if (gRo > 0.5) { vec2 g_ = texture2D(tNo,vDet).rg; g_ = vec2(g_.x*2.0-1.0,1.0-g_.y*2.0); normal = normalize(tf(-vViewPosition,normal,vDet)*vec3(g_,sqrt(max(0.05,1.0-dot(g_,g_))))); }' };
export const massa = (ef, perto, T) => mat({ color: C(1, 1, 1), vertexColors: true, roughness: 0.8, metalness: 0 }, { srf: 1, ef, perto: perto || 0, un: T ? { tC: { value: T.c }, tNo: { value: T.n } } : null, cabeca: (T ? TEX.cabeca : '') + `float gHe = 0.0; const float uBrasa = ${perto ? '1.2' : '1.8'}, uRec = ${perto ? '0.35' : '1.0'};`, cor: T ? TEX.cor + COR + TEX.fim : COR, extra: T ? TEX.extra + RELEVO : RELEVO });
const LIN = new Float32Array(256).map((_, i) => { const c = i / 255; return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; });
function geo(j, a, z) {
  const v = j.nv; let o = z + j.o; const P = new Uint16Array(a, o, v * 4); o += v * 8; const N = new Int8Array(a, o, v * 4); o += v * 4; const K = new Uint8Array(a, o, v * 4); o += v * 4; const D = new Uint16Array(a, o, v * 2); o += v * 4; const g = new THREE.BufferGeometry(), A = (k, x, n, u) => g.setAttribute(k, new THREE.BufferAttribute(x, n, u));
  if (j.osso) { A('skinIndex', new Uint8Array(a, o, v * 4), 4); A('skinWeight', new Uint8Array(a, o + v * 4, v * 4), 4, true); o += v * 8; }
  const p = new Float32Array(v * 3), n = new Int8Array(v * 3), ao = new Uint8Array(v), s = new Uint8Array(v), c = new Uint16Array(v * 3), d = new Float32Array(v * 2);
  for (let i = 0; i < v; i++) { for (let k = 0; k < 3; k++) { p[i * 3 + k] = j.lo[k] + (P[i * 4 + k] / 65535) * (j.hi[k] - j.lo[k]); n[i * 3 + k] = N[i * 4 + k]; c[i * 3 + k] = LIN[K[i * 4 + k]] * 65535; } ao[i] = P[i * 4 + 3] >> 8; s[i] = N[i * 4 + 3]; for (let k = 0; k < 2; k++) d[i * 2 + k] = j.dl[k] + (D[i * 2 + k] / 65535) * (j.dh[k] - j.dl[k]); }
  A('position', p, 3); A('normal', n, 3, true); A('uv1', d, 2); A('aoV', ao, 1, true); A('srf', s, 1); A('color', c, 3, true); g.setIndex(new THREE.BufferAttribute(new (j.big ? Uint32Array : Uint16Array)(a, o, j.ni), 1)); g.boundingSphere = new THREE.Sphere(new V3(0, j.osso ? 1 : 0, 0), 2.2); return g;
}
export async function trazer(id, cheio, soma) {
  const arq = (cheio ? 'b/' : 'm/b/') + id, a = await ler(arq + '.bin', soma), [j, z] = abre(a), G = {}; for (const k in j.malhas) G[k] = geo(j.malhas[k], a, z); let T = null;
  if (j.tex) { const [c, n] = await Promise.all(['c', 'n'].map(async (k) => { const t = new THREE.Texture(await imagem(`${arq}_${k}.webp`, { premultiplyAlpha: 'none' }, soma)); t.flipY = false; t.wrapS = THREE.RepeatWrapping; t.anisotropy = cheio ? 8 : 4; if (k === 'c') t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t; })); T = { c, n }; }
  return { id, j, G, T };
}
/* cópia pronta para animar, com os nomes de osso do jogo; a arma encosta no centro do punho e aponta para onde o polegar aponta */
export function campeao(K) {
  const j = K.j, PAI = j.pai || PAIH, def = j.ossos, pos = Object.fromEntries(def.map((b) => [b[0], b])), bones = {}, list = []; for (const [n, x, y, z] of def) { const b = new THREE.Bone(), q = pos[PAI[n]]; b.name = n; b.position.set(x - (q ? q[1] : 0), y - (q ? q[2] : 0), z - (q ? q[3] : 0)); b.userData.rest = b.position.clone(); bones[n] = b; list.push(b); } for (const n in bones) if (PAI[n]) bones[PAI[n]].add(bones[n]);
  const g = new THREE.Group(), inner = new THREE.Group(); inner.add(bones.root); inner.updateMatrixWorld(true); const sk = new THREE.Skeleton(list), I = new THREE.Matrix4(), u = novoEf(), M = massa(u, 0, K.T), sm = new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false }), mk = (geo, m) => { const o = new THREE.SkinnedMesh(geo, m); o.bind(sk, I); o.frustumCulled = false; inner.add(o); return o; }, mesh = mk(K.G.corpo, M), somb = mk(K.G.somb, sm); mesh.receiveShadow = true; somb.castShadow = true; somb.renderOrder = 9; inner.scale.setScalar(j.escala); g.add(inner);
  if (j.cabo) { const h = pos.haR, pega = new THREE.Group(), add = bones.haR.add.bind(bones.haR); pega.position.set(j.cabo[0] - h[1], j.cabo[1] - h[2], j.cabo[2] - h[3]); pega.quaternion.setFromUnitVectors(new V3(0, 0, 1), new V3(...j.eixo)); add(pega); bones.haR.add = (o) => (o === pega ? add(o) : pega.add(o)); bones.haR.remove = (o) => pega.remove(o); }
  return { g, inner, bones, u, scale: j.escala, kind: j.tipo || 'human', id: K.id, pose: {}, somb, boneco: true, arma: armaMat(u, false), free() { this.arma.dispose(); M.dispose(); sm.dispose(); sk.dispose(); } };
}

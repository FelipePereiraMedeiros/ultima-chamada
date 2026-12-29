/* Pele, olho e fio: como a luz se comporta neles. Três contas no lugar da genérica, escolhidas pela matéria do vértice:
   a pele deixa a luz dar a volta e passar pelas partes finas, o fio brilha ao longo de si, e o resto segue como antes. */
import * as THREE from '../vendor/three.module.min.js';
/* pedra que deixa ver por dentro: duas profundidades de névoa e uma fratura, lidas onde o raio dobrado chegaria. R: raio refratado, e: escala (1/m) */
export const GEMA = `vec3 gema(vec3 c, vec3 p, vec3 R, float nv, float e){ float a = n3((p+R*0.30/e)*e*3.1), b = n3((p+R*0.95/e)*e*1.7+4.0), f = 1.0-smoothstep(0.0,0.10,abs(n3((p+R*0.62/e)*e*1.2+9.0)-0.5)); return c*(0.05+1.15*a*a*nv+1.9*b*b*b)+(c*0.7+0.22*max(c.r,max(c.g,c.b)))*f*(0.15+0.45*nv); } `;
const V3 = THREE.Vector3;
/* cor do que há debaixo da pele: sangue nos vivos, bile, lodo ou frio nos outros */
const ESP = { helsing: [0.62, 0.19, 0.10], morgana: [0.56, 0.17, 0.12], dracula: [0.40, 0.15, 0.17], criatura: [0.34, 0.29, 0.13], noiva: [0.23, 0.20, 0.30], sereia: [0.09, 0.40, 0.33], medusa: [0.27, 0.34, 0.07], lobisomem: [0.55, 0.20, 0.10], goblin: [0.30, 0.36, 0.09], troll: [0.18, 0.24, 0.10], espectro: [0.12, 0.26, 0.34], wyrm: [0.34, 0.14, 0.24], fantasma: [0.58, 0.19, 0.11] };
export const espalha = (id) => ({ value: new V3(...(ESP[id] || [0.30, 0.22, 0.15])) });

export const CARNE = `int gTp = 0; float gSo = 1.0, gFi = 0.0, gMe = 0.5; vec3 gT, gRe; uniform vec3 uEsp; uniform vec4 uOw[2]; uniform vec3 uOd[2];
  vec3 volta(float nl){ vec3 w = uEsp*0.85; return max(vec3(0.0),nl+w)/((1.0+w)*(1.0+w)); }
  float passa(vec3 L, vec3 n, vec3 v){ float k = max(0.0,dot(v,-normalize(L+n*0.35))); return gFi*(k*k*k+0.05); }
  float lobo(vec3 T, vec3 H, float e){ float d = dot(T,H); return smoothstep(-1.0,0.0,d)*pow(max(0.0001,1.0-d*d),e); }`;
/* depois das contas do motor: uma luz com sombra (gSo) sobre cada matéria */
export const RECEBE = `
void RE_Viva( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
  float so = gSo; gSo = 1.0; vec3 L = directLight.direction; float nl = dot(geometryNormal,L);
  if (gTp == 1) { vec3 s = mix(vec3(so),sqrt(vec3(so)),uEsp); s = mix(s,vec3(1.0),smoothstep(0.12,-0.2,nl)*0.55); reflectedLight.directDiffuse += directLight.color*(volta(nl)*s+uEsp*passa(L,geometryNormal,geometryViewDir)*mix(so,1.0,0.7)*2.2)*BRDF_Lambert(material.diffuseColor); reflectedLight.directSpecular += directLight.color*so*saturate(nl)*BRDF_GGX(L,geometryViewDir,geometryNormal,material); }
  else if (gTp == 2) { vec3 H = normalize(L+geometryViewDir), c = directLight.color*so; float e = saturate(nl*0.72+0.28); reflectedLight.directDiffuse += c*e*BRDF_Lambert(material.diffuseColor); e *= gMe; reflectedLight.directSpecular += c*e*(vec3(0.060)*lobo(normalize(gT+geometryNormal*0.10),H,90.0)+gRe*lobo(normalize(gT-geometryNormal*0.16),H,16.0)); }
  else { vec3 e = saturate(nl)*directLight.color*so; reflectedLight.directSpecular += e*BRDF_GGX(L,geometryViewDir,geometryNormal,material); reflectedLight.directDiffuse += e*BRDF_Lambert(material.diffuseColor); }
}
#undef RE_Direct
#define RE_Direct RE_Viva
`;
/* as velas, sem sombra: a mesma ideia, com menos contas */
export const VELAS = (n) => `{ float al = max(0.045,material.roughness*material.roughness), a2 = al*al, k = 1.0/(material.roughness*4.0+2.0); vec3 sd = vec3(0.0), sp = vec3(0.0), T1 = gTp == 2 ? normalize(gT-geometryNormal*0.10) : gT; for (int i = 0; i < ${n}; i++) { vec3 L = uVP[i]-geometryPosition; float d2 = dot(L,L); if (d2 > 121.0) continue; L *= inversesqrt(d2); float w = 1.0-d2*d2/14641.0, nl = dot(geometryNormal,L), e = w*w/max(d2,0.05); vec3 H = normalize(L+geometryViewDir);
    if (gTp == 2) { e *= saturate(nl*0.72+0.28); sd += e; sp += e*lobo(T1,H,14.0); continue; }
    if (gTp == 1) sd += e*(volta(nl)+uEsp*passa(L,geometryNormal,geometryViewDir)*2.2); else sd += e*max(0.0,nl);
    if (nl > 0.0) { e *= nl; float nh = max(0.0,dot(geometryNormal,H)), lh = max(0.1,dot(L,H)), q = nh*nh*(a2-1.0)+1.00001; sp += e*a2*k/(q*q*lh*lh); } }
  reflectedLight.directDiffuse += sd*uVC*material.diffuseColor*RECIPROCAL_PI; reflectedLight.directSpecular += sp*uVC*(gTp == 2 ? (gRe+0.02)*gMe : material.specularColor*RECIPROCAL_PI); }`;

/* onde ficam os olhos: das ilhas de matéria 10, o maior par de bolas. O bojo da córnea diz para onde cada um olha */
export function achaOlhos(p, s, ix, n) {
  const pai = new Int32Array(s.length).fill(-1), raiz = (i) => { while (pai[i] !== i) i = pai[i] = pai[pai[i]]; return i; }, cola = new Map();
  for (let i = 0; i < s.length; i++) if (s[i] === 10) { const k = `${Math.round(p[i * 3] * 5000)},${Math.round(p[i * 3 + 1] * 5000)},${Math.round(p[i * 3 + 2] * 5000)}`; if (cola.has(k)) pai[i] = cola.get(k); else { cola.set(k, i); pai[i] = i; } }
  for (let t = 0; t < n; t += 3) { const a = ix[t]; if (pai[a] < 0 || pai[ix[t + 1]] < 0 || pai[ix[t + 2]] < 0) continue; const r = raiz(a); pai[raiz(ix[t + 1])] = r; pai[raiz(ix[t + 2])] = r; }
  const G = new Map(); for (let i = 0; i < s.length; i++) if (pai[i] >= 0) { const r = raiz(i); if (!G.has(r)) G.set(r, []); G.get(r).push(i); }
  /* esfera que melhor cabe nos pontos (mínimos quadrados) */
  const bola = (l) => { const A = [...Array(4)].map(() => [0, 0, 0, 0, 0]), o = [0, 1, 2].map((k) => l.reduce((q, i) => q + p[i * 3 + k], 0) / l.length); for (const i of l) { const x = p[i * 3] - o[0], y = p[i * 3 + 1] - o[1], z = p[i * 3 + 2] - o[2], v = [x, y, z, 1, x * x + y * y + z * z]; for (let a = 0; a < 4; a++) for (let b = 0; b < 5; b++) A[a][b] += v[a] * v[b]; } for (let a = 0; a < 4; a++) { let m = a; for (let b = a + 1; b < 4; b++) if (Math.abs(A[b][a]) > Math.abs(A[m][a])) m = b; [A[a], A[m]] = [A[m], A[a]]; if (Math.abs(A[a][a]) < 1e-15) return null; for (let b = 0; b < 4; b++) if (b !== a) { const f = A[b][a] / A[a][a]; for (let c = a; c < 5; c++) A[b][c] -= f * A[a][c]; } } const [x, y, z, w] = A.map((q, a) => q[4] / q[a]), c = [x / 2, y / 2, z / 2]; return { c: c.map((v, k) => v + o[k]), R: Math.sqrt(w + c[0] ** 2 + c[1] ** 2 + c[2] ** 2) }; };
  const B = []; for (const l of G.values()) { if (l.length < 24) continue; let e = bola(l), dir = null; if (!e || !(e.R > 0.008 && e.R < 0.05)) continue;
    for (let n = 0; n < 3 && e; n++) { const d = new V3(); let m = 0; for (const i of l) { const v = new V3(p[i * 3] - e.c[0], p[i * 3 + 1] - e.c[1], p[i * 3 + 2] - e.c[2]), r = v.length(); m = Math.max(m, Math.abs(r / e.R - 1)); d.addScaledVector(v, Math.max(0, r / e.R - 1.012) / r); } if (m > 0.16) { dir = null; break; } if (d.lengthSq() < 1e-9) break; dir = d.normalize(); if (n < 2) { const q = l.filter((i) => (p[i * 3] - e.c[0]) * dir.x + (p[i * 3 + 1] - e.c[1]) * dir.y + (p[i * 3 + 2] - e.c[2]) * dir.z < e.R * 0.55); if (q.length < 14) break; e = bola(q); } }
    if (e && dir && e.R > 0.008 && e.R < 0.05) B.push({ ...e, dir, n: l.length }); }
  let me = null; for (const a of B) for (const b of B) if (a.c[0] > 0 && b.c[0] < 0 && Math.abs(a.c[1] - b.c[1]) < 0.03 && Math.abs(a.c[0] + b.c[0]) < 0.03 && (!me || a.n + b.n > me[0].n + me[1].n)) me = [a, b];
  /* quem olha para a frente olha reto: o bojo, em malha leve, erra uns graus. Olho de lado ou duvidoso fica de fora */
  if (!me || me[0].dir.z < 0.5 || me[1].dir.z < 0.5) return null; for (const e of me) if (e.dir.z > 0.85) e.dir.set(0, 0.02, 1).normalize(); return me;
}
/* finura da carne em cada vértice de pele: distância até a superfície do outro lado (orelha, nariz, dedo). Aos pedaços, para não travar */
export async function finura(p, n, s, quais) {
  const L = 0.018, f = new Uint8Array(s.length), H = new Map(), k = (x, y, z) => (((x + 512) << 20) | ((y + 512) << 10) | (z + 512)), l = []; for (let i = 0; i < s.length; i++) if (quais(i)) { l.push(i); const c = k(Math.floor(p[i * 3] / L), Math.floor(p[i * 3 + 1] / L), Math.floor(p[i * 3 + 2] / L)); if (!H.has(c)) H.set(c, []); H.get(c).push(i); }
  let t = performance.now(); for (const i of l) { const x = p[i * 3], y = p[i * 3 + 1], z = p[i * 3 + 2], a = n[i * 3] / 127, b = n[i * 3 + 1] / 127, c = n[i * 3 + 2] / 127, X = Math.floor(x / L), Y = Math.floor(y / L), Z = Math.floor(z / L); let m = L;
    for (let u = -1; u < 2; u++) for (let v = -1; v < 2; v++) for (let w = -1; w < 2; w++) { const g = H.get(k(X + u, Y + v, Z + w)); if (!g) continue; for (const j of g) { const e = (x - p[j * 3]) * a + (y - p[j * 3 + 1]) * b + (z - p[j * 3 + 2]) * c; if (e < 0.0008 || e >= m) continue; if (a * n[j * 3] + b * n[j * 3 + 1] + c * n[j * 3 + 2] > -50) continue; const q = (x - p[j * 3]) ** 2 + (y - p[j * 3 + 1]) ** 2 + (z - p[j * 3 + 2]) ** 2 - e * e; if (q < 0.00005) m = e; } }
    f[i] = 255 * Math.max(0, Math.min(1, (L - m) / (L - 0.004))) ** 1.3; if (performance.now() - t > 8) { await new Promise((r) => setTimeout(r)); t = performance.now(); } }
  return f;
}

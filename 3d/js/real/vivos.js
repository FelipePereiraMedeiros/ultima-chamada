/* Quem anda pela Ópera: o Fantasma esculpido em estilo realista, com o esqueleto do jogo, e uma pele de material
   realista para os que ainda usam o modelo antigo. */
import * as THREE from '../vendor/three.module.min.js';
import { HUMAN } from '../render/rigs.js';
import { charMat } from '../render/materials.js';
import { itemGeo } from '../render/items3d.js';
import { mat, C, V3 } from './mat.js';

/* modelos antigos: cor por vértice, luz e reflexo novos, sem contorno */
const COR = '{ float g = n3(vOb*38.0)*0.6+n3(vOb*120.0)*0.4; diffuseColor.rgb *= 0.62+0.5*g; roughnessFactor = clamp(roughnessFactor+(g-0.5)*0.35,0.1,1.0); }';
export const velho = (u) => mat({ vertexColors: true, color: C(0.62, 0.62, 0.62), roughness: 0.72 }, { cru: 1, ef: u, cor: COR });
/* armas: cada superfície do modelo (metal, ferro, madeira, couro...) vira um material; perto: a que está na sua mão */
const SRF = `{ float id = floor(vS+0.01), ax = fract(vS+0.01); vec3 q = ax < 0.2 ? vOb : ax < 0.45 ? vOb.xzy : vOb.zyx; float a = n3(vec3(q.xy*220.0,q.z*12.0)), b = n3(vec3(q.xy*28.0,q.z*8.0)), c = n3(vOb*46.0), d = n3(vOb*120.0);
  if (id == 1.0) { metalnessFactor = 0.9; float cz = max(diffuseColor.r,max(diffuseColor.g,diffuseColor.b)), sa = cz-min(diffuseColor.r,min(diffuseColor.g,diffuseColor.b)); if (sa < 0.18*cz+0.05) diffuseColor.rgb = mix(diffuseColor.rgb,vec3(0.54,0.55,0.58),0.75)*mix(1.0,0.66,smoothstep(0.62,0.9,c)); roughnessFactor = 0.24+0.10*a+0.16*smoothstep(0.45,0.85,b)+0.16*smoothstep(0.62,0.85,c); }
  else if (id == 2.0) { metalnessFactor = 0.85; diffuseColor.rgb = mix(diffuseColor.rgb,vec3(0.17,0.16,0.155),0.5)*(0.7+0.6*c); roughnessFactor = 0.42+0.3*c; }
  else if (id == 11.0) { float g = smoothstep(0.4,0.62,n3(vOb*21.0)*0.6+n3(vOb*62.0)*0.4); metalnessFactor = 0.8*(1.0-g); diffuseColor.rgb = mix(diffuseColor.rgb,mix(vec3(0.06,0.022,0.010),vec3(0.17,0.062,0.022),d),g); roughnessFactor = 0.45+0.45*g; }
  else if (id == 3.0) { float g = n3(vec3(q.xy*60.0,q.z*4.0)), h = n3(vec3(q.xy*170.0,q.z*9.0)); diffuseColor.rgb *= 0.35+0.55*g+0.25*h; roughnessFactor = 0.42+0.3*(1.0-g); }
  else if (id == 4.0) { diffuseColor.rgb *= 0.45+0.35*d+0.3*c; roughnessFactor = 0.5+0.25*d; } else if (id == 5.0) { diffuseColor.rgb *= 0.6+0.4*d; roughnessFactor = 0.95; }
  else if (id == 6.0) { diffuseColor.rgb *= mix(vec3(0.55,0.42,0.28),vec3(1.0),smoothstep(0.1,0.6,b)); roughnessFactor = 0.45; } else if (id == 7.0) { diffuseColor.rgb *= 0.45+0.7*c*d+0.2*b; roughnessFactor = 0.85; }
  else if (id == 8.0) { roughnessFactor = 0.05; diffuseColor.rgb *= 0.6; } else if (id == 9.0) { roughnessFactor = 0.06; diffuseColor.rgb *= 0.7; totalEmissiveRadiance += diffuseColor.rgb*0.35; } else if (id == 12.0) { roughnessFactor = 0.25+0.3*c; } else { diffuseColor.rgb *= 0.75; roughnessFactor = 0.6+0.2*c; } }`;
export const armaMat = (u, perto) => mat({ vertexColors: true, metalness: 1, roughness: 1, side: 0 }, { cru: 1, srf: 1, ef: u, perto: perto ? 0.06 : 0, extra: SRF });
/* cabo afinado para caber no punho fechado: só a parte que a mão cobre */
const finas = {}; export function cabo(id) { if (finas[id]) return finas[id]; const g = itemGeo(id).clone(), p = g.attributes.position, lim = 0.0118; for (let i = 0; i < p.count; i++) { const z = p.getZ(i), r = Math.hypot(p.getX(i), p.getY(i)); if (z < -0.085 || z > 0.058 || r > 0.045 || r <= lim) continue; const t = Math.min(1, Math.min(z + 0.085, 0.058 - z) / 0.012), k = 1 + (Math.max(lim, lim + (r - lim) * 0.12) / r - 1) * t; p.setX(i, p.getX(i) * k); p.setY(i, p.getY(i) * k); } return (finas[id] = g); }

/* o Fantasma: ossos com os mesmos nomes do jogo, então toda a animação que já existe serve nele */
export function fantasma(A, cheio) {
  const J = A.G.fantasma.j, G = A.G.fantasma, def = J.ossos, pai = Object.fromEntries(HUMAN.map((b) => [b[0], b[1]])), pos = Object.fromEntries(def.map((b) => [b[0], b])), bones = {}, list = [];
  for (const [n, x, y, z] of def) { const b = new THREE.Bone(), q = pos[pai[n]]; b.name = n; b.position.set(x - (q ? q[1] : 0), y - (q ? q[2] : 0), z - (q ? q[3] : 0)); b.userData.rest = b.position.clone(); bones[n] = b; list.push(b); } for (const n in bones) if (pai[n]) bones[pai[n]].add(bones[n]);
  const g = new THREE.Group(), inner = new THREE.Group(); inner.add(bones.root); inner.updateMatrixWorld(true); const sk = new THREE.Skeleton(list), I = new THREE.Matrix4(), mk = (geo, m) => { const o = new THREE.SkinnedMesh(geo, m); o.bind(sk, I); o.frustumCulled = false; inner.add(o); return o; }, mesh = mk(cheio ? G.cheia : G.leve, G.m.map((k) => A.M[k])), somb = mk(G.somb, new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false })); mesh.receiveShadow = true; somb.castShadow = true; somb.renderOrder = 9; g.add(inner);
  /* a arma encosta no centro do punho fechado, apontando para onde o polegar aponta */
  const h = pos.haR, pega = new THREE.Group(), add = bones.haR.add.bind(bones.haR); pega.position.set(J.cabo[0] - h[1], J.cabo[1] - h[2], J.cabo[2] - h[3]); pega.quaternion.setFromUnitVectors(new V3(0, 0, 1), new V3(...J.eixo)); add(pega); bones.haR.add = (o) => (o === pega ? add(o) : pega.add(o)); bones.haR.remove = (o) => pega.remove(o);
  const dm = charMat(), u = A.ef; u.uGhost.value = 1; u.uStone.value = u.uFlash.value = 0; u.uTint.value.setRGB(0, 0, 0); return { g, inner, bones, mesh, line: null, mat: dm, u, lu: null, scale: 1.03, kind: 'human', id: 'fantasma', pose: {}, somb, novo: true, free: () => { dm.dispose(); sk.dispose(); } };
}

/* Personagens prontos para a cena: junta esqueleto, malha esculpida, material e contorno.
   As malhas são montadas uma vez por nível de detalhe e reaproveitadas por todas as cópias. */
import * as THREE from '../vendor/three.module.min.js';
import { Kit } from './kit.js';
import { charMat, outlineMat } from './materials.js';
import { HUMAN, BEAST, SPIDER } from './rigs.js';
import { setDetail } from './sculpt.js';
import { HERO } from './heroes3d.js';
import { MONSTER } from './monsters.js';
/* densidade de malha: `near` para retrato e escolha do campeão, `far` para fileira do menu e partida */
export const LOD = { near: 0.85, far: 0.4 };
const SCALE = { criatura: 1.17, lobisomem: 1.09, sereia: 0.98, helsing: 1.02, medusa: 1.0, morgana: 0.98, noiva: 0.98, mumia: 1, dracula: 1.05, fantasma: 1.02 };


/* troca a malha de um campeão sem mexer no esqueleto, na pose ou na arma */
export function setLod(c, det) { const { geo } = geoFor(c.id, false, det); if (c.mesh.geometry !== geo) { c.mesh.geometry = geo; c.line.geometry = geo.userData.line; } }
const geos = {};
function geoFor(id, mon, det) {
  if (mon) det = Math.min(1, det * 1.15);
  const at = `${id}@${det}`; if (geos[at]) return geos[at]; setDetail(det);
  const def = mon ? MONSTER[id][0] : HUMAN, k = new Kit();
  k.bones = {}; def.forEach((b, i) => (k.bones[b[0]] = i));
  (mon ? MONSTER[id][2] : HERO[id])(k);
  return (geos[at] = { geo: k.build(true), def, scale: mon ? MONSTER[id][1] : SCALE[id] || 1 });
}
export function makeChar(id, mon = false, det = LOD.far) {
  const { geo, def, scale } = geoFor(id, mon, det), bones = {}, list = [];
  for (const [n, p, x, y, z] of def) { const b = new THREE.Bone(); b.name = n; const q = p ? def.find((d) => d[0] === p) : null; b.position.set(x - (q ? q[2] : 0), y - (q ? q[3] : 0), z - (q ? q[4] : 0)); b.userData.rest = b.position.clone(); if (p) bones[p].add(b); bones[n] = b; list.push(b); }
  /* estilo realista: cabeça e corpo em proporção de gente */
  if (Kit.real && def === HUMAN) { const f = { criatura: 0.8, lobisomem: 0.86, medusa: 0.8 }[id] || 0.76; bones.head.scale.setScalar(f); for (const s of 'RL') { bones['ul' + s].scale.set(0.94, 1, 0.94); bones['ha' + s].scale.setScalar(0.88); } }
  const mat = charMat(), mesh = new THREE.SkinnedMesh(geo, mat), g = new THREE.Group(), inner = new THREE.Group();
  inner.add(bones.root); inner.updateMatrixWorld(true);
  const sk = new THREE.Skeleton(list);
  mesh.bind(sk, new THREE.Matrix4()); mesh.castShadow = true; mesh.receiveShadow = true; mesh.frustumCulled = false; inner.add(mesh);
  const om = outlineMat(0.0115 / Math.sqrt(scale)), line = new THREE.SkinnedMesh(geo.userData.line, om); line.bind(sk, new THREE.Matrix4()); line.frustumCulled = false; inner.add(line);
  inner.scale.setScalar(scale); g.add(inner);
  return { g, inner, bones, mesh, line, mat, u: mat.userData.u, lu: line.material.userData.u, scale, kind: def === HUMAN ? 'human' : def === BEAST ? 'beast' : def === SPIDER ? 'spider' : 'serpent', id, pose: {}, free: () => { mat.dispose(); line.material.dispose(); sk.dispose(); } };
}
export const HERO_KEYS = Object.keys(HERO), MON_KEYS = Object.keys(MONSTER);

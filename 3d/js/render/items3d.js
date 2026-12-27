/* Porta de entrada dos itens: malha pronta de cada um, arma na mão e item solto. Os ícones da interface são uma folha pronta
   (real3d/icones.webp), refeita por fontes3d/assar/ quando um item muda. */
import * as THREE from '../vendor/three.module.min.js';
import { ItemKit } from './itemkit.js';
import { WEAPON, BRILHO } from './weapons3d.js';
import { GOOD } from './goods3d.js';

/* material dos itens soltos; a tela do jogador o cria */
export const SOLTO = { mat: null };
const cache = {};
export function itemGeo(id) { if (cache[id]) return cache[id]; const k = new ItemKit(); (WEAPON[id] || GOOD[id])(k); return (cache[id] = k.build()); }
export const glowOf = (id) => BRILHO[id] || 0;
/* item solto: centrado, com raio 0.5; armas de haste vêm inteiras */
export function makeItem(id) {
  const geo = itemGeo(id), s = geo.boundingSphere, m = new THREE.Mesh(geo, SOLTO.mat), g = new THREE.Group(), o = new THREE.Group(); m.position.copy(s.center).multiplyScalar(-1); m.castShadow = true; g.add(m); g.scale.setScalar(0.5 / s.radius); o.add(g); o.userData.id = id; return o;
}

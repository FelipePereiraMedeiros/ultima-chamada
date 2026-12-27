/* As suas mãos: fechadas no cabo, com a palma atrás e os dedos na frente. O giro de cada golpe continua vindo da
   tela do jogo; aqui só se define a pegada, a luva de cada amaldiçoado e onde nasce a chama da tocha. */
import * as THREE from '../vendor/three.module.min.js';
import { C, V3, mat } from './mat.js';
import { armaMat, cabo } from './vivos.js';
import { tochaFogo, halo } from './salao.js';
const PI = Math.PI, base = (z, y) => { const Z = new V3(...z).normalize(), Y = new V3(...y).addScaledVector(Z, -new V3(...y).dot(Z)).normalize(), X = new V3().crossVectors(Y, Z); return new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(X, Y, Z)); };
/* direção da arma na tela, por tipo: para cima e um pouco para dentro; hastes mais em pé */
const RUMO = { espada: [-0.2, 0.92, -0.36], adaga: [-0.22, 0.88, -0.44], machado: [-0.16, 0.95, -0.3], martelo: [-0.14, 0.96, -0.26], lanca: [-0.2, 0.9, -0.4], cajado: [-0.05, 0.99, -0.14], arco: [0.12, 0.98, -0.1] }, GIRO = { espada: -0.14, adaga: -0.14, machado: -0.1, martelo: 0, lanca: -0.14, cajado: 0, arco: 1.35 }, DT = -0.1;
export class Maos {
  constructor(A) { this.A = A; this.dir = new THREE.Group(); this.esq = new THREE.Group(); this.lu = {}; this.u = { uFlash: { value: 0 }, uFlashCol: { value: new THREE.Color(0xffffff) }, uStone: { value: 0 }, uGhost: { value: 1 }, uTint: { value: new THREE.Color(0, 0, 0) } }; this.am = armaMat(this.u, true); this.fogo = tochaFogo(0.22, 0.36); this.hl = halo(1.1, C(1, 0.42, 0.1), 0.34); this.ponta = new V3(0, 0, 0.5); }
  /* couro e tecido na cor de cada um */
  luvas(key, cor) { if (this.lu[key]) return this.lu[key]; const M = this.A.M, k = (h, f, mi) => { const c = new THREE.Color(h), m = Math.max(c.r, c.g, c.b, 0.001); return c.multiplyScalar(Math.min(1, mi / m) * f); }, cl = (m, c) => { const n = m.clone(); n.color.copy(c); n.onBeforeCompile = m.onBeforeCompile; n.customProgramCacheKey = m.customProgramCacheKey; return n; }; const pele = k(cor[0], 1, 0.10), manga = k(cor[1], 1, key === 'fantasma' ? 0.035 : 0.07), aro = k(cor[2], 1, 0.075); pele.lerp(C(0.085, 0.039, 0.021), key === 'fantasma' || key === 'helsing' ? 0.55 : 0.12); aro.lerp(C(0.075, 0.035, 0.018), 0.2); return (this.lu[key] = { luva: cl(M.luva, pele), pano: cl(M.pano, manga), punho: cl(M.punho, aro) }); }
  malha(nome, lv) { const G = this.A.G[nome], o = new THREE.Mesh(G.cheia, G.m.map((k) => (lv && lv[k]) || this.A.M[k === 'folha' ? 'ourom' : k])); o.rotation.x = PI / 2; o.frustumCulled = false; return o; }
  veste(id, wt, key, cor) {
    const lv = this.luvas(key, cor), D = this.dir, E = this.esq; D.clear(); E.clear(); D.add(this.malha('mao_d', lv)); D.quaternion.copy(base(RUMO[wt] || RUMO.espada, [0.68, -0.58, 0.44])); this.arma = null; this.arco = wt === 'arco'; this.luz = !this.arco;
    if (id) { const g = new THREE.Group(); if (id === 'lamina_prata') g.add(this.malha('espada')); else { const m = new THREE.Mesh(cabo(id), this.am); m.frustumCulled = false; m.scale.setScalar(wt === 'lanca' || wt === 'cajado' ? 0.8 : wt === 'arco' ? 0.8 : 0.96); g.add(m); } g.rotation.z = GIRO[wt] || 0; D.add(g); this.arma = g; }
    if (this.luz) { E.add(this.malha('mao_e', lv)); const t = this.malha('tocha'); t.position.z = DT; this.fogo.position.set(0, 0, 0.42 + DT); this.hl.position.set(0, 0, 0.55 + DT); E.add(t, this.fogo, this.hl); E.quaternion.copy(base([0.02, 0.95, -0.24], [-0.68, -0.58, 0.44])); } this.semArma = !id;
    /* o que está a um palmo do olho vai primeiro à placa: o cenário atrás das mãos nem chega a ser pintado */
    for (const g of [D, E]) g.traverse((o) => { if (o.isMesh && !o.material.transparent) o.renderOrder = -1; });
  }
}

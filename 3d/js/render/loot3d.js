/* Itens de verdade no mundo: o que sobrou num baú aberto, o que alguém deixou cair, a relíquia no pedestal,
   as suas armadilhas; e os que passam diante dos olhos quando você acha, forja ou come. Só mostra o que já está à vista:
   recipiente fechado continua segredo. */
import * as THREE from '../vendor/three.module.min.js';
import { ITEMS } from '../core/data.js';
import { GS, CELL, DX, DY } from '../core/maps.js';
import { clamp, lerp, smooth } from '../core/util.js';
import { makeItem } from './items3d.js';

const V3 = THREE.Vector3, COR = [0xd8d0b8, 0x6ed682, 0x56aaff, 0xbe78ff, 0xffb232], ease = (t) => t * t * (3 - 2 * t), MAX = 14;
const halo = () => { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,255,255,.95)'); g.addColorStop(0.35, 'rgba(255,255,255,.4)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); };
export class Loot {
  constructor(scene, fx) {
    this.scene = scene; this.fx = fx; this.g = new THREE.Group(); scene.add(this.g); this.sets = new Map(); this.fly = []; const t = halo(); this.pl = new THREE.PlaneGeometry(1, 1);
    this.disc = COR.map((c) => new THREE.MeshBasicMaterial({ map: t, color: c, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0.55, fog: false, toneMapped: false }));
    const rc = document.createElement('canvas'); rc.width = 32; rc.height = 128; const x = rc.getContext('2d'), im = x.createImageData(32, 128); for (let j = 0; j < 128; j++) for (let i = 0; i < 32; i++) { const a = Math.exp(-(((i - 15.5) / 7) ** 2)) * (j / 127) ** 1.6, k = (j * 32 + i) * 4; im.data[k] = im.data[k + 1] = im.data[k + 2] = 255; im.data[k + 3] = a * 255; } x.putImageData(im, 0, 0); const rt = new THREE.CanvasTexture(rc);
    this.beam = COR.map((c) => new THREE.MeshBasicMaterial({ map: rt, color: c, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0.34, fog: false, toneMapped: false }));
  }
  clear() { this.g.clear(); this.sets.clear(); for (const f of this.fly) this.scene.remove(f.o); this.fly = []; }
  /* um monte: itens em leque, do mais raro ao mais comum */
  pile(ids, x, z, o = {}) {
    const g = new THREE.Group(), l = ids.slice().sort((a, b) => ITEMS[b].r - ITEMS[a].r).filter((v, i, a) => a.indexOf(v) === i).slice(0, o.max ?? 5), n = l.length, top = ITEMS[l[0]].r, w = Math.min(0.64, 1.7 / n); g.position.set(x, 0, z);
    l.forEach((id, i) => { const m = makeItem(id), arma = ITEMS[id].t === 'arma', s = (o.s ?? 0.68) * (arma ? 1.75 : 1); m.scale.setScalar(s); m.userData = { id, i, u: n > 1 ? (i % 2 ? 1 : -1) * Math.ceil(i / 2) * w : 0, y: (o.y ?? 0.62) + (arma ? 0.2 : 0) + (i % 2) * 0.05, arma }; g.add(m); });
    const d = new THREE.Mesh(this.pl, this.disc[top]); d.rotation.x = -Math.PI / 2; d.position.y = (o.chao ?? 0.05) + 0.01; d.scale.setScalar(1.3 + n * 0.12); d.renderOrder = 2; g.add(d); if (top >= 2) { const b = new THREE.Mesh(this.pl, this.beam[top]); b.scale.set(0.75, 1.9 + top * 0.25, 1); b.position.y = b.scale.y / 2; b.renderOrder = 3; g.add(b); g.userData.b = b; } g.userData.r = top; return g;
  }
  sync(S, reg, me) {
    const want = new Map(); for (const b of S.boxes) { if (b.reg !== reg || !b.items.length || (!b.open && b.k !== 'espolio' && b.k !== 'reliquia')) continue; want.set('b' + b.id + b.items.join(), b); } for (const t of S.traps) if (t.reg === reg && t.by === me.id) want.set('t' + t.c + t.id, t);
    for (const [k, g] of this.sets) if (!want.has(k)) { this.g.remove(g); this.sets.delete(k); }
    for (const [k, b] of want) { if (this.sets.has(k) || this.sets.size >= MAX) continue; const x = (b.c % GS) * CELL, z = ((b.c / GS) | 0) * CELL; let g; if (k[0] === 't') { g = new THREE.Group(); const m = makeItem(b.id); m.scale.setScalar(0.95); m.position.y = 0.2; m.rotation.x = 0.3; g.add(m); g.position.set(x, 0, z); g.userData.quieto = 1; } else if (b.k === 'reliquia') g = this.pile(b.items, x + 0.5, z + 0.55, { y: 1.5, s: 0.8, max: 1, chao: 0.86 }); else if (b.k === 'espolio') g = this.pile(b.items, x + 0.5, z + 0.55, { y: 0.98 }); else g = this.pile(b.items, x + DX[b.d] * 0.72, z + DY[b.d] * 0.72, { y: 0.78, max: 3 }); g.userData.c = b.c; this.sets.set(k, g); this.g.add(g); }
  }
  /* item que cruza a tela: sai de `de`, para diante dos olhos e some em `ate` ('bolsa' ou 'boca') */
  show(id, de, { atraso = 0, para = 0.3, ate = 'bolsa', lado = 0, s = 0.3 } = {}) { if (this.fly.length > 7) return; const o = makeItem(id), arma = ITEMS[id].t === 'arma'; o.visible = false; o.traverse((m) => { m.castShadow = false; }); this.scene.add(o); this.fly.push({ o, de: de && de.clone(), t: -atraso, para, ate, lado, s: s * (arma ? 1.5 : 1), arma, r: ITEMS[id].r }); }
  update(dt, T, cam, lit, calm) {
    const pt = cam.aspect < 1 ? 0.68 : 1, p = cam.position, R = new V3(1, 0, 0).applyQuaternion(cam.quaternion), U = new V3(0, 1, 0).applyQuaternion(cam.quaternion), F = new V3(0, 0, -1).applyQuaternion(cam.quaternion), P = (f, r, u) => p.clone().addScaledVector(F, f).addScaledVector(R, r).addScaledVector(U, u);
    for (const g of this.sets.values()) { const d = Math.hypot(g.position.x - p.x, g.position.z - p.z), on = d < 15 && (!lit || lit.has(g.userData.c)); g.visible = on; if (!on || g.userData.quieto) continue; const a = Math.atan2(p.x - g.position.x, p.z - g.position.z), k = smooth(0.35, 1.3, d); g.rotation.y = a; for (const m of g.children) { const q = m.userData; if (!q.id) continue; m.position.set(q.u, q.y + (calm ? 0 : Math.sin(T * 1.9 + q.i * 1.7) * 0.035), Math.abs(q.u) * -0.25); q.arma ? m.rotation.set(0.1, 1.2 + (calm ? 0 : Math.sin(T * 0.9 + q.i) * 0.3), 1.0, 'ZXY') : m.rotation.set(0.15, calm ? 0 : Math.sin(T * 0.9 + q.i) * 0.55, 0, 'ZXY'); m.visible = k > 0.05; } if (g.userData.b) g.userData.b.visible = k > 0.5; if (g.userData.r > 1 && Math.random() < dt * (1 + g.userData.r)) this.fx.burst(1, g.position.x + (Math.random() - 0.5) * 0.7, 0.3, g.position.z + (Math.random() - 0.5) * 0.7, { c: COR[g.userData.r], v: 0.1, up: 0.8, r: 0.05, size: 0.05, life: 1.4, grav: 0.1 }); }
    this.fly = this.fly.filter((f) => { f.t += dt; if (f.t < 0) return true; const e1 = 0.26, e2 = e1 + f.para, e3 = e2 + 0.24; if (f.t >= e3) { this.scene.remove(f.o); return false; } f.o.visible = true; const meio = f.ate === 'boca' ? P(0.62, -0.1, -0.16) : P(1.75, f.lado * pt * 1.6 + 0.12, -0.1) /* longe da tocha, senão estoura em branco */, fim = f.ate === 'boca' ? P(0.3, 0, -0.2) : P(0.6, 0.42, -0.62), de = f.de || P(0.6, 0.36, -0.6); let s = f.s * (pt < 1 ? 0.85 : 1) * (f.ate === 'boca' ? 1 : 1.55); if (f.t < e1) { const k = ease(f.t / e1); f.o.position.lerpVectors(de, meio, k); f.o.position.y += Math.sin(k * Math.PI) * 0.12; s *= lerp(0.5, 1, k); } else if (f.t < e2) { f.o.position.copy(meio); s *= 1 + 0.1 * Math.exp(-(f.t - e1) * 9); } else { const k = ease((f.t - e2) / (e3 - e2)); f.o.position.lerpVectors(meio, fim, k); s *= lerp(1, 0.3, k); }
      f.o.scale.setScalar(s); f.o.quaternion.copy(cam.quaternion); if (f.arma) { f.o.rotateZ(0.75); f.o.rotateY(1.25 + Math.sin(f.t * 3) * 0.3); } else { f.o.rotateX(0.25); f.o.rotateY(calm ? -0.3 : -0.9 + clamp(f.t / e2, 0, 1) * 1.1); } if (f.r > 1 && Math.random() < dt * 26) this.fx.burst(1, f.o.position.x, f.o.position.y, f.o.position.z, { c: COR[f.r], v: 0.35, up: 0.3, r: 0.08, h: 0, size: 0.022, life: 0.5, grav: 0 }); return true; });
  }
}

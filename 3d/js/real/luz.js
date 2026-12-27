/* Fotografa o lugar em volta e transforma a foto em reflexo e luz ambiente. */
import * as THREE from '../vendor/three.module.min.js';
import { V3, SH, C } from './mat.js';
const PI = Math.PI, H = THREE.DataUtils.fromHalfFloat;
/* luz difusa resumida em nove cores */
function harmonicos(r, rt) {
  const n = rt.width, d = new Uint16Array(n * n * 4), K = [...Array(9)].map(() => new V3()), bs = [0, 0, 0, 0, 0, 0, 0, 0, 0], v = new V3(); let W = 0;
  for (let f = 0; f < 6; f++) { r.readRenderTargetPixels(rt, 0, 0, n, n, d, f); for (let y = 0; y < n; y += 2) for (let x = 0; x < n; x += 2) { const i = (y * n + x) * 4, a = -(1 - ((x + 0.5) * 2) / n), b = 1 - ((y + 0.5) * 2) / n; [() => v.set(1, b, -a), () => v.set(-1, b, a), () => v.set(a, 1, -b), () => v.set(a, -1, b), () => v.set(a, b, 1), () => v.set(-a, b, -1)][f](); const l = v.lengthSq(), w = 4 / (Math.sqrt(l) * l), c = [H(d[i]), H(d[i + 1]), H(d[i + 2])]; if (!(c[0] + c[1] + c[2] < 1e4)) continue; W += w; THREE.SphericalHarmonics3.getBasisAt(v.normalize(), bs); for (let j = 0; j < 9; j++) { K[j].x += bs[j] * c[0] * w; K[j].y += bs[j] * c[1] * w; K[j].z += bs[j] * c[2] * w; } } }
  return K.map((k) => k.multiplyScalar((4 * PI) / W));
}
export const usaLuz = (S, foto, forca) => { S.environment = foto.env; S.environmentIntensity = forca; foto.sh.forEach((v, i) => SH.value[i].copy(v)); };
/* fica: o que deve aparecer na foto; o resto da cena some por um instante. voltas: quantas vezes a luz rebate.
   Vem aos pedaços (uma face por passo) para não travar a tela: monta() prepara a cena antes de cada passo e devolve quem a desfaz,
   e entre um passo e outro tudo fica como estava. sombraCada: refaz a sombra a cada face, quando há quadros desenhados no meio */
const PMS = new WeakMap();
export function* aosPoucos(r, S, fica, pos, voltas = 2, monta = () => () => {}, sombraCada = () => false) {
  let pm = PMS.get(r); if (!pm) PMS.set(r, (pm = new THREE.PMREMGenerator(r)));
  const rt = new THREE.WebGLCubeRenderTarget(128, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }), cc = new THREE.CubeCamera(0.05, 95, rt), foto = { env: null, sh: null }; cc.position.copy(pos); cc.coordinateSystem = r.coordinateSystem; cc.updateCoordinateSystem(); cc.updateMatrixWorld(true);
  const face = (f) => {
    const volta = monta(), viz = S.children.filter((o) => !fica.has(o) && o.visible), au = r.shadowMap.autoUpdate, env = S.environment, forca = S.environmentIntensity, sh = SH.value.map((v) => v.clone()), alvo = r.getRenderTarget(); viz.forEach((o) => (o.visible = false)); r.shadowMap.autoUpdate = false; if (sombraCada() || (!foto.env && f === 0)) r.shadowMap.needsUpdate = true;
    if (foto.env) usaLuz(S, foto, 1); else { S.environment = null; SH.value.forEach((v) => v.set(0, 0, 0)); }
    rt.texture.generateMipmaps = f === 5; r.setRenderTarget(rt, f); r.render(S, cc.children[f]); r.setRenderTarget(alvo);
    S.environment = env; S.environmentIntensity = forca; sh.forEach((v, i) => SH.value[i].copy(v)); r.shadowMap.autoUpdate = au; viz.forEach((o) => (o.visible = true)); volta();
  };
  try { for (let i = 0; i < voltas; i++) { for (let f = 0; f < 6; f++) { face(f); yield; } const velha = foto.env; foto.env = pm.fromCubemap(rt.texture).texture; foto.sh = harmonicos(r, rt); if (velha) velha.dispose(); if (i < voltas - 1) yield; } } finally { rt.dispose(); }
  return foto;
}
export function retrata(r, S, fica, pos, voltas = 2) { const it = aosPoucos(r, S, fica, pos, voltas); let s; while (!(s = it.next()).done); usaLuz(S, s.value, 1); return s.value; }
/* estúdio neutro para retratos e ícones */
export function estudio(r) {
  const s = new THREE.Scene(), cx = (x, y, z, w, h, c, k) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: c.multiplyScalar(k), side: 2 })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); }; s.background = C(0.05, 0.05, 0.065); cx(-4, 4, 4, 4, 4, C(1, 0.86, 0.7), 9); cx(5, 1, -3, 3, 6, C(0.5, 0.68, 1), 6); cx(4, 0, 5, 1.5, 5, C(1, 0.95, 0.9), 2.2); cx(0, -5, 0, 9, 9, C(0.5, 0.38, 0.3), 0.35); return retrata(r, s, new Set(s.children), new V3(), 1);
}

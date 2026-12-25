/* A ilha: relevo, objetos, colisão, estradas e pontos de interesse.
   É sempre a mesma (semente fixa); o que muda a cada partida é o que há dentro dela.
   Não depende do desenho: a simulação e os testes usam este módulo sozinho. */
import { noise, fbm, smooth, clamp, rngOf, TAU } from './util.js';
import { makeNav } from './nav.js';

export const RS = 46, N = 208;
export const center = (i) => ({ x: (i % 4) * RS - 69, z: Math.floor(i / 4) * RS - 69 });
export const neighbors = (i) => {
  const r = Math.floor(i / 4), c = i % 4, o = [];
  if (r > 0) o.push(i - 4); if (r < 3) o.push(i + 4); if (c > 0) o.push(i - 1); if (c < 3) o.push(i + 1);
  return o;
};
export function regionAt(x, z) {
  const wx = x + (noise(x * 0.07 + 40, z * 0.07) - 0.5) * 10, wz = z + (noise(x * 0.07, z * 0.07 + 80) - 0.5) * 10;
  return clamp(Math.floor((wz + 92) / RS), 0, 3) * 4 + clamp(Math.floor((wx + 92) / RS), 0, 3);
}
/* Distância normalizada até a costa: <1 é terra */
export function coast(x, z) {
  const a = Math.atan2(z, x), w = 0.05 * Math.sin(a * 5 + 1) + 0.04 * Math.sin(a * 9 + 4) + (noise(x * 0.09 + 11, z * 0.09 + 5) - 0.5) * 0.09;
  return Math.pow(Math.pow(Math.abs(x) / 97, 5) + Math.pow(Math.abs(z) / 97, 5), 0.2) + w * 0.7;
}
export const LAKE = { x: 23, z: -26, r: 12.5 };
export const PIT = { x: 77, z: 75, r: 9 };
export function height(x, z) {
  const d = coast(x, z);
  let h = d > 1 ? -Math.min(4, (d - 1) * 34) : 1.15 * smooth(1, 0.955, d);
  if (d > 1.12) return h;
  const land = smooth(1, 0.93, d);
  h += (fbm(x * 0.045, z * 0.045) - 0.42) * 1.5 * land;
  // lago
  const dl = Math.hypot(x - LAKE.x, z - LAKE.z) + (noise(x * 0.16, z * 0.16) - 0.5) * 4;
  h -= 2.6 * smooth(LAKE.r + 2.5, LAKE.r - 3.5, dl);
  const r = regionAt(x, z), c = center(r), lx = x - c.x, lz = z - c.z;
  if (r === 8) h -= 1.5 * smooth(0.56, 0.68, noise(x * 0.13 + 3, z * 0.13)) * smooth(24, 18, Math.max(Math.abs(lx), Math.abs(lz)));
  if (r === 14) h += (Math.sin(x * 0.33 + Math.sin(z * 0.16) * 2) * 0.5 + 0.5) * 0.55 * smooth(23, 17, Math.max(Math.abs(lx), Math.abs(lz)));
  if (r === 7) { const q = lx - lz * 0.5; h += 2.2 * smooth(17, 18.2, q) + 2.2 * smooth(22, 23.2, q); }
  if (r === 3) h += 0.8 * smooth(22, 15, Math.max(Math.abs(lx), Math.abs(lz)));
  const dp = Math.hypot(x - PIT.x, z - PIT.z) + (noise(x * 0.3, z * 0.3) - 0.5) * 2.4;
  h -= 9 * smooth(PIT.r + 0.6, PIT.r - 1.6, dp);
  return h;
}

/* Corpo de colisão por tipo de objeto: círculos {r} ou caixas {w,d} (meias medidas), com deslocamento opcional.
   t: alto o bastante para barrar projéteis */
const C = {
  rocha: [{ r: 1.05, t: 1 }], rochedo: [{ r: 2.1, t: 1 }], pedrinha: [], navio: [{ w: 2.6, d: 7.2, t: 1 }], farol: [{ r: 2.6, t: 1 }], mastro: [{ r: 0.4 }],
  casa: [{ w: 3.1, d: 2.5, t: 1 }], poco: [{ r: 1.25 }], archote: [{ r: 0.22 }], cerca: [{ w: 1.6, d: 0.16 }], carroca: [{ w: 1.1, d: 1.8, t: 1 }], fogueira: [{ r: 0.8 }],
  moinho: [{ r: 2.8, t: 1 }], menir: [{ r: 0.75, t: 1 }], feno: [{ r: 1.05, t: 1 }], seca: [{ r: 0.42, t: 1 }],
  torre: [{ r: 2.5, t: 1 }], muralha: [{ w: 4, d: 0.8, t: 1 }], fortaleza: [{ w: 5.6, d: 3.4, t: 1 }], mesa: [{ w: 1, d: 3.4 }],
  tenda: [{ r: 4.6, t: 1 }], tendinha: [{ r: 1.9, t: 1 }], roda: [{ w: 3.8, d: 1, t: 1 }], jaula: [{ w: 1.15, d: 1.15, t: 1 }], poste: [{ r: 0.2 }],
  pinheiro: [{ r: 0.5, t: 1 }], carvalho: [{ r: 0.6, t: 1 }], tronco: [{ w: 2, d: 0.42 }], cogumelao: [{ r: 0.45 }], salgueiro: [{ r: 0.6, t: 1 }], cipreste: [{ r: 0.7, t: 1 }],
  pier: [], barco: [{ w: 0.7, d: 1.6 }], arco: [{ r: 0.75, x: -2.2, t: 1 }, { r: 0.75, x: 2.2, t: 1 }],
  guindaste: [{ w: 1.3, d: 1.3, t: 1 }], vagoneta: [{ w: 0.8, d: 1.1 }], trilho: [], veio: [{ r: 1.3, t: 1 }], andaime: [{ w: 2.4, d: 1, t: 1 }],
  palafita: [{ w: 2.6, d: 2.3, t: 1 }], mangue: [{ r: 0.75, t: 1 }], passarela: [],
  coluna: [{ r: 0.55, t: 1 }], colunaq: [{ r: 0.6 }], cella: [{ w: 3.4, d: 2.6, t: 1 }], estatua: [{ r: 0.62, t: 1 }], frontao: [{ w: 2.4, d: 0.8 }], oliveira: [{ r: 0.55, t: 1 }],
  lab: [{ w: 4.4, d: 3.6, t: 1 }], bobina: [{ r: 0.85, t: 1 }], caldeira: [{ r: 1.25, t: 1 }], maca: [{ w: 0.65, d: 1.3 }], fornalha: [{ w: 1.5, d: 1.2, t: 1 }],
  capela: [{ w: 3.4, d: 5.4, t: 1 }], banco: [{ w: 1.3, d: 0.35 }], arcoflor: [{ r: 0.3, x: -1.5 }, { r: 0.3, x: 1.5 }], lanterna: [{ r: 0.2 }],
  lapide: [{ w: 0.5, d: 0.25 }], cruz: [{ r: 0.35 }], mausoleu: [{ w: 2.5, d: 3, t: 1 }], cova: [{ w: 0.75, d: 1.35 }], grade: [{ w: 2, d: 0.14 }], anjo: [{ r: 0.75, t: 1 }],
  palco: [{ w: 8, d: 3.6, t: 1 }], poltrona: [{ w: 1.7, d: 0.4 }], lustre: [{ r: 2 }], parede: [{ w: 3, d: 0.6, t: 1 }],
  piramide: [{ w: 7.4, d: 7.4, t: 1 }], obelisco: [{ r: 0.85, t: 1 }], sarcofago: [{ w: 0.75, d: 1.35 }], anubis: [{ r: 1.1, t: 1 }], palmeira: [{ r: 0.35, t: 1 }],
  costela: [{ r: 0.6, x: -3.1, t: 1 }, { r: 0.6, x: 3.1, t: 1 }], cranio: [{ r: 2.6, t: 1 }], cristalroxo: [{ r: 0.95, t: 1 }], queimada: [{ r: 0.45, t: 1 }],
};
const Q = Math.PI / 2;
/* Peças desenhadas à mão de cada região, em coordenadas locais; hub é a praça por onde passam as estradas. */
const A = [
  { hub: [8, 8], p: [['navio', -7, -3, 0.65], ['mastro', -1, -9], ['farol', 13, -11], ['barco', 1, 14, 1.9], ['barco', -9, 10, 0.4], ['rochedo', -14, 6], ['rochedo', 3, -13], ['rocha', 6, -5], ['rocha', -3, 5]],
    s: [['rocha', 5], ['pedrinha', 8], ['mastro', 1]], ct: ['caixote', 'barril', 'bau'], mato: 2 },
  { hub: [0, 2], p: [['casa', -13, -12, 0], ['casa', 12, -13, 0], ['casa', -14, 11, Q], ['casa', 14, 10, -Q], ['casa', -3, -16, 0], ['casa', 4, 17, Math.PI], ['poco', 6, 5], ['carroca', -7, 6, 0.7], ['fogueira', -1, -4],
    ['archote', -5, -8], ['archote', 6, -9], ['archote', -8, 1], ['archote', 9, 0], ['cerca', -13, -5, 0], ['cerca', -9.6, -5, 0], ['cerca', 13, 4, 0], ['cerca', -14, 17, 0]],
    s: [['carvalho', 4], ['feno', 2], ['cerca', 2]], ct: ['barril', 'caixote', 'bau'], mato: 2 },
  { hub: [0, 5], p: [['moinho', 12, -11], ['menir', -11, -13], ['menir', -6.5, -11], ['menir', -5.5, -6.5], ['menir', -9.5, -3.5], ['menir', -14, -5], ['menir', -15.5, -9.5], ['feno', 15, -3], ['feno', 7, -8]],
    s: [['seca', 6], ['pedrinha', 8], ['rocha', 3], ['feno', 2]], ct: ['saco', 'caixote', 'bau'], mato: 6 },
  { hub: [0, 5], p: [['torre', -15, -16], ['torre', 15, -16], ['torre', 15, 8], ['torre', -15, 8], ['muralha', -8.6, -17, 0], ['muralha', 8.6, -17, 0], ['muralha', 0, -17.4, 0], ['muralha', 15.6, -8.5, Q], ['muralha', 15.6, 0, Q],
    ['muralha', -15.6, -9.5, Q], ['muralha', -8.6, 9, 0], ['muralha', 8.6, 9, 0], ['fortaleza', 0, -11, 0], ['mesa', -8, 0, 0], ['archote', -4.6, 9.8], ['archote', 4.6, 9.8], ['archote', -4, -6.4], ['archote', 4, -6.4], ['estatua', 8, 1, 0]],
    s: [['seca', 3], ['rocha', 2], ['cipreste', 3]], ct: ['bau', 'caixote', 'barril'], mato: 2 },
  { hub: [1, 3], p: [['tenda', -11, -10], ['roda', 12, -13, 0.25], ['tendinha', -14, 8], ['tendinha', 13, 9], ['tendinha', 14, -1], ['tendinha', -4, 16], ['jaula', -5, -3, 0.3], ['jaula', -9, 2, 0.1], ['jaula', 6, -6, -0.4], ['carroca', 7, 13, 1.2],
    ['poste', -3, -8], ['poste', 5, -1], ['poste', -6, 8], ['poste', 7, 7], ['poste', 2, -14], ['fogueira', 2, 9]],
    s: [['feno', 3], ['carvalho', 2]], ct: ['caixote', 'barril', 'bau'], mato: 2 },
  { hub: [0, 1], p: [['tronco', -7, -5, 0.5], ['tronco', 9, 8, -0.7], ['cogumelao', 5, -7], ['cogumelao', -9, 7], ['cogumelao', -10, 8.6], ['rochedo', 13, -12], ['cogumelao', 6.4, -8]],
    s: [['pinheiro', 34], ['cogumelao', 4], ['rocha', 4], ['tronco', 1]], ct: ['saco', 'toco', 'bau'], mato: 6 },
  { hub: [-15, 15], p: [['salgueiro', -13, -15], ['salgueiro', 14, -17], ['salgueiro', 16, 5], ['salgueiro', -16, 2], ['pier', -9.5, 9.5, -0.75], ['arco', 0, -3, 0.35], ['barco', 6, 9.4, 1.1], ['menir', 17, 14], ['rocha', -17, -7]],
    s: [['salgueiro', 3], ['pedrinha', 8], ['rocha', 3]], ct: ['saco', 'bau', 'urna'], mato: 4 },
  { hub: [-6, 5], p: [['guindaste', -12, -12, 0.3], ['trilho', -1, -4, 0.15], ['trilho', -2, 2, 0.15], ['vagoneta', -1.2, -5, 0.15], ['andaime', 7, -13, 0], ['veio', 5, -7], ['veio', 11, 6], ['veio', -14, 13], ['rochedo', 1, -16], ['rochedo', 8, 15], ['archote', 1, 7]],
    s: [['rocha', 8], ['pedrinha', 12], ['veio', 2]], ct: ['caixote', 'barril', 'bau'], mato: 1 },
  { hub: [2, 0], p: [['palafita', -12, -10, 0.2], ['palafita', 12, 12, 2.6], ['passarela', -7, -4, 0.8], ['passarela', 7, 7, 0.8], ['tronco', 9, -9, 0.4], ['cogumelao', -5, 9], ['cogumelao', 14, -4]],
    s: [['mangue', 15], ['cogumelao', 5], ['pedrinha', 4]], ct: ['saco', 'toco', 'bau'], mato: 4 },
  { hub: [0, 7], p: [['cella', 0, -13, 0], ...[-6.5, -3.9, -1.3, 1.3, 3.9, 6.5].map((x) => ['coluna', x, -7]), ...[-10, -13, -16].flatMap((z) => [['coluna', -6.5, z], ['coluna', 6.5, z]]),
    ['estatua', -11, -3, 0.6], ['estatua', 11, -4, -0.8], ['estatua', -14, 5, 1.2], ['estatua', 14, 6, -1.4], ['estatua', -17, 15, 1.9], ['estatua', 17, 15, -1.9], ['colunaq', -14, -11], ['colunaq', 15, 1], ['frontao', 14, -13, 0.4]],
    s: [['oliveira', 5], ['colunaq', 3], ['pedrinha', 8]], ct: ['urna', 'bau', 'urna'], mato: 2 },
  { hub: [-2, 6], p: [['lab', 8, -11, 0], ['bobina', -1, -8], ['bobina', 2, -15], ['bobina', 16, -3], ['bobina', -14, 3], ['caldeira', -8, -14], ['caldeira', -11.4, -13], ['fornalha', -14, -7, Q], ['maca', -6, -5, 0.3], ['maca', 8, 2, 1.2], ['parede', 14, 13, 0.2], ['parede', -13, 14, -0.3]],
    s: [['rocha', 3], ['seca', 4], ['pedrinha', 6]], ct: ['caixote', 'urna', 'bau'], mato: 1 },
  { hub: [0, 5], p: [['capela', 3, -12, 0], ['banco', -9, -3, 0], ['banco', -5.5, -3, 0], ['banco', -9, -0.6, 0], ['banco', -5.5, -0.6, 0], ['banco', -9, 1.8, 0], ['banco', -5.5, 1.8, 0], ['arcoflor', -7.2, -7, 0], ['lanterna', -11, -7], ['lanterna', -3.4, -7], ['lanterna', 6, 1], ['anjo', 11, 2, -0.6], ['cruz', 14, -6], ['cruz', 15, -9]],
    s: [['cipreste', 8], ['carvalho', 3]], ct: ['saco', 'urna', 'bau'], mato: 3 },
  { hub: [0, 1], p: [['mausoleu', -13, -12, 0], ['mausoleu', 14, 12, Math.PI], ...[-6, -3, 0, 3, 6, 9, 12].flatMap((x, i) => [['lapide', x + (i % 2) * 0.4, -14], ['lapide', x, -10.4], ['lapide', x - 1, -6.8]]),
    ['cova', -10, 6, 0.1], ['cova', -14, 7, -0.1], ['lapide', -10, 3.9], ['lapide', -14, 4.9], ['cruz', -6, 10], ['cruz', -10, 13], ['cruz', 6, 9], ['cruz', 4, 13], ['anjo', 9, 5, -0.5], ['grade', -9, -18.5, 0], ['grade', -4.6, -18.5, 0], ['grade', 4, -18.5, 0], ['grade', 8.4, -18.5, 0], ['lanterna', -8, -8], ['lanterna', 3, 7]],
    s: [['seca', 6], ['lapide', 5], ['pedrinha', 5]], ct: ['urna', 'tumba', 'bau'], mato: 2 },
  { hub: [0, 11], p: [['palco', 0, -12, 0], ['lustre', 0, 2], ...[-1.5, 1.2, 3.9].flatMap((z) => [['poltrona', -5.6, z], ['poltrona', -9.6, z], ['poltrona', 5.6, z], ['poltrona', 9.6, z]]),
    ['parede', -15, -12, Q], ['parede', -15, -2, Q], ['parede', 15, -12, Q], ['parede', 15, -3, Q], ['parede', -14, 13, 0.1], ['coluna', -13, 7], ['coluna', 13, 7], ['lanterna', -4, 7], ['lanterna', 4, 7]],
    s: [['seca', 2], ['colunaq', 3], ['pedrinha', 6]], ct: ['bau', 'caixote', 'urna'], mato: 1 },
  { hub: [-4, 6], p: [['piramide', 10, -11], ['obelisco', -3, -4], ['obelisco', -13, -13], ['anubis', 5, 1.4, -0.3], ['anubis', 15, 1.4, 0.3], ['sarcofago', -12, -3, 0.4], ['sarcofago', -8, -14, 0], ['sarcofago', 13, 11, 1.3], ['colunaq', -15, 8], ['coluna', -5, -13]],
    s: [['palmeira', 6], ['rocha', 3], ['pedrinha', 6], ['colunaq', 2]], ct: ['urna', 'tumba', 'bau'], mato: 0 },
  { hub: [-8, -2], p: [['cranio', -10, -13, 0.5], ['costela', -2, -9, 0.9], ['costela', 2.4, -6, 0.9], ['costela', 6.6, -3.2, 0.9], ['cristalroxo', 14, -12], ['cristalroxo', -13, 9], ['cristalroxo', -5, 15], ['cristalroxo', 16, -7], ['cristalroxo', -4, 5]],
    s: [['queimada', 8], ['rocha', 5], ['pedrinha', 8], ['cristalroxo', 2]], ct: ['toco', 'bau', 'urna'], mato: 0 },
];

let cached = null;
export function world() {
  if (cached) return cached;
  const o = { rs: 90210 }, R = rngOf(o);
  const props = [], cols = [];
  const put = (k, x, z, rot = 0, s = 1) => {
    props.push({ k, x, z, rot, s, reg: regionAt(x, z) });
    const cs = Math.cos(rot), sn = Math.sin(rot);
    for (const c of C[k]) {
      const dx = (c.x || 0) * s, dz = (c.z || 0) * s;
      const e = { x: x + dx * cs + dz * sn, z: z - dx * sn + dz * cs, t: !!c.t };
      if (c.r) e.r = c.r * s; else { e.w = c.w * s; e.d = c.d * s; e.cs = cs; e.sn = sn; e.R = Math.hypot(e.w, e.d); }
      cols.push(e);
    }
  };
  A.forEach((a, i) => { const c = center(i); for (const [k, x, z, rot = 0] of a.p) put(k, c.x + x, c.z + z, rot); });

  /* distância com sinal até um corpo (negativa por dentro) */
  const gap = (c, x, z) => {
    const dx = x - c.x, dz = z - c.z;
    if (c.r) return Math.hypot(dx, dz) - c.r;
    const lx = Math.abs(dx * c.cs - dz * c.sn) - c.w, lz = Math.abs(dx * c.sn + dz * c.cs) - c.d;
    return Math.hypot(Math.max(lx, 0), Math.max(lz, 0)) + Math.min(Math.max(lx, lz), 0);
  };
  const blocked = new Uint8Array(N * N), cost = new Float32Array(N * N).fill(1), reg = new Uint8Array(N * N), H = N / 2;
  const mark = (c) => {
    const rr = (c.r || c.R) + 1.2;
    for (let z = Math.floor(c.z - rr); z <= c.z + rr; z++) for (let x = Math.floor(c.x - rr); x <= c.x + rr; x++) {
      const i = (z + H) * N + x + H;
      if (x < -H || z < -H || x >= H || z >= H) continue;
      const g = gap(c, x + 0.5, z + 0.5);
      if (g < 0.42) blocked[i] = 1; else if (g < 1.1) cost[i] = Math.max(cost[i], 1.5);
    }
  };
  for (let r = 0; r < N; r++) for (let c = 0; c < N; c++) {
    const x = c - H + 0.5, z = r - H + 0.5, i = r * N + c, h = height(x, z);
    reg[i] = regionAt(x, z);
    const sl = Math.max(Math.abs(height(x + 0.5, z) - height(x - 0.5, z)), Math.abs(height(x, z + 0.5) - height(x, z - 0.5)));
    if (h < -0.42 || sl > 1.1) blocked[i] = 1; else if (h < 0) cost[i] = 1.6;
  }
  cols.forEach(mark);
  const nav = makeNav(N, blocked, cost);

  /* estradas: A* entre as praças vizinhas, antes de espalhar o mato e as árvores */
  const hubs = A.map((a, i) => { const c = center(i), k = nav.nearestFree(c.x + a.hub[0], c.z + a.hub[1]); return { x: nav.cx(k), z: nav.cz(k) }; });
  const roads = [], road = new Float32Array(N * N).fill(9);
  for (let i = 0; i < 16; i++) for (const j of neighbors(i)) {
    if (j < i) continue;
    const p = nav.find(hubs[i].x, hubs[i].z, hubs[j].x, hubs[j].z, (k) => 1.3 * noise(nav.cx(k) * 0.12, nav.cz(k) * 0.12 + 30));
    if (p) roads.push([[hubs[i].x, hubs[i].z], ...p]);
  }
  for (const p of roads) for (let s = 1; s < p.length; s++) {
    const [x0, z0] = p[s - 1], [x1, z1] = p[s], n = Math.ceil(Math.hypot(x1 - x0, z1 - z0));
    for (let q = 0; q <= n; q++) {
      const x = x0 + ((x1 - x0) * q) / n, z = z0 + ((z1 - z0) * q) / n;
      for (let dz = -4; dz <= 4; dz++) for (let dx = -4; dx <= 4; dx++) {
        const k = nav.cell(x + dx, z + dz);
        if (k >= 0) road[k] = Math.min(road[k], Math.hypot(nav.cx(k) - x, nav.cz(k) - z));
      }
    }
  }
  const roadAt = (x, z) => { const k = nav.cell(x, z); return k < 0 ? 9 : road[k]; };

  /* espalha k objetos numa região, longe de estradas e uns dos outros */
  const taken = props.map((p) => ({ x: p.x, z: p.z, r: 2.2 }));
  const spot = (i, gapR, roadMin, tries = 60, ok = null) => {
    const c = center(i);
    for (let t = 0; t < tries; t++) {
      const x = c.x + (R() - 0.5) * 42, z = c.z + (R() - 0.5) * 42, k = nav.cell(x, z);
      if (reg[k] !== i || blocked[k] || cost[k] > 1.2 && gapR > 1 || roadAt(x, z) < roadMin || coast(x, z) > 0.95) continue;
      if (taken.some((q) => Math.hypot(q.x - x, q.z - z) < q.r + gapR)) continue;
      if (ok && !ok(x, z)) continue;
      if (i === 9 && z > c.z + 1 && Math.abs(x - c.x) < 12) continue; // esplanada livre diante do templo (cena de abertura)
      return { x, z };
    }
    return null;
  };
  A.forEach((a, i) => a.s.forEach(([k, n]) => {
    for (let q = 0; q < n; q++) {
      const small = k === 'pedrinha', p = spot(i, small ? 0.3 : 1.1, small ? 1.4 : 3);
      if (!p) continue;
      const n0 = cols.length;
      put(k, p.x, p.z, R() * TAU, k === 'pinheiro' ? 0.85 + R() * 0.5 : 0.85 + R() * 0.35);
      for (let m = n0; m < cols.length; m++) mark(cols[m]);
      if (!small) taken.push({ ...p, r: k === 'pinheiro' ? 1.3 : 1.8 });
    }
  }));

  const boxes = [], bushes = [], camps = [];
  A.forEach((a, i) => {
    for (let q = 0; q < 9; q++) {
      const p = spot(i, 1.2, 1.6, 200, (x, z) => !boxes.some((b) => Math.hypot(b.x - x, b.z - z) < 5.5));
      if (!p) continue;
      boxes.push({ ...p, reg: i, k: a.ct[q % a.ct.length], rot: Math.round(R() * 8) * (TAU / 8) + (R() - 0.5) * 0.3 });
      taken.push({ ...p, r: 1 });
    }
    for (let q = 0; q < a.mato; q++) { const p = spot(i, 0.8, 2.6, 80); if (p) { bushes.push({ ...p, r: 1.9 + R() * 0.9, reg: i }); taken.push({ ...p, r: 2.2 }); } }
    for (let q = 0; q < 3; q++) {
      const p = spot(i, 0.5, 2, 200, (x, z) => Math.hypot(x - hubs[i].x, z - hubs[i].z) > 8 && !camps.some((b) => Math.hypot(b.x - x, b.z - z) < 9));
      if (p) camps.push({ ...p, reg: i });
    }
  });

  /* busca espacial de corpos */
  const S = 4, grid = new Map();
  cols.forEach((c) => {
    const rr = (c.r || c.R) + 1.4;
    for (let z = Math.floor((c.z - rr) / S); z <= Math.floor((c.z + rr) / S); z++) for (let x = Math.floor((c.x - rr) / S); x <= Math.floor((c.x + rr) / S); x++) {
      const k = x * 1000 + z; if (!grid.has(k)) grid.set(k, []); grid.get(k).push(c);
    }
  });
  const near = (x, z) => grid.get(Math.floor(x / S) * 1000 + Math.floor(z / S)) || [];
  /* empurra {x,z} de raio r para fora dos corpos; devolve true se encostou */
  function resolve(p, r) {
    let hit = false;
    for (let it = 0; it < 2; it++) for (const c of near(p.x, p.z)) {
      const dx = p.x - c.x, dz = p.z - c.z;
      if (c.r) {
        const d = Math.hypot(dx, dz), m = c.r + r;
        if (d < m) { hit = true; const k = d > 1e-4 ? m / d : 0; p.x = c.x + (k ? dx * k : m); p.z = c.z + dz * (k || 1); }
      } else {
        const lx = dx * c.cs - dz * c.sn, lz = dx * c.sn + dz * c.cs;
        const qx = clamp(lx, -c.w, c.w), qz = clamp(lz, -c.d, c.d);
        let ex = lx - qx, ez = lz - qz; const d = Math.hypot(ex, ez);
        if (d >= r) continue;
        hit = true;
        let nx, nz;
        if (d > 1e-4) { nx = qx + (ex / d) * r; nz = qz + (ez / d) * r; }
        else if (c.w - Math.abs(lx) < c.d - Math.abs(lz)) { nx = Math.sign(lx || 1) * (c.w + r); nz = lz; } else { nx = lx; nz = Math.sign(lz || 1) * (c.d + r); }
        p.x = c.x + nx * c.cs + nz * c.sn; p.z = c.z - nx * c.sn + nz * c.cs;
      }
    }
    return hit;
  }
  const shotBlocked = (x, z) => near(x, z).some((c) => c.t && gap(c, x, z) < 0.05);
  const walk = (x, z) => { const h = height(x, z); return h > -0.5 && coast(x, z) < 0.995 && Math.hypot(x - PIT.x, z - PIT.z) > PIT.r + 0.2; };
  cached = { props, cols, nav, reg, hubs, roads, roadAt, boxes, bushes, camps, resolve, shotBlocked, walk, near };
  return cached;
}

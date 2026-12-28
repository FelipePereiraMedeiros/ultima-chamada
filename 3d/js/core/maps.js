/* As 16 regiões da ilha. Cada uma é um labirinto de 9 x 9 casas, sempre o mesmo: quem joga aprende o lugar.
   O que muda a cada partida é o que está guardado, quem está lá e a ordem da névoa.
   Direções: 0 norte (-z), 1 leste (+x), 2 sul (+z), 3 oeste (-x). */
import { rngOf, shuffled } from './util.js';

export const GS = 9, CELL = 4, MID = 4, DX = [0, 1, 0, -1], DY = [-1, 0, 1, 0];
export const at = (x, y) => y * GS + x, inside = (x, y) => x >= 0 && y >= 0 && x < GS && y < GS;
export const GATE = [[MID, 0], [GS - 1, MID], [MID, GS - 1], [0, MID]];
/* região vizinha pela direção, ou -1 no mar */
export const beside = (r, d) => { const c = r % 4, l = r >> 2, x = c + DX[d], y = l + DY[d]; return x < 0 || y < 0 || x > 3 || y > 3 ? -1 : y * 4 + x; };
export const neighbors = (r) => [0, 1, 2, 3].map((d) => beside(r, d)).filter((q) => q >= 0);

/* salas [x, y, largura, altura] e marcos sólidos [objeto, x, y, largura, altura, giro, escala] */
const PLAN = [
  { rooms: [[2, 2, 4, 5], [7, 7, 3, 2], [7, 1, 2, 3]], marks: [['navio', 3, 3, 2, 3, 0, 0.78], ['barco', 8, 8, 1, 1, 0.7, 0.9]] },
  { rooms: [[1, 1, 4, 4], [6, 6, 4, 4], [2, 7, 3, 2]], marks: [['casa', 2, 2, 2, 2, 0, 1], ['poco', 8, 8, 1, 1, 0, 0.9]] },
  { rooms: [[6, 1, 4, 4], [1, 6, 4, 4]], marks: [['moinho', 7, 2, 2, 2, 0, 1], ['menir', 2, 7, 1, 1, 0, 1], ['feno', 3, 8, 1, 1, 0, 0.9]] },
  { rooms: [[3, 1, 5, 4], [1, 7, 3, 3], [8, 7, 2, 3]], marks: [['mesa', 5, 2, 1, 2, 0, 0.95]] },
  { rooms: [[1, 1, 4, 4], [6, 6, 4, 4], [7, 1, 3, 2]], marks: [['tenda', 2, 2, 2, 2, 0, 0.78], ['jaula', 8, 7, 1, 1, 0.3, 0.95]] },
  { rooms: [[4, 2, 3, 3], [1, 7, 3, 3], [7, 7, 3, 2]], marks: [['carvalho', 5, 3, 1, 1, 0, 1.5], ['rocha', 2, 8, 1, 1, 0.4, 1.1]] },
  { rooms: [[3, 3, 5, 5], [1, 8, 2, 2]], marks: [['arco', 4, 4, 2, 2, 0, 1.0]] },
  { rooms: [[2, 1, 4, 3], [6, 6, 4, 3]], marks: [['vagoneta', 3, 2, 1, 1, 0, 1], ['veio', 8, 7, 1, 1, 0, 1]] },
  { rooms: [[1, 1, 4, 4], [6, 5, 4, 4]], marks: [['palafita', 2, 2, 2, 2, 0, 1], ['mangue', 8, 7, 1, 1, 0, 1]] },
  { rooms: [[3, 2, 5, 4], [1, 7, 3, 3], [7, 7, 3, 3]], marks: [['estatua', 5, 3, 1, 1, 0, 1.5], ['coluna', 2, 8, 1, 1, 0, 0.8], ['coluna', 8, 8, 1, 1, 0, 0.8]] },
  { rooms: [[2, 2, 4, 4], [6, 7, 4, 3]], marks: [['bobina', 3, 3, 1, 1, 0, 1], ['maca', 8, 8, 1, 1, 0, 1], ['caldeira', 5, 5, 1, 1, 0, 0.95]] },
  { rooms: [[3, 1, 5, 5], [1, 7, 3, 3]], marks: [['arcoflor', 5, 1, 1, 1, 0, 1]] },
  { rooms: [[1, 1, 4, 4], [6, 5, 4, 5]], marks: [['mausoleu', 2, 2, 2, 2, 0, 1], ['anjo', 8, 7, 1, 1, 0, 1]] },
  { rooms: [[3, 3, 5, 5], [1, 1, 2, 2], [8, 8, 2, 2]], marks: [['lustre', 5, 4, 1, 1, 0, 0.8]] },
  { rooms: [[3, 1, 5, 4], [1, 7, 3, 3], [7, 7, 3, 3]], marks: [['sarcofago', 5, 2, 1, 1, 0, 1.1], ['anubis', 2, 8, 1, 1, 0, 0.85], ['anubis', 8, 8, 1, 1, 0, 0.85]] },
  { rooms: [[1, 1, 5, 5], [6, 6, 4, 4]], marks: [['cranio', 2, 2, 2, 2, 0.6, 0.95], ['cristalroxo', 8, 8, 1, 1, 0, 1]] },
];

/* a planta foi desenhada em 11 x 11: as duas faixas do meio se fecham e tudo fica a poucos passos */
const aperta = (v) => (v > 5 ? v - 2 : v > 4 ? 4 : v);
for (const p of PLAN) { p.rooms = p.rooms.map(([x, y, w, h]) => [aperta(x), aperta(y), Math.min(w, GS - aperta(x)), Math.min(h, GS - aperta(y))]); p.marks = p.marks.map(([k, x, y, ...q]) => [k, aperta(x), aperta(y), ...q]); }

/* recipientes de cada região */
const CT = [['caixote','barril','bau'],['barril','caixote','bau'],['saco','caixote','bau'],['bau','caixote','barril'],['caixote','barril','bau'],['saco','toco','bau'],['saco','bau','urna'],['caixote','barril','bau'],['saco','toco','bau'],['urna','bau','urna'],['caixote','urna','bau'],['saco','urna','bau'],['urna','tumba','bau'],['bau','caixote','urna'],['urna','tumba','bau'],['toco','bau','urna']];
const cache = [];
export function regionMap(r) {
  if (cache[r]) return cache[r];
  const o = { rs: 7001 + r * 97 }, R = rngOf(o), n = GS * GS, E = new Uint8Array(n).fill(1), S = new Uint8Array(n).fill(1), solid = new Uint8Array(n), room = new Uint8Array(n), plan = PLAN[r];
  const set = (x, y, d, v) => { if (d === 1) E[at(x, y)] = v; else if (d === 2) S[at(x, y)] = v; else if (d === 0 && y > 0) S[at(x, y - 1)] = v; else if (d === 3 && x > 0) E[at(x - 1, y)] = v; };
  const wall = (x, y, d) => { const nx = x + DX[d], ny = y + DY[d]; if (!inside(nx, ny)) return 1; return d === 1 ? E[at(x, y)] : d === 2 ? S[at(x, y)] : d === 0 ? S[at(x, y - 1)] : E[at(x - 1, y)]; };
  /* labirinto por busca em profundidade */
  const seen = new Uint8Array(n), st = [[MID, MID]]; seen[at(MID, MID)] = 1;
  while (st.length) { const [x, y] = st[st.length - 1], q = shuffled([0, 1, 2, 3], R).find((d) => inside(x + DX[d], y + DY[d]) && !seen[at(x + DX[d], y + DY[d])]); if (q == null) { st.pop(); continue; } set(x, y, q, 0); seen[at(x + DX[q], y + DY[q])] = 1; st.push([x + DX[q], y + DY[q]]); }
  for (const [x0, y0, w, h] of plan.rooms) for (let y = y0; y < y0 + h; y++) for (let x = x0; x < x0 + w; x++) { room[at(x, y)] = 1; if (x < x0 + w - 1) set(x, y, 1, 0); if (y < y0 + h - 1) set(x, y, 2, 0); }
  const deg = (x, y) => [0, 1, 2, 3].filter((d) => !wall(x, y, d)).length;
  /* becos: metade ganha uma segunda saída, para haver rotas de fuga */
  for (let y = 0; y < GS; y++) for (let x = 0; x < GS; x++) if (deg(x, y) === 1 && R() < 0.55) { const c = shuffled([0, 1, 2, 3], R).find((d) => wall(x, y, d) && inside(x + DX[d], y + DY[d])); if (c != null) set(x, y, c, 0); }
  for (let y = 0; y < GS - 1; y++) for (let x = 0; x < GS - 1; x++) if (R() < 0.07) set(x, y, R() < 0.5 ? 1 : 2, 0);
  const gates = [0, 1, 2, 3].map((d) => beside(r, d));
  const reach = () => { const v = new Uint8Array(n), q = [at(MID, MID)]; if (solid[q[0]]) { const f = [0, 1, 2, 3].map((d) => at(MID + DX[d], MID + DY[d])).find((c) => !solid[c]); q[0] = f; } v[q[0]] = 1; let k = 1; for (let i = 0; i < q.length; i++) { const x = q[i] % GS, y = (q[i] / GS) | 0; for (let d = 0; d < 4; d++) { if (wall(x, y, d)) continue; const c = at(x + DX[d], y + DY[d]); if (!v[c] && !solid[c]) { v[c] = 1; k++; q.push(c); } } } return k; };
  /* marcos: só ficam se ninguém perder a passagem */
  const marks = []; let ns = 0;
  for (const [k, x, y, w, h, rot, s] of plan.marks) { const cs = []; for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) cs.push(at(x + i, y + j)); cs.forEach((c) => (solid[c] = 1)); ns += cs.length; if (reach() < n - ns) { cs.forEach((c) => (solid[c] = 0)); ns -= cs.length; continue; } marks.push({ k, x: (x + (w - 1) / 2) * CELL, z: (y + (h - 1) / 2) * CELL, rot, s, cells: cs }); }
  /* recipientes: becos primeiro, depois cantos de sala */
  const cells = []; for (let c = 0; c < n; c++) if (!solid[c]) cells.push(c); const gc = new Set(GATE.map(([x, y]) => at(x, y))), D = (c) => deg(c % GS, (c / GS) | 0);
  const order = [...shuffled(cells.filter((c) => D(c) === 1 && !gc.has(c)), R), ...shuffled(cells.filter((c) => D(c) === 2 && !gc.has(c)), R)], boxes = []; for (const c of order) { if (boxes.length >= 9) break; const x = c % GS, y = (c / GS) | 0; if (boxes.some((b) => Math.abs((b.c % GS) - x) + Math.abs(((b.c / GS) | 0) - y) < 3)) continue; const ws = [0, 1, 2, 3].filter((d) => wall(x, y, d)); if (!ws.length) continue; const back = ws.find((d) => !wall(x, y, (d + 2) % 4)) ?? ws[0]; boxes.push({ c, d: back, k: CT[r][boxes.length % 3] }); }
  return (cache[r] = { r, E, S, solid, room, wall, gates, marks, boxes, cells, deg });
}
/* pode ir da casa (x,y) na direção d? devolve casa, 'porta' ou null */
export const pass = (m, x, y, d) => { if (GATE[d][0] === x && GATE[d][1] === y && m.gates[d] >= 0) return 'porta'; if (m.wall(x, y, d)) return null; const nx = x + DX[d], ny = y + DY[d]; return m.solid[at(nx, ny)] ? null : [nx, ny]; };
/* distância em passos a partir de uma casa; block marca casas ocupadas */
export function flood(m, x, y, block = null) { const D = new Int16Array(GS * GS).fill(-1), q = [at(x, y)]; D[q[0]] = 0; for (let i = 0; i < q.length; i++) { const c = q[i], cx = c % GS, cy = (c / GS) | 0; for (let d = 0; d < 4; d++) { if (m.wall(cx, cy, d)) continue; const e = at(cx + DX[d], cy + DY[d]); if (D[e] < 0 && !m.solid[e] && !(block && block.has(e))) { D[e] = D[c] + 1; q.push(e); } } } return D; }
/* primeira direção de (x,y) até o alvo */
export function toward(m, x, y, tx, ty, block = null) { const b = block && new Set(block); if (b) { b.delete(at(x, y)); b.delete(at(tx, ty)); } const D = flood(m, tx, ty, b), here = D[at(x, y)]; if (here <= 0) return -1; for (let d = 0; d < 4; d++) { if (m.wall(x, y, d)) continue; const nx = x + DX[d], ny = y + DY[d]; if (D[at(nx, ny)] === here - 1) return d; } return -1; }
/* linha de visão entre centros de casas */
export function sight(m, x0, y0, x1, y1, range = 6) {
  const dx = x1 - x0, dy = y1 - y0; if (!dx && !dy) return true; if (Math.max(Math.abs(dx), Math.abs(dy)) > range) return false;
  const n = Math.max(Math.abs(dx), Math.abs(dy)) * 4; let px = x0, py = y0;
  for (let i = 1; i <= n; i++) { const x = Math.round(x0 + (dx * i) / n + 1e-6), y = Math.round(y0 + (dy * i) / n + 1e-6); if (x === px && y === py) continue; if (x !== px && y !== py) { const a = !m.wall(px, py, x > px ? 1 : 3) && !m.wall(x, py, y > py ? 2 : 0), b = !m.wall(px, py, y > py ? 2 : 0) && !m.wall(px, y, x > px ? 1 : 3); if (!a && !b) return false; } else if (m.wall(px, py, x > px ? 1 : x < px ? 3 : y > py ? 2 : 0)) return false; px = x; py = y; }
  return true;
}

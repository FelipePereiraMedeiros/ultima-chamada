/* Esqueletos (nome, pai, posição de repouso) e pesos dos ossos. */
import { smooth, clamp } from '../core/util.js';
export const HUMAN = [
  ['root', null, 0, 0, 0], ['hips', 'root', 0, 0.93, 0], ['chest', 'hips', 0, 1.14, 0], ['head', 'chest', 0, 1.49, 0.01],
  ['uaR', 'chest', -0.25, 1.4, 0], ['faR', 'uaR', -0.33, 1.13, 0], ['haR', 'faR', -0.385, 0.86, 0.02], ['uaL', 'chest', 0.25, 1.4, 0], ['faL', 'uaL', 0.33, 1.13, 0], ['haL', 'faL', 0.385, 0.86, 0.02],
  ['ulR', 'hips', -0.115, 0.9, 0], ['llR', 'ulR', -0.125, 0.49, 0.01], ['ulL', 'hips', 0.115, 0.9, 0], ['llL', 'ulL', 0.125, 0.49, 0.01],
  ['cA', 'chest', 0, 1.36, -0.15], ['cB', 'cA', 0, 0.95, -0.22], ['cC', 'cB', 0, 0.55, -0.27], ['xA', 'hips', 0, 0.95, -0.12], ['xB', 'xA', 0, 0.8, -0.4], ['xC', 'xB', 0, 0.7, -0.7],
];
export const BEAST = [
  ['root', null, 0, 0, 0], ['hips', 'root', 0, 0.62, -0.35], ['chest', 'hips', 0, 0.68, 0.2], ['head', 'chest', 0, 0.86, 0.55], ['jaw', 'head', 0, 0.78, 0.66],
  ['fR', 'chest', -0.17, 0.62, 0.32], ['fR2', 'fR', -0.18, 0.34, 0.34], ['fL', 'chest', 0.17, 0.62, 0.32], ['fL2', 'fL', 0.18, 0.34, 0.34],
  ['bR', 'hips', -0.16, 0.6, -0.42], ['bR2', 'bR', -0.17, 0.34, -0.5], ['bL', 'hips', 0.16, 0.6, -0.42], ['bL2', 'bL', 0.17, 0.34, -0.5], ['xA', 'hips', 0, 0.7, -0.62], ['xB', 'xA', 0, 0.74, -0.9],
];
const legs8 = []; for (let i = 0; i < 4; i++) for (const s of [-1, 1]) { const a = (0.45 + i * 0.75) * s, n = (s < 0 ? 'R' : 'L') + i; legs8.push(['l' + n, 'hips', Math.sin(a) * 0.3, 0.55, Math.cos(a) * 0.3], ['m' + n, 'l' + n, Math.sin(a) * 0.82, 0.98, Math.cos(a) * 0.82]); }
export const SPIDER = [['root', null, 0, 0, 0], ['hips', 'root', 0, 0.55, 0], ['chest', 'hips', 0, 0.62, -0.25], ['head', 'hips', 0, 0.55, 0.3], ...legs8];
const spine = [[0, 0.7, -0.9], [0, 0.95, 0], [0, 1.9, 0.75], [0, 2.75, 0.85], [0, 3.35, 1.25]];
export const SERPENT = [
  ['root', null, 0, 0, 0], ['hips', 'root', ...spine[0]], ['s1', 'hips', ...spine[1]], ['s2', 's1', ...spine[2]], ['s3', 's2', ...spine[3]], ['head', 's3', ...spine[4]], ['jaw', 'head', 0, 3.2, 1.4],
  ['t1', 'hips', 0.2, 0.55, -1.7], ['t2', 't1', 0.9, 0.45, -2.6], ['t3', 't2', 1.8, 0.35, -3.0], ['wR', 's1', -0.6, 1.7, 0.2], ['wR2', 'wR', -1.9, 2.5, -0.1], ['wL', 's1', 0.6, 1.7, 0.2], ['wL2', 'wL', 1.9, 2.5, -0.1],
];

/* ---------- pesos ---------- */
export const armW = (s) => (x, y) => ['ua' + s, 'fa' + s, smooth(1.2, 1.06, y)];
export const legW = (s) => (x, y) => ['ul' + s, 'll' + s, smooth(0.57, 0.41, y)];
export const torW = (x, y) => ['hips', 'chest', smooth(0.98, 1.18, y)];
export const skirtW = (f = 0.75) => (x, y) => ['hips', x < 0 ? 'ulR' : 'ulL', clamp((0.98 - y) / 0.6, 0, 1) * f * smooth(0, 0.1, Math.abs(x))];
export const capeW = (x, y) => (y > 1.15 ? ['chest', 'cA', smooth(1.42, 1.15, y)] : y > 0.75 ? ['cA', 'cB', smooth(1.1, 0.8, y)] : ['cB', 'cC', smooth(0.75, 0.4, y)]);
export const sides = [[-1, 'R'], [1, 'L']];


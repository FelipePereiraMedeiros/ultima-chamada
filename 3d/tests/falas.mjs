/* joga partidas sozinho e conta quais falas o Drácula dispararia, com o mesmo código do jogo */
import { readFileSync } from 'node:fs'; import { createMatch } from '../js/core/turn.js'; import { HEROES } from '../js/core/moves.js'; import { ITEMS } from '../js/core/data.js';
const src = readFileSync(new URL('../js/main.js', import.meta.url), 'utf8'), corpo = src.slice(src.indexOf('const GRANDES ='), src.indexOf('function sound(e, u, vis)')), N = +(process.argv[2] || 60), conta = {}, partidas = {};
for (let i = 0; i < N; i++) {
  const sim = createMatch({ seed: 3000 + i, allBots: true, hero: 2 }), me = sim.me(), ja = new Set(), audio = { tem: (k, n) => k === 'dracula' && (!n.startsWith('encontro_') || /helsing|noiva/.test(n)), fala: (k, n) => { if (k === 'dracula') { conta[n] = (conta[n] || 0) + 1; ja.add(n); } } };
  const fala = new Function('sim', 'HEROES', 'ITEMS', 'audio', 'setTimeout', corpo + '; return fala;')(sim, HEROES, ITEMS, audio, (f) => f()); let n = 0;
  while (!sim.S.over && n++ < 900) { sim.tick(); for (const e of sim.drain()) { const u = e.u ? sim.U(e.u) : null; if (e.u && !u) continue; const mine = u === me; fala(e, u, me, mine, !!u && u.reg === me.reg, 0, me); } } for (const k of ja) partidas[k] = (partidas[k] || 0) + 1;
}
for (const k of ['golpe', 'magia', 'supremo', 'dano', 'fraco', 'esquiva', 'encontro', 'encontro_helsing', 'encontro_noiva', 'abate', 'monstro', 'lendario', 'nevoa', 'final', 'morte']) console.log(k.padEnd(18), 'em', partidas[k] || 0, 'de', N, 'partidas,', ((conta[k] || 0) / N).toFixed(1), 'chances por partida');

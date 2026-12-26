/* node tests/resposta.mjs [pasta] — mede os controles: toques perdidos, passos a mais e demora entre o toque e a ação, com relógio falso a 60 quadros/s */
import { serve, launch } from './shot.mjs'; const d = process.argv[2] || 'real'; process.chdir('/home/claude');
const s = await serve(), b = await launch(), p = await b.newPage({ viewport: { width: 320, height: 480 } }); p.on('pageerror', (e) => console.log('ERRO', e.message)); await p.goto(`http://localhost:${s.address().port}/${d}/index.html?teste=1&q=baixa`); await p.waitForFunction('window.ok', null, { timeout: 170000 });
const r = await p.evaluate(() => {
  const v = G.view(); v.draw = () => {}; v.adapt = () => {}; v.prepare = () => {}; const out = {}, DT = 1000 / 60; let T = 0, log = [];
  const novo = (foes) => { begin(createMatch({ hero: 4, seed: 11 })); const g = G.sim(), u = G.me(); for (const k in g.S.units) if (+k !== +u.id && k !== u.id) { const w = g.S.units[k]; if (w.reg === u.reg) { w.reg = (u.reg + 5) % 16; } } const m = regionMap(u.reg); let best = null, bl = 0; for (const c of m.cells) for (let dir = 0; dir < 4; dir++) { let x = c % 11, y = (c / 11) | 0, n = 0; const dx = [0, 1, 0, -1][dir], dy = [-1, 0, 1, 0][dir]; while (!m.wall(x, y, dir) && m.cells.includes((y + dy) * 11 + x + dx) && n < 9) { x += dx; y += dy; n++; } if (n > bl) { bl = n; best = [c % 11, (c / 11) | 0, dir]; } } [u.x, u.y, u.dir] = best; g.drain(); out.corredor = bl; const cmd = g.cmd; log = []; g.cmd = (c, a) => { const k = cmd(c, a); log.push([c, k, Math.round(T)]); return k; }; for (let i = 0; i < 60; i++) advance(DT / 1000); T = 0; log = []; return u; };
  const key = (t, c) => dispatchEvent(new KeyboardEvent(t, { code: c, bubbles: true })); const corre = (ev, ms) => { const e = [...ev]; while (T < ms) { while (e.length && e[0][0] <= T) { const q = e.shift(); q[1] === '+' ? key('keydown', q[2]) : key('keyup', q[2]); } advance(DT / 1000); T += DT; } return log.map((q) => q.join(' ')); };
  const toque = (t, c, n = 70) => [[t, '+', c], [t + n, '-', c]], F = (...a) => a.flat().sort((x, y) => x[0] - y[0]);
  novo(); out['3 passos rápidos (110 ms entre toques)'] = corre(F(toque(0, 'KeyW'), toque(110, 'KeyW'), toque(220, 'KeyW')), 1500);
  novo(); out['passo, vira, passo (90 ms)'] = corre(F(toque(0, 'KeyW'), toque(90, 'KeyD'), toque(180, 'KeyA'), toque(270, 'KeyW')), 1500);
  novo(); out['um toque de 260 ms'] = corre(F(toque(0, 'KeyW', 260)), 1200);
  novo(); out['segura W 1 s'] = corre(F(toque(0, 'KeyW', 1000)), 1500);
  novo(); out['segura W, toca D no meio, segue W'] = corre(F([[0, '+', 'KeyW'], [900, '-', 'KeyW']], toque(300, 'KeyD', 60)), 1500);
  novo(); out['segura D 1 s'] = corre(F(toque(0, 'KeyD', 1000)), 1500);
  novo(); { const u = G.me(); u.dir = (u.dir + 2) % 4; } out['bate na parede e recua'] = corre(F(toque(0, 'KeyW'), toque(60, 'KeyS')), 900);
  /* dedos: gesto, dois polegares e habilidade */
  const cv = document.getElementById('gl'), dedo = (t, alvo, id, x, y) => alvo.dispatchEvent(new PointerEvent(t, { pointerId: id, pointerType: 'touch', clientX: x, clientY: y, bubbles: true, button: t === 'pointermove' ? -1 : 0 })), bt = (a) => document.querySelector(`#hud [data-a="${a}"]`), passa = (ev, ms) => { const e = [...ev]; while (T < ms) { while (e.length && e[0][0] <= T) dedo(...e.shift().slice(1)); advance(DT / 1000); T += DT; } return log.map((q) => q.join(' ')); };
  novo(); out['desliza para cima (dedo fica 200 ms)'] = passa([[0, 'pointerdown', cv, 1, 150, 200], [50, 'pointermove', cv, 1, 150, 170], [200, 'pointerup', cv, 1, 150, 120]], 900);
  novo(); out['polegar anda, outro gira'] = passa([[0, 'pointerdown', bt('f'), 1, 0, 0], [320, 'pointerdown', bt('gr'), 2, 0, 0], [380, 'pointerup', bt('gr'), 2, 0, 0], [900, 'pointerup', bt('f'), 1, 0, 0]], 1400);
  novo(); out['toque de 60 ms no botão'] = passa([[0, 'pointerdown', bt('f'), 1, 0, 0], [60, 'pointerup', bt('f'), 1, 0, 0]], 800);
  /* luta: inimigo encostado, golpes em sequência */
  { const u = novo(), g = G.sim(), f = g.S.units[g.S.champs.find((i) => i !== u.id)]; f.reg = u.reg; f.x = u.x + [0, 1, 0, -1][u.dir]; f.y = u.y + [-1, 0, 1, 0][u.dir]; f.hp = 9999; u.hp = 9999; out['luta: 4 golpes a cada 250 ms'] = corre(F(toque(0, 'Space'), toque(250, 'Space'), toque(500, 'Space'), toque(750, 'Space')), 3500); }
  { const u = novo(), g = G.sim(), f = g.S.units[g.S.champs.find((i) => i !== u.id)]; f.reg = u.reg; f.x = u.x + [0, 1, 0, -1][u.dir]; f.y = u.y + [-1, 0, 1, 0][u.dir]; f.hp = 9999; u.hp = 9999; out['luta: segura golpe 3 s'] = corre(F(toque(0, 'Space', 3000)), 3500); }
  return out; });
for (const k in r) console.log(k, '→', JSON.stringify(r[k])); await b.close(); s.close();

/* Entrada: teclado e mouse, ou toque. Traduz tudo para os mesmos comandos do simulador. */
export function makeInput(G) {
  const st = { aim: null, mouse: { x: innerWidth / 2, y: innerHeight / 2 }, down: false, keys: new Set(), touch: false }, $ = (i) => document.getElementById(i);
  const live = () => G.playing(), me = () => G.me(), K = { KeyW: [0, -1], ArrowUp: [0, -1], KeyS: [0, 1], ArrowDown: [0, 1], KeyA: [-1, 0], ArrowLeft: [-1, 0], KeyD: [1, 0], ArrowRight: [1, 0] };
  const mode = (t) => { if (st.touch === t && st.set) return; st.set = true; st.touch = t; document.body.classList.toggle('pc', !t); G.view().resize(); };
  const cursor = () => { const p = G.view().pick(st.mouse.x, st.mouse.y), u = me(); return { px: p.x, pz: p.z, ang: Math.atan2(p.x - u.x, p.z - u.z) }; };
  const walk = () => { let x = 0, z = 0; for (const k of st.keys) if (K[k]) { x += K[k][0]; z += K[k][1]; } const l = Math.hypot(x, z) || 1; G.send('mover', { x: x / l, z: z / l }); };
  addEventListener('keydown', (e) => {
    if (e.target.tagName === 'INPUT') return; if (e.code === 'Escape') { G.escape(); return; } if (e.repeat) { if (K[e.code] || e.code === 'Space') e.preventDefault(); return; }
    if (G.modalKey(e.code)) { e.preventDefault(); return; } if (!live()) return; mode(false);
    if (K[e.code]) { st.keys.add(e.code); walk(); e.preventDefault(); return; }
    const S = { KeyQ: 'q', KeyE: 'w', KeyR: 'r' }[e.code]; if (S) { const c = cursor(); G.send('hab', { slot: S, ...c }); return; }
    if (e.code === 'Space') { e.preventDefault(); G.send('esquivar'); } else if (e.code === 'KeyF') G.send('vasculhar'); else if (e.code === 'KeyX') G.send('descansar'); else if (/^Digit[123]$/.test(e.code)) G.quick(+e.code[5] - 1, cursor());
  });
  addEventListener('keyup', (e) => { if (st.keys.delete(e.code)) walk(); }); addEventListener('blur', () => { st.keys.clear(); st.down = false; if (live()) { G.send('mover', { x: 0, z: 0 }); G.send('atacar', { on: false }); } });
  addEventListener('pointermove', (e) => { if (e.pointerType === 'mouse') { st.mouse.x = e.clientX; st.mouse.y = e.clientY; } });
  const gl = $('gl'); gl.addEventListener('pointerdown', (e) => { if (e.pointerType !== 'mouse' || !live()) return; mode(false); st.mouse.x = e.clientX; st.mouse.y = e.clientY; if (e.button !== 0) return; const b = G.boxAt(cursor()); if (b) { G.send('vasculhar', { box: b.id }); return; } st.down = true; });
  addEventListener('pointerup', (e) => { if (e.pointerType === 'mouse' && st.down) { st.down = false; if (live()) G.send('atacar', { on: false }); } }); gl.addEventListener('contextmenu', (e) => e.preventDefault()); document.addEventListener('contextmenu', (e) => e.preventDefault());
  addEventListener('wheel', (e) => { if (live()) G.view().zoom = Math.max(0.7, Math.min(1.45, G.view().zoom * (e.deltaY > 0 ? 1.08 : 0.925))); }, { passive: true });
  addEventListener('touchstart', () => mode(true), { passive: true, capture: true }); document.addEventListener('gesturestart', (e) => e.preventDefault()); document.addEventListener('dblclick', (e) => e.preventDefault());

  /* direcional flutuante: nasce onde o polegar encosta */
  const pad = $('pad'), stick = $('stick'), nub = stick.firstElementChild; let sp = null; const pts = new Map(); let pinch = 0;
  const rest = () => { stick.classList.remove('on'); stick.style.cssText = ''; nub.style.transform = ''; };
  pad.addEventListener('pointerdown', (e) => { if (!live()) return; mode(e.pointerType !== 'mouse'); if (sp) return; pad.setPointerCapture(e.pointerId); sp = { id: e.pointerId, x: e.clientX, y: e.clientY }; stick.classList.add('on'); stick.style.left = `${e.clientX - 62}px`; stick.style.top = `${e.clientY - 62}px`; stick.style.bottom = 'auto'; });
  pad.addEventListener('pointermove', (e) => { if (!sp || e.pointerId !== sp.id) return; let dx = e.clientX - sp.x, dy = e.clientY - sp.y, d = Math.hypot(dx, dy); const M = 52; if (d > M) { if (d > M + 26) { sp.x += (dx / d) * (d - M - 26); sp.y += (dy / d) * (d - M - 26); stick.style.left = `${sp.x - 62}px`; stick.style.top = `${sp.y - 62}px`; } dx = (dx / d) * M; dy = (dy / d) * M; } nub.style.transform = `translate(${dx}px,${dy}px)`; const v = Math.min(1, d / 34); G.send('mover', d < 7 ? { x: 0, z: 0 } : { x: (dx / Math.hypot(dx, dy)) * v, z: (dy / Math.hypot(dx, dy)) * v }); });
  const endS = (e) => { if (sp && e.pointerId === sp.id) { sp = null; rest(); G.send('mover', { x: 0, z: 0 }); } }; pad.addEventListener('pointerup', endS); pad.addEventListener('pointercancel', endS);

  const drag = (el, on, mv, up) => { let p = null; el.addEventListener('pointerdown', (e) => { if (!live()) return; e.preventDefault(); el.setPointerCapture(e.pointerId); p = { id: e.pointerId, x: e.clientX, y: e.clientY }; on(e); }); el.addEventListener('pointermove', (e) => { if (p && e.pointerId === p.id) mv(e.clientX - p.x, e.clientY - p.y); }); const f = (e) => { if (p && e.pointerId === p.id) { const dx = e.clientX - p.x, dy = e.clientY - p.y; p = null; up(dx, dy, e.type === 'pointercancel'); } }; el.addEventListener('pointerup', f); el.addEventListener('pointercancel', f); };
  drag($('bAtk'), () => G.send('atacar', { on: true }), (x, y) => G.send('atacar', { on: true, ang: Math.hypot(x, y) > 24 ? Math.atan2(x, y) : null }), () => G.send('atacar', { on: false }));
  /* toque rápido mira sozinho; arrastar mira à mão; soltar no centro cancela */
  for (const [id, slot] of [['bQ', 'q'], ['bW', 'w'], ['bR', 'r']]) {
    let moved = false; const at = (x, y) => { const u = me(), ab = G.ability(slot), d = Math.min(1, Math.hypot(x, y) / 80) * ab.range, a = Math.atan2(x, y); return { slot, ang: a, px: u.x + Math.sin(a) * d, pz: u.z + Math.cos(a) * d }; };
    drag($(id), (e) => { moved = false; if (!st.touch) { moved = null; } }, (x, y) => { if (moved === null) return; if (Math.hypot(x, y) > 18) moved = true; if (moved) st.aim = Math.hypot(x, y) > 16 ? at(x, y) : null; }, (x, y, c) => { const a = st.aim; st.aim = null; if (c) return; if (moved && !a) return; G.send('hab', a ? a : { slot }); });
  }
  $('bD').addEventListener('pointerdown', (e) => { e.preventDefault(); if (live()) G.send('esquivar'); });
  st.frame = () => { if (!live()) { st.aim = null; return; } if (st.down) G.send('atacar', { on: true, ang: cursor().ang }); }; st.reset = () => { st.keys.clear(); st.down = false; st.aim = null; sp = null; rest(); };
  mode(matchMedia('(pointer: coarse)').matches); return st;
}

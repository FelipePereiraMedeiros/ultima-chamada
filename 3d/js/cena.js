/* Cena final: o desejo do campeão realizado, em vídeo (cenas/<campeão>.mp4, feito no Blender por fontes3d/cenas). Só baixa quando a vitória está perto. */
import { audio } from './audio.js';
/* quem já tem cena; falas: [segundo em que entra, gravação] */
export const CENAS = { dracula: { falas: [[2.6, 'desperte'], [25.2, 'castelo']] } };
const url = (k) => new URL(`../cenas/${k}.mp4`, import.meta.url).href, pronto = {}; let viva = null;
export const temCena = (k) => !!CENAS[k], emCena = () => !!viva;
export function preparaCena(k) { if (!CENAS[k] || pronto[k]) return; const v = (pronto[k] = document.createElement('video')); v.preload = 'auto'; v.playsInline = true; v.src = url(k); v.load(); }
/* toca por cima de tudo e chama fim() ao acabar, ao pular ou se o vídeo não abrir */
export function tocaCena(k, texto, volume, fim) {
  if (!CENAS[k] || viva) return fim(); preparaCena(k); const v = pronto[k], el = document.createElement('div'); delete pronto[k]; el.id = 'cena'; el.innerHTML = `<div class="tela"></div><p></p><button class="btn ghost" aria-label="Pular a cena">Pular</button>`;
  el.firstChild.append(v); el.children[1].textContent = texto; document.body.append(el); let dita = 0, t = 0, andou = -1; v.volume = Math.min(1, volume); v.muted = volume <= 0;
  const sai = () => { if (viva !== el) return; viva = null; clearInterval(t); audio.cala(); audio.silencio(false); v.pause(); el.classList.add('sai'); setTimeout(() => { el.remove(); v.removeAttribute('src'); v.load(); }, 700); fim(); };
  viva = el; audio.cala(); audio.silencio(true); requestAnimationFrame(() => el.classList.add('on'));
  /* o texto do desejo só aparece no último ato, para não contar o final antes */
  v.ontimeupdate = () => { if (v.currentTime > v.duration * 0.66) el.classList.add('texto'); const f = CENAS[k].falas[dita]; if (f && v.currentTime >= f[0]) { dita++; audio.fala(k, f[1], 0, true); } }; v.onended = v.onerror = sai; el.querySelector('button').onclick = sai;
  /* sem rede a cena não prende ninguém: 12 s parada e ela sai */
  t = setInterval(() => { if (document.hidden) { andou = -1; return; } if (v.currentTime === andou) sai(); andou = v.currentTime; }, 12000);
  document.addEventListener('visibilitychange', function h() { if (viva !== el) return document.removeEventListener('visibilitychange', h); document.hidden ? v.pause() : v.play().catch(() => {}); });
  v.play().catch(() => { v.muted = true; v.play().catch(sai); });
}

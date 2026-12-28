/* Acervo do estilo realista: busca pela rede, monta malhas e materiais. Três pacotes, cada um pedido só quando faz falta:
   base (mãos, tocha, espada e superfícies do mundo), fantasma e opera. Cada malha tem a versão cheia, uma leve para longe e outra
   bem leve só para projetar sombra. O celular recebe arquivos próprios (pasta m), já sem o que ele não desenharia. */
import * as THREE from '../vendor/three.module.min.js';
import { materiais, olhos } from './mat.js';
import { mundo, camadas, mato, SUPERF } from './mundo.js';
import { U, materiaisDoMundo } from '../render/materials.js';
const RAIZ = new URL('../../real3d/', import.meta.url).href;
export const novoEf = () => ({ uFlash: { value: 0 }, uFlashCol: { value: new THREE.Color(0xffffff) }, uStone: { value: 0 }, uGhost: { value: 1 }, uTint: { value: new THREE.Color(0, 0, 0) } });
/* lê um arquivo do acervo, com três tentativas; soma(bytes) informa o andamento */
export async function ler(n, soma) {
  for (let i = 0; ; i++) {
    let lidos = 0; try {
      const r = await fetch(RAIZ + n); if (!r.ok) throw new Error(`${n}: ${r.status}`); if (!soma || !r.body) return await r.arrayBuffer();
      const rd = r.body.getReader(), p = []; for (;;) { const { done, value } = await rd.read(); if (done) break; p.push(value); lidos += value.length; soma(value.length); } const a = new Uint8Array(lidos); let o = 0; for (const x of p) { a.set(x, o); o += x.length; } return a.buffer;
    } catch (e) { if (soma) soma(-lidos); if (i > 1) throw e; await new Promise((f) => setTimeout(f, 700 * (i + 1))); }
  }
}
export const imagem = async (n, op, soma) => createImageBitmap(new Blob([await ler(n, soma)], { type: 'image/webp' }), { colorSpaceConversion: 'none', ...op });
/* folhas prontas (ícones, caras, vultos): baixadas uma vez e servidas da memória para a página e para o 3D */
export const FOLHAS = {};
export async function folhas(soma) { await Promise.all(['icones', 'caras', 'vultos'].map(async (n) => { FOLHAS[n] = URL.createObjectURL(new Blob([await ler(n + '.webp', soma)], { type: 'image/webp' })); })); }
/* cabeçalho em JSON e, atrás dele, os números */
export const abre = (a) => { const n = new Uint32Array(a, 0, 1)[0]; return [JSON.parse(new TextDecoder().decode(new Uint8Array(a, 4, n))), 4 + n]; };
function geo(j, b, z0) {
  const v = j.nv, o = z0 + j.o, q = new Uint16Array(b, o, v * 4), nn = new Int8Array(b, o + v * 8, v * 4), u = new Uint16Array(b, o + v * 12, v * 2), d = new Float32Array(b.slice(o + v * 16, o + v * 24)), pele = j.ossos ? v * 8 : 0, I = j.i2 ? Uint16Array : Uint32Array, nx = j.ni + (j.leve ? j.leve.n : 0), z1 = o + v * 24 + pele, todos = new I(b.slice(z1, z1 + nx * I.BYTES_PER_ELEMENT)), ix = todos.subarray(0, j.ni), p = new Float32Array(v * 3), no = new Int8Array(v * 3), uv = new Float32Array(v * 2), ao = new Uint8Array(v), g = new THREE.BufferGeometry(), A = (k, a, n, z) => g.setAttribute(k, new THREE.BufferAttribute(a, n, z));
  for (let i = 0; i < v; i++) { for (let k = 0; k < 3; k++) { p[i * 3 + k] = j.lo[k] + (q[i * 4 + k] / 65535) * (j.hi[k] - j.lo[k]); no[i * 3 + k] = nn[i * 4 + k]; } ao[i] = j.ao ? q[i * 4 + 3] >> 8 : 255; uv[i * 2] = u[i * 2] / 65535; uv[i * 2 + 1] = u[i * 2 + 1] / 65535; }
  A('position', p, 3); A('normal', no, 3, true); A('uv', j.ao ? d : uv, 2); A('uv1', d, 2); A('aoV', ao, 1, true); if (j.ossos) { const s = o + v * 24; A('skinIndex', new Uint8Array(b.slice(s, s + v * 4)), 4); A('skinWeight', new Uint8Array(b.slice(s + v * 4, s + v * 8)), 4, true); }
  g.computeBoundingSphere(); const m = j.grupos.map((x) => x[0]), mk = (ind, gr) => { const x = new THREE.BufferGeometry(); for (const k in g.attributes) x.setAttribute(k, g.attributes[k]); x.setIndex(ind); x.boundingSphere = g.boundingSphere; if (gr) gr.forEach(([, s, c], i) => x.addGroup(s, c, i)); return x; };
  const r = { m, cheia: mk(new THREE.BufferAttribute(ix, 1), j.grupos), j }; r.leve = r.somb = r.cheia; if (j.leve) { const l = j.leve, li = new THREE.BufferAttribute(todos.subarray(j.ni), 1), z = l.niveis[j.ossos ? 0 : 1], e = z[z.length - 1]; r.leve = mk(li, l.niveis[0]); r.somb = mk(li); r.somb.setDrawRange(z[0][1], e[1] + e[2] - z[0][1]); } return r;
}
const TEX = {
  base: ['dcouro:d_couro', 'dla:d_la', 'dlinho:d_linho', 'ouron:ouro_n', 'nogueirac:nogueira_c', 'nogueiran:nogueira_n', 'nogueirao:nogueira_o'],
  fantasma: ['fn:f_n', 'fao:f_ao', 'dcabelo:d_cabelo', 'damascoc:damasco_c', 'damascon:damasco_n', 'veludon:veludo_n'],
  opera: ['damascoc:damasco_c', 'damascon:damasco_n', 'damascoo:damasco_o', 'ouroc:ouro_c', 'ouroo:ouro_o', 'veludon:veludo_n', ...['marmore', 'coluna', 'tapete'].flatMap((n) => ['c', 'n', 'o'].map((k) => `${n}${k}:${n}_${k}`))],
};
/* no celular, a Ópera vem comprimida (navegador antigo pega a do computador) e com texturas próprias na metade do tamanho;
   as que ela divide com o Fantasma ou com as mãos continuam inteiras */
const ZIP = typeof DecompressionStream === 'function', MEIA = /^(marmore|coluna|tapete)_|^ouro_[co]$|^damasco_o$/, solta = (b) => { const h = new Uint8Array(b, 0, 2); return h[0] === 31 && h[1] === 139 ? new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer() : b; };
export class Acervo {
  /* cheio: computador, qualidade alta; lado: tamanho das superfícies do mundo; ani: nitidez em ângulo raso */
  constructor(cheio, ani, lado) { Object.assign(this, { cheio, ani, lado, G: {}, M: {}, T: {}, ef: novoEf(), vem: {} }); }
  textura(par, soma) { const [k, n] = par.split(':'); return (this.vem[k] ||= (async () => { const x = new THREE.Texture(await imagem(`${!this.cheio && (k[0] === 'f' || MEIA.test(n)) ? 'm/t' : 't'}/${n}.webp`, { imageOrientation: 'flipY', premultiplyAlpha: 'none' }, soma)); x.flipY = false; x.wrapS = x.wrapT = k[0] === 'f' ? THREE.ClampToEdgeWrapping : THREE.RepeatWrapping; x.anisotropy = this.ani; if (k.endsWith('c')) x.colorSpace = THREE.SRGBColorSpace; x.needsUpdate = true; this.T[k] = x; })()); }
  /* um pacote: malhas, texturas e os materiais que elas vestem; os que já existem ficam */
  pacote(n, soma) { return (this.vem['_' + n] ||= (async () => { try {
    const m = !this.cheio && (n === 'fantasma' || (n === 'opera' && ZIP)) ? 'm/' : '', [a] = await Promise.all([ler(`${m}${n}.bin`, soma).then((b) => (m && n === 'opera' ? solta(b) : b)), ...TEX[n].map((p) => this.textura(p, soma))]), [J, z] = abre(a), usa = new Set(n === 'opera' ? ['marmore'] : []); for (const k in J) { this.G[k] = geo(J[k], a, z); for (const m of this.G[k].m) usa.add(n === 'base' && m === 'folha' ? 'ourom' : n === 'opera' && m === 'veludo' ? 'veludo2' : m); }
    const M = materiais(this.T, this.ef); for (const k of usa) this.M[k] = M[k]; /* mesmo os repetidos: a placa desenha na ordem em que os materiais nasceram, e misturar pacotes custou 5% na Ópera */ if (n === 'fantasma') olhos(this.G.fantasma.cheia, this.G.fantasma.m, this.M);
  } catch (e) { delete this.vem['_' + n]; for (const k in this.vem) if (k[0] !== '_' && !this.T[k]) delete this.vem[k]; throw e; } })()); }
  /* chão, paredes, mato e folhas de todas as regiões */
  async superficies(soma) {
    const S = await Promise.all(SUPERF.concat('rug', 'mato', 'mato2').map((n, i) => imagem(`${!this.cheio && i < SUPERF.length ? 'm/t' : 't'}/s_${n}.webp`, {}, soma))); U.tLeaf.value = mato(S[13], S[14], this.ani); this.W = mundo(camadas(S.slice(0, 12), S[12], this.lado, this.ani), U); materiaisDoMundo(this.W); S.forEach((i) => i.close());
  }
}

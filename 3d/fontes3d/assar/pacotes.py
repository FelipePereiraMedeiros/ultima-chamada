"""Recorta os modelos cheios no que cada tela usa de verdade.
   python3 pacotes.py <pasta real3d de origem> <pasta real3d de destino>
   base.bin (mãos, tocha, espada), opera.bin (móveis e paredes da Ópera), fantasma.bin; m/ é o jogo de arquivos do
   celular (qualidades média e baixa): só os vértices da malha leve e da sombra, e texturas na metade do tamanho."""
import json, struct, sys, os, glob, shutil, gzip
import numpy as np
from PIL import Image
de, para, SO = sys.argv[1], sys.argv[2], sys.argv[3:]  # nomes no fim: refaz só esses campeões (os cheios saem de gente.py em SAIDA/c)
os.makedirs(para + '/m/c', exist_ok=True); os.makedirs(para + '/m/t', exist_ok=True); os.makedirs(para + '/c', exist_ok=True); os.makedirs(para + '/t', exist_ok=True)

def grava(nome, cab, corpo):
    h = json.dumps(cab, separators=(',', ':')).encode(); h += b' ' * (-len(h) % 4)
    open(nome, 'wb').write(struct.pack('<I', len(h)) + h + corpo)

# ---------- cenário, mãos e Fantasma ----------
if not SO:
    J = json.load(open(de + '/modelos.json')); B = open(de + '/modelos.bin', 'rb').read()
    def peca(n, enxuta=False):
        j = dict(J[n]); v, o = j['nv'], j.pop('o')
        q, nn, u, d = (np.frombuffer(B, t, v * k, o + v * a).reshape(v, k) for t, k, a in ((np.uint16, 4, 0), (np.int8, 4, 8), (np.uint16, 2, 12), (np.float32, 2, 16)))
        ix = np.frombuffer(B, np.uint32, j['ni'], o + v * 24); s = o + v * 24 + j['ni'] * 4
        pele = [np.frombuffer(B, np.uint8, v * 4, s + v * 4 * i).reshape(v, 4) for i in (0, 1)] if 'ossos' in j else []
        lv = j.pop('leve', None); li = np.frombuffer(B, np.uint32, lv['n'], lv['o']) if lv else np.zeros(0, np.uint32); niv = lv['niveis'] if lv else None
        if enxuta: ix, j['grupos'], li, niv = li, niv[0], np.zeros(0, np.uint32), None
        todos = np.concatenate([ix, li]); usa, novo = np.unique(todos, return_inverse=True); f = lambda a: a[usa]
        j['nv'], j['ni'], v = len(usa), len(ix), len(usa); T = np.uint16 if v < 65536 else np.uint32
        if T is np.uint16: j['i2'] = 1
        if niv: j['leve'] = {'n': len(li), 'niveis': niv}
        b = b''.join(f(a).tobytes() for a in (q, nn, u, d)) + b''.join(f(a).tobytes() for a in pele) + novo.astype(T).tobytes()
        return j, b + b'\0' * (-len(b) % 4)
    def pacote(nome, nomes, **k):
        cab, corpo = {}, b''
        for n in nomes: j, b = peca(n, **k); j['o'] = len(corpo); cab[n] = j; corpo += b
        grava(f'{para}/{nome}.bin', cab, corpo)
    MAO = ['mao_d', 'mao_e', 'tocha', 'espada']
    pacote('base', MAO); pacote('opera', [n for n in J if n not in MAO + ['fantasma']]); pacote('fantasma', ['fantasma']); pacote('m/fantasma', ['fantasma'], enxuta=True)

    open(para + '/m/opera.bin', 'wb').write(gzip.compress(open(para + '/opera.bin', 'rb').read(), 9, mtime=0))  # comprimida, só para o celular

# ---------- campeões e criaturas ----------
def webp(a, b, lado, q):
    im = Image.open(a); im.resize((lado, round(lado * im.height / im.width)), Image.LANCZOS).save(b, quality=q, method=6)
for f in sorted(glob.glob(de + '/c/*.bin')):
    i = os.path.basename(f)[:-4]
    if SO and i not in SO: continue
    a = open(f, 'rb').read(); hl = struct.unpack('<I', a[:4])[0]; j = json.loads(a[4:4 + hl]); v = j['nv']; o = 4 + hl; C = []
    for t, k in ((np.uint16, 4), (np.int8, 4), (np.uint16, 2), (np.uint16, 2), (np.uint8, 4), (np.uint8, 4)):
        x = np.frombuffer(a, t, v * k, o).reshape(v, k); C.append(x); o += x.nbytes
    ix = np.frombuffer(a, np.uint32 if j.get('big') else np.uint16, j['nt'] + j['nf'] + j['nl'] + j['ns'], o); lo = j['nt'] + j['nf']; fio = max(j['meio'], j['pouco'])
    novo = np.concatenate([ix[lo:lo + j['nl']], ix[j['nt']:j['nt'] + fio], ix[lo + j['nl']:]]); usa, novo = np.unique(novo, return_inverse=True)
    m = {**j, 'nv': len(usa), 'nt': j['nl'], 'nf': fio, 'nl': 0, 'so': 1}; m.pop('big', None)
    if len(usa) >= 65536: m['big'] = 1
    grava(f'{para}/m/c/{i}.bin', m, b''.join(x[usa].tobytes() for x in C) + novo.astype(np.uint32 if 'big' in m else np.uint16).tobytes())
    for s in '_c', '_n': webp(f'{de}/c/{i}{s}.webp', f'{para}/m/c/{i}{s}.webp', 1024, 84 if s == '_c' else 86)
    # computador: a malha cheia e a sombra; a leve não é desenhada na qualidade alta
    if j['nl'] and de != para: grava(f'{para}/c/{i}.bin', {**j, 'nl': 0}, b''.join(x.tobytes() for x in C) + np.concatenate([ix[:lo], ix[lo + j['nl']:]]).tobytes()); [shutil.copy(x, para + '/c/') for x in glob.glob(f'{de}/c/{i}_*')]

if SO: sys.exit()
# ---------- superfícies: o celular usa metade do tamanho ----------
for f in sorted(glob.glob(de + '/t/*.webp')):
    n = os.path.basename(f); w = Image.open(f).width
    if n[:2] == 's_' and w == 1024: webp(f, f'{para}/m/t/{n}', 512, 84)
    if n[:2] == 'f_': webp(f, f'{para}/m/t/{n}', 1024, 86)
    if n.split('_')[0] in ('marmore', 'coluna', 'tapete') or n in ('ouro_c.webp', 'ouro_o.webp', 'damasco_o.webp'): webp(f, f'{para}/m/t/{n}', 512, 86)  # Ópera
    if de != para: shutil.copy(f, para + '/t/')
if de != para: [shutil.copy(x, para + '/c/') for x in glob.glob(de + '/c/det*')]

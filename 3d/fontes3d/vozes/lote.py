"""Corta a gravação corrida nas falas do roteiro e modula cada uma. uso: python lote.py campeao gravacao
cortes/<campeao>.json: {"fala": [inicio, fim, tom, volume LUFS]}. Sai em ../../voz/<campeao>_<fala>.mp3"""
import sys, os, json, subprocess, modula as M
AQ = os.path.dirname(os.path.abspath(__file__))
# semitons, formante, drive, subgrave, sala. Drácula: B fala, S fala terna ou sussurrada, C supremo e morte. Cada campeão ganha os seus
TONS = dict(dracula=dict(B=(-4.5, .88, .70, .12, .07), S=(-4.5, .88, .40, .06, .05), C=(-6.5, .84, 1.1, .28, .10)))
if __name__ == '__main__':
    quem, grav = sys.argv[1:3]; so = sys.argv[3:]; sai = os.path.join(AQ, '../../voz'); os.makedirs(sai, exist_ok=True)
    for n, (a, e, t, l) in json.load(open(f'{AQ}/cortes/{quem}.json')).items():
        if so and n not in so: continue
        M.modula(grav, '/tmp/z.mp3', *TONS[quem][t], max(0, a - .10), e - a + .32)
        subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-i', '/tmp/z.mp3', '-af', f'afade=t=in:d=0.03,loudnorm=I={l}:TP=-1.5', '-ar', '44100', '-ac', '1', '-b:a', '64k', f'{sai}/{quem}_{n}.mp3'], check=True)

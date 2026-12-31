import json,os,subprocess,parselmouth as pm,numpy as np
from trata import trata,N
R=json.load(open('px/notas.json')); os.makedirs('final',exist_ok=True); A={}
FIX=dict(vitoria=6,morte=14)
ALVO=dict(escolha=125,inicio=122,golpe=142,magia=125,dano=135,abate=122,morte=112,vitoria=126)
for n in N:
    L=[r for r in R if r['fala']==n]; mx=max(r['certo'] for r in L); L=[r for r in L if r['certo']>=min(mx,.97)]
    r=next((r for r in L if r['i']==FIX.get(n)),None) or max(L,key=lambda r:min(r['varia'],22)-abs(np.log2(r['tom']/140))*8-(4 if r['dur']>4.6 else 0)); f=f"px/dracula_nobre_{n}_{r['i']:02d}.wav"; _,d=trata(f,ALVO[n],f'final/dracula_{n}.mp3')
    s=pm.Sound(f'final/dracula_{n}.mp3'.replace('.mp3','.mp3')) if 0 else None; print(n,r['i'],r['certo'],r['tom'],'varia',r['varia'],'dur',round(d,1),r['ouvi'])
a=['ffmpeg','-y','-v','error']
for n in N: a+=['-i',f'final/dracula_{n}.mp3']
f=''.join(f'[{k}]apad=pad_dur=0.9[a{k}];' for k in range(8))+''.join(f'[a{k}]' for k in range(8))+'concat=n=8:v=0:a=1,aecho=0.8:0.5:55|110:0.12|0.07[o]'
subprocess.run(a+['-filter_complex',f,'-map','[o]','-b:a','128k','/mnt/user-data/outputs/Dracula voz 3 com emocao.mp3'],check=True)

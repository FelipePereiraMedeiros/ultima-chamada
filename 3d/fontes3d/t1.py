import sys; sys.path.insert(0,'.')
import bpy, numpy as np
from corpo import *; from ver import *
bpy.ops.wm.read_factory_settings(use_empty=True)
A=[('macrodetails/caucasian-male-young',.7),('macrodetails/caucasian-male-old',.3),('macrodetails/universal-male-young-averagemuscle-minweight',.45),('macrodetails/universal-male-young-averagemuscle-averageweight',.35),('macrodetails/universal-male-old-averagemuscle-averageweight',.2)]
V,T,F,FT,G=corpo(A); B,W=esqueleto(V)
print('altura',V[:,1].max()-V[:,1].min()); from collections import Counter; print(Counter(G).most_common(12)); print([n for n in B if 'finger' not in n and 'toe' not in n])
P,M=posar(V,B,W,{})
z=zup(P)
for g,c in [('body',(.6,.4,.3)),('helper-tights',(.2,.3,.6)),('helper-skirt',(.2,.6,.3)),('helper-hair',(.6,.6,.2))]:
    i=[k for k in range(len(F)) if G[k]==g]; o=malha(g,z,[F[k] for k in i]); o.data.materials.append(mat(g,c)); 
    if g!='body': o.location.x={'helper-tights':1.4,'helper-skirt':2.8,'helper-hair':4.0}[g]
foto('/tmp/t1.png',res=(1300,700),alvo=(2,0,.9),dist=6.5,ang=0.0,lente=50,amostras=8)

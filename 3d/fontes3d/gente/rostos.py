"""ossos do rosto das quatro mulheres: cada uma é uma pessoa. `python3 rostos.py saida.png` mostra as quatro em barro, de frente, três quartos e perfil, em 1 minuto e sem assar"""
D_='macrodetails/'; X_='expression/units/caucasian/'
par=lambda n,w,d=0:[(n.replace('*','l'),w+d),(n.replace('*','r'),w-d)]   # d: assimetria
CORPO={
 # filha do mar: olhos enormes e afastados, nariz quase plano, boca larga e fina, queixo que foge
 'sereia':[(D_+'caucasian-female-young',.40),(D_+'asian-female-young',.60),(D_+'universal-female-young-averagemuscle-averageweight',.6),(D_+'universal-female-young-averagemuscle-minweight',.4),('neck/neck-scale-vert-incr',.5),('neck/neck-scale-horiz-decr',.25)],
 # sacerdotisa grega: rosto quadrado, nariz reto da testa à ponta, pálpebra pesada, boca cheia
 'medusa':[(D_+'caucasian-female-young',.66),(D_+'african-female-young',.24),(D_+'caucasian-female-old',.10),(D_+'universal-female-young-maxmuscle-averageweight',.55),(D_+'universal-female-young-averagemuscle-averageweight',.45),('neck/neck-scale-horiz-incr',.25)],
 # bruxa de cinquenta e tantos: rosto comprido, maçãs altas, nariz com osso, lábio fino
 'morgana':[(D_+'caucasian-female-young',.52),(D_+'caucasian-female-old',.48),(D_+'universal-female-young-averagemuscle-minweight',.8),(D_+'universal-female-young-maxmuscle-minweight',.2),('neck/neck-scale-vert-incr',.45)],
 # noiva de dezenove anos, morta de fome: rosto redondo de menina com a carne indo embora
 'noiva':[(D_+'caucasian-female-young',1.),(D_+'universal-female-young-averagemuscle-minweight',.75),(D_+'universal-female-young-averagemuscle-averageweight',.25),('neck/neck-scale-vert-incr',.35)]}
FACE={
 'sereia':[('head/head-invertedtriangular',.75),('forehead/forehead-scale-vert-incr',.15),*par('eyes/*-eye-scale-incr',2.1,.06),*par('eyes/*-eye-trans-out',.95),*par('eyes/*-eye-corner2-up',.40),*par('eyes/*-eye-corner1-down',.40),*par('eyes/*-eye-height2-incr',.7),
  ('nose/nose-scale-depth-decr',.42),('nose/nose-greek-decr',.15),('nose/nose-scale-vert-decr',.25),('nose/nose-width1-incr',.35),('nose/nose-point-width-decr',.4),('nose/nose-flaring-decr',.4),('nose/nose-hump-decr',.3),('mouth/mouth-scale-horiz-incr',.50),('mouth/mouth-lowerlip-volume-incr',.35),('mouth/mouth-cupidsbow-decr',.4),
  ('chin/chin-prominent-decr',.20),('chin/chin-triangle',.45),*par('cheek/*-cheek-bones-incr',.45),*par('cheek/*-cheek-volume-decr',.35),*par('ears/*-ear-scale-decr',.6),('asym/asym-jaw-1-l',.3),('asym/asym-mouth-1-r',.25)],
 'medusa':[('head/head-square',.08),('head/head-oval',.35),('chin/chin-width-incr',.05),('chin/chin-prominent-incr',.22),('nose/nose-greek-incr',1.0),('nose/nose-scale-depth-incr',.18),('nose/nose-scale-vert-incr',.18),('nose/nose-width1-incr',.10),('nose/nose-hump-incr',.12),('nose/nose-point-width-decr',.25),
  *par('eyes/*-eye-corner2-up',.45),*par('eyes/*-eye-scale-incr',.40),*par('eyes/*-eye-eyefold-down',.35),*par('eyes/*-eye-trans-in',.05),('eyebrows/eyebrows-trans-up',.15),*par('cheek/*-cheek-bones-incr',.60),*par('cheek/*-cheek-volume-decr',.25),('mouth/mouth-scale-horiz-incr',.15),('mouth/mouth-lowerlip-volume-incr',.85),('mouth/mouth-upperlip-volume-incr',.80),('mouth/mouth-cupidsbow-incr',.4),('mouth/mouth-angles-down',.18),
  (X_+'eyebrows-left-inner-up',.35),(X_+'eyebrows-right-inner-up',.20),('asym/asym-nose-2-l',.35),('asym/asym-jaw-2-r',.3),('asym/asym-eye-3-l',.3)],
 'morgana':[('head/head-scale-vert-incr',.28),('head/head-rectangular',.12),('head/head-scale-horiz-decr',.22),('forehead/forehead-temple-decr',.3),*par('cheek/*-cheek-bones-incr',.95),*par('cheek/*-cheek-trans-up',.3),*par('cheek/*-cheek-volume-decr',.80),*par('cheek/*-cheek-inner-decr',.3),('chin/chin-triangle',.40),('chin/chin-height-incr',.12),('chin/chin-prominent-incr',.18),
  ('nose/nose-hump-incr',.48),('nose/nose-scale-vert-incr',.28),('nose/nose-scale-depth-incr',.10),('nose/nose-scale-horiz-decr',.40),('nose/nose-point-down',.22),*par('eyes/*-eye-corner2-up',.75),*par('eyes/*-eye-scale-incr',.25),*par('eyes/*-eye-bag-incr',.35),
  ('mouth/mouth-lowerlip-volume-incr',.05),('mouth/mouth-upperlip-volume-decr',.25),('mouth/mouth-scale-horiz-incr',.12),('mouth/mouth-angles-up',.15),(X_+'eyebrows-left-extern-up',.85),(X_+'eyebrows-right-extern-up',.40),(X_+'eyebrows-left-down',.25),(X_+'eyebrows-right-down',.25),('asym/asym-nose-1-r',.35),('asym/asym-mouth-2-l',.45),('asym/asym-jaw-3-l',.25)],
 'noiva':[('head/head-round',.42),('head/head-scale-vert-decr',.18),*par('eyes/*-eye-scale-incr',1.4,.05),*par('eyes/*-eye-corner2-down',.40),*par('eyes/*-eye-bag-incr',.4),*par('cheek/*-cheek-inner-decr',.35),*par('cheek/*-cheek-volume-decr',.30),*par('cheek/*-cheek-bones-incr',.15),
  ('nose/nose-scale-vert-decr',.28),('nose/nose-scale-horiz-decr',.40),('nose/nose-point-up',.38),('nose/nose-curve-concave',.30),('nose/nose-scale-depth-decr',.12),('mouth/mouth-scale-horiz-decr',.32),('mouth/mouth-lowerlip-volume-incr',.55),('mouth/mouth-upperlip-volume-incr',.60),('mouth/mouth-cupidsbow-incr',.5),('mouth/mouth-angles-down',.22),('chin/chin-height-decr',.18),('chin/chin-width-decr',.45),
  (X_+'eyebrows-left-inner-up',.90),(X_+'eyebrows-right-inner-up',.65),('asym/asym-eye-2-r',.35),('asym/asym-mouth-2-r',.35),('asym/asym-jaw-1-r',.3)]}
ALVOS={k:CORPO[k]+FACE[k] for k in CORPO}; ALTURA=dict(sereia=1.74,medusa=1.80,morgana=1.79,noiva=1.70)
if __name__=='__main__':
    import sys; from gente import *; from ver import foto,mat
    ids=[a for a in sys.argv[2:]] or list(ALVOS); pl=mat('pele',(.55,.40,.33),.55); ol=mat('olho',(.8,.8,.78),.2); lb=mat('iris',(.05,.12,.12),.2)
    for i,n in enumerate(ids):
        c=Corpo(n,ALVOS[n],ALTURA[n]); o=c.peca('r',lambda q:q[2]>c.zp-.06,2); print(n,'rolho',[round(r,4) for r in c.rolho],'dist',round((c.olho[0]-c.olho[1])[0],4)); L=[]
        for p,r in zip(c.olho,c.rolho): b=bola(p,r*.985,seg=32); b.data.materials.append(ol); q=bola(p+np.array([0,-r*.62,0]),r*.47,(1,.85,1),24); q.data.materials.append(lb); L+=[b,q]
        o.data.materials.clear(); o.data.materials.append(pl); L=[o]+L; X0=np.array([0,c.co[1]+.07,c.co[2]])
        for j,a in enumerate((0,-.6,-1.45)):
            for k in L: m=copia(k,'c'); R_=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]]); setco(m,(co(m)-X0)@R_.T+np.array([(i-(len(ids)-1)/2)*.30,0,1.-j*.31]))
        for k in L: O.remove(k)
    foto(sys.argv[1],res=(1600,1240),amostras=20,alvo=(0,0,.70),dist=6.4,ang=0,alt=.70,lente=190)

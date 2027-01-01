"""Dracula: a esposa desperta; anos depois, a mesa esta posta para tres."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from castelo import *
ATO=sys.argv[sys.argv.index('--')+1]; QS=sys.argv[sys.argv.index('--')+2]; PCT=int(sys.argv[sys.argv.index('--')+3]); AM=int(sys.argv[sys.argv.index('--')+4])
P=lambda *q:J(*q)
s=limpa(); w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.010,.014,.024,1)
def ato1():
    K=castelo(); FIM=472; d=Ator('dracula'); e=Ator('esposa'); TO=.80
    # essa
    for i,x in enumerate((-.93,-.31,.31,.93)): caixa('esquife',(x-.03,.34,0),(.60,.62,.74),K['pedra'],.02,ama=.005)
    caixa('soco',(-.03,.05,0),(2.62,.10,1.02),K['claro'],.02); caixa('tampo',(-.03,.715,0),(2.56,.13,.94),K['claro'],.03,ama=.004)
    lin=pano('linho',(.52,.50,.46),(.34,.33,.33)); n,m=60,26; vs=[J(-.03+(i/(n-1)-.5)*2.30,(.787+.006*math.sin(i*.9+j)*math.sin(j*.7) if abs(j/(m-1)-.5)<.36 else .787-.22*((abs(j/(m-1)-.5)-.36)/.14)**1.3),(.47+.02+.012*math.sin(i*1.1))*(1 if j/(m-1)>.5 else -1)*min(1,abs(j/(m-1)-.5)/.36)) for j in range(m) for i in range(n)]; o=obj('lencol',vs,[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(m-1) for i in range(n-1)],lin,True); o.modifiers.new('e','SOLIDIFY').thickness=.008
    al=pano('almofada',(.20,.03,.05),(.10,.015,.03)); b=caixa('almofada',(-.90,.87,0),(.50,.15,.60),al,.0); b.modifiers.clear(); q=b.modifiers.new('s','SUBSURF'); q.levels=q.render_levels=3
    e.achata(); e.deitada(.72,TO+.085); H=.72
    for l,sg,f_ in (('R',1,1),('L',-1,1),('R',1,352),('L',-1,352)): e.alcanca(l,J(-.10+.07*(sg<0),1.005+.02*(sg<0),.075*sg),J(.1,-.2,sg),palma=J(0,-1,0),dedos=J(.30,-.10,-.9*sg),f=f_)
    e.mao('R','solta',1); e.mao('L','solta',1); e.palp('fechada',1); e.rosto('neutra',1)
    for f in (1,352): e.gira('head',(.10,0,0),f); e.gira('nk',(.08,0,0),f); e.gira('chest',(0,0,0),f)
    px=-.30; pf=lambda f:J(px,1.16,.02)
    # rosas
    rr=random.Random(8); RS=[]
    for i in range(24):
        sg=1 if i%2 else -1; x=rr.uniform(-1.15,1.1); z=sg*rr.uniform(.36,.43); r=rosa(f'rosa{i}',(x,.812,z),(rr.uniform(-.5,.5),.75,sg*rr.uniform(.3,1.)),rr.uniform(.042,.058),i,False,.0 if i%3 else .22); RS.append((abs(x-px),r))
    for i in range(6): x=-1.05+i*.41; r=rosa(f'rosc{i}',(x+rr.uniform(-.08,.08),.125,.465+rr.uniform(-.01,.02)),(rr.uniform(-.6,.6),.7,rr.uniform(.2,.9)),.05,40+i,False,.20); RS.append((abs(x-px)+.45,r))
    for di,r in RS:
        f0=int(212+di*78)
        for f,v,c,k in ((1,0,0,.72),(f0-1,0,0,.72),(f0+10,.5,1.,.86),(f0+34,1.,0.,1.16)): r['vida']=v; r['calor']=c; r.scale=(k,)*3; r.keyframe_insert('["vida"]',frame=f); r.keyframe_insert('["calor"]',frame=f); r.keyframe_insert('scale',frame=f)
    # velas que se acendem sozinhas
    candelabro(-1.95,-1.35,1.45,318,1,2.0,ate=FIM+8); candelabro(1.75,-1.45,1.30,326,2,2.0,ate=FIM+8)
    for i,(x,z) in enumerate(((-1.15,-.30),(-1.20,.26),(1.14,.28),(1.19,-.26))): vela((x,.782,z),.10+.05*(i%2),.026,308+i*5,1.3,60+i,ate=FIM+8)
    cortina(-.98,-2.32,.95,3.95,s=-1); cortina(.98,-2.32,.95,3.95,s=1)
    # conde
    d.poe(px+.02,-.70,0); d.mao('R','concha',1); d.mao('L','concha',1); ch=Chama('chama',.62,16,FIM+8,1); rs=lambda f,a:a*math.sin(f*.11)
    def conde(f,h,incl,cab,z=.04,ol=None):
        d.gira('hips',(incl*.35,0,0),f); d.gira('chest',(incl*.65,rs(f,.02),rs(f+9,.012)),f); d.sobe((0,-.01,-.05*incl),f); c=J(px,h,z)
        for l,sg in (('R',-1),('L',1)): d.alcanca(l,c+J(sg*.085,-.075,-.045),J(sg,-.55,-.35),palma=J(-sg*.55,.80,.15),dedos=J(-sg*.55,.12,.85),f=f)
        d.olha(ol or c+J(-.12,-.05,0),f,.75)
        d.gira('cA',(-incl*.55,0,0),f)
    for f in range(1,97,12): conde(f,1.30+rs(f,.006),.24,.7)
    conde(108,1.285,.27,.7); conde(126,1.27,.30,.7); conde(150,1.23,.38,.8); conde(172,1.17,.46,.8); conde(188,1.15,.48,.8); conde(204,1.19,.46,.8); conde(216,1.24,.40,.8,-.10)
    fc=e.onde('head')+J(-.22,.10,0)
    for f in range(232,344,16): conde(f,1.16,.36+rs(f,.01),.8,-.22,fc)
    for f,h,k,w_ in ((1,1.335,.62,16),(96,1.335,.62,16),(108,1.325,.62,16),(126,1.31,.62,16),(150,1.27,.60,16),(172,1.20,.54,15),(188,1.13,.44,13),(200,1.06,.24,10),(210,.99,.05,5),(214,.97,.04,0)): ch.em((px,h+.006*math.sin(f),.045),f,k,w_)
    for i in range(1,9): 
        for c in curvas(ch.e): pass
    some([m_ for m_ in bpy.data.objects if m_.parent==ch.e and m_.type=='MESH'],1,213)
    tr=ponto('dentro',(px,1.12,.05),0,(1.,.45,.12),.10)
    for f,v in ((1,0),(196,0),(212,5),(240,4),(300,2),(340,0)): tr.data.energy=v; tr.data.keyframe_insert('energy',frame=f)
    for f,v,c in ((1,0,0),(200,0,0),(202,.02,1.),(262,.48,1.),(292,1.0,.6),(312,1.15,0.)): e.valor('vida',v,f); e.valor('calor',c,f)
    faiscas((px,1.05,.03),196,350,46,3,.8,.5)
    # desperta
    e.palp('fechada',2); e.palp('meia',282); e.palp('fechada',287); e.palp('meia',296); e.palp('aberta',303); e.pisca(326); e.rosto('terno',322)
    for f,x,y in ((296,.0,-.1),(303,-.12,-.30),(330,-.10,-.42)): e.gira('oj0',(x,y,0),f); e.gira('oj1',(x,y,0),f)
    for f,a,b in ((296,.10,0),(318,.02,-.16),(344,0,-.20)): e.gira('head',(a,b,0),f); e.gira('nk',(a,b*.5,0),f)
    # senta; os dois se olham
    for f,k in ((353,.45),(366,.80),(380,1.10),(392,1.24),(404,1.28),(440,1.30),(472,1.30)): e.gira('hips',(0,0,0),f); e.gira('chest',(k,.30*(k-.4),0),f); e.gira('cA',(0,0,0),f)
    def perto(f,incl,zz=0.):
        d.gira('hips',(incl*.35,-.05,0),f); d.gira('chest',(incl*.65,-.10,-.03),f); d.sobe((0,-.01,-.03),f)
    conde(352,1.16,.36,.8,-.22,fc); d.poe(px+.02,-.70,0,f=1); d.poe(px+.02,-.70,0,f=352); d.palp('meia',1); d.palp('aberta',353); d.poe(-.10,-.63,.42,f=353)
    for f,i in ((353,.20),(380,.24),(404,.30),(430,.36),(472,.37)): perto(f,i)
    s.frame_set(404)
    for f in (353,366,380,392,404,420,434,446,472):
        s.frame_set(f); cd=d.onde('head')+J(0,.26,0); ce=e.onde('head')+J(0,.22,0); d.olha(ce,f,.85,tomba=-.10 if f>420 else 0,desvio=J(.42,-.05,0)); e.olha(cd,f,.85,tomba=.10 if f>430 else 0,desvio=J(.42,0,0))
        for l,sg in (('R',-1),('L',1)): d.alcanca(l,J(-.02+.16*sg*.6,1.02 if f<392 else 1.06,-.16),J(sg,-.7,-.5),palma=J(-.3,.2,1),dedos=J(-.6*sg,.1,.8),f=f)
        fa=cd+J(.20+.065*min(1,max(0,(f-404)/30)),-.17,.12); k={353:0,366:0,380:.15,392:.40,404:.72,420:.96,434:1,446:1,472:1}[f]; de=e.onde('chest')+J(.28,-.02,-.12); e.alcanca('L',de.lerp(fa,k),J(.3,-1,-.2),palma=J(-1,0,-.15),dedos=J(-.05,.80,-.60),f=f); e.alcanca('R',J(.34,.94,.12),J(.2,-.4,1),palma=J(0,-1,0),dedos=J(1,-.1,-.3),f=f)
    e.mao('L','solta',353); e.mao('R','solta',353); e.mao('L','aberta',404); d.mao('R','solta',353); d.mao('L','solta',353); d.pisca(384); d.palp('meia',432); d.palp('fechada',438); d.rosto('terno',424); d.rosto('neutra',1); d.cenho(.40,1); d.cenho(.55,200); d.cenho(.70,312); d.cenho(.80,400); e.palp('aberta',353); e.pisca(398)
    # fala: a boca troca de peca
    for a in range(58,90,8): d.rosto('fala',a); d.rosto('neutra',a+5)
    em_dois(d.arm,e.arm)
    # luz
    L=foco('lua',(1.9,5.4,-6.4),(-.35,.9,.1),5200,(.55,.72,1.),.55,.12,.2); area('recorte',(-2.6,2.6,-1.6),(-.3,1.2,-.3),60,(.45,.65,1.),.7); area('cheia',(1.2,2.4,4.2),(-.1,1.0,0),26,(.50,.62,.95),2.2); qu=area('quente',(1.6,1.6,2.0),(-.1,1.1,-.2),0,(1.,.55,.25),1.2)
    for f,v in ((1,0),(306,0),(344,30),(353,42),(472,48)): qu.data.energy=v; qu.data.keyframe_insert('energy',frame=f)
    nevoa((0,2.0,0),(6.4,4.6,6.2),.030)
    # planos
    a=Camera('a',34,2.8); a.em(1,(1.35,1.62,4.55),(-.12,1.22,-.2),(px,1.3,0)); a.em(120,(.75,1.48,3.35),(-.18,1.20,-.2),(px,1.3,0))
    b=Camera('b',70,2.2); b.em(121,(.62,1.52,1.75),(-.30,1.20,-.05),(px,1.25,.05)); b.em(216,(.38,1.38,1.45),(-.33,1.08,-.02),(px,1.08,.05))
    fh=(-.66,.99,0); c=Camera('c',62,2.4); c.em(217,(-.10,2.16,1.22),(fh[0]+.10,fh[1],.02),(fh[0],1.06,0),tomba=.95); c.em(312,(-.26,1.92,.98),(fh[0]+.04,fh[1]+.02,.02),(fh[0],1.07,0),tomba=1.12)
    g=Camera('g',60,2.2); g.em(313,(1.55,1.02,1.45),(.45,.86,.10),(.55,.83,.40)); g.em(352,(1.30,1.08,1.50),(.10,.92,.05),(.20,.83,.40))
    h=Camera('h',46,2.4); h.em(353,(2.25,1.60,.62),(-.12,1.38,-.28),(-.05,1.5,-.2)); h.em(472,(1.85,1.62,.22),(-.12,1.47,-.30),(-.08,1.5,-.25))
    corta([(1,a),(121,b),(217,c),(313,g),(353,h)])
def ato2():
    K=castelo(lua=.8); D0=473; FIM=700; d=Ator('dracula'); e=Ator('esposa'); m=Ator('menina'); mad=madeira('mesa',(.16,.075,.035),.42,(1,12,12)); ou=metal('ouro',(.80,.52,.18),.25,.35); lin=pano('toalha',(.50,.045,.07),(.26,.02,.04)); br=liso('louca',(.72,.68,.60),.18,.15)
    # mesa posta para tres, fogo, tapete
    caixa('tampo',(0,.80,-1.05),(2.5,.07,.92),mad,.018,ama=.003)
    for x in (-1.05,1.05):
        for z in (-1.36,-.74): torno('perna',[(0,0),(.05,0),(.06,.05),(.035,.12),(.06,.34),(.04,.46),(.065,.60),(.05,.77),(0,.77)],mad,14,(x,0,z))
    vs=[J((u-.5)*2.62,.842 if abs(v-.5)<.30 else .842-.26*((abs(v-.5)-.30)/.20),-1.05+(.215+.012*math.sin(u*40))*(1 if v>.5 else -1)*min(1,abs(v-.5)/.30)) if 0 else J((u-.5)*.5*2,.84+.001,-1.05+(v-.5)*.99) for v in np.linspace(0,1,12) for u in np.linspace(0,1,40)]; o=obj('caminho',vs,[(j*40+i,j*40+i+1,(j+1)*40+i+1,(j+1)*40+i) for j in range(11) for i in range(39)],lin,True); o.modifiers.new('e','SOLIDIFY').thickness=.006
    def lugar(x,z,k=1.,g=0):
        torno('prato',[(0,0),(.07*k,0),(.125*k,.016),(.128*k,.020),(.07*k,.008),(0,.006)],br,30,(x,.843,z)); torno('taca',[(0,0),(.034*k,0),(.006,.012),(.006,.075*k),(.030*k,.10*k),(.040*k,.15*k),(.036*k,.19*k),(.033*k,.185*k),(.036*k,.15*k),(.0,.105*k)],ou,20,(x+.19*k,.843,z-.06)); 
        for s_ in (-1,1): caixa('talher',(x+s_*.155*k,.848,z),(.012,.005,.17*k),ou,.002)
    lugar(-.75,-.84); lugar(.70,-.84); lugar(0.,-.80,.62)
    def cadeira(x,z,h=1.55,w_=.52,giro=0.,as_=.47):
        r=bpy.data.objects.new('cad',None); bpy.context.scene.collection.objects.link(r); r.location=J(x,0,z); r.rotation_euler.z=giro
        for q in (caixa('enc',(0,h*.5+.15,-.22),(w_,h-.3,.05),mad,.015),caixa('ass',(0,as_,0),(w_,.06,.46),mad,.015),caixa('alm',(0,as_+.05,0),(w_*.86,.06,.40),lin,.025),caixa('estofo',(0,h*.56+.1,-.185),(w_*.72,h*.42,.04),lin,.02),*[torno('pc',[(0,0),(.022,0),(.026,as_*.5),(.022,as_),(0,as_)],mad,10,(a*w_*.42,0,b*.18)) for a in (-1,1) for b in (-1,1)],*[torno('pin',[(0,0),(.03,0),(.02,.05),(.035,.09),(0,.14)],ou,12,(a*w_*.42,h-.01,-.22)) for a in (-1,1)]): q.parent=r
    cadeira(-.75,-1.62); cadeira(.70,-1.62); cadeira(0.,-1.60,1.20,.40,0,.60)
    for i,(x,z) in enumerate(((-.42,-1.10),(-.34,-1.02),(.36,-1.08),(.44,-1.0),(1.0,-1.12),(-1.08,-1.1))): vela((x,.845,z),.10+.07*((i*5)%3)/2,.022,1,1.2,80+i,ate=FIM)
    for i,x in enumerate((-.14,-.03,.09,.02)): rosa(f'r{i}',(x,1.06+.03*(i%2),-1.12+.05*(i%3)),((x)*4,1,.4),.05,i,True,.16)
    torno('vaso',[(0,0),(.05,0),(.03,.03),(.075,.10),(.05,.18),(.06,.20),(.05,.19),(0,.10)],ou,22,(-.01,.845,-1.10))
    candelabro(-1.95,-1.55,1.55,1,1,2.6,ate=FIM); candelabro(1.95,-1.55,1.45,1,2,2.6,ate=FIM); candelabro(-2.35,.55,1.5,1,3,2.6,ate=FIM)
    cortina(-.98,-2.32,.95,3.95,(.30,.03,.05),-1); cortina(.98,-2.32,.95,3.95,(.30,.03,.05),1)
    t=caixa('tapete',(0,.008,.75),(3.0,.016,1.75),pano('tapete',(.30,.045,.06),(.14,.03,.06)),.004); caixa('orla',(0,.005,.75),(3.16,.014,1.90),pano('orla',(.50,.34,.12)),.004)
    # lustre de velas
    fe=bpy.data.materials['ferro']; o=torno('aro',[(.62,0),(.65,0),(.65,.035),(.62,.035),(.62,0)],fe,40,(0,2.75,-.7)); K['vara']([(0,2.78),(0,4.5)],.008,-.7,fe)
    for i in range(8): a=i/8*6.283; vela((.635*math.cos(a),2.785,-.7+.635*math.sin(a)),.10,.018,1,1.5,120+i,ate=FIM); cu=K['vara']([(0,0),(.1,.1)],.005,0,fe); cu.data.splines[0].points[0].co=(*J(.635*math.cos(a),2.78,-.7+.635*math.sin(a)),1); cu.data.splines[0].points[1].co=(*J(0,3.35,-.7),1)
    # o casal, de maos dadas
    [x.poe(0,-40,0,f=f) for x in (d,e) for f in (473,514)]; d.poe(-.60,-.28,.30,f=515); e.poe(-.02,-.36,-.10,f=515); d.rosto('terno',D0); e.rosto('terno',D0); d.cenho(.74,D0); m.cenho(.25,D0)
    # a menina entra correndo, da a volta neles e para no meio do tapete, rodando a capa
    TR=[(515,(3.0,1.55),-1.75),(527,(2.15,1.45),-1.7),(539,(1.25,1.35),-1.6),(551,(.35,1.30),-1.55),(561,(-.42,1.22),-1.35),(571,(-1.02,.86),-.35),(579,(-1.02,.50),.9),(587,(-.62,.42),1.75),(595,(-.10,.56),2.4)]
    for f,(x,z),g in TR: m.poe(x,z,g,f=f)
    gir=[(605,.10,.64,4.3),(615,.18,.70,6.6),(625,.22,.72,8.9),(637,.24,.73,11.2),(651,.24,.73,12.35),(664,.24,.73,12.56),(700,.24,.73,12.56)]
    for f,x,z,g in gir: m.poe(x,z,g,f=f)
    m.rosto('riso',D0); m.rosto('terno',654); m.palp('aberta',D0); m.pisca(602); m.palp('meia',630); m.palp('fechada',634); m.palp('aberta',642); m.pisca(672)
    for f in range(515,596,4):
        t=(f-515)/8*math.pi; c_=math.sin(t); y=abs(math.cos(t))*.045; m.sobe((0,y,0),f); m.gira('hips',(.20,0,.05*c_),f); m.gira('chest',(.02,.16*c_,-.05*c_),f); m.gira('head',(-.14,-.10*c_,.05*c_),f)
        for l,sg in (('R',1),('L',-1)): a=c_*sg; m.gira('ul'+l,(-.72*a+.05,0,0),f); m.gira('ll'+l,(.15+.95*max(0,-a+.25),0,0),f); m.gira('ua'+l,(.55*a+.25,0,-sg*.55),f); m.gira('fa'+l,(-.95,0,0),f)
        for o_,k in (('cA',.75),('cB',.42),('cC',.35)): m.gira(o_,(k+.12*math.sin(t*1.5+len(o_)),.12*math.sin(t),0),f)
    for f,ab,ca in ((605,1.15,.85),(615,1.40,1.0),(625,1.42,.95),(637,1.25,.55),(651,.75,.15),(666,.62,.06),(690,.62,.05)):
        m.sobe((0,.0,0),f); m.gira('hips',(0,0,0),f); m.gira('chest',(-.06,0,0),f); m.gira('cA',(ca*.6,0,0),f); m.gira('cB',(ca*.45,0,0),f); m.gira('cC',(ca*.4,0,0),f)
        for l,sg in (('R',1),('L',-1)): m.gira('ua'+l,(-.1,0,-sg*ab),f); m.gira('fa'+l,(-.30,0,0),f); m.gira('ul'+l,(-.10*sg,0,0),f); m.gira('ll'+l,(.06,0,0),f)
    for f,a,b_ in ((651,1.1,-.3),(662,2.35,-.25),(668,2.45,.35),(674,2.35,-.35),(680,2.45,.35),(686,2.35,-.30),(694,2.4,.1),(700,2.4,.1)): m.gira('uaL',(-.15,0,a),f); m.gira('faL',(-.15,0,b_),f)
    for f in (651,664,700): m.gira('uaR',(-.15 if f>651 else -.1,0,-(.42 if f>651 else .8)),f); m.gira('faR',(-.55 if f>651 else -.3,0,0),f)
    m.mao('R','aberta',D0); m.mao('L','aberta',D0)
    for f in range(515,701,8):
        s.frame_set(f); cm=m.onde('head')+J(0,.14,0); r_=.014*math.sin(f*.09); pe=e.onde('head')+J(0,.2,0); pd=d.onde('head')+J(0,.25,0)
        d.gira('chest',(.05+r_,0,0),f); e.gira('chest',(.04-r_,0,0),f); d.olha(cm if f<646 or f>682 else pe,f,.62,tomba=-.05); e.olha(cm if f<654 else pd,f,.62,tomba=.10 if f>654 else .04)
        mm=J(-.33,.93,-.17); d.alcanca('L',mm+J(-.02,.0,0),J(.2,-.5,-1),palma=J(1,0,.1),dedos=J(.35,-.85,.35),f=f); e.alcanca('R',mm+J(.03,.01,.03),J(-.2,-.5,-1),palma=J(-1,0,-.1),dedos=J(-.35,-.85,.3),f=f); d.alcanca('R',J(-.92,1.02,-.05),J(-1,-.4,-.4),f=f); e.alcanca('L',J(.18,1.06+r_*.4,.02),J(1,-.4,-.3),palma=J(-.5,0,-1),dedos=J(-.9,.25,.1),f=f)
        if f>666: m.olha(J(-.3,1.5,-.3) if 0 else J(.30,1.25,3.5),f,.6)
    d.mao('L','concha',D0); e.mao('R','concha',D0); e.pisca(562); d.pisca(590); e.pisca(632); d.pisca(664); d.palp('aberta',D0); e.palp('aberta',D0)
    em_dois(d.arm,e.arm,m.arm)
    foco('lua',(1.9,5.4,-6.4),(-.35,.9,.1),600,(.55,.72,1.),.55,.12,.2); area('lareira',(3.4,.9,1.9),(-.1,.9,0),330,(1.,.48,.18),1.1); tremula(bpy.data.objects['lareira'],D0,FIM,330,.14,5); area('cheia',(-2.2,2.6,3.6),(0,1.0,0),95,(1.,.74,.50),2.0); area('recorte',(-1.8,2.9,-1.9),(0,1.3,-.2),55,(.55,.70,1.),.7); nevoa((0,2.0,0),(6.4,4.6,6.2),.014,(1.,.88,.72))
    i=Camera('i',58,2.0); i.em(473,(-1.15,1.22,.45),(-.25,.92,-.85),(-.70,.88,-.84)); i.em(514,(-.10,1.16,.35),(.10,.90,-.85),(0,.90,-.80))
    a=Camera('a',36,2.8); a.em(515,(.75,.66,3.75),(.10,1.00,0),(.1,.9,.9)); a.em(604,(.25,.80,3.70),(-.15,1.08,-.1),(-.3,1.0,.4))
    b=Camera('b',40,2.4); b.em(605,(.55,.95,3.75),(.0,.90,0),(.15,.8,.72)); b.em(700,(.30,1.10,4.15),(-.06,1.00,-.1),(.15,.9,.72))
    corta([(473,i),(515,a),(605,b)])
globals()['ato'+ATO]()
qs=[]; FINAL=PCT==100
for t in QS.split(','):
    if '-' in t: a,b=t.split('-'); b,*p=b.split(':'); qs+=list(range(int(a),int(b)+1,int(p[0]) if p else 1))
    else: qs.append(int(t))
rende(os.path.join(AQUI,'dracula' if PCT==100 else 'prova'),qs,1152 if FINAL else 1280,864 if FINAL else 960,am=AM,pct=PCT,expo=.35)

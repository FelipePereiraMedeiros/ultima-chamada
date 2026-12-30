"""Ladrão de Túmulos: coveiro que passou a morar nas covas; leva uma tampa de caixão às costas, a pá e a lanterna dos enterros"""
from bicho import *
from roupas import *
import esculpe; from esculpe import parte,luz; luz(.95); esculpe.CORTE[0]=.6
D_='macrodetails/'; c=Corpo('goblin',[(D_+'caucasian-male-old',.75),(D_+'african-male-old',.25),(D_+'universal-male-old-averagemuscle-minweight',.7),(D_+'universal-male-old-minmuscle-minweight',.3),
 ('nose/nose-hump-incr',.8),('nose/nose-scale-vert-incr',.55),('nose/nose-point-down',.6),('cheek/l-cheek-volume-decr',1.),('cheek/r-cheek-volume-decr',1.),('cheek/l-cheek-bones-incr',.7),('cheek/r-cheek-bones-incr',.7),('chin/chin-height-incr',.45),('ears/l-ear-scale-incr',.8),('ears/r-ear-scale-incr',.8),('eyes/l-eye-bag-incr',1.),('eyes/r-eye-bag-incr',1.),('mouth/mouth-angles-down',.4),('armslegs/l-hand-scale-incr',.55),('armslegs/r-hand-scale-incr',.55),('expression/units/caucasian/eyebrows-left-down',.4),('expression/units/caucasian/eyebrows-right-down',.4)],1.62)
e=c.e; zp=c.zp; Ja={s:eixo_braco(c,s) for s in 'LR'}; PELE=(.215,.200,.145)
def ext(q,X,k,r): f=sm(-.01,-.05,q[:,1])[:,None]*.35; k=k*(1-f)+np.array([.16,.10,.075])*f; t=sm(.0,.6,ruido(X,40,5))[:,None]*.5; return k*(1-t)+np.array([.075,.062,.045])*t,r+.05
r=rosto(c,PELE,idade=1.5,labio=(.12,.075,.065),olheira=1.6,barba=.5,rubor=.35,veias=.7,pintas=1.,extra=ext,corbarba=(.5,.5,.5),pescoco=zp-.03)
of=olhos(c,iris=(.62,.48,.10),branco=(.46,.40,.24),sangue=1.,pupila=.45); casco=couro_cabeludo(c,r,lambda q:(q[:,1]>.055)&(q[:,2]<.02)|(q[:,2]<-.06),(.05,.045,.038),.002); g1,g2=rampa((.10,.09,.075),(.34,.31,.26),.6),rampa((.05,.045,.035),(.19,.17,.14),.6)
sobrancelha(c,r,g1,n=40,alt=.0125,arco=.004,esp=1.7,comp=.018); barba(c,r,[g1,g2],300,lambda q:.030+.03*np.clip((c.by-q[1])/.05,0,1),lambda q:AREA_BARBA(c,.006)(q)*.6,.0105,curl=.2); cabelo_liso(c,casco,110,lambda q:.17,[g1,g2],(bvh(r,casco),),.015,3,zc=.05,tras=.4,vol=.006,onda=.4,seg=6,peso='head')
de=[dente((c.co[0]+x,c.co[2]+c.by+.004,-c.co[1]+.017-abs(x)*.3),(0,-1,.1),l,.0042) for x,l in ((-.013,.013),(.004,.010),(.015,.014))]
# ---- materiais ----
tinta('pele',0); tinta('olho',10,cav=0); tinta('casco',1,cav=.3); tinta('dente',9,(.34,.25,.09),.4,cav=.8)
tinta('calca',1,(.050,.042,.032),.95,ruido=(16,.45),mancha=((.095,.075,.050),6,.5,.2,.7),desg=((.13,.105,.075),.53,.6),barra=(.15,.62,(.100,.074,.048),.92),cav=.9)
tinta('casaco',1,(.062,.050,.036),.95,ruido=(13,.45),mancha=((.028,.024,.019),6,.46,.2,.8),mancha2=((.115,.092,.060),13,.58,.14,.6),desg=((.17,.135,.09),.53,.65),barra=(.22,.85,(.112,.082,.052),.92),cav=.9)
tinta('gola',1,(.100,.030,.023),.95,ruido=(16,.45),mancha=((.040,.022,.018),8,.44,.3,.85),desg=((.19,.075,.055),.53,.6),cav=.95); tinta('capuz',2,(.058,.056,.044),.95,ruido=(16,.45),mancha=((.026,.024,.020),8,.42,.35,.85),desg=((.13,.12,.09),.53,.6),cav=.9); tinta('couro',4,(.055,.030,.016),.6,ruido=(26,.4),desg=((.17,.10,.055),.52,.8),mancha=((.10,.078,.054),9,.55,.2,.6),cav=.85)
tinta('faixa',2,(.150,.118,.075),.95,ruido=(30,.4),mancha=((.09,.060,.036),12,.46,.2,.85),cav=.95); tinta('ferro',6,(.095,.088,.084),.5,1,ruido=(40,.45,.3),mancha=((.062,.027,.013),34,.40,.3,.9,.92),desg=((.44,.41,.38),.53,.75),cav=.9); tinta('ouro',5,(.55,.36,.11),.30,1,ruido=(60,.3,.2),mancha=((.07,.045,.02),30,.55,.2,.8),cav=.85)
tinta('lampada',12,(.95,.42,.085),.5); tinta('unha',9,(.050,.040,.026),.5,ruido=(80,.4))
def veio(x):
    import random; random.seed(4)
    for i in range(5):
        g=.8+.35*random.random(); x.set_source_rgba(.105*g,.066*g,.038*g,1); x.rectangle(i/5,0,.2,1); x.fill()
        for j in range(60): a=i/5+random.random()*.2; x.set_source_rgba(.03,.018,.010,.55*random.random()); x.set_line_width(.002+.004*random.random()); x.move_to(a,0); x.curve_to(a+.01*random.gauss(0,1),.3,a+.01*random.gauss(0,1),.7,a,1); x.stroke()
        x.set_source_rgba(.008,.005,.003,1); x.set_line_width(.012); x.move_to(i/5,0); x.line_to(i/5,1); x.stroke()
tinta('tabua',9,(.09,.055,.03),.8,img=(papel('tabua',veio,1024,1024),1,1),ruido=(30,.4),mancha=((.045,.050,.028),7,.52,.2,.7),desg=((.24,.17,.10),.52,.8),barra=(.55,1.0,(.10,.075,.05),.7),cav=.9); tinta('cabo',9,(.155,.095,.050),.6,ruido=(70,.5),desg=((.30,.21,.12),.53,.6),cav=.8)
# ---- roupa ----
tr=colide(sub(c.peca('corpo',lambda q:True,0,'t'),1)); cal=c.peca('calca',lambda q:.07*e<q[2]<1.06*e and not c.braco(q),2,'t'); infla(cal,.014,6); z=co(cal)[:,2]/e; pano(cal,22,np.clip((z-.97)/.06,0,1),grow=.06,dobra=.5,coli=.006); esgarca(cal,lambda X:(.150*e+.035*ruido(X,26,2,3)+.025*np.abs(S(np.arctan2(X[:,1],np.abs(X[:,0])-.13)*4)))-X[:,2]); solid(cal,.0035,0)
cas=tronco(c,'casaco',.98,1.50,.026,2,8); pano(cas,26,pinos(c,cas,1),grow=.08,dobra=1.4,massa=.5,coli=.006); ab=lambda z:np.interp(z/e,[.98,1.15,1.36,1.47],[.035,.030,.050,.055]); zc=co(cas)[np.abs(co(cas)[:,0])<.15][:,2].min()+.02; base=copia(cas,'base'); abre_frente(cas,ab,0,1.53*e)
aba=saia('aba',base,zc,zc-.42,lambda t:.13+.07*max(0,-C(t))+.02*abs(S(t)),lambda v:.22+.22*v,9,.017,170,64,.004); colide(cal,.004); pano(aba,40,[1. if k<171 else 0 for k in range(len(aba.data.vertices))],dobra=1.6,massa=.6,coli=.006); O.remove(base); esgarca(aba,lambda X:(.50+.075*ruido(X,20,3)+.05*sm(.1,.5,ruido(X,7,5)))-X[:,2])
mg=[]
for s in 'LR': a,b,w=Ja[s]; d=un(w-b)
solid(aba,.0042,0); solid(cas,.0042,0); colide(cas,.005); ce,rr=contorno(cas,1.0*e)
cin=jtubo('cinto',[(ce[0]+S(a)*(rr(a)+.012),.985*e+.004*S(a*3),-(ce[1]-C(a)*(rr(a)+.012))) for a in np.linspace(0,2*pi,49)[:-1]],.0125,8,True)
# remendos costurados
bc=bvh(cas); rem=[]; li=[]
# ---- capuz e pano no rosto ----
O0=c.co; pc=np.array([0,c.J('neck01')[1]+.01,0])
def fca(u,v):
    mx=np.interp(v,[0,.10,.24,.50,.78,1],[2.98,2.95,2.62,2.30,2.42,3.0]); t=(u*2-1)*mx; r0=np.interp(v,[0,.12,.30,.55,.75,.90,1],[.175,.132,.104,.112,.104,.066,.010])*e; z=np.interp(v,[0,.12,.30,.55,.75,.90,1],[zp-.075,zp-.012,zp+.030,O0[2]+.002,O0[2]+.070,O0[2]+.112,O0[2]+.128]); y=O0[1]+.083*e+np.interp(v,[0,.5,.8,1],[-.020,-.006,.004,.030]); fr=max(0,-C(t))
    pr=.0075*S(t*7+2.2*S(v*5)+v*7)*sm(.80,.45,v)+.0045*S(t*15+v*11)*sm(.6,.2,v)+.006*S(v*26+abs(t)*2.4)*sm(.25,.40,v)*sm(.75,.55,v)*sm(1.2,2.2,abs(t)); w=np.exp(-((abs(u*2-1)-1)/.05)**2)*sm(.12,.3,v)
    return (S(t)*(r0+pr)*.93,y+C(t)*(r0*1.03+pr)-fr*.016*sm(.35,.6,v)+w*.006,z-.030*abs(S(t))*sm(.2,0,v)-.012*fr*sm(.75,.95,v)*0)
cap=grade('capuz',fca,150,70,(.8,.45)); infla(cap,lambda X:.0035*ruido(X,28,4)+.0015*ruido(X,70,5)); solid(cap,.0062,1,0); bico=tubo('bico',suave([(0,O0[1]+.085,O0[2]+.098),(.004,O0[1]+.150,O0[2]+.082),(.010,O0[1]+.205,O0[2]+.010),(.012,O0[1]+.205,O0[2]-.050)],5),np.linspace(.052,.008,16),14)
gol=grade('gola',lambda u,v:(lambda t:(S(t)*(.088+.105*v+.012*S(t*6+v*4))*e,pc[1]-C(t)*(.082+.075*v+.010*S(t*5))*e,zp-.004-.075*v*(1+.35*abs(S(t)))+.010*S(t*7+v*5)*v))(u*2*pi),110,18,(1.,.2)); infla(gol,lambda X:.003*ruido(X,40,5)); solid(gol,.005,0)
fx=[solid(faixa_braco(c,s,.30,.95,5.4,.030,lambda k:.0490*e-.022*(k-.3)*e,sem=2+i),.0016,0) for i,s in enumerate('LR')]
unh=[cone(p-d*.013,p+d*.012,.0066 if f==1 else .0058,9,.0016,4) for s in 'LR' for p,d,f in dedos(c,s)]
mo=[]
for s in 'LR':
    o=mao(c,s,2); X=co(o); k=cor_pele(o,(.175,.155,.110),3); g=sm(-.01,.075,(X-Ja[s][2])@un(Ja[s][2]-Ja[s][1]))[:,None]*.75; k=k*(1-g)+np.array([.038,.029,.021])*g; pinta(o,k,.7); mo.append(o)
bo=botas(c,.24,.007,.008,.010)
# ---- tampa de caixão às costas, com a placa do último dono ----
yb=max(ray(bvh(cas),x,1.25*e,.1,1.) for x in (-.08,0,.08))+.034; TC=np.array([.0,yb,1.115*e]); Rt=np.array(Matrix.Rotation(.13,3,'X'))@np.array(Matrix.Rotation(-.12,3,'Y')); pf=[(-.110,-.50),(.110,-.50),(.205,.27),(.118,.46),(-.118,.46),(-.205,.27)]
def tampa(pf,y0,y1,k): 
    n=len(pf); q=cria('tampa',[TC+Rt@np.array([x*k,y0,z*(1-(1-k)*.45)]) for x,z in pf]+[TC+Rt@np.array([x*k,y1,z*(1-(1-k)*.45)]) for x,z in pf],[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]); bm=bmesh.new(); bm.from_mesh(q.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(q.data); bm.free(); mod(q,'BEVEL',width=.0035,segments=2,limit_method='ANGLE'); aplica(q); 
    for _ in range(4): mod(q,'SUBSURF',levels=1,subdivision_type='SIMPLE'); aplica(q)
    X=co(q); me=q.data; u=me.uv_layers.new(name='uv').data; L=(X-TC)@Rt; [setattr(u[l.index],'uv',(L[l.vertex_index][0]/.42+.5,L[l.vertex_index][2])) for l in me.loops]; infla(q,lambda P:.0013*ruido(P*np.array([1,1,.12]),130,3)-.004*sm(.5,.8,ruido(P,26,5))); return q
tp=[tampa(pf,0,.020,1.),tampa(pf,.018,.032,.80)]; TT=lambda x,y,z:TC+Rt@np.array([x,y,z]); fe=[]; ou=[]
cz=[caixa(TT(0,.036,.05),(.020,.009,.34),.002,Rt),caixa(TT(0,.036,.115),(.150,.009,.020),.002,Rt)]; ou+=cz+[caixa(TT(0,.035,-.23),(.11,.006,.055),.002,Rt)]
for s in (-1,1):
    for z in (-.30,.18): x=s*(.155 if z>0 else .110)*.80; fe+=[bola(TT(x*1.12,.024,z+q),.0085,seg=8) for q in (-.05,.05)]+[tubo('alca',[TT(x*1.12,.024,z-.05),TT(x*1.16,.048,z-.035),TT(x*1.16,.050,z+.035),TT(x*1.12,.024,z+.05)],.0055,7)]
    for z in (-.44,-.1,.2,.40): fe.append(tubo('prego',[TT(s*np.interp(z,[-.5,.27,.46],[.10,.19,.11]),.012,z),TT(s*np.interp(z,[-.5,.27,.46],[.10,.19,.11]),.030,z)],[.0035,.0070],7))
# cordas que prendem a tampa, cruzadas no peito
bq=bvh(cas,gol); cor_=[]
for s in (1,-1):
    P_=[]
    for t in np.linspace(0,1,40): x=s*(.125-.21*t)*e; z=(1.485-.44*t)*e; y=min([ray(bq,x+dx,z,-.02) for dx in (-.05,-.025,0,.025,.05)])-.010; P_.append((x,y,z))
    P_=np.array(P_); P_[:,1]=np.minimum(P_[:,1],np.convolve(np.pad(P_[:,1],5,'edge'),np.ones(11)/11,'valid')); P_[:,1]=np.convolve(np.pad(P_[:,1],6,'edge'),np.ones(13)/13,'valid')-.004; topo=np.array([s*.128*e,yb-.02,1.47*e]); P_=np.r_[[topo,[s*.128*e,(yb+P_[0,1])/2,1.505*e]],P_,[[-s*.155*e,(P_[-1,1]+yb)/2-.01,1.02*e],[-s*.12*e,yb-.01,1.04*e]]]; cor_.append(tubo('corda',suave(P_,2),.0085,8))
# ---- lanterna no cinto, molho de anéis, pá ----
LA=np.array([.205*e,ce[1]-.075,.80*e]); lt=[]; vd=[tubo('luz',[LA+[0,0,-.030],LA+[0,0,-.012],LA+[0,0,.010],LA+[.002,0,.036]],[.008,.019,.016,.001],10)]
hx=[(C(k*pi/3)*.038,S(k*pi/3)*.038) for k in range(6)]
for x,y in hx: lt.append(tubo('v',[LA+[x,y,-.052],LA+[x,y,.045]],.0036,6))
lt+=[tubo('b',[LA+[0,0,-.066],LA+[0,0,-.060],LA+[0,0,-.050],LA+[0,0,-.048]],[.040,.047,.047,.036],12),tubo('t',[LA+[0,0,.042],LA+[0,0,.050],LA+[0,0,.072],LA+[0,0,.090],LA+[0,0,.094]],[.048,.048,.024,.013,.004],12),anel(LA+[0,0,.112],.020,.0035,18,(0,1,0))]+corrente([LA+[-.004*k,.003*k,.128+.021*k] for k in range(5)],.022,.0028)
an=anel(np.array([-.085,ce[1]-rr(-.5)-.028,.945*e]),.030,.0032,22,(0,1,.1)); ou.append(an); rg=np.random.default_rng(2)
for i in range(9): a=pi+1.1*(i/8-.5)*2; p=np.array([-.085+S(a)*.030,ce[1]-rr(-.5)-.028+.008*(i%2)-.004,.945*e+C(a)*.030-.011]); ou.append(anel(p,.0105,.0024+.0008*(i%3),14,un(rg.normal(size=3)*[1,.5,.3])))
PB=c.cabo; ex=c.eixo; lado=un(np.cross(ex,[0,0,1.])); up=np.cross(lado,ex); pa=[tubo('cb',[PB+ex*t for t in np.linspace(-.42,.44,24)],[.0132+.0012*S(i*2.1) for i in range(24)],10)]; pa.append(tubo('t',[PB-ex*.42-lado*.05,PB-ex*.42,PB-ex*.42+lado*.05],.0125,9))
def lamp(u,v): x=(u-.5)*2; w=.082*(1-.0*v)*(1 if v<.55 else max(.0,1-((v-.55)/.45)**2)**.55); return tuple(PB+ex*(.46+.25*v)+lado*x*w+up*(.020*x*x-.010*S(v*pi)))
lm=grade('lam',lamp,22,26); esgarca(lm,lambda X:.012-np.linalg.norm(X-(PB+ex*.655+lado*.055),axis=1)+.006*ruido(X,90,3)); solid(lm,.0032,0); fe+=[lm,tubo('soq',[PB+ex*.36,PB+ex*.44,PB+ex*.50,PB+ex*.56],[.0165,.0175,.0150,.0040],10)]
parte(r,4800,2.4,'corpo',(.0015,.004),['pele']); parte(of,800,1.8,'head',(.0008,.002),['olho']); parte(casco,500,.4,'head',(.002,.005),['casco']); parte(junte('dentes',de),120,1.,'head',(.0006,.0012),['dente']); parte(junte('maos',mo),2300,1.2,'corpo',(.0012,.003),['pele']); parte(junte('unhas',unh),300,.9,'corpo',(.0008,.0016),['unha'])
parte(cal,2600,.8,'calca',(.0018,.0035),['calca']); parte(cas,3400,1.,'corpo',(.0022,.0042),['casaco']); parte(aba,1900,.85,'saia',(.0022,.0042),['casaco']); parte(cap,2100,1.2,'head',(.0022,.0045),['capuz']); parte(bico,260,.8,'head',(.0015,.003),['capuz']); parte(gol,1200,1.,'chest',(.0025,.005),['gola']); parte(junte('faixas',fx),1500,.9,'corpo',(.0007,.0014),['faixa']); parte(bo,1900,.7,'pernas',(.0016,.0032),['couro'])
parte(junte('tampa',tp),1200,1.,'chest',(.0018,.0036),['tabua']); FE=lambda X:(lambda h:dict(haR=h,chest=1-h))(1.*((X-PB)@ex>.2)); pa_=junte('cabo',pa); parte(pa_,420,1.,'haR',(.001,.002),['cabo']); parte(junte('ferros',fe),1500,1.1,FE,(.0008,.0016),['ferro']); OU=lambda X:(lambda h:dict(hips=h,chest=1-h))(1.*(X[:,2]<.99*e)*(X[:,1]<.02)); parte(junte('ouros',ou),1300,1.1,OU,(.0007,.0014),['ouro']); parte(junte('cordas',cor_),900,.9,'chest',(.001,.002),['faixa']); parte(cin,300,.7,'hips',(.001,.002),['couro']); parte(junte('lanterna',lt),1000,1.1,'hips',(.0008,.0016),['ferro']); parte(junte('luz',vd),120,.5,'hips',(.001,.002),['lampada'])
O.remove(tr); assa(c)

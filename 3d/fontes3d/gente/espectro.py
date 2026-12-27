"""Alma Penada: o que ficou foi a mortalha; o rosto grita por baixo do pano colado e outras mãos empurram de dentro para sair"""
from bicho import *
B_=HUMANO(ca=1.53,om=(.18,1.45),co_=(.275,1.17),pu=(.325,.91)); EV=dict(chest=[((0,1.10,0),(0,1.40,0),.14),((-.13,1.42,0),(.13,1.42,0),.05)],hips=[((0,.85,0),(0,1.0,0),.16)],head=[((0,1.58,0),(0,1.72,.02),.10)])
for s,q in (('R',-1),('L',1)): EV['ua'+s]=[((q*.20,1.42,0),(q*.27,1.19,0),.04)]; EV['fa'+s]=[((q*.278,1.15,0),(q*.322,.93,.02),.05)]; EV['ha'+s]=[((q*.327,.90,.02),(q*.35,.72,.05),.03)]
c=Bicho('espectro','human',B_,EV,2.05,1.13,(-.34,.83,.05),(0,.1,1),p=5.); rg=np.random.default_rng(6); H=A(0,1.665,.055); T=lambda x,y,z:H+A(x,y,z)
F=Campo((-.40,.08,-.50),(.40,1.90,.42),.0066)
F.elip(T(0,.040,-.050),(.088,.108,.112),.03); F.elip(T(0,-.055,.012),(.062,.105,.070),.03); F.tubo([T(0,.028,.052),T(0,-.012,.082)],(.0125,.0155),.014)
for s in (-1,1): F.tubo([T(s*.012,.036,.050),T(s*.040,.044,.046),T(s*.070,.024,.012)],(.0125,.0135,.010),.014); F.elip(T(s*.048,-.022,.028),(.026,.019,.028),.018); F.elip(T(s*.034,.012,.060),(.0215,.0170,.022),.014,corta=True)
F.elip(T(0,-.088,.070),(.0285,.052,.060),.013,corta=True)
F.tubo([(0,1.56,-.01),(0,1.40,-.03)],(.058,.085),.05); F.tubo([(-.165,1.435,-.02),(0,1.455,-.03),(.165,1.435,-.02)],(.058,.075,.058),.05); F.tubo([(0,1.40,-.01),(0,1.20,-.01),(0,1.00,-.01),(0,.70,-.03),(0,.38,-.08),(0,.10,-.16)],(.125,.115,.120,.160,.215,.270),.05,esc=(.86,1,1))
# mãos e um segundo rosto por dentro do pano
for b,d,q in (((.055,1.215,.095),(.15,.55,.65),1),((-.090,1.03,.085),(-.35,.35,.80),-1),((.110,.80,.085),(.35,.25,.85),1)):
    b=A(*b); d=un(d); l=un(np.cross(d,A(0,0,1))); F.tubo([b-d*.06,b+d*.03],(.028,.026),.03)
    for j in range(4): e0=b+d*.035+l*(j-1.5)*.021; F.tubo([e0,e0+d*.045+l*(j-1.5)*.004,e0+d*.080+l*(j-1.5)*.007],(.0125,.0105,.0085),.013)
    F.tubo([b,b+l*q*.045+d*.030],(.014,.010),.013)
P0=A(-.045,.745,.150); F.elip(P0,(.058,.078,.050),.05); F.elip(P0+A(-.022,.018,.046),(.014,.010,.014),.012,corta=True); F.elip(P0+A(.022,.018,.046),(.014,.010,.014),.012,corta=True); F.elip(P0+A(0,-.034,.046),(.014,.022,.02),.010,corta=True)
ap=F.malha('apoio',2); colide(ap,.0045,6,16000); ba=bvh(ap); nu,nv=230,190
def fman(u,v): # pano inteiro: da coroa da cabeça até a barra
    a=u*2*pi; y=np.interp(v,[0,.10,.22,.34,.60,1],[1.838,1.800,1.640,1.505,1.05,.13]); r=np.interp(v,[0,.10,.22,.34,.42,.60,1],[.004,.105,.150,.235,.262,.285,.40]); rz=r*np.interp(v,[0,.22,.40,1],[1.12,1.05,.80,.92]); w=1+.035*S(a*8+1.5*S(a*3))*sm(.35,.7,v); return A(S(a)*r*w,y,C(a)*rz*w-.018-.07*sm(.4,1,v))
co_=jgrade('mortalha',fman,nu,nv,(1.6,1.9)); mod(co_,'WELD',merge_threshold=.0006); aplica(co_); X=jco(co_); pano(co_,46,np.clip(sm(1.812,1.832,X[:,1]),0,1),grow=.0,dobra=.35,massa=.35,coli=.005,q=6,vento=None)
# o pano gruda no rosto: puxa cada ponto até a pele de quem está embaixo
X=co(co_); Y=J2(X); w=np.exp(-(np.linalg.norm((Y-T(0,-.03,.06))/A(.080,.135,.10),axis=1))**4)*(Y[:,2]>.045); 
for n,ds in enumerate((w,)):
    for k in np.where(ds>.03)[0]:
        h=ba.ray_cast(Vector(X[k]+np.array([0,-.12,0])),Vector((0,1,0)),.30)
        if h[0] is not None: X[k]=X[k]*(1-ds[k])+(np.array(h[0])+np.array([0,-.0035,0]))*ds[k]
setco(co_,X); liso(co_,1,.4)
esgarca(co_,lambda X:(lambda Y:.27+.16*ruido(Y*A(1,.10,1),15,3)+.05*ruido(Y*A(1,.2,1),50,4)-Y[:,1])(J2(X)))
for i in range(16): a=rg.uniform(-pi,pi); y=rg.uniform(.35,1.05); p=P2((S(a)*.24,y,C(a)*.2-.05)); r_=rg.uniform(.015,.050); esgarca(co_,lambda X:r_-np.linalg.norm((X-p)*A(1.2,.9,.5),axis=1)+.022*ruido(X,40,i))
sub(co_,1); desl(co_,lambda X:.0010*ruido(X,60,9)+.0007*ruido(X*A(1,.4,1),160,8))
def pmo(X,N):
    n1=ruido(X,7,1); n2=ruido(X,34,2); k=np.tile(A(.150,.155,.146),(len(X),1)); k=mist(k,(.070,.066,.052),sm(-.1,.55,n1+.35*n2)*.8); k=mist(k,(.022,.025,.026),sm(.95,.20,X[:,1]+.16*n1)*.92); k=mist(k,(.050,.026,.014),sm(.35,.7,ruido(X,11,14))*.7); d=np.zeros(len(X))
    for s in (-1,1): e_=T(s*.034,.012,.050); d=np.maximum(d,np.exp(-(np.linalg.norm((X-e_)/A(.024,.021,.035),axis=1))**3)); l=np.exp(-((X[:,0]-e_[0]-.005*S(X[:,1]*60))/.0080)**2)*(X[:,1]<e_[1])*sm(1.30,1.60,X[:,1])*(X[:,2]>.0); k=mist(k,(.018,.016,.015),l*.85)
    d=np.maximum(d,np.exp(-(np.linalg.norm((X-T(0,-.088,.058))/A(.031,.056,.07),axis=1))**4)); k=mist(k,(.0035,.004,.005),d*.97); l=np.exp(-((X[:,0]-.004*S(X[:,1]*40))/.020)**2)*sm(1.15,1.52,X[:,1])*(X[:,1]<1.56)*(X[:,2]>0); return mist(k,(.020,.017,.015),l*.7),.90
jpinta(co_,pmo); solid(co_,.0032,0,1)
# braços secos que furaram o pano, enfaixados em trapos
Fm=Campo((-.42,.66,-.08),(.42,1.48,.18),.0040)
for s in (-1,1):
    sh,el,w=A(s*.165,1.43,-.01),A(s*.276,1.17,-.006),A(s*.326,.915,.022); Fm.tubo([sh,sh+(el-sh)*.45,el],(.034,.027,.0225),.02); Fm.elip(el+A(0,0,-.012),(.021,.024,.021),.015); Fm.tubo([el,el+(w-el)*.3,w+A(0,.03,0),w],(.022,.0245,.0150,.0170),.015); Fm.tubo([el+A(s*.008,-.01,.012),w+A(s*.008,.01,.010)],(.012,.009),.012)
    Fm.elip(w+A(s*.004,-.062,.014),(.017,.036,.032),.012)
    for j in range(4): z=.036-.021*j; q=[w+A(s*.006,-.085,z*.9+.010),w+A(s*.018,-.135+.004*j,z*1.25+.020),w+A(s*.012,-.185+.007*j,z*1.45+.034),w+A(-s*.006,-.232+.010*j,z*1.5+.040)]; Fm.tubo(q,(.0098,.0066,.0064,.0026),.007); [Fm.elip(q[k],(.0092,)*3,.004) for k in (1,2)]
    Fm.tubo([w+A(-s*.006,-.045,.040),w+A(-s*.022,-.080,.068),w+A(-s*.024,-.118,.078),w+A(-s*.018,-.146,.078)],(.0105,.0078,.0068,.0026),.008)
ma=Fm.malha('bracos',2); desl(ma,lambda X:.0016*ruido(X*A(1,.3,1),70,2)+.0008*ruido(X,150,3)); jpinta(ma,lambda X,N:(mist(mist(np.tile(A(.125,.118,.098),(len(X),1)),(.040,.034,.030),sm(-.2,.5,ruido(X,30,3)+.4*ruido(X,90,4))*.85),(.012,.011,.011),sm(.80,.69,X[:,1])*.9),.5))
fe=[]; tr=[]
for s,L in ((1,.42),(-1,.24)):
    w=A(s*.324,.925,.020); o=jgrade('g',lambda u,v:w+A(S(u*2*pi)*.0265,(v-.5)*.036,C(u*2*pi)*.0265),30,4); solid(o,.006,1); k0=P2(w+A(0,-.010,-.038)); fe+=[o,anel(k0,.012,.0036,14,(0,.3,1))]+corrente([k0+np.array([.012*S(v*6),.03*v,-L*v]) for v in np.linspace(0,1,16)],.029,.0040,.64)
br=junte('frio',[jbola(T(s*.034,.008,.030),.0042,(1.2,.8,.6),10) for s in (-1,1)])
tinta('mortalha',2,cav=1.); tinta('avesso',2,(.020,.022,.022),.95,ruido=(14,.4)); tinta('pele',0,cav=.9); tinta('ferro',6,(.050,.044,.040),.6,1,ruido=(40,.45,.3),mancha=((.045,.026,.018),60,.28,.55,.8,.9),cav=.9); tinta('frio',12,(.10,.22,.27),.5)
vr=[rampa((.030,.033,.033),(.105,.110,.104),.9),rampa((.018,.019,.019),(.075,.073,.062),.9)]; K_=lambda n:int(n*(.4 if RAP else 1)); XR=lambda X:(lambda f:dict(hips=1-f,xA=f))(sm(.85,.25,X[:,1])*.65); hs=co(co_); hs=J2(hs); hb=hs[hs[:,1]<.42]
for i in range(K_(110)): # fiapos na barra rasgada
    p=hb[rg.integers(len(hb))]+A(0,.05,0); n=un(A(p[0],0,p[2]+.08)); d=un(n*.25+A(0,-1,-.15)); L=rg.uniform(.12,.30); q=[p-n*.004]
    for k in range(3): d=un(d+A(.16*S(k*1.7+i),0,.14*C(k*1.3+i)-.05)); q.append(q[-1]+d*L/3)
    jfita(q,np.array([.030,.034,.026,.008])*rg.uniform(.6,1.4),n,7,vr[i%2],XR,ao=(.6,1),du=(0,.5))
hr=rampa((.010,.010,.010),(.060,.062,.058),.6)
for s in (-1,1):
    for i in range(K_(34)): e0,w=A(s*.276,1.17,-.006),A(s*.326,.93,.02); t=rg.uniform(-.2,1.); a=rg.uniform(0,6.28); c0=e0+(w-e0)*t+A(S(a)*.022,0,C(a)*.022); L=rg.uniform(.06,.20); jfita([c0,c0+A(S(a)*.012,-L*.5,C(a)*.012),c0+A(S(a)*.010,-L,C(a)*.010-.01)],[.022,.024,.006],(S(a),.1,C(a)),7,vr[i%2],'fa'+('L' if s>0 else 'R') if t>0 else 'ua'+('L' if s>0 else 'R'),ao=(.6,1),du=(0,.5))
RW=lambda X:(lambda h,t,f:dict(head=h,chest=(1-h)*t,hips=(1-h)*(1-t)*(1-f),xA=(1-h)*(1-t)*f))(sm(1.46,1.60,X[:,1]),sm(.90,1.20,X[:,1]),sm(.85,.25,X[:,1])*.65)
parte(co_,13500,1.,RW,(.003,.007),['mortalha','avesso']); parte(ma,3600,1.2,'corpo:uaL,uaR,faL,faR,haL,haR',(.0012,.003),['pele']); parte(junte('ferros',fe),1900,1.,lambda X:dict(faL=(X[:,0]>0)*1.,faR=(X[:,0]<=0)*1.),(.001,.002),['ferro']); parte(br,100,.4,'head',(.001,.002),['frio'])
fim(c)

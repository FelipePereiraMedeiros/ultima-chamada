"""Alma Penada: carpideira que se afogou no caminho do enterro; o cabelo molhado esconde o rosto e a sineta do cortejo ainda pende do pulso"""
from bicho import *
import esculpe; from esculpe import parte,luz; luz(.95); esculpe.CORTE[0]=.6
B_=HUMANO(qu=.98,pe=1.16,ca=1.52,om=(.158,1.415),co_=(.225,1.12),pu=(.262,.845),zp=.03)
for b in B_:
    if b[0] in ('xA','xB','xC'): b[2:]={'xA':[0,.98,0],'xB':[0,.70,-.05],'xC':[0,.42,-.11]}[b[0]]
EV=dict(chest=[((0,1.14,0),(0,1.36,0),.11),((-.11,1.40,0),(.11,1.40,0),.035)],hips=[((0,.90,0),(0,1.02,0),.13)],head=[((0,1.56,.01),(0,1.70,.02),.09)])
for s,q in (('R',-1),('L',1)): EV['ua'+s]=[((q*.165,1.39,0),(q*.222,1.14,0),.03)]; EV['fa'+s]=[((q*.226,1.10,0),(q*.260,.87,.028),.03)]; EV['ha'+s]=[((q*.264,.83,.03),(q*.285,.60,.06),.03)]
c=Bicho('espectro','human',B_,EV,2.02,1.13,(-.27,.77,.05),(0,.1,1),p=6.); rg=np.random.default_rng(6); H=A(0,1.640,.070); T=lambda x,y,z:H+A(x,y,z); nn_=.4 if RAP else 1; K_=lambda n:int(n*nn_)
# ---- corpo magro: clavículas, costelas, cintura ----
F=Campo((-.40,.60,-.22),(.40,1.86,.24),.0046)
F.elip(T(0,.045,-.052),(.078,.096,.100),.03); F.elip(T(0,-.048,.004),(.056,.092,.064),.03); F.tubo([T(0,.028,.050),T(0,-.012,.076)],(.0095,.0125),.012)
for s in (-1,1):
    F.tubo([T(s*.010,.034,.050),T(s*.036,.040,.046),T(s*.062,.022,.014)],(.0100,.0105,.008),.012); F.elip(T(s*.044,-.018,.030),(.021,.015,.024),.016); F.elip(T(s*.031,.012,.058),(.0195,.0145,.022),.012,corta=True); F.elip(T(s*.040,-.060,.030),(.013,.032,.022),.018,corta=True); F.tubo([T(s*.046,-.035,.010),T(s*.036,-.105,.020),T(0,-.132,.040)],(.012,.012,.014),.018)
F.elip(T(0,-.082,.066),(.0190,.046,.050),.010,corta=True); F.tubo([T(-.018,-.052,.056),T(0,-.040,.068),T(.018,-.052,.056)],(.005,.006,.005),.008)
F.tubo([(0,1.585,.010),(0,1.49,-.008),(0,1.40,-.022)],(.040,.037,.052),.03); [F.tubo([(s*.034,1.565,.005),(s*.012,1.405,.040)],(.009,.008),.012) for s in (-1,1)]
F.tubo([(0,1.38,-.020),(0,1.27,-.012),(0,1.14,-.008),(0,1.03,-.006),(0,.90,-.004)],(.098,.112,.090,.088,.118),.04,esc=(.84,1,1.16))
for s in (-1,1):
    F.tubo([(s*.012,1.408,.044),(s*.060,1.424,.052),(s*.112,1.434,.022),(s*.150,1.428,-.004)],(.0095,.0080,.0085,.012),.014); F.elip((s*.050,1.290,.074),(.045,.050,.030),.035)
    F.elip((s*.068,1.35,-.082),(.040,.066,.014),.020,(.1,s*-.35,s*.15))
    a,b,w=A(s*.158,1.410,-.004),A(s*.225,1.120,-.004),A(s*.262,.845,.030); F.elip(a+A(-s*.006,-.004,0),(.031,.034,.031),.05); F.tubo([(s*.030,1.485,-.022),(s*.085,1.440,-.022),a],(.020,.021,.022),.04); F.tubo([a,a+(b-a)*.35,a+(b-a)*.85,b],(.033,.0265,.0205,.0225),.02); F.elip(b+A(0,.0,-.012),(.018,.022,.018),.012); F.tubo([b,b+(w-b)*.28,b+(w-b)*.8,w],(.0215,.0235,.0145,.0155),.014); F.tubo([b+A(s*.006,-.02,-.012),w+A(s*.006,.012,-.006)],(.010,.008),.012)
    # mão comprida de osso
    F.tubo([w,w+A(s*.003,-.040,.008)],(.0150,.0165),.012)
    for j in range(4): z=.030-.0195*j; L=(1.,1.10,1.04,.86)[j]; q=[w+A(s*.002,-.030,z*.7+.004),w+A(s*.006,-.092,z*1.05+.012),w+A(s*.014,-.092-.062*L,z*1.35+.026),w+A(s*.008,-.092-.112*L,z*1.55+.042),w+A(-s*.004,-.092-.160*L,z*1.65+.046)]; F.tubo(q,(.0090,.0080,.0056,.0052,.0020),.006); [F.elip(q[k],(.0086,.0092,.0086),.004) for k in (1,2,3)]
    q=[w+A(-s*.004,-.018,.022),w+A(-s*.016,-.056,.052),w+A(-s*.018,-.096,.066),w+A(-s*.012,-.132,.070)]; F.tubo(q,(.0100,.0072,.0062,.0022),.008); [F.elip(q[k],(.0088,)*3,.004) for k in (1,2)]
co_=F.malha('corpo',2)
def costelas(X): f=S((X[:,1]+.55*np.maximum(0,X[:,2])-.25*np.abs(X[:,0]))*2*pi/.036); return sm(1.08,1.14,X[:,1])*sm(1.40,1.34,X[:,1])*sm(.035,.075,np.abs(X[:,0]))*sm(.118,.098,np.abs(X[:,0]))*f
desl(co_,lambda X:.0040*costelas(X)+.0050*np.exp(-(X[:,0]/.012)**2)*(X[:,2]<-.03)*sm(1.52,1.45,X[:,1])*np.maximum(0,S(X[:,1]*2*pi/.036))+.0014*ruido(X,40,1)+.0008*ruido(X,120,2))
def pele(X,N):
    n1=ruido(X,9,3); n2=ruido(X,45,4); k=np.tile(A(.062,.100,.122),(len(X),1)); k=mist(k,(.024,.044,.062),sm(-.2,.5,n1+.4*n2)*.8); k=mist(k,(.100,.140,.155),sm(.1,.6,-n1+.3*n2)*.45); v=np.abs(ruido(X*A(1,.7,1),24,21,3)); k=mist(k,(.020,.030,.046),np.exp(-(v/.045)**2)*.60); k=mist(k,(.034,.030,.024),sm(.45,.75,ruido(X,16,9))*.6)
    k*=(1-.35*sm(.3,-1.,costelas(X)))[:,None]; k=mist(k,(.013,.014,.016),sm(.86,.70,X[:,1])*.92); d=np.zeros(len(X))
    for s in (-1,1): d=np.maximum(d,np.exp(-(np.linalg.norm((X-T(s*.031,.012,.046))/A(.024,.020,.030),axis=1))**4))
    d=np.maximum(d,np.exp(-(np.linalg.norm((X-T(0,-.084,.050))/A(.0215,.050,.05),axis=1))**6)); k=mist(k,(.0022,.0025,.003),d); q=X-H; cb=sm(.0,.02,np.maximum(q[:,1]-.062,-(q[:,2]+.002)))*(X[:,1]>1.56); return mist(k,(.006,.007,.008),cb*.95),(lambda ag:(.74+.10*n2)*(1-ag)+.16*ag)(np.exp(-(np.abs(ruido(X*A(1,.07,1),75,31,2))/.030)**2)*sm(-.2,.3,ruido(X,12,32)))
jpinta(co_,pele); bc=bvh(co_)
# ---- vestido de luto encharcado: corpete colado e saia que se desfaz ----
cor=copia(co_,'corpete'); X=jco(cor); apaga(cor,(X[:,1]>1.40)|(X[:,1]<.90)|(np.abs(X[:,0])>.150+.0*X[:,1])); liso(cor,14,.5); infla(cor,.0085); desl(cor,lambda X:.0026*S(np.arctan2(X[:,0],X[:,2]+.01)*11+2.2*S(X[:,1]*14)+3*ruido(X,9,6))*sm(1.34,1.15,X[:,1])+.0020*np.abs(ruido(X*A(1,.5,1),26,5)))
esgarca(cor,lambda X:(lambda Y:-(Y[:,1]-(1.335+.55*np.maximum(0,.09-np.abs(Y[:,0]-.02))*-1+.25*Y[:,0]+.030*ruido(Y,30,7)))*-1)(J2(X))); 
for i,(p,r_) in enumerate((((.075,1.215,.08),.030),((.02,1.06,-.09),.034))): esgarca(cor,lambda X:(lambda Y:r_-np.linalg.norm((Y-A(*p))*A(3.2,.42,1.)+A(.35,0,0)*(Y[:,1:2]-p[1]),axis=1)+.030*ruido(Y*A(1,.5,1),70,i)+.014*ruido(Y,160,i+4))(J2(X)))
solid(cor,.0026,0)
def saia_(R1,y1,am,sd,rec): return lambda u,v:(lambda a:(lambda r,y:A(S(a)*r,y,C(a)*r*.92-.006-rec*v**1.6))(np.interp(v,[0,.10,.35,1],[.118,.138,.170,R1])+am*(.15+v)*(S(a*7+sd+1.7*S(a*2+sd)+v*1.3)*.62+S(a*17+2*S(a*3+sd)+v*2)*.38),1.005-(1.005-y1)*v))(u*2*pi)
sai=[]
for k,(R1,y1,am,sd,rec,h0,h1) in enumerate(((.235,.18,.034,0.,.17,.50,.34),(.255,.44,.026,2.1,.12,.70,.26))):
    o=jgrade('saia',saia_(R1,y1,am,sd,rec),200,110,(1.2,.85)); mod(o,'WELD',merge_threshold=.0006); aplica(o)
    esgarca(o,lambda X:(lambda Y:h0+h1*(ruido(Y*A(1,.06,1),13,3+k)*.75+.35*ruido(Y*A(1,.12,1),42,6+k))-Y[:,1])(J2(X)))
    for i in range(12): a=rg.uniform(-pi,pi); y=rg.uniform(y1+.1,.92); f_=saia_(R1,y1,0,sd,rec)((a/(2*pi))%1,(1.005-y)/(1.005-y1)); p=P2(f_); r_=rg.uniform(.012,.040); esgarca(o,lambda X:r_-np.linalg.norm((X-p)*A(1.4,1.,.40),axis=1)+.022*ruido(X,45,i+20*k))
    solid(o,.0028,0,1); sai.append(o)
sai=junte('saia',sai)
ct=[jtubo('ct',[A(S(a+k*2.1)*(.121+.004*C(a*9+k*2)),1.003+.012*S(a*2+k)+.006*S(a*9+k*2)-.010*C(a),C(a+k*2.1)*(.112+.004*C(a*9+k*2))-.006) for a in np.linspace(0,2*pi,61)[:-1]],.0080,7,True) for k in (0,1)]+[jtubo('p',[A(.045,1.00,.110),A(.056,.93,.125),A(.050,.82,.135),A(.060,.70+.04,.145)],[.009,.008,.009,.004],7,False,5),jtubo('p',[A(.040,1.00,.110),A(.030,.94,.124),A(.036,.86,.132)],[.009,.008,.004],7,False,5)]; ct=junte('cinta',ct)
tinta('pele',0,cav=.85); tinta('luto',2,(.011,.018,.025),.90,ruido=(18,.5,.15),mancha=((.024,.034,.040),7,.52,.25,.7),mancha2=((.010,.011,.013),13,.45,.25,.8),desg=((.045,.060,.068),.53,.6),cav=.95); tinta('avesso',2,(.010,.011,.013),.8,ruido=(18,.4))
tinta('bronze',5,(.150,.100,.045),.45,1,ruido=(60,.35,.3),mancha=((.045,.105,.085),26,.44,.28,.85,.8),desg=((.42,.30,.15),.53,.7),cav=.9); tinta('ferro',6,(.050,.044,.040),.6,1,ruido=(40,.45,.3),mancha=((.045,.026,.018),60,.28,.55,.8,.9),cav=.9)
# ---- sineta do cortejo, presa ao pulso direito por uma corrente ----
w=A(-.262,.845,.030); fe=[]; o=jgrade('g',lambda u,v:w+A(S(u*2*pi)*.0225,(v-.5)*.020+.018,C(u*2*pi)*.0225),30,4); solid(o,.0045,1); fe.append(o); k0=w+A(-.030,.010,.010); fe+=corrente([P2(k0+A(-.012*S(v*3),-.30*v,.006*S(v*7))) for v in np.linspace(0,1,13)],.026,.0034,.64); SB=k0+A(-.002,-.315,.004)
pf=[(.010,.012),(.012,.002),(.030,-.004),(.037,-.020),(.040,-.050),(.047,-.074),(.060,-.092),(.0605,-.097),(.054,-.095),(.040,-.070),(.034,-.040),(.028,-.016)]; sn=jgrade('sino',lambda u,v:(lambda i,f:SB+.82*A(S(u*2*pi)*(pf[i][0]*(1-f)+pf[i+1][0]*f),pf[i][1]*(1-f)+pf[i+1][1]*f,C(u*2*pi)*(pf[i][0]*(1-f)+pf[i+1][0]*f)))(min(int(v*11),10),v*11-min(int(v*11),10)),36,22); br=[sn,anel(P2(SB+A(0,.022,0)),.013,.0040,16,(0,1,.2)),jbola(SB+A(.006,-.080,0),.0105,seg=12),jtubo('b',[SB+A(0,-.02,0),SB+A(.006,-.075,0)],.004,6)]+[jtubo('fr',[SB+.82*A(S(a)*r,y,C(a)*r) for a in np.linspace(0,2*pi,33)[:-1]],.0018,6,True) for y,r in ((-.050,.0405),(-.076,.0485),(-.080,.0510))]
# ---- cabelo encharcado: mechas que descem pela testa, tapam o rosto e grudam no peito ----
hr=[rampa((.0045,.005,.006),(.020,.024,.028),.30),rampa((.006,.007,.008),(.032,.037,.040),.34),rampa((.0035,.004,.004),(.013,.015,.017),.28)]; bo=bvh(co_,cor)
HW=lambda X:(lambda h,b:dict(head=h,chest=(1-h)*(1-b),cA=(1-h)*b*(1-sm(1.05,.85,X[:,1])),cB=(1-h)*b*sm(1.05,.85,X[:,1])))(sm(1.42,1.58,X[:,1]),sm(-.02,-.10,X[:,2])*sm(1.42,1.25,X[:,1])*.75)
def mecha(p,d0,L,n,larg,alvo,rp,folga,junta=.0,t1=1.):
    al=P2(alvo) if alvo is not None else None
    def campo(q,d,k): 
        g=np.array([0,0,-1.]); v=np.array(d0_)*(1-k)**4*1.2+g*min(1,.25+k*2.6)
        if al is not None: v=v+np.array([np.clip((al[0]-q[0])*9,-.5,.5),np.clip((al[1]-q[1])*6,-.35,.35),0])*min(1,k*2)
        return v+np.array([.10*S(k*9+p[0]*300),.05*C(k*8+p[0]*200),0])
    d0_=P2(d0); Q,N=anda(P2(p),d0_,L,n,campo,(bo,),folga,.10)
    for _ in range(3): Q[1:-1]=(Q[:-2]+Q[1:-1]*2+Q[2:])/4
    if al is not None and al[1]<-.09 and larg>.008:
        z_=Q[:,2]; f_=np.clip(np.minimum((z_-1.475)/.03,(1.690-z_)/.03),0,1)*(Q[:,1]<-.03); c0,c1=-.001,.040; e_=al[0]<.02; lim=(c0-.003-abs(al[0])*.30) if e_ else (c1+.003+abs(al[0]-.04)*.30); Q[:,0]=np.where((Q[:,0]>lim) if e_ else (Q[:,0]<lim),Q[:,0]*(1-f_)+lim*f_,Q[:,0])
    N=np.array([N[0]]+[N[k] for k in range(1,len(N))]); N[2:]=N[2:]*.35+np.array([[Q[k][0]*3,(-1. if Q[k][1]<.0 else 1.),.1] for k in range(2,len(N))])*.65; N/=np.linalg.norm(N,axis=1)[:,None]
    w_=np.interp(np.linspace(0,1,n+1),[0,.10,.30,.7,1],[.10,.45,1,.85,.12])*larg; FIOS.fita(Q,w_,N,7,rp,HW,t=(0,t1),ao=(.75,1)); return Q
def raiz(th,ph): d=A(S(th)*C(ph),S(ph),C(th)*C(ph)); h=bc.ray_cast(Vector(P2(T(0,.030,-.045)+d*.4)),Vector(P2(-d)))[0]; return J2(np.array([h]))[0] if h else T(0,.12,0)
# risca torta no alto; na frente fica uma fresta por onde se vê meia boca e uma órbita
for i in range(K_(560)):
    th=rg.uniform(-pi,pi); ph=rg.uniform(.05,1.40) if .8<abs(th)<1.75 else rg.uniform(.35,1.45) if abs(th)>1.35 else np.clip(1.18+rg.normal()*.20,.80,1.5); p=raiz(th,ph); tr=abs(th)>1.35; x=p[0]; L=rg.uniform(.60,.88) if tr else rg.uniform(.45,.72)
    if tr: al=A(np.clip(x*1.6+rg.normal()*.03,-.13,.13),1.1,-.12)
    else:
        lx=np.clip(rg.normal()*.050,-.082,.082); 
        if -.004<lx<.042: lx=-.012-abs(rg.normal())*.032 if rg.random()<.60 else .046+abs(rg.normal())*.022
        
        
        if (lx<.02)!=(x<.02) and abs(x-.02)>.012: lx=-.010-abs(rg.normal())*.030 if x<.02 else .046+abs(rg.normal())*.022
        al=A(lx,1.2,.105)
    lat=.80<abs(th)<1.75
    if lat: al=A(np.sign(th)*rg.uniform(.080,.100),1.2,rg.uniform(-.02,.075)); L=rg.uniform(.50,.80)
    mecha(p,A(x*2,.35 if ph>1.1 else -.1,(-.6 if tr else .9)),L,9,rg.uniform(.009,.015),al,hr[i%3],rg.uniform(.004,.013),t1=rg.uniform(.6,1))
for i in range(K_(9)): # fios soltos que cruzam a fresta
    p=raiz(rg.uniform(-.5,.7),rg.uniform(1.0,1.4)); mecha(p,A(0,.2,1.),rg.uniform(.30,.55),11,.006,A(rg.uniform(.004,.028),1.2,.115),hr[1],.012)
# ---- véu e algas que prolongam a barra: aqui ela já não tem corpo ----
vr=[rampa((.008,.012,.016),(.034,.046,.054),.8),rampa((.006,.009,.012),(.024,.033,.040),.8)]; ag=rampa((.010,.014,.008),(.036,.046,.024),.3); XR=lambda X:(lambda a,b,d:dict(hips=1-a,xA=a*(1-b),xB=a*b*(1-d),xC=a*b*d))(sm(1.0,.84,X[:,1]),sm(.80,.58,X[:,1]),sm(.52,.30,X[:,1]))
for i in range(K_(230)):
    u=rg.random(); v=rg.uniform(.10,.75); k=i%2; p=saia_(*((.235,.18,.030,0.,.17) if k else (.255,.44,.024,2.1,.12)))(u,v); a=u*2*pi; n=un(A(S(a),0,C(a))); d=un(n*.10+A(0,-1,-.10)); L=rg.uniform(.18,.46); q=[p+n*.004]
    for j in range(5): d=un(d+A(.10*S(j*1.7+i),0,.10*C(j*1.3+i)-.05)+A(-p[0],0,-p[2]-.05)*.35*(j>1)); q.append(q[-1]+d*L/5)
    al=i%9==0; jfita(q,np.array([.030,.046,.044,.034,.020,.004])*rg.uniform(.5,1.3)*(.35 if al else 1),n,7 if al else 15,ag if al else vr[k],XR,ao=(.55,1),du=(0,.5),t=(0,rg.uniform(.6,1)))
for s in (-1,1): # trapos dos braços
    for i in range(K_(26)): b,w_=A(s*.225,1.12,-.004),A(s*.262,.845,.03); t=rg.uniform(-.75,.35); c0=(b+(w_-b)*t if t>0 else b+(A(s*.158,1.41,0)-b)*-t); a=rg.uniform(0,6.28); c0=c0+A(S(a)*.022,0,C(a)*.022); L=rg.uniform(.07,.22); jfita([c0,c0+A(S(a)*.008,-L*.33,C(a)*.010),c0+A(S(a)*.006,-L*.7,C(a)*.006-.008),c0+A(S(a)*.004,-L,-.014)],np.array([.022,.028,.020,.004]),(S(a),.1,C(a)),15,vr[i%2],('fa' if t>0 else 'ua')+('L' if s>0 else 'R'),ao=(.6,1),du=(0,.5))
parte(co_,8600,1.35,'corpo',(.0022,.005),['pele']); parte(cor,2600,1.1,'corpo:chest,hips',(.0016,.0035),['luto']); parte(sai,6800,.85,XR,(.0025,.005),['luto','avesso']); parte(ct,700,.8,'hips',(.001,.002),['luto']); parte(junte('ferros',fe),900,1.,'haR',(.0009,.002),['ferro']); parte(junte('sineta',br),1100,1.3,'haR',(.0009,.002),['bronze'])
fim(c)

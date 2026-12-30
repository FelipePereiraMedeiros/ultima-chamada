"""Aranha de Cripta: teceu o ninho dentro de um ossuário; carrega nas costas o crânio que lhe serve de tampa e os ovos em seda"""
from bicho import *
from rigs_ import SPIDER
import esculpe; from esculpe import parte,luz; luz(.95); esculpe.CORTE[0]=.6
Bo={b[0]:A(*b[2:]) for b in SPIDER}; EV=dict(hips=[((0,.55,-.10),(0,.56,.16),.14)],chest=[((0,.70,-.36),(0,.74,-.80),.24)],head=[((0,.54,.30),(0,.52,.44),.09)]); PN=[]
for i in range(4):
    for s,q in (('R',-1),('L',1)):
        a=(.45+i*.75)*q; X_,Z_=S(a),C(a); n=s+str(i); L=(1.02,.94,.92,1.06)[i]; P=lambda r,y:A(X_*r*(1 if r<.9 else 1),y,Z_*r); EV['l'+n]=[(P(.20,.54),P(.80,.95),.035)]; EV['m'+n]=[(P(.84,.98),P(1.0*L+.02,.60),.03),(P(1.0*L+.02,.60),P(1.25*L,.0),.02)]; PN.append((n,X_,Z_,L,i,q))
c=Bicho('aranha','spider',SPIDER,EV,1.05,1.18,p=6.)
rg=np.random.default_rng(8); SW_=lambda X,Z,r,y,t=0.:A(X*r-Z*t,y,Z*r+X*t)
# ---- pernas: coxa, fêmur, patela, tíbia, metatarso, tarso ----
F=Campo((-1.36,-.01,-1.36),(1.36,1.12,1.36),.0092)
def perna(n,X,Z,L,i,q):
    g=lambda r,y,t=0.:A(X*r-Z*t,y,Z*r+X*t); w=rg.uniform(-.02,.02)
    return [([g(.13,.535),g(.215,.555)],(.062,.056)),([g(.225,.560),g(.30,.640,w),g(.52,.860,w),g(.745,.985)],(.036,.052,.0465,.036)),([g(.765,.993),g(.845,.985)],(.0395,.0385)),([g(.86,.970),g(.93,.840),g(1.01*L,.640,w),g(1.065*L,.500,w)],(.0275,.0385,.0315,.0245)),([g(1.072*L,.480,w),g(1.13*L,.330,w),g(1.185*L,.165)],(.0215,.0195,.0165)),([g(1.19*L,.150),g(1.225*L,.060),g(1.245*L,.008)],(.0150,.0125,.0060))]
SEG=[]
for p in PN:
    for k,(pt,r) in enumerate(perna(*p)): F.tubo(pt,r,.010 if k else .03); SEG.append((p[0],k,suave(np.c_[np.array(pt),np.array(r)],6) if len(pt)>2 else np.c_[np.array(pt),np.array(r)]))
ju=[]
F.elip((0,.545,.03),(.205,.105,.225),.03); F.elip((0,.590,.20),(.115,.085,.125),.05); F.elip((0,.500,.02),(.13,.07,.17),.03)
for i in range(4):
    for q in (-1,1): a=(.45+i*.75)*q; F.tubo([(S(a)*.05,.640-.01*i,C(a)*.05+.02),(S(a)*.18,.620,C(a)*.19+.03)],(.006,.010),.012,corta=True)
F.elip((0,.655,.0),(.018,.02,.045),.02,corta=True)
co_=F.malha('corpo',3)
# distância ao osso da perna, para anéis e articulações
JT=np.array([g for n,k,q in SEG for g in (q[0,:3],q[-1,:3])]); from scipy.spatial import cKDTree; kj=cKDTree(JT)
def pcor(X,N):
    n1=ruido(X,9,1); n2=ruido(X,48,2); n3_=ruido(X,150,3); k=np.tile(A(.024,.018,.016),(len(X),1)); k=mist(k,(.066,.046,.031),sm(-.1,.6,n1*.5+n2*.6)*.75); k=mist(k,(.018,.014,.014),sm(.1,.7,ruido(X,20,5))*.7); d,_=kj.query(X); k=mist(k,(.21,.125,.060),np.exp(-(d/.022)**2)*.80*(np.hypot(X[:,0],X[:,2])>.28)); k=mist(k,(.012,.009,.009),np.exp(-(d/.008)**2)*.8); k=mist(k,(.17,.150,.115),sm(.1,.0,X[:,1])*.35*sm(-.2,.4,n2)); return k*(1+.25*n3_)[:,None],.50+.14*n2
desl(co_,lambda X:.0040*ruido(X,22,1)*(np.hypot(X[:,0],X[:,2])<.3)+.0016*ruido(X,60,2)-.0040*np.exp(-(kj.query(X)[0]/.0075)**2)*(np.hypot(X[:,0],X[:,2])>.21)); jpinta(co_,pcor)
# ---- abdome: seda velha, veias, e o crânio engastado ----
AB=A(0,.780,-.560); F2=Campo((-.50,.36,-1.14),(.50,1.22,-.10),.0072); F2.elip(AB,(.330,.300,.400),.04); F2.elip(AB+A(0,.060,-.04),(.300,.290,.330),.08); F2.elip(AB+A(0,-.09,.10),(.22,.20,.26),.06); F2.tubo([(0,.585,-.13),(0,.640,-.24)],(.050,.095),.04); F2.elip(AB+A(0,-.10,-.375),(.060,.055,.060),.04)
for s in (-1,0,1): F2.tubo([AB+A(s*.030,-.105,-.42),AB+A(s*.045,-.115,-.47-.02*(s==0))],(.021,.009),.012)
ab=F2.malha('abdome',4)
def veia(X): return rach(X*A(1,.8,.7),8,41,.10)
desl(ab,lambda X:.0085*ruido(X,8,1)+.0030*ruido(X,26,2)+.0014*ruido(X,75,3)+.0055*veia(X)-.007*np.exp(-(((X[:,2]-AB[2])*S(1)+0*X[:,0])/.02)**2)*0)
def pab(X,N):
    n1=ruido(X,7,7); n2=ruido(X,34,8); k=np.tile(A(.036,.027,.023),(len(X),1)); k=mist(k,(.105,.072,.046),sm(-.25,.55,n1+.4*n2)*.7); k=mist(k,(.030,.020,.022),sm(0,.6,ruido(X,13,9))*.75); k=mist(k,(.055,.020,.028),veia(X)*.65); f=np.exp(-((np.abs(X[:,0])-.10-.05*S((X[:,2])*30))/.022)**2)*sm(.86,.98,X[:,1]); k=mist(k,(.018,.012,.012),f*.8); return k,.40+.18*n2
jpinta(ab,pab)
# crânio humano preso no alto do abdome, olhando para trás e para cima: é a marca que se vê de longe
CR=AB+A(0,.285,.215); Fc=Campo((-.17,-.20,-.24),(.17,.18,.10),.0044); cranio(Fc,(0,0,0),1.42,mand=False); cr=Fc.malha('cranio',1); Rc=rmat((-.38,0,.07)); 
def poe(o): return setco(o,(lambda Y:np.c_[Y[:,0],-Y[:,2],Y[:,1]])(jco(o)@Rc.T+CR))
desl(cr,lambda X:-.0016*rach(X,22,7,.04)+.0008*ruido(X,70,5))
def pcr(X,N): n=ruido(X,18,2); n2=ruido(X,70,3); k=np.tile(A(.30,.232,.135),(len(X),1)); k=mist(k,(.115,.068,.034),sm(-.2,.5,n+.4*n2)*.85); k*=(1-.75*rach(X,22,7,.04))[:,None]; e_=np.exp(-((np.abs(X[:,0])-.045)/.026)**2-(X[:,1]/.024)**2)*sm(-.10,-.03,X[:,2]); k*=(1-.85*np.clip(e_*1.2,0,1))[:,None]; return k,.6
jpinta(cr,pcr); poe(cr); dn=junte('dentes',dentes_cranio((0,0,0),1.42,0.,(1,3,5,7,9,11,13,15,17,19,21,23,6,14))); poe(dn)
# seda: fios esticados que amarram crânio e ovos, e casulos
bv=bvh(ab,cr); fi=[]; rs=rampa((.24,.22,.18),(.58,.55,.47),.75)
def noab(d,f=.004): # ponto na superfície do abdome na direção d
    o=AB+un(d)*.8; h=bv.ray_cast(Vector(P2(o)),Vector(P2(-un(d))))[0]; return J2(np.array([h]))[0]+un(d)*f if h else AB+un(d)*.36
for i in range(52):
    a=rg.uniform(0,6.28); b=a+rg.uniform(1.7,3.6); e0=rg.uniform(.1,.9); e1=rg.uniform(-.1,.9); m=[noab(A(S(t_)*C(ee),S(ee)+.25,C(t_)*C(ee)*1.1),.004) for t_,ee in zip(np.linspace(a,b,18),np.interp(np.linspace(0,1,18),[0,.5,1],[e0,1.25,e1]))]; fi.append(jtubo('fio',m,rg.uniform(.0010,.0022),4,False,1))
ov=[]
for i,(dx,dy,dz,r) in enumerate(((.62,.30,-.30,.072),(.72,-.05,.05,.060),(-.66,.22,-.45,.078),(-.70,-.12,-.05,.056),(.42,.35,-.72,.064),(-.30,.42,-.80,.055))): p=noab(A(dx,dy,dz),r*.05); ov.append(jbola(p,r,(1,1.12,1),26,A(dx,dy,dz)))
ov=junte('ovos',ov); mod(ov,'SUBSURF',levels=1); aplica(ov); mod(ov,'SUBSURF',levels=1); aplica(ov); desl(ov,lambda X:.0065*ruido(X,24,6)+.0048*np.abs(ruido(X*A(1,.35,1),60,4))+.0024*ruido(X*A(.4,1,1),130,5)); jpinta(ov,lambda X,N:(mist(np.tile(A(.235,.205,.150),(len(X),1)),(.075,.050,.032),sm(-.3,.5,ruido(X,16,3)))*(1+.3*ruido(X*A(1,.4,1),110,5))[:,None],.72))
# ---- cabeça: quelíceras, presas, oito olhos que devolvem a luz da tocha ----
H=A(0,.560,.315); F3=Campo((-.20,.24,.16),(.20,.74,.80),.0040); T=lambda x,y,z:H+A(x,y,z); F3.elip(T(0,.010,.00),(.108,.090,.115),.03); F3.elip(T(0,.055,.050),(.066,.046,.055),.03)
for s in (-1,1): F3.tubo([T(s*.040,-.010,.070),T(s*.054,-.035,.130),T(s*.053,-.105,.155)],(.042,.050,.036),.014); F3.elip(T(s*.046,-.02,.135),(.040,.045,.045),.012)
F3.tubo([T(0,-.05,.05),T(0,-.09,.09)],(.03,.018),.02); cb=F3.malha('cabeca',2); desl(cb,lambda X:.0022*ruido(X,40,1)+.0010*ruido(X,110,2)); jpinta(cb,lambda X,N:(pcor(X,N)[0]*A(.85,.8,.8),.42))
PP=Campo((-.42,.10,.24),(.42,.66,.96),.0062); pp=[]
for s in (-1,1):
    for pt,r in (([T(s*.080,-.04,.045),T(s*.135,-.020,.115)],(.030,.030)),([T(s*.140,-.015,.125),T(s*.180,.045,.215),T(s*.185,.050,.285)],(.024,.029,.024)),([T(s*.186,.040,.305),T(s*.178,-.050,.370),T(s*.165,-.135,.400)],(.022,.024,.019)),([T(s*.163,-.150,.402),T(s*.150,-.235,.395)],(.020,.012))): PP.tubo(pt,r,.008); pp.append(np.array(pt))
pal=PP.malha('palpos',2); desl(pal,lambda X:.0014*ruido(X,60,1)); jpinta(pal,lambda X,N:(pcor(X,N)[0],.5))
pr=[jtubo('presa',[T(s*.054,-.095,.150),T(s*.056,-.130,.172),T(s*.040,-.185,.178),T(s*.018,-.232,.150)],(.022,.0195,.0115,.0010),12,False,4) for s in (-1,1)]
OL=[(.022,.072,.098,.0165),(.050,.066,.088,.0130),(.026,.100,.080,.0100),(.060,.092,.066,.0115)]; ol=junte('olhos',[jbola(T(s*x,y,z),r,seg=22) for x,y,z,r in OL for s in (-1,1)])
def pol(X,N): f=np.clip(N@un(A(0,.25,1)),0,1); k=np.tile(A(.010,.012,.008),(len(X),1)); k=mist(k,(.10,.17,.05),sm(.60,.97,f)*.8); return mist(k,(.004,.006,.003),sm(.985,.998,f)*.6),.04
jpinta(ol,pol)
gr=[]
for n,X,Z,L,i,q in PN:
    for t in (-1,1): gr.append(dente(A(X*1.243*L-Z*t*.005,.016,Z*1.243*L+X*t*.005),(X*.8-Z*t*.5,-.35,Z*.8+X*t*.5),.030,.0050,(0,-.010,0),7))
tinta('quitina',1,cav=.85); tinta('abdomen',1,cav=.8); tinta('osso',9,cav=.85); tinta('dente',9,(.30,.23,.12),.42,ruido=(80,.3),cav=.9); tinta('seda',2,cav=.6); tinta('fio',13,(.42,.39,.32),.6); tinta('olho',10,cav=0); tinta('presa',9,(.030,.012,.010),.16,desg=((.16,.05,.03),.54,.6),cav=.5)
# ---- cerdas ----
nn_=.35 if RAP else 1; K_=lambda n:int(n*nn_); R1=[rampa((.020,.014,.011),(.13,.090,.060),.6),rampa((.012,.009,.008),(.055,.040,.032),.6),rampa((.06,.040,.025),(.30,.205,.125),.55)]
# rumo das cerdas nas pernas: para fora, ao longo do membro
CL=np.concatenate([q[:-1,:3] for n,k,q in SEG]); DL=np.concatenate([np.diff(q[:,:3],axis=0) for n,k,q in SEG]); kc=cKDTree(CL)
def rperna(p,m): r=np.hypot(p[0],p[2]); return un(DL[kc.query(p)[1]])+m*.2 if r>.24 else A(p[0],.2,-.6)
pelos(co_,K_(3000),lambda p:.036+.034*float(sm(.05,.4,p[1])),.0062,R1,'corpo',rperna,1,lambda X:.35+1.*(np.hypot(X[:,0],X[:,2])>.24)*sm(.02,.12,X[:,1]),levanta=.48,seg=1,cai=.05)
pelos(ab,K_(1700),lambda p:.050+.040*rg.random(),.0075,R1,'chest',lambda p,m:A(p[0]*.6,.1,-1.),2,lambda X:sm(-.25,.2,ruido(X,7,11))*(1-.9*(np.linalg.norm(X-CR,axis=1)<.20))+.08,levanta=.32,seg=2,cai=.12)
pelos(cb,K_(420),.030,.0060,R1,'head',lambda p,m:A(p[0],-.6 if p[2]>H[2]+.10 else .5,-.3),3,lambda X:1.-1.*(np.min([np.linalg.norm(X-T(s*x,y,z),axis=1) for x,y,z,r in OL for s in (-1,1)],0)<.024),levanta=.5,seg=2); pelos(pal,K_(420),.032,.0060,R1,'head',lambda p,m:A(0,-.5,.5),4,levanta=.6,seg=2)
parte(co_,9000,.85,'corpo',(.003,.007),['quitina']); parte(ab,3000,1.1,'chest',(.003,.008),['abdomen']); parte(cr,2300,1.7,'chest',(.002,.005),['osso']); parte(dn,200,1.2,'chest',(.0008,.002),['dente']); parte(ov,1500,1.,'chest',(.002,.005),['seda']); parte(junte('fios',fi),1500,.35,'chest',(.0008,.0016),['fio']); parte(cb,1700,1.7,'head',(.002,.005),['quitina']); parte(pal,900,1.,'head',(.002,.005),['quitina']); parte(junte('presas',pr),300,1.4,'head',(.0008,.002),['presa']); parte(ol,700,1.5,'head',(.0008,.002),['olho']); parte(junte('garras',gr),330,.6,'corpo:'+','.join('m'+p[0] for p in PN),(.0008,.002),['presa'])
fim(c)

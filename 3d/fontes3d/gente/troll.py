"""Abominação do Lodo: lama e raízes que se levantaram com o que afundou ali; um barco partido nas costas, um toco no lugar da cabeça e, dentro do oco, o crânio do barqueiro"""
from bicho import *
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
import esculpe; from esculpe import parte,luz; luz(.95); esculpe.CORTE[0]=.6
B_=HUMANO(qu=.90,pe=1.10,ca=1.44,om=(.33,1.38),co_=(.47,1.03),pu=(.52,.68),zp=.07,qd=.17,jo=(.20,.46))
for b in B_:
    if b[0]=='uaL': b[2:]=[.37,1.36,-.02]
    if b[0]=='faL': b[2:]=[.60,.99,.0]
    if b[0]=='haL': b[2:]=[.68,.50,.10]
    if b[0]=='head': b[2:]=[-.05,1.44,.06]
EV=dict(hips=[((0,.80,0),(0,.98,0),.24)],chest=[((0,1.13,-.02),(.04,1.36,-.06),.27),((-.20,1.34,0),(.24,1.38,-.05),.12)],head=[((-.06,1.52,.13),(-.17,1.80,.17),.13)],uaR=[((-.35,1.34,0),(-.45,1.08,0),.07)],faR=[((-.475,1.00,0),(-.515,.74,.06),.06)],haR=[((-.525,.64,.08),(-.53,.42,.12),.07)],uaL=[((.42,1.30,-.02),(.56,1.06,0),.13)],faL=[((.61,.95,.01),(.67,.58,.09),.14)],haL=[((.69,.44,.11),(.71,.22,.16),.12)])
for s,q in (('R',-1),('L',1)): EV['ul'+s]=[((q*.17,.84,0),(q*.20,.52,.01),.11)]; EV['ll'+s]=[((q*.20,.42,.01),(q*.22,.08,.03),.13)]
c=Bicho('troll','human',B_,EV,2.45,1.40,p=5.); rg=np.random.default_rng(11); F=Campo((-.80,-.01,-.56),(.98,1.92,.62),.0100)
# ---- massa torta: o peso todo do lado do barco ----
F.elip((.02,.96,.05),(.33,.28,.30),.08); F.elip((.05,1.22,-.02),(.36,.25,.28),.10); F.elip((.16,1.40,-.14),(.30,.20,.22),.10); F.elip((-.14,1.05,.14),(.22,.20,.19),.08); F.elip((.10,.86,.15),(.24,.20,.21),.08); F.elip((-.24,1.32,-.04),(.15,.12,.14),.08); F.elip((.30,1.50,-.16),(.17,.15,.17),.08)
F.tubo([(.38,1.38,-.02),(.52,1.20,-.01),(.60,1.00,.0)],(.180,.165,.140),.07); F.tubo([(.60,1.02,.0),(.655,.78,.045),(.685,.54,.10)],(.135,.175,.150),.06); F.elip((.695,.42,.12),(.135,.140,.160),.05)
for j,(x,z,L) in enumerate(((.62,.20,.24),(.70,.24,.30),(.78,.21,.27),(.82,.12,.20))): F.tubo([(x,.40,z),(x+.015*(j-1.2),.30,z+.040),(x+.012*(j-1.2),.40-L*.62,z+.055),(x-.004,.40-L,z+.040)],(.056,.047,.036,.013),.025)
F.tubo([(-.32,1.36,.0),(-.42,1.18,.0),(-.47,1.03,.0)],(.085,.062,.048),.07); F.tubo([(-.17,.90,0),(-.20,.66,.03),(-.205,.47,.01),(-.215,.26,-.01),(-.225,.10,.02)],(.175,.145,.115,.135,.170),.07); F.tubo([(.18,.90,0),(.215,.66,.02),(.21,.47,-.01),(.23,.26,-.02),(.245,.10,.02)],(.195,.175,.150,.170,.205),.07)
F.elip((-.24,.045,.08),(.165,.060,.215),.05); F.elip((.265,.045,.07),(.205,.070,.250),.05)
# ---- os afogados ----
AF=[((.215,1.045,.330),1.18,(.05,.60,-.35)),((-.150,.930,.318),1.10,(.10,-.40,.45)),((-.215,1.215,.170),1.02,(-.15,-.80,.10))]
for p,e_,r in AF:
    R=rmat(r); M=Campo((-.11*e_,-.15*e_,-.16*e_),(.11*e_,.14*e_,.05*e_),.007); cranio(M,(0,0,0),e_,abre=.9)
    def fc(G,M=M,R=R,p=p): q=(G-A(*p))@R; ix=((q-M.lo)/M.h); d=map_coordinates(M.D,[np.clip(ix[...,i],0,M.n[i]-1) for i in range(3)],order=1); fo=np.linalg.norm(np.maximum(0,np.maximum(M.lo-q,q-(M.lo+(M.n-1)*M.h))),axis=-1); return d+fo-.004
    F.op(fc,A(*p)-.22,A(*p)+.22,.014)
for a,b,cc in (((.02,1.10,.30),(.05,1.20,.395),1),((-.30,1.02,.18),(-.375,1.10,.255),-1)):
    a,b=A(*a),A(*b); d=un(b-a); F.tubo([a-d*.05,b],(.034,.021),.03); l=un(np.cross(d,A(0,0,1)))
    for j in range(4): q=b+l*(j-1.5)*.020; F.tubo([b,q+d*.050,q+d*.085+A(0,-.014,.024)],(.013,.0105,.0068),.010)
    F.tubo([b,b+l*.047*cc+d*.022,b+l*.058*cc+d*.048],(.013,.011,.007),.012)
for i in range(44): # lama que escorre
    if i<20: a=A(rg.uniform(.50,.80),rg.uniform(.50,1.05),rg.uniform(-.10,.14)); L=rg.uniform(.08,.24)
    elif i<38: an=rg.uniform(0,6.28); a=A(S(an)*.28,rg.uniform(.72,.84),C(an)*.25+.03); L=rg.uniform(.06,.20)
    else: a=A(rg.uniform(-.45,-.36),rg.uniform(1.02,1.2),rg.uniform(-.03,.05)); L=rg.uniform(.05,.14)
    F.tubo([a+A(0,.05,0),a,a-A(0,L*.6,0),a-A(0,L,0)],(.036,.022,.009,.013),.035)
# ---- toco no lugar da cabeça ----
F.tubo([(-.02,1.36,.02),(-.045,1.46,.10)],(.185,.13),.06); Ft=Campo((-.50,1.26,-.10),(.24,2.12,.50),.0056)
Ft.tubo([(-.02,1.36,.02),(-.050,1.49,.125),(-.105,1.62,.185),(-.165,1.74,.175)],(.185,.150,.128,.112),.06)
for i in range(26): # lascas da quebra: estilhaços chatos e finos, alto e baixo sem ordem
    a=i/26*2*pi+.25*S(i*5.1); h=.035+.25*abs(S(i*2.7+1)*S(i*1.13))**1.3; R0=.092 if i%3 else .060; p=A(-.165+S(a)*R0,1.735+.02*C(i*2),.175+C(a)*R0); n=A(C(a),0,-S(a)); w=.020+.010*abs(S(i*3.3))
    for q in (-.6,0,.6): Ft.tubo([p-A(0,.08,0)+n*q*w,p+n*q*w*.8+A(-.012,h*(.55-.12*abs(q)),0),p+n*(q*.25*w+.010*S(i*4))+A(-.030,h*(1-.35*abs(q)),0)],(.0175,.0130,.0030),.008)
Ft.elip((-.180,1.80,.175),(.060,.085,.060),.015,corta=True); Ft.elip((-.093,1.605,.315),(.086,.108,.150),.018,corta=True); Ft.elip((-.150,1.715,.31),(.030,.060,.09),.02,corta=True); Ft.elip((-.06,1.50,.31),(.026,.060,.08),.02,corta=True)
for a0 in ((-.21,1.62,.14,-.36,1.74,.06,.028),(.02,1.58,.10,.12,1.70,.02,.030),(-.03,1.44,.17,.12,1.40,.30,.040),(-.13,1.42,.14,-.29,1.36,.24,.036)): Ft.tubo([a0[:3],((a0[0]+a0[3])/2,(a0[1]+a0[4])/2+.03,(a0[2]+a0[5])/2),a0[3:6]],(a0[6],a0[6]*.7,a0[6]*.35),.03)
to_=Ft.malha('toco',2)
co_=F.malha('lama',2); casca=lambda X:np.zeros(len(X))
umid=lambda X:sm(-.10,.30,ruido(X*A(1,.40,1),8,3)+.30*ruido(X,30,4))
def bark(X): a=np.arctan2(X[:,0]+.09+.35*(X[:,1]-1.6),X[:,2]-.16); g=ruido(X*A(1,.28,1),26,14,2); return np.clip(.55*np.abs(S(a*6+3.4*ruido(X*A(1,.35,1),8,17)+X[:,1]*5))**.7+.75*np.abs(g)**.7,0,1)
desl(co_,lambda X:(1-casca(X))*(.0150*ruido(X*A(1,.55,1),11,1)+.0100*ruido(X*A(1,.6,1),30,2)+.0050*ruido(X,70,5)+.0022*ruido(X,150,6)-(.0095*rach(X,13,31,.07)+.0050*rach(X,34,32,.08))*(1-umid(X)))+casca(X)*(.0220*bark(X)-.012+.0060*ruido(X,26,15)+.0030*ruido(X,80,16)))
def pl(X,N):
    n1=ruido(X,6,1); n2=ruido(X,28,2); n3_=ruido(X,90,7); u=umid(X); k=np.tile(A(.025,.019,.0135),(len(X),1)); k=mist(k,(.056,.044,.031),(1-u)*sm(-.3,.5,n2+.4*n3_)*.85); k=mist(k,(.008,.007,.0055),u*.85); k*=(1-.75*np.clip(rach(X,13,31,.07)+.6*rach(X,34,32,.08),0,1)*(1-u))[:,None]
    m=sm(.10,.65,N[:,1]+.3*n1)*sm(.7,1.0,X[:,1]+.2*n1); k=mist(k,(.020,.026,.012),m*.85); k=mist(k,(.044,.048,.020),m*sm(.0,.6,n3_)*.65); r=.90-(.50+.16*n3_)*u*(1-m)
    for p,e_,_ in AF: d=np.linalg.norm(X-A(*p),axis=1); w=np.exp(-(d/(.098*e_))**6); k=mist(k,(.150,.135,.105),w*.85*sm(-.6,.1,n2+.5*n3_+.15)); q=(X-A(*p))@rmat(_)/e_; o_=np.exp(-((np.abs(q[:,0])-.032)/.019)**4-(q[:,1]/.018)**4)+np.exp(-(q[:,0]/.012)**4-((q[:,1]+.030)/.016)**4)+np.exp(-(q[:,0]/.030)**4-((q[:,1]+.080)/.012)**4); k*=(1-.85*np.clip(o_*w,0,1))[:,None]; r=r*(1-.45*w)
    cs=casca(X); b=bark(X); kb=np.tile(A(.040,.031,.023),(len(X),1))*(.18+1.05*b)[:,None]; kb=mist(kb,(.080,.069,.054),sm(.70,1.,b)*sm(.0,.5,n2)*.6); kb=mist(kb,(.024,.030,.013),sm(.0,.6,N[:,1]+.4*n1)*.8); k=k*(1-cs[:,None])+kb*cs[:,None]; r=r*(1-cs)+cs*.78
    oc=np.exp(-(np.linalg.norm((X-A(-.093,1.605,.270))/A(.086,.108,.135),axis=1))**6); k=mist(k,(.004,.0035,.003),oc*.97); k=mist(k,(.007,.006,.005),sm(.24,.0,X[:,1])*.5); return k,np.clip(r,.16,1)
jpinta(co_,pl); casca=lambda X:np.ones(len(X))
desl(to_,lambda X:.0240*bark(X)*sm(1.80,1.70,X[:,1])-.012+.0055*ruido(X,26,15)+.0032*ruido(X*A(1,.4,1),75,16)+.0016*ruido(X,190,17,2)-.0060*rach(X*A(1,.30,1),24,18,.07)); jpinta(to_,lambda X,N:(lambda k,r:(k*(1-.75*rach(X*A(1,.30,1),24,18,.08))[:,None]*(.75+.5*np.clip(ruido(X*A(1,.4,1),75,16)+.5,0,1))[:,None],r))(*pl(X,N))); casca=lambda X:np.zeros(len(X))
# ---- crânio do barqueiro no fundo do oco, dois brilhos fracos nas órbitas ----
CE=A(-.097,1.622,.268); Fc=Campo((-.11,-.15,-.12),(.11,.13,.05),.0036); cranio(Fc,(0,0,0),1.02,abre=.45); cr=Fc.malha('cranio',1); Rc=rmat((.22,-.12,-.24)); poe=lambda o:setco(o,(lambda Y:np.c_[Y[:,0],-Y[:,2],Y[:,1]])(jco(o)@Rc.T+CE)); dn=junte('dentes',dentes_cranio((0,0,0),1.02,.45,(2,5,9,14,17,20)))
jpinta(cr,lambda X,N:(lambda k:k*(1-.88*np.clip(np.exp(-((np.abs(X[:,0])-.032)/.019)**4-(X[:,1]/.018)**4)*1.2,0,1))[:,None])(mist(mist(np.tile(A(.095,.076,.048),(len(X),1)),(.030,.024,.015),sm(-.25,.35,ruido(X,18,4)+.4*ruido(X,70,5))*.9),(.012,.010,.007),sm(.02,.09,X[:,1])*.85))); poe(cr); poe(dn); ol=junte('olhos',[jbola(CE+Rc@A(s*.0310,-.003-.002*(s<0),-.0255),.0050 if s>0 else .0034,(1.25,.75,.7),9) for s in (-1,1)])
# ---- raízes: barba do toco, braço direito trançado, fios que saem da massa ----
ra=[]
def raiz(P_,r0,r1=.003,n=7): ra.append(jtubo('raiz',P_,np.linspace(r0,r1,len(P_)),n,False,3))
for i in range(19): # pendem da beira do oco e do pé do toco
    a=-1.55+3.1*i/18+rg.normal()*.05; p=A(-.065+S(a)*.140,1.475+.03*S(i*3),.135+C(a)*.120); P_=[p-A(S(a),0,C(a))*.03]; d=un(A(S(a)*.8,-.35,C(a)*.8)); L=rg.uniform(.16,.44); 
    for k in range(6): P_.append(P_[-1]+d*L/6); d=un(d+A(rg.normal()*.35,-.55,rg.normal()*.25))
    raiz(P_,rg.uniform(.010,.022))
h0,h1,h2=A(-.46,1.05,.0),A(-.515,.70,.07),A(-.53,.52,.11)
for k in range(5): # antebraço de raízes torcidas
    P_=[]
    for t in np.linspace(-.35,1.12,12): a=t*5.2+k*1.257; c0=h0+(h1-h0)*t; w=.034*(1+.5*S(t*3)); P_.append(c0+A(C(a)*w,0,S(a)*w)+rg.normal(size=3)*.004)
    raiz(P_,.026,.017,9)
for j in range(5): # dedos de raiz, compridos e tortos
    z=.085-.040*j; p=h1+A(.008*(j-2),.02,z*.5); P_=[p]; d=un(A(-.10+.05*(j%2),-1,z*2.2+.15)); L=rg.uniform(.30,.44)
    for k in range(6): P_.append(P_[-1]+d*L/6); d=un(d+A(rg.normal()*.28+(.10 if k>3 else -.05),-.25,rg.normal()*.22+(.16 if k<3 else -.05)))
    raiz(P_,.019,.003,8)
for i in range(24):
    s=rg.choice([-1,1]); a=A(rg.uniform(-.30,.42),rg.uniform(.85,1.50),rg.uniform(-.24,.10)*1.); d=un(A(a[0]*2+s*.3,rg.uniform(-.3,.7),rg.uniform(-1,.5))); P_=[a+d*.12]; v=d
    for k in range(6): v=un(v+rg.normal(size=3)*.50+A(0,-.25,0)); P_.append(P_[-1]+v*rg.uniform(.045,.08))
    raiz(P_,rg.uniform(.009,.017),.002)
rb=ra; ra=[]
for i in range(30): # saia de raízes: esconde o vão das pernas
    a=rg.uniform(-pi,pi); p=A(S(a)*.27+.02,rg.uniform(.74,.90),C(a)*.24+.04); P_=[p-A(S(a),0,C(a))*.05]; d=un(A(S(a)*.7,-1,C(a)*.7)); L=rg.uniform(.22,.58)
    for k in range(6): P_.append(P_[-1]+d*L/6); d=un(d+A(rg.normal()*.30,-.45,rg.normal()*.30))
    raiz(P_,rg.uniform(.011,.024),.003)
rs=junte('saia',ra); ra=rb
cr_=lambda X,N:(mist(mist(np.tile(A(.034,.024,.016),(len(X),1)),(.075,.060,.042),sm(.1,.7,ruido(X,60,3))*.55),(.009,.008,.006),sm(-.1,.5,ruido(X,12,8))*.7),.62+.25*ruido(X,20,9)); desl(rs,lambda X:.0026*ruido(X*A(1,.6,1),80,3)); jpinta(rs,cr_)
ra=junte('raizes',ra); desl(ra,lambda X:.0026*ruido(X*A(1,.6,1),80,3)); jpinta(ra,cr_)
# ---- metade de um barco cravada nas costas, por cima do ombro esquerdo ----
BC=A(.22,1.40,-.30); Rb=rmat((-.62,.25,-.38)); tb=[]
def casco_(u,v): # u: do meio à borda, v: ao comprido; meia nau
    a=-1.25+2.5*u; w=.235*(1-.62*min(max(v,0),1.05)**2.2); return BC+Rb@A(S(a)*w,-.22+.92*v,-C(a)*w*.80+.06+.12*v*v)
for i in range(9): # tábuas do costado
    u0,u1=i/9+.006,(i+1)/9-.006; q0,q1=rg.uniform(0,.10),(rg.uniform(.62,1.) if i not in (2,6) else rg.uniform(.28,.42))
    o=jgrade('tab',lambda u,v,u0=u0,u1=u1,q0=q0,q1=q1,i=i:casco_(u0+(u1-u0)*u,q0+(q1-q0)*v)+Rb@A(0,0,-.004*(i%2)),5,26); esgarca(o,lambda X,q1=q1:(lambda Y:-(q1-.05*np.abs(ruido(Y*A(1,1,1),70,i+3))-((Y-BC)@Rb[:,1]+.22)/.92)*1.)(J2(X))); solid(o,.014,0); mod(o,'SUBSURF',levels=1,subdivision_type='SIMPLE'); aplica(o); tb.append(o)
for v in (.10,.34,.58,.82): tb.append(jtubo('cav',[casco_(u,v)+Rb@A(0,0,.022) for u in np.linspace(.0,1.,11)],.0155,7))
tb.append(jtubo('quilha',[casco_(.5,v)+Rb@A(0,0,-.020) for v in np.linspace(-.05,1.10,10)],[.024]*9+[.012],8)); tb=junte('barco',tb); desl(tb,lambda X:.0022*ruido(((X-BC)@Rb)*A(1,.12,1),95,3)+.0012*ruido(X,120,4))
def pb(X,N): Y=(X-BC)@Rb; g=ruido(Y*A(1,.10,1),85,3); n=ruido(X,14,5); k=np.tile(A(.070,.060,.047),(len(X),1))*(1+.55*g)[:,None]; k=mist(k,(.034,.026,.018),sm(-.15,.5,n)*.8); k=mist(k,(.016,.020,.010),sm(.15,-.18,Y[:,1]+.1*n)*.85); return mist(k,(.105,.096,.080),sm(.35,.8,g)*.4),.72
jpinta(tb,pb); pg=junte('pregos',[jbola(casco_((i+.5)/9,v)+Rb@A(0,0,-.012),.0072,seg=7) for i in range(9) for v in (.10,.34,.58) if not (i in (2,6) and v>.3)])
# corda podre amarrada no barco e no peito
bx=bvh(co_); cd=[]
P_=[]; 
for t in np.linspace(0,1,26): x=.30-.62*t; y=1.50-.52*t; h=bx.ray_cast(Vector(P2((x,y,1.))),Vector((0,1,0)))[0]; P_.append((x,y,(-h.y if h else .1)+.012))
P_=np.array(P_); P_[:,2]=np.maximum(P_[:,2],np.convolve(np.pad(P_[:,2],4,'edge'),np.ones(9)/9,'valid')); P_=np.r_[[[.33,1.62,-.10],[.33,1.60,.02]],P_]
for k in range(3): s_=np.linspace(0,1,120); Q=np.c_[[np.interp(s_,np.linspace(0,1,len(P_)),P_[:,i]) for i in range(3)]].T; a=s_*2*pi*17+k*2.094; Q[:,1]+=C(a)*.0085; Q[:,2]+=S(a)*.0085; cd.append(jtubo('cd',Q,.0085,6))
# âncora pequena pendurada na ponta
an=[jtubo('a',[(-.335,.99,.20),(-.345,.90,.235),(-.348,.76,.25)],[.010,.011,.013],8),jtubo('a',[(-.445,.83,.25),(-.425,.775,.25),(-.348,.748,.252),(-.270,.775,.25),(-.250,.83,.25)],[.004,.011,.014,.011,.004],8,False,4),jtubo('a',[(-.392,.945,.215),(-.300,.945,.225)],.0085,7),anel(P2((-.335,1.005,.195)),.020,.0055,14,(0,1,.2))]
tinta('lodo',0,cav=.95); tinta('pau',9,cav=.95); tinta('osso',9,cav=.9); tinta('dente',9,(.110,.080,.040),.4,ruido=(60,.4),cav=.9); tinta('olho',12,(.060,.025,.003),.3,ruido=(420,.95)); tinta('corda',2,(.075,.060,.038),.9,ruido=(70,.5),mancha=((.020,.017,.012),12,.45,.3,.85),cav=.95); tinta('ferro',6,(.048,.036,.029),.7,1,ruido=(40,.45,.3),mancha=((.060,.027,.014),50,.34,.4,.85,.9),mancha2=((.022,.026,.012),12,.55,.2,.7),cav=.95)
al=[rampa((.007,.008,.004),(.030,.036,.015),.28),rampa((.009,.007,.004),(.046,.036,.017),.45),rampa((.006,.007,.004),(.022,.026,.012),.25)]; K_=lambda n:int(n*(.35 if RAP else 1))
pelos(co_,K_(1000),lambda p:rg.uniform(.10,.30),.015,al,'corpo',lambda p,n:A(n[0]*.35,-1.,n[2]*.35),1,lambda X:(sm(1.0,1.3,X[:,1])*sm(.1,-.1,X[:,2])+.9*sm(-.1,.4,ruido(X,6,6))*(X[:,1]>.30)*(X[:,2]<.20)+.9*(X[:,0]>.46)*(X[:,1]>.45))*(1-casca(X)),levanta=.10,seg=2,id=7,cai=.8,raiz=True)
kp=cKDTree(jco(tb)[::7]); pelos(tb,K_(240),lambda p:rg.uniform(.10,.34),.014,al,'chest',lambda p,n:A(0,-1.,0),3,levanta=.05,seg=3,id=7,cai=.9)
parte(to_,3400,1.7,'head',(.003,.008),['lodo']); parte(co_,11500,1.,'corpo',(.005,.014),['lodo']); parte(cr,1300,1.6,'head',(.002,.005),['osso']); parte(dn,150,1.,'head',(.001,.002),['dente']); parte(ol,80,.4,'head',(.001,.002),['olho']); parte(ra,4200,.8,'corpo:chest,head,uaR,faR,haR',(.002,.004),['pau']); parte(rs,2600,.6,lambda X:(lambda f:dict(hips=1-f,ulL=f*sm(-.05,.05,X[:,0]),ulR=f*(1-sm(-.05,.05,X[:,0]))))(np.clip((.80-X[:,1])/.45,0,1)*.6),(.002,.004),['pau']); parte(tb,2600,.9,'chest',(.003,.006),['pau']); parte(pg,260,.4,'chest',(.001,.002),['ferro']); parte(junte('corda',cd),900,.8,'chest',(.0015,.003),['corda']); parte(junte('ancora',an),420,.8,'chest',(.001,.002),['ferro'])
fim(c)

"""Mastim Infernal: cão de guarda que ardeu na corrente; a pele rachou e a brasa ainda corre nas costelas"""
from bicho import *
from rigs_ import BEAST
import esculpe; from esculpe import parte,luz; luz(.95); esculpe.CORTE[0]=.6
EV=dict(hips=[((0,.66,-.56),(0,.70,-.18),.12)],chest=[((0,.70,.02),(0,.74,.30),.16),((0,.78,.34),(0,.86,.46),.10)],head=[((0,.90,.56),(0,.90,.92),.07)],jaw=[],xA=[((0,.70,-.66),(0,.70,-.86),.03)],xB=[((0,.70,-.93),(0,.60,-1.16),.03)])
for s,q in (('R',-1),('L',1)): EV['f'+s]=[((q*.15,.64,.30),(q*.165,.40,.27),.045)]; EV['f'+s+'2']=[((q*.168,.33,.27),(q*.17,.03,.34),.03)]; EV['b'+s]=[((q*.13,.60,-.44),(q*.155,.38,-.36),.055)]; EV['b'+s+'2']=[((q*.158,.30,-.42),(q*.165,.12,-.52),.03),((q*.165,.10,-.50),(q*.165,.02,-.40),.03)]
c=Bicho('lobo','beast',BEAST,EV,1.05,1.20,p=5.)
rg=np.random.default_rng(5)
# ---- corpo: magro, peito fundo, ventre recolhido ----
F=Campo((-.36,-.01,-.80),(.36,1.12,.72),.0052)
F.tubo([(0,.665,-.60),(0,.690,-.42),(0,.690,-.20),(0,.665,.02),(0,.660,.22),(0,.740,.38),(0,.840,.52)],(.085,.120,.108,.142,.168,.128,.098),.05,esc=(1.18,1,1)); F.elip((0,.600,.20),(.105,.135,.17),.06); F.elip((0,.770,.14),(.085,.055,.16),.05)
for s in (-1,1):
    F.elip((s*.095,.735,.20),(.052,.135,.095),.035,(.45,0,s*-.12)); F.elip((s*.110,.610,.300),(.050,.075,.060),.035); F.tubo([(s*.10,.80,.12),(s*.125,.66,.22)],(.030,.042),.03)            # escápula, ponta do ombro
    F.tubo([(s*.135,.625,.31),(s*.155,.500,.255),(s*.163,.395,.245)],(.066,.054,.040),.035); F.elip((s*.158,.520,.215),(.034,.075,.040),.03)                                                           # úmero e tríceps
    F.elip((s*.163,.385,.232),(.026,.026,.028),.02); F.tubo([(s*.163,.385,.250),(s*.168,.290,.265),(s*.170,.165,.285),(s*.170,.105,.300)],(.040,.034,.0235,.0225),.025); F.elip((s*.170,.150,.288),(.028,.024,.027),.02) # antebraço e punho
    F.tubo([(s*.170,.105,.300),(s*.170,.045,.330)],(.024,.030),.02); F.elip((s*.170,.034,.345),(.034,.030,.036),.015)
    F.elip((s*.095,.655,-.43),(.075,.135,.125),.05,(.25,0,s*.1)); F.tubo([(s*.115,.610,-.42),(s*.150,.480,-.345),(s*.156,.400,-.335)],(.092,.068,.046),.04); F.elip((s*.152,.500,-.420),(.040,.105,.060),.035,(-.30,0,0))   # coxa
    F.elip((s*.157,.405,-.310),(.030,.032,.026),.02); F.tubo([(s*.157,.400,-.345),(s*.160,.335,-.440),(s*.163,.262,-.525)],(.046,.036,.0200),.022); F.tubo([(s*.158,.40,-.43),(s*.162,.265,-.568)],(.020,.0100),.012)               # canela e tendão
    F.elip((s*.163,.258,-.560),(.0170,.026,.0230),.014); F.tubo([(s*.163,.245,-.535),(s*.165,.140,-.505),(s*.165,.055,-.450)],(.0205,.0165,.0220),.014); F.elip((s*.165,.034,-.425),(.032,.028,.034),.015)
    for z0,x0 in ((.372,.170),(-.400,.165)):
        for j in range(4): u=(j-1.5); m=j in (1,2); x=s*x0+u*.0170; F.tubo([(x,.040,z0-.030),(x+u*.0010,.040,z0-.004+.010*m),(x+u*.0012,.021,z0+.010+.012*m)],(.0165,.0165,.0150),.004)
    F.tubo([(s*.030,.72,-.60),(s*.060,.76,-.46)],(.03,.035),.03)
F.tubo([(0,.700,-.60),(0,.715,-.72),(0,.700,-.86),(0,.655,-1.0),(0,.60,-1.14)][:3],(.048,.034,.026),.03)
co_=F.malha('corpo',4)
# costelas, vértebras e ventre sugado
def rcor(X):
    d=np.zeros(len(X)); lad=sm(.045,.10,np.abs(X[:,0])); fa=sm(-.17,-.08,X[:,2])*sm(.20,.10,X[:,2])*sm(.815,.75,X[:,1])*sm(.50,.60,X[:,1]); fr=S((X[:,2]+.30*(X[:,1]-.70))*2*pi/.044); d+=.0085*fa*lad*fr; d-=.010*sm(-.02,-.12,X[:,2])*sm(-.38,-.24,X[:,2])*sm(.68,.58,X[:,1])*lad
    d+=.009*np.exp(-(X[:,0]/.016)**2)*sm(.72,.78,X[:,1])*(X[:,2]<.36)*(.4+.6*np.maximum(0,S(X[:,2]*2*pi/.050))); return d
lava=lambda X:np.maximum(rach(X*A(1,.8,1),17,31,.10),.9*rach(X*A(1,.7,1),27,38,.07))*np.clip(sm(.02,.07,np.abs(X[:,0]))*sm(-.40,-.20,X[:,2])*sm(.42,.24,X[:,2])*sm(.84,.76,X[:,1])*sm(.40,.52,X[:,1])*sm(-.55,.0,ruido(X,6,44))+.8*sm(.36,.20,X[:,1])*sm(.06,.14,X[:,1])*sm(-.1,.4,ruido(X,7,4)),0,1)
crosta=lambda X:rach(X,24,32,.05)*.8+rach(X,60,33,.06)*.4
desl(co_,lambda X:rcor(X)+.0028*ruido(X,30,1)+.0010*ruido(X*A(1,.35,.5),140,2)+.0012*ruido(X*A(1,.5,.35),70,12)-.0030*crosta(X)*.6-.0065*lava(X))
def pcor(X,N,q=1.):
    n1=ruido(X,13,6); n2=.6*ruido(X*A(1,.4,.5),110,7)+.5*ruido(X,40,17); k=np.tile(A(.020,.016,.0155),(len(X),1)); k=mist(k,(.050,.039,.034),sm(.0,.6,n1+.4*n2)*.7); k=mist(k,(.080,.066,.060),sm(.45,.8,n2)*.45); k*=(1-.7*np.clip(crosta(X),0,1))[:,None]; k=mist(k,(.105,.030,.018),sm(.2,.7,ruido(X,9,9))*.45)
    L=lava(X); k=mist(k,(.22,.018,.004),sm(.05,.45,L)); k=mist(k,(1.,.20,.015),sm(.45,.85,L)); return k,.66+.16*n2-.1*L
jpinta(co_,pcor)
def forja(X,uv): # material de brasa só no fundo das fendas
    Y=J2(X); return (lava(Y)>.46).astype(int)
faixas(co_,forja)
tinta('couro_q',1,cav=.8); tinta('brasa',12,(.62,.085,.006),.6,ruido=(60,.9))
# ---- cabeça: mastim descarnado, o focinho mostra o osso ----
H=A(0,.905,.66); F2=Campo((-.15,.74,.42),(.15,1.10,1.00),.0026); T=lambda x,y,z:H+A(x,y,z)
F2.elip(T(0,-.004,-.045),(.088,.056,.105),.03); F2.tubo([T(0,-.02,-.10),T(0,-.050,-.22)],(.082,.108),.05)
F2.tubo([T(0,-.004,.02),T(0,-.014,.13),T(0,-.020,.240)],(.054,.048,.042),.035,esc=(1,1.10,1)); F2.tubo([T(0,.040,-.06),T(0,.031,.03),T(0,.018,.14),T(0,.008,.258)],(.030,.027,.021,.018),.025)
for s in (-1,1):
    F2.elip(T(s*.066,-.026,-.030),(.036,.050,.062),.025); F2.tubo([T(s*.020,.044,.066),T(s*.048,.047,.044),T(s*.080,.030,-.005)],(.012,.0170,.0130),.012); F2.tubo([T(s*.070,-.012,.040),T(s*.084,-.010,-.02),T(s*.076,.004,-.080)],(.011,.013,.010),.014); F2.tubo([T(s*.028,.050,-.03),T(s*.040,.044,-.10)],(.026,.024),.03)
    F2.elip(T(s*.034,-.040,.215),(.022,.026,.045),.014); F2.elip(T(s*.038,-.036,.120),(.022,.024,.060),.014); F2.elip(T(s*.053,.021,.056),(.0165,.0085,.018),.005,rot=(0,s*.5,s*.42),corta=True); F2.elip(T(s*.055,-.004,.095),(.012,.012,.035),.015,corta=True)
    F2.elip(T(s*.0135,.004,.290),(.0068,.0075,.014),.004,corta=True)
F2.elip(T(0,.004,.268),(.024,.019,.020),.010); F2.tubo([T(0,-.062,-.01),T(0,-.066,.10),T(0,-.062,.27)],(.030,.030,.024),.008,corta=True)
cb=F2.malha('cabeca',2)
osso_=lambda X:sm(-.10,.16,ruido(X,16,41,2)*.62+ruido(X,52,42,2)*.42+ruido(X*A(1,1,.3),130,43,2)*.22+(X[:,2]-H[2]-.150)*3.0-np.abs(X[:,1]-H[1]+.018)*2.)
rugas=lambda X:np.exp(-((np.abs(S((X[:,2]-H[2])*150+np.abs(X[:,0])*70)))/.32)**2)*sm(.08,.13,X[:,2]-H[2])*sm(.24,.19,X[:,2]-H[2])*sm(-.03,.0,X[:,1]-H[1])
desl(cb,lambda X:.0016*ruido(X,60,1)-.0040*osso_(X)+.0022*ruido(X*A(1,1,.35),95,9,2)*np.exp(-((osso_(X)-.35)/.25)**2)+(.0030*ruido(X*A(1,.8,.28),120,21,2)+.0016*ruido(X*A(1,.8,.3),60,22,2))*(1-osso_(X))-.0022*rugas(X)*(1-osso_(X))-.0016*crosta(X)*(1-osso_(X))-.0009*rach(X,45,8,.05)*osso_(X))
def pcab(X,N):
    k,r=pcor(X,N); o=osso_(X); n=ruido(X,70,3); w=sm(.52,.74,o); b=np.tile(A(.36,.28,.165),(len(X),1)); b=mist(b,(.115,.060,.030),sm(-.1,.5,n)*.8); b*=(1-.7*rach(X,45,8,.05))[:,None]; k=k*(1-w[:,None])+b*w[:,None]; n4=ruido(X*A(1,1,.35),95,9,2); cr_=sm(.03,.40,o)*(1-sm(.60,.95,o)); k=mist(k,(.105,.016,.010),cr_*.88); k=mist(k,(.030,.010,.008),cr_*sm(-.1,.5,n4)*.85); k=mist(k,(.20,.060,.036),cr_*sm(.35,.75,-n4)*.6); k=mist(k,(.085,.045,.025),w*sm(-.2,.5,ruido(X,30,19))*.55); r=r-.22*cr_
    e=np.min([np.linalg.norm(X-T(s*.052,.021,.054),axis=1) for s in (-1,1)],0); k*=(1-.85*sm(.026,.012,e))[:,None]; k=mist(k,(.014,.011,.011),np.exp(-(np.linalg.norm((X-T(0,.004,.272))/A(1.2,1,1),axis=1)/.032)**4)); return k,r-.12*w
jpinta(cb,pcab)
M=A(0,.795,.70); F3=Campo((-.10,.70,.56),(.10,.87,.98),.0028); q=lambda x,y,z:A(x,y,z)
for s in (-1,1): F3.tubo([q(s*.066,.875,.60),q(s*.058,.830,.665),q(s*.040,.800,.78),q(s*.022,.795,.885),q(0,.797,.912)],(.018,.020,.0155,.0145,.0145),.014)
F3.tubo([q(0,.812,.66),q(0,.800,.80),q(0,.800,.90)],(.034,.022,.012),.02,esc=(1,1.5,1)); mj=F3.malha('mand',2); desl(mj,lambda X:.0012*ruido(X,60,3)-.0014*crosta(X))
jpinta(mj,lambda X,N:(lambda kr,w:(kr[0]*(1-w[:,None])+A(.33,.25,.15)*w[:,None],kr[1]))(pcor(X,N),sm(.80,.87,X[:,2]+.03*ruido(X,30,2))))
li=Campo((-.05,.79,.62),(.05,.86,.96),.004); li.tubo([q(0,.822,.64),q(0,.828,.76),q(0,.822,.87),q(.004,.808,.935)],(.020,.024,.021,.010),.01,esc=(.75,1.5,1)); li=li.malha('lingua',1); jpinta(li,lambda X,N:(np.tile(A(.075,.014,.012),(len(X),1))*(1+.4*ruido(X,120,2))[:,None],.28))
de=[]; dj=[]
for s in (-1,1):
    de.append(dente(T(s*.0315,-.050,.232),(s*.10,-1,.10),.062,.0088,(0,0,-.010))); dj.append(dente(q(s*.0265,.806,.892),(s*.14,1,.12),.050,.0080,(0,0,-.008)))
    for i in range(3): de.append(dente(T(s*(.006+.0095*i),-.050,.262-.004*i*i),(0,-1,.1),.017,.0046)); dj.append(dente(q(s*(.005+.0080*i),.808,.915-.003*i*i),(0,1,.15),.015,.0040))
    for i,(h,r) in enumerate(((.018,.0062),(.022,.0072),(.028,.0088),(.021,.0085),(.015,.007))): de.append(dente(T(s*(.036+.0042*i),-.054,.195-.031*i),(s*.05,-1,-.05),h,r)); dj.append(dente(q(s*(.030+.0052*i),.812+.004*i,.858-.031*i),(s*.05,1,-.05),h*.85,r*.95))
rgd=np.random.default_rng(21); [ (lambda X,m,f,g:setco(o,(np.c_[X[:,0],-X[:,2],X[:,1]]-0)) if False else setco(o,co(o).mean(0)+(co(o)-co(o).mean(0))@np.array(Matrix.Rotation(rgd.normal()*.20,3,Vector((rgd.normal(),rgd.normal(),.2)).normalized())).T*np.array([1,1,rgd.uniform(.72,1.15)])))(0,0,0,0) for o in de+dj]
tinta('dente',9,(.30,.215,.105),.30,ruido=(70,.25),mancha=((.060,.024,.012),55,.38,.35,.88),mancha2=((.13,.012,.008),90,.58,.2,.6),cav=.85); tinta('garra',9,(.022,.018,.016),.35,ruido=(60,.3),desg=((.16,.12,.08),.54,.6))
ol=[jbola(T(s*.0500,.0205,.052),.0098,(1,.92,1),24) for s in (-1,1)]; ol=junte('olhos',ol); X=jco(ol); 
def polho(X,N): s=np.sign(X[:,0]); d=np.array([un(A(q_*.62,.0,1)) for q_ in s]); a=np.arccos(np.clip((N*d).sum(1),-1,1)); k=np.tile(A(.50,.10,.006),(len(X),1)); k=mist(k,(.09,.007,.002),sm(.30,.62,a)); k=mist(k,(.004,.002,.002),sm(.20,.12,a)); return k,.08
jpinta(ol,polho); tinta('olho',10,cav=0); tinta('lingua',0,cav=.6)
# orelhas rasgadas
or_=[]
for s in (-1,1):
    def fo(u,v,s=s): t=(u-.5)*2; w=.050*(1-v)**.85+.002; b_=T(s*.062,.040,-.062); return b_+A(s*(.038*v+.020*(1-t*t)*(1-v)),.078*v-.030*v*v*2*(s>0)*.6,-.040*v)+A(s*t*w*.50,-t*w*.42*0-.010*t*t*(1-v),-t*w*.86)
    o=jgrade('or',fo,18,18); esgarca(o,lambda X,s=s:.013+.010*ruido(X,80,2+s)-np.linalg.norm(J2(X)-T(s*(.092),.095 if s>0 else .078,-.085 if s>0 else -.120),axis=1)); solid(o,.0038,0); or_.append(o)
or_=junte('orelhas',or_); jpinta(or_,pcor)
# garras
ga=[]
for s in (-1,1):
    for z0,x0 in ((.372,.170),(-.400,.165)):
        for j in range(4): u=j-1.5; m=j in (1,2); ga.append(dente((s*x0+u*.0182,.020,z0+.021+.012*m),(0,-.50,1),.021,.0062,(0,-.006,0)))
# ---- coleira de ferro em brasa apagada e a corrente que ele arrancou da parede ----
cc=A(0,.800,.455); nx=un(A(0,.62,1)); e1=A(1,0,0); e2=np.cross(nx,e1); col=jgrade('coleira',lambda u,v:cc+nx*.052*(v-.5)+(e1*S(u*2*pi)*.118+e2*C(u*2*pi)*.136),60,5); solid(col,.009,1); fe=[col]+[jtubo('b',[cc+nx*t+(e1*S(a)*.124+e2*C(a)*.142) for a in np.linspace(0,2*pi,49)[:-1]],.0062,8,True) for t in (-.026,.026)]
for i in range(11): a=i/11*2*pi+.28; d=e1*S(a)*.124+e2*C(a)*.142; fe.append(dente(cc+d,un(d),.052,.0115,n=8)); fe.append(jtubo('r',[cc+d*.97,cc+d*1.03],.0165,10))
k0=cc-e2*0+A(0,-.142,.070); fe.append(anel(P2(k0),.024,.0062,18,(1,0,.1))); fe+=corrente([P2(k0+A(.016*S(v*5),-.030-.30*v,.012+.05*S(v*2.4))) for v in np.linspace(0,1,14)],.036,.0056,.64)
tinta('ferro',6,(.085,.078,.074),.5,1,ruido=(40,.45,.3),mancha=((.060,.026,.013),34,.38,.32,.9,.92),desg=((.40,.37,.34),.53,.7),cav=.9)
# ---- pelo queimado: crina, dorso, cauda ----
R1=[rampa((.010,.009,.009),(.062,.056,.053),.75),rampa((.014,.012,.011),(.100,.092,.086),.75),rampa((.007,.006,.006),(.032,.028,.027),.7)]; R2=R1
nn_=.35 if RAP else 1; K_=lambda n:int(n*nn_)
crina=lambda X:np.clip(np.exp(-(X[:,0]/.060)**2)*sm(.70,.78,X[:,1])*sm(-.62,-.50,X[:,2])+sm(.27,.40,X[:,2])*sm(.60,.70,X[:,1]),0,1)
def rumo(p,n):
    if p[1]<.42: return A(0,-1.,-.10)
    if p[2]>.30: return A(p[0]*1.2,-.55,-1.)
    return A(p[0]*.5,-.12 if p[1]>.76 else -.62,-1.)
nl=lambda X:1-np.clip(lava(X)*4,0,1)
pelos(co_,K_(1500),lambda p:.060+.055*float(np.exp(-(p[0]/.05)**2)+sm(.28,.40,p[2])*.8)*float(sm(.60,.74,p[1])),.0150,R2,'corpo',rumo,1,lambda X:crina(X)*nl(X),levanta=.16,seg=2,cai=.30)
pelos(co_,K_(3800),lambda p:.046+.014*float(sm(.5,.7,p[1])),.0165,R1,'corpo',rumo,2,lambda X:(1-.8*crina(X))*(X[:,1]>.07)*nl(X)*(.35+.65*sm(-.35,.1,ruido(X,8,14))),levanta=.15,seg=1,cai=.08)
pelos(cb,K_(1900),lambda p:.026+.024*float(sm(.68,.52,p[2])),.0100,R1,'head',lambda p,n:A(p[0]*2,-.15,-1.),3,lambda X:(1-osso_(X)*1.8).clip(0,1)*(X[:,2]<H[2]+.20)*(1-sm(.030,.018,np.min([np.linalg.norm(X-T(s*.052,.021,.054),axis=1) for s in (-1,1)],0))),levanta=.30,seg=1,cai=.05)
pelos(mj,K_(260),.024,.0085,R1,'jaw',lambda p,n:A(p[0]*2,-.25,-1.),8,lambda X:1.*(X[:,2]<.84)*(X[:,1]<.85),levanta=.28,seg=1)
pelos(or_,K_(170),.022,.0085,R1,'head',lambda p,n:A(p[0],1.,-.6),6,levanta=.05,seg=1)
tp=suave(A(0,.700,-.62,0,.720,-.74,0,.700,-.90,0,.64,-1.04,0,.585,-1.15).reshape(-1,3),8); XW=lambda X:dict(xA=1-sm(-.78,-.96,X[:,2]),xB=sm(-.78,-.96,X[:,2])); ta=jtubo('cauda',tp,np.linspace(.030,.007,len(tp)),10); jpinta(ta,pcor); pelos(ta,K_(380),.10,.018,R2,XW,lambda p,n:A(n[0]*.6,n[1]*.5-.15,-1.),4,lambda X:sm(-.62,-.72,X[:,2])+.2,levanta=.16,seg=2)
parte(co_,9000,1.,'corpo:hips,chest,fR,fR2,fL,fL2,bR,bR2,bL,bL2',(.003,.007),['couro_q','brasa']); parte(cb,3400,2.0,'head',(.0016,.004),['couro_q']); parte(mj,1000,1.5,'jaw',(.0014,.003),['couro_q']); parte(li,260,1.,'jaw',(.001,.003),['lingua']); parte(junte('dc',de),900,1.2,'head',(.0006,.0014),['dente']); parte(junte('db',dj),800,1.1,'jaw',(.0006,.0014),['dente'])
parte(ol,420,1.4,'head',(.0006,.0014),['olho']); parte(or_,460,1.2,'head',(.0012,.003),['couro_q']); parte(junte('garras',ga),520,.9,'corpo:fR2,fL2,bR2,bL2',(.0008,.0016),['garra']); parte(junte('ferros',fe),2200,1.1,'chest',(.0010,.002),['ferro']); parte(ta,260,.6,XW,(.002,.004),['couro_q'])
fim(c)

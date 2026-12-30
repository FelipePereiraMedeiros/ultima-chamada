"""Serpe do Abismo: caça no escuro com uma chama falsa pendurada na testa; no lombo, os arpões de quem acreditou que era a última"""
from bicho import *
from rigs_ import SERPENT
import esculpe; from esculpe import parte,luz; luz(.95); esculpe.CORTE[0]=.6
Bo={b[0]:A(*b[2:]) for b in SERPENT}
EV=dict(hips=[((0,.45,-1.35),(0,.72,-.55),.26)],s1=[((0,.85,-.20),(0,1.45,.40),.26)],s2=[((0,1.90,.75),(0,2.50,.82),.20)],s3=[((0,2.75,.85),(0,3.12,1.05),.15)],head=[((0,3.35,1.22),(0,3.28,1.80),.16)],jaw=[],t1=[((.22,.36,-1.80),(.70,.26,-2.35),.15)],t2=[((.92,.24,-2.6),(1.55,.20,-2.92),.09)],t3=[((1.8,.18,-3.0),(2.5,.16,-2.8),.04)])
for s,q in (('R',-1),('L',1)): EV['w'+s]=[((q*.55,1.68,.20),(q*1.75,2.42,-.08),.07)]; EV['w'+s+'2']=[((q*1.95,2.5,-.1),(q*2.7,1.2,-.6),.4)]
c=Bicho('wyrm','serpent',SERPENT,EV,3.7,1.12,p=5.); rg=np.random.default_rng(9)
SP=suave(np.array([(2.62,.13,-2.68),(2.30,.15,-2.98),(1.80,.17,-3.02),(1.30,.20,-2.84),(.86,.24,-2.50),(.45,.28,-2.08),(.14,.34,-1.62),(0,.42,-1.15),(0,.56,-.70),(0,.80,-.24),(0,1.22,.22),(0,1.72,.58),(0,2.24,.76),(0,2.74,.84),(0,3.10,1.00),(0,3.30,1.26)]),7)
q_=np.linspace(0,1,len(SP)); RR=np.interp(q_,[0,.10,.22,.36,.47,.56,.66,.74,.82,.90,1],[.012,.045,.085,.15,.235,.285,.310,.265,.205,.165,.150])
F=Campo((-.62,-.01,-3.22),(2.78,3.56,1.62),.0205); F.tubo(SP[::2],RR[::2],.04,n=2)
for s in (-1,1): F.tubo([(s*.12,1.35,.28),(s*.34,1.55,.24),(s*.60,1.72,.18)],(.18,.15,.115),.08); F.tubo([(s*.16,.92,.05),(s*.36,.74,.22),(s*.46,.50,.14),(s*.48,.20,.26)],(.13,.105,.070,.052),.07); F.tubo([(s*.14,.52,-.72),(s*.40,.56,-.52),(s*.50,.34,-.74),(s*.52,.14,-.62)],(.17,.135,.078,.060),.07)
for s in (-1,1):
    for x,y,z in ((.48,.085,.30),(.52,.075,-.57)): F.elip((s*x,y,z),(.088,.070,.125),.06); [F.tubo([(s*(x+(j-1.5)*.040),y,z+.06),(s*(x+(j-1.5)*.056),y*.72,z+.155)],(.036,.026),.02) for j in range(4)]
co_=F.malha('corpo',2)
from scipy.spatial import cKDTree
SD=suave(SP,4); sl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(SD,axis=0),axis=1))]; TG=np.gradient(SD,axis=0); TG/=np.linalg.norm(TG,axis=1)[:,None]; ks=cKDTree(SD); RD=np.interp(np.linspace(0,1,len(SD)),q_,RR)
def eixo(X): # posição ao longo da espinha, ângulo (0 = ventre) e raio
    _,i=ks.query(X); r=X-SD[i]; t=TG[i]; up=A(0,1,0)-t*t[:,1:2]; up/=np.linalg.norm(up,axis=1)[:,None]+1e-9; sd=np.cross(up,t); return sl[i]+(r*t).sum(1),np.arctan2((r*sd).sum(1),-(r*up).sum(1)),RD[i]
def escamas(X):
    s,a,r=eixo(X); L=np.clip(r*.21,.018,.060); nn=np.maximum(8,np.round(2*pi*r/L)); v=s/L; h=np.zeros(len(X)); 
    for off in (0,1): # telhas alternadas, a ponta virada para a cauda
        lin=np.floor((v+off)/2)*2-off; f=(v-lin)/2; u=a/(2*pi)*nn+.5*off; du=np.abs(u-np.round(u))*2; b=np.where(f>=0,(1-f)**.8*np.sqrt(np.clip(1-(du/np.clip(1.15*np.sqrt(np.clip(f*1.6,0,1)),.05,2))**2,0,1)),0); h=np.maximum(h,b)
    ven=sm(.72,.55,np.abs(a)); pl=(s/(r*.32+.03))%1; pv=(1-pl)**.6*sm(0,.12,pl); return h*(1-ven),pv*ven,ven,s,a,r
def fpat(X): return sm(.26,.36,np.min([np.linalg.norm(X-A(s*x,y,z),axis=1) for s in (-1,1) for x,y,z in ((.48,.22,.25),(.52,.16,-.62),(.60,1.72,.18))],0))
X=jco(co_); h,pv,ven,s_,a_,r_=escamas(X); setco(co_,co(co_)+nor(co_)*(h*np.clip(r_*.075,.004,.021)+pv*np.clip(r_*.085,.004,.022)+.012*ruido(X,5,1)+.0045*ruido(X,18,2))[:,None])
def pcor(X,N,h=0,pv=0,ven=0):
    n1=ruido(X,3.2,1); n2=ruido(X,14,2); k=np.tile(A(.026,.033,.035),(len(X),1)); k=mist(k,(.080,.092,.082),sm(-.2,.6,n1+.4*n2)*.6); k=mist(k,(.105,.040,.030),sm(.25,.75,ruido(X,5,5))*.5); k=k*(.45+.95*np.asarray(h*(1-ven)+ven*.7)*np.ones(len(X)))[:,None]; k=mist(k,(.150,.120,.078),np.ones(len(X))*ven*.75); k*=(1-.55*np.ones(len(X))*ven*(1-pv))[:,None]; k=mist(k,(.17,.155,.135),sm(.62,.78,ruido(X*A(1,.3,1),16,6))*.6); return k,.42+.18*n2
pinta(co_,*pcor(X,jnor(co_),h,pv,ven))
# ---- cabeça de peixe do abismo: sem olhos bons, dentes de agulha que não cabem na boca ----
H=A(0,3.34,1.36); T=lambda x,y,z:H+A(x,y,z); Fh=Campo(H-A(.36,.42,.40),H+A(.36,.50,.72),.0066)
Fh.elip(T(0,.040,-.02),(.205,.165,.270),.06); Fh.tubo([T(0,.03,.10),T(0,-.010,.36),T(0,-.045,.58)],(.165,.120,.078),.06,esc=(.85,1.15,1)); Fh.tubo([T(0,-.05,-.20),T(0,-.16,-.36)],(.18,.17),.06)
for s in (-1,1):
    Fh.tubo([T(s*.045,.060,.50),T(s*.105,.095,.26),T(s*.165,.120,.04),T(s*.205,.150,-.16)],(.030,.046,.054,.040),.035); Fh.elip(T(s*.145,.040,.135),(.036,.028,.045),.012,corta=True); Fh.elip(T(s*.040,.012,.62),(.018,.014,.030),.010,corta=True); Fh.elip(T(s*.170,-.050,-.04),(.070,.110,.130),.05); Fh.tubo([T(s*.150,-.075,.02),T(s*.112,-.090,.30),T(s*.062,-.100,.56)],(.040,.032,.030),.03)
    for i in range(4): Fh.tubo([T(s*(.185+.01*i),.120-.085*i,-.12-.02*i),T(s*(.245+.01*i),.155-.095*i,-.24),T(s*(.290-.01*i),.190-.110*i,-.38+.02*i)],(.034,.024,.004),.02)
Fh.elip(T(0,-.135,.30),(.095,.055,.30),.02,corta=True); cb=Fh.malha('cabeca',2)
bcb=bvh(cb); XO={q:abs((bcb.ray_cast(Vector(P2((q*1.2,H[1]+.050,H[2]+.150))),Vector((-q,0,0)))[0] or Vector((.19,0,0))).x) for q in (-1,1)}; print('olho',XO,flush=True); PO={q:A(q*(XO[q]-.014),H[1]+.050,H[2]+.150) for q in (-1,1)}
PC=J2(espalha(cb,1500,3,lambda X:(lambda q:.35+1.6*sm(.30,.60,q[:,2]-H[2])+.5*sm(H[1]+.02,H[1]-.08,q[:,1]))(J2(X)))[0]); kp=cKDTree(PC)
def placas(X): d,_=kp.query(X,2); g=d[:,1]-d[:,0]; return sm(.0,.013,g),1-.35*np.clip(d[:,0]/.03,0,1)
def escab(X): p,q=placas(X); return p*q
de_=lambda X:np.min([np.linalg.norm(X-PO[s],axis=1) for s in (-1,1)],0)
desl(cb,lambda X:.0130*np.exp(-((de_(X)-.056)/.014)**2)-.004*sm(.050,.035,de_(X))+.0125*escab(X)*sm(.040,.075,de_(X))*(.45+.55*sm(H[1]-.10,H[1]+.03,X[:,1]))+.0065*ruido(X,16,1)+.0016*ruido(X,70,2)-.005*np.exp(-((np.abs(S((X[:,2]*46+np.abs(X[:,0])*20)))/.25)**2))*sm(.3,.5,X[:,2]-H[2]))
def pcab(X,N): p_=placas(X)[0]; k,r=pcor(X,N,.25+.75*p_); k*=(.25+.75*p_)[:,None]; k=mist(k,(.150,.118,.078),sm(H[1]-.03,H[1]-.12,X[:,1])*.7); d=np.min([np.linalg.norm(X-T(s*.145,.040,.135),axis=1) for s in (-1,1)],0); k*=(1-.8*sm(.055,.030,d))[:,None]; b=np.exp(-(np.linalg.norm((X-T(0,-.105,.30))/A(.085,.045,.28),axis=1))**6); return mist(k,(.105,.018,.022),b*.85),r-.14*b
jpinta(cb,pcab)
q=lambda x,y,z:T(x,y,z); Fj=Campo(H+A(-.26,-.46,-.24),H+A(.26,-.02,.70),.0082)
for s in (-1,1): Fj.tubo([q(s*.170,-.085,-.08),q(s*.150,-.210,.10),q(s*.105,-.275,.34),q(s*.045,-.290,.56),q(0,-.285,.61)],(.055,.050,.040,.038,.040),.035)
Fj.tubo([q(0,-.20,.02),q(0,-.275,.26),q(0,-.290,.50)],(.085,.060,.034),.05,esc=(.75,1.4,1)); Fj.tubo([q(0,-.300,.58),q(0,-.365,.63)],(.028,.006),.02); mj=Fj.malha('mand',2); PM=J2(espalha(mj,650,4)[0]); km=cKDTree(PM); desl(mj,lambda X:.0085*(lambda d:sm(0,.012,d[:,1]-d[:,0]))(km.query(X,2)[0])*sm(.6,.2,jnor(mj)[:,1])+.0040*ruido(X,18,3)+.0016*ruido(X,70,4)); jpinta(mj,lambda X,N:(lambda kr:(mist(mist(kr[0],(.150,.118,.078),sm(H[1]-.26,H[1]-.32,X[:,1])*.6),(.10,.018,.022),sm(.2,.8,N[:,1])*(np.abs(X[:,0])<.10)*.85),.4))(pcor(X,N,.5)))
de=[];dj=[]
for s in (-1,1):
    for i in range(8): z=.585-.066*i; x=np.interp(z,[.10,.30,.56,.60],[.150,.112,.062,.030]); l=(.060,.165,.095,.140,.080,.110,.065,.050)[i]; de.append(dente(T(s*x,-.095,z),(s*.16,-1,.18),l,.0165 if l>.1 else .0125,(0,0,-.022*l/.1),8))
    for i in range(8): z=.560-.066*i; x=np.interp(z,[.08,.34,.56,.60],[.150,.105,.050,.025]); l=(.120,.085,.180,.070,.130,.075,.090,.050)[i]; dj.append(dente(q(s*x,-.262+.10*sm(.30,.05,z),z),(s*.20,1,.22),l,.0165 if l>.1 else .0120,(0,0,-.020*l/.1),8))
# a isca: haste que nasce da testa e a chama falsa na ponta
ha=suave(np.array([T(0,.170,.02),T(0,.300,.12),T(0,.420,.34),T(0,.425,.58),T(0,.330,.74)]),6); hs=jtubo('haste',ha,np.linspace(.030,.0095,len(ha)),9); desl(hs,lambda X:.0028*ruido(X,40,2)); jpinta(hs,pcor); ip=ha[-1]; ic=[jtubo('chama',[ip+A(0,.010,0),ip+A(0,-.018,.004),ip+A(.002,-.062,.006),ip+A(-.004,-.105,.002),ip+A(.004,-.155,.0)][::-1],[.0008,.013,.026,.020,.008],11,False,3)]; fil=[jtubo('fil',[ip,ip+A(S(a)*.03,-.03,C(a)*.03),ip+A(S(a)*.050,-.11,C(a)*.050),ip+A(S(a)*.030,-.185-.02*S(a*3),C(a)*.03)],[.007,.0045,.0032,.001],5,False,4) for a in np.arange(7)/7*6.28]
ol=junte('olhos',[jbola(PO[s],.0340,seg=28) for s in (-1,1)]); 
def polho(X,N): d=np.array([un(A(q_*.86,.10,.50)) for q_ in np.sign(X[:,0])]); a_=np.arccos(np.clip((N*d).sum(1),-1,1)); k=np.tile(A(.42,.20,.030),(len(X),1))*(1+.5*ruido(X,150,2))[:,None]; k=mist(k,(.055,.035,.022),sm(.55,.95,a_)); v=np.cross(d,A(0,1,0)); v/=np.linalg.norm(v,axis=1)[:,None]; return mist(k,(.003,.003,.003),sm(.20,.12,np.abs((N*v).sum(1)))*sm(.75,.6,a_)),.08
jpinta(ol,polho)
# ---- asas rasgadas ----
Fa=[];mbs=[]
for s in (-1,1):
    G=Campo((min(s*.50,s*2.95),.55,-1.05),(max(s*.50,s*2.95),3.05,.45),.0190); om=A(s*.58,1.72,.19); co1=A(s*1.90,2.50,-.10); G.tubo([om,A(s*1.15,2.00,.08),co1],(.105,.080,.066),.03); G.elip(co1,(.085,.085,.085),.03); TI=[A(s*2.86,2.70,-.40),A(s*2.90,1.75,-.62),A(s*2.42,1.05,-.72),A(s*1.70,.80,-.66)]; G.tubo([co1,co1+A(s*.02,.16,.10),co1+A(s*.0,.30,.12)],(.045,.030,.006),.03); L=[]
    for t in TI: m=(co1+t)/2+A(s*.07,.11,-.05); G.tubo([co1,m,t],(.050,.032,.010),.03); G.elip(m,(.040,)*3,.02); L.append(suave(np.array([co1,m,t]),12))
    o=G.malha('asa',2); desl(o,lambda X:.0065*ruido(X,14,3)+.0030*ruido(X,45,4)); jpinta(o,lambda X,N:pcor(X,N,.6)); Fa.append(o); L.append(suave(np.array([om+A(0,-.06,-.05),A(s*.60,1.25,-.12),A(s*.62,.92,-.30)]),12)); L4=L[3]
    for j in range(4):
        P0,P1=L[j],L[j+1]; n_=min(len(P0),len(P1))
        def fm(u,v): k=v*(n_-1); i=min(int(k),n_-2); w=k-i; a=P0[i]*(1-w)+P0[i+1]*w; b=P1[i]*(1-w)+P1[i+1]*w; return a*(1-u)+b*u+A(-s*.05*S(u*pi)*v,.20*S(u*pi)*v*v,-.10*S(u*pi)*(.3+v))
        o=jgrade('mb',fm,44,60,(1.,1.)); 
        for h_ in range(3): p_=P2(fm(rg.uniform(.15,.85),rg.uniform(.45,.98))); rr_=rg.uniform(.05,.13); esgarca(o,lambda X:rr_-np.linalg.norm(X-p_,axis=1)+.05*ruido(X,12,h_+j))
        solid(o,.012,0); desl(o,lambda X:.006*ruido(X,9,6)+.0045*np.maximum(0,1-np.abs(ruido(X,7,8))/.07)); jpinta(o,lambda X,N:(mist(mist(np.tile(A(.042,.021,.018),(len(X),1)),(.014,.011,.013),sm(-.2,.5,ruido(X,4,2))*.85),(.080,.020,.014),np.clip(1-np.abs(ruido(X,7,8))/.08,0,1)*.7)*(1+.3*ruido(X,30,3))[:,None],.5)); mbs.append(o)
# espinhos do dorso, garras, arpões
es=[]
for i in range(24,len(SP)-8,3): t=un(SP[i+1]-SP[i-1]); up=un(A(0,1,0)-t*t[1]) if abs(t[1])<.92 else un(A(0,0,-1)-t*-t[2]); up=up if t[1]<.5 else un(A(0,.35,-1)-t*(A(0,.35,-1)@t)); r=RR[i]; es.append(dente(SP[i]+up*r*.94,up-t*.9,r*.75+.03,r*.13+.008,-t*r*.18,8))
for s in (-1,1):
    for (x,y,z) in ((.48,.085,.30),(.52,.075,-.57)):
        for j in range(4): u=(j-1.5); es.append(dente((s*(x+u*.056),y*.75,z+.160),(u*.30,-.30,1),.085,.020,(0,-.035,.0),8))
ar=[]
for p,d,l in ((SP[-24]+A(.10,.12,-.18),(.55,.55,-.75),.95),(SP[-38]+A(-.14,.18,-.10),(-.75,.62,-.25),.80),(SP[-50]+A(.12,.24,0),(.35,.90,.20),.70)): p=A(*p); d=un(d); ar.append(jtubo('arp',[p-d*.10,p+d*l],[.016,.014],8)); ar.append(jtubo('cabo',[p+d*(l*.72)]+[p+d*l*.72+A(.03*S(k),-.13*k,-.03*k) for k in range(1,6)],[.0085]*6,6,False,4))
tinta('escama',0,cav=.85); tinta('dente',9,(.40,.33,.20),.26,ruido=(30,.3),mancha=((.11,.055,.025),22,.45,.3,.85),cav=.85); tinta('espinho',9,(.055,.050,.045),.4,ruido=(30,.4),desg=((.24,.21,.16),.53,.7),cav=.8); tinta('chama',12,(.95,.33,.045),.5); tinta('filete',12,(.30,.09,.015),.6); tinta('olho',10,cav=0); tinta('memb',4,cav=.7); tinta('arpao',6,(.080,.060,.050),.6,1,ruido=(30,.4,.3),mancha=((.066,.036,.022),30,.35,.4,.8,.9),cav=.9)
WL=lambda n:'corpo:'+n
parte(co_,13500,1.,'corpo:hips,s1,s2,s3,t1,t2,t3',(.010,.028),['escama']); parte(cb,3800,2.2,'corpo:head,s3',(.005,.014),['escama']); parte(mj,1200,1.3,'jaw',(.004,.012),['escama']); parte(junte('dc',de),900,1.,'head',(.002,.005),['dente']); parte(junte('db',dj),900,1.,'jaw',(.002,.005),['dente']); parte(hs,260,.8,'head',(.003,.008),['escama']); parte(junte('isca',ic),260,.7,'head',(.002,.004),['chama']); parte(junte('fil',fil),420,.3,'head',(.001,.003),['filete']); parte(ol,260,1.2,'head',(.002,.004),['olho']); parte(junte('asas',Fa),4200,.55,'corpo:wR,wR2,wL,wL2',(.007,.018),['escama']); parte(junte('memb',mbs),4600,.42,'corpo:wR,wR2,wL,wL2,s1',(.006,.014),['memb']); parte(junte('espinhos',es),1500,.7,'corpo:hips,s1,s2,s3,t1,t2,t3',(.002,.005),['espinho']); parte(junte('arpoes',ar),420,.6,'corpo:s1,s2,hips',(.002,.004),['arpao'])
fim(c)

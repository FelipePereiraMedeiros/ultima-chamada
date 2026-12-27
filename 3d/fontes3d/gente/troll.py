"""Abominação do Lodo: o pântano que se ergueu com tudo o que engoliu; os afogados ainda procuram a superfície na barriga dele"""
from bicho import *
from scipy.ndimage import map_coordinates
B_=HUMANO(qu=.90,pe=1.10,ca=1.46,om=(.33,1.40),co_=(.50,1.03),pu=(.56,.66),zp=.06,qd=.17,jo=(.20,.46))
EV=dict(hips=[((0,.80,0),(0,.98,0),.24)],chest=[((0,1.15,-.02),(0,1.36,-.04),.27),((-.22,1.36,0),(.22,1.36,0),.12)],head=[((0,1.50,.12),(0,1.60,.16),.12)])
for s,q in (('R',-1),('L',1)): EV['ua'+s]=[((q*.36,1.36,0),(q*.48,1.08,0),.11)]; EV['fa'+s]=[((q*.50,1.00,0),(q*.56,.72,.06),.10)]; EV['ha'+s]=[((q*.565,.62,.07),(q*.57,.44,.10),.09)]; EV['ul'+s]=[((q*.17,.84,0),(q*.20,.52,.01),.11)]; EV['ll'+s]=[((q*.20,.42,.01),(q*.22,.08,.03),.13)]
c=Bicho('troll','human',B_,EV,2.45,1.42,p=5.); rg=np.random.default_rng(11)
F=Campo((-.86,-.01,-.52),(.86,1.92,.62),.0098)
F.elip((0,.98,.06),(.34,.30,.31),.08); F.elip((0,1.28,-.03),(.37,.27,.27),.10); F.elip((0,1.44,-.13),(.30,.17,.20),.10); F.elip((.06,.90,.16),(.25,.22,.22),.08); F.elip((-.10,1.12,.14),(.22,.17,.18),.08)
F.elip((0,1.555,.115),(.150,.170,.165),.07); F.elip((0,1.480,.205),(.125,.080,.105),.05)
for s in (-1,1):
    g=1.12 if s>0 else .92; F.elip((s*.34,1.41,-.02),(.17*g,.15*g,.16*g),.08); F.tubo([(s*.35,1.38,0),(s*.44,1.18,.01),(s*.50,1.03,0)],np.array((.135,.120,.100))*g,.05); F.tubo([(s*.50,1.03,0),(s*.545,.86,.03),(s*.56,.68,.06)],np.array((.108,.135,.105))*g,.05); F.elip((s*.565,.59,.075),A(.080,.105,.110)*g,.04)
    for j in range(4): z=.150-.062*j; x=s*(.575+.012*g); F.tubo([(x,.555,z),(x+s*.030,.460,z+.010),(x+s*.010,.375-.02*(j in(1,2)),z+.020),(x-s*.030,.320-.02*(j in(1,2)),z+.022)],np.array((.040,.034,.028,.010))*g,.02)
    F.tubo([(s*.520,.60,.120),(s*.480,.520,.185),(s*.490,.440,.205)],np.array((.040,.034,.012))*g,.02)
    F.tubo([(s*.16,.90,0),(s*.195,.66,.03),(s*.20,.47,.01),(s*.215,.26,-.01),(s*.225,.10,.02)],(.185,.160,.130,.150,.185),.07); F.elip((s*.235,.045,.07),(.185,.065,.235),.05)
F.elip((.12,1.50,-.24),(.17,.13,.12),.06); F.elip((-.20,1.33,-.22),(.15,.17,.11),.06)
F.elip((0,1.468,.300),(.108,.048,.125),.02,corta=True); F.elip((.02,1.430,.300),(.070,.045,.11),.02,corta=True)
OLH=((1,.062,1.590,.030),(-1,.070,1.605,.024),(-1,.030,1.655,.015),(1,.105,1.640,.014))
for s,x,y,r in OLH: F.elip((s*x,y,.265-.24*x),(r,r*.8,.045),.02,corta=True)
F.tubo([(-.13,1.66,.19),(0,1.625,.285),(.13,1.655,.19)],(.030,.036,.030),.03)
AF=[((.115,1.045,.392),1.15,(.10,.35,-.25)),((-.180,.905,.352),1.05,(.05,-.50,.35)),((-.285,1.285,.255),1.0,(-.05,-.95,.15))] # os afogados: rostos que empurram a lama por dentro
for p,e_,r in AF:
    R=rmat(r); M=Campo((-.11*e_,-.15*e_,-.16*e_),(.11*e_,.14*e_,.05*e_),.007); cranio(M,(0,0,0),e_,abre=.9)
    def fc(G,M=M,R=R,p=p): q=(G-A(*p))@R; ix=((q-M.lo)/M.h); d=map_coordinates(M.D,[np.clip(ix[...,i],0,M.n[i]-1) for i in range(3)],order=1); fo=np.linalg.norm(np.maximum(0,np.maximum(M.lo-q,q-(M.lo+(M.n-1)*M.h))),axis=-1); return d+fo-.006
    F.op(fc,A(*p)-.2,A(*p)+.2,.012)
for a,b,cc in (((-.02,1.12,.30),(.02,1.20,.385),1),((-.30,1.02,.18),(-.375,1.10,.245),-1)): # mãos
    a,b=A(*a),A(*b); d=un(b-a); F.tubo([a-d*.05,b],(.034,.021),.03); l=un(np.cross(d,A(0,0,1)))
    for j in range(4): q=b+l*(j-1.5)*.019; F.tubo([b,q+d*.045,q+d*.075+A(0,-.012,.022)],(.013,.0105,.0070),.012)
    F.tubo([b,b+l*.045*cc+d*.022,b+l*.055*cc+d*.045],(.013,.011,.007),.012)
for i in range(46): # lama que pende
    s=rg.choice([-1,1])
    if i<18: a=A(s*rg.uniform(.40,.56),rg.uniform(.63,1.15),rg.uniform(-.09,.12))
    elif i<34: an=rg.uniform(0,6.28); a=A(S(an)*.27,rg.uniform(.74,.84),C(an)*.24+.03)
    else: a=A(rg.uniform(-.10,.10),1.40,.20+rg.uniform(0,.05))
    L=rg.uniform(.05,.19)*(.6 if i>=34 else 1); F.tubo([a+A(0,.05,0),a,a-A(0,L*.6,0),a-A(0,L,0)],(.034,.022,.009,.012),.035)
co_=F.malha('lama',2)
umid=lambda X:sm(-.15,.35,ruido(X*A(1,.45,1),7,3)+.25*ruido(X,30,4))
desl(co_,lambda X:.0125*ruido(X*A(1,.55,1),11,1)+.0085*ruido(X*A(1,.6,1),30,2)+.0046*ruido(X,70,5)+.0020*ruido(X,150,6)-(.0085*rach(X,13,31,.07)+.0045*rach(X,34,32,.08))*(1-umid(X)))
def pl(X,N):
    n1=ruido(X,6,1); n2=ruido(X,28,2); u=umid(X); k=np.tile(A(.030,.023,.016),(len(X),1)); k=mist(k,(.072,.056,.038),(1-u)*sm(-.3,.5,n2)*.85); k=mist(k,(.011,.010,.008),u*.8); k*=(1-.75*np.clip(rach(X,13,31,.07)+.6*rach(X,34,32,.08),0,1)*(1-u))[:,None]
    m=sm(.05,.6,N[:,1]+.3*n1)*sm(.7,1.0,X[:,1]+.2*n1); k=mist(k,(.022,.034,.011),m*.85); k=mist(k,(.050,.062,.018),m*sm(.1,.6,ruido(X,70,9))*.7)
    for p,e_,r in AF: d=np.linalg.norm(X-A(*p),axis=1); w=np.exp(-(d/(.085*e_))**4)*(1-u*.4); k=mist(k,(.145,.128,.095),w*.8*sm(-.5,.2,n2+.3))
    bo=np.exp(-(np.linalg.norm((X-A(0,1.462,.265))/A(.095,.036,.10),axis=1))**4); k=mist(k,(.018,.006,.006),bo*.97); k=mist(k,(.008,.007,.006),sm(.22,.0,X[:,1])*.45); return k,.88-.62*u*(1-m)
jpinta(co_,pl); de=[]
for i in range(15): x=(i/14-.5)*.176+rg.normal()*.006; z=.300-x*x*6.5; up=i%2==0; de.append(dente((x,(1.512 if up else 1.408+.10*abs(x))+rg.normal()*.006,z-.014),(rg.normal()*.45,-1 if up else 1,rg.uniform(-.1,.45)),rg.uniform(.022,.075)*(1 if i not in (3,8) else .5),rg.uniform(.0055,.0125),(rg.normal()*.012,0,rg.normal()*.010),7))
ol=junte('olhos',[jbola((s*x,y,.238-.24*x),r*.78,seg=20) for s,x,y,r in OLH]); fo_=un(A(0,-.1,1)); jpinta(ol,lambda X,N:(mist(mist(np.tile(A(.30,.29,.17),(len(X),1)),(.42,.44,.10),sm(.80,.93,N@fo_)),(.010,.012,.006),sm(.965,.985,N@fo_)),.10))
def ossol(a,b,r): a,b=A(*a),A(*b); d=un(b-a); l=un(np.cross(d,A(.3,.2,1))); G=Campo(np.minimum(a,b)-.06,np.maximum(a,b)+.06,.0052); G.tubo([a,a+(b-a)*.2,a+(b-a)*.8,b],(r*1.5,r,r*.95,r*1.4),.01); [G.elip(p+l*r*1.1*s,(r*1.25,)*3,.01) for p in (a,b) for s in (-1,1)]; return G.malha('o',2)
os_=[ossol((.20,1.60,-.16),(.33,1.86,-.24),.016),ossol((-.30,1.44,-.12),(-.47,1.62,-.20),.015),ossol((.05,1.62,-.22),(-.03,1.84,-.34),.014),ossol((.46,.98,.09),(.60,1.02,.20),.012)]
for i in range(6): a=A(.02,1.50-.055*i,-.265-.03*S(i*.6)); os_.append(jtubo('cost',[a+A(.03,0,0),a+A(.13,.03,-.07),a+A(.20,-.02,-.03),a+A(.235,-.09,.06)],[.012,.012,.0105,.006],8,False,4))
os_=junte('ossos',os_); jpinta(os_,lambda X,N:(mist(np.tile(A(.20,.155,.090),(len(X),1)),(.050,.036,.022),sm(-.2,.4,ruido(X,20,4)+.3*ruido(X,70,5))*.85),.6)); ra=[]
for i in range(16):
    s=rg.choice([-1,1]); a=A(s*rg.uniform(.05,.36),rg.uniform(1.05,1.52),rg.uniform(-.26,.10)); d=un(A(s*rg.uniform(.2,1),rg.uniform(.0,.9),rg.uniform(-1,.2))); P_=[a-d*.10]; v=d
    for k in range(6): v=un(v+rg.normal(size=3)*.45+A(0,-.12,0)); P_.append(P_[-1]+v*rg.uniform(.05,.085))
    ra.append(jtubo('raiz',P_,np.linspace(rg.uniform(.012,.020),.002,7),7,False,3))
ra=junte('raizes',ra); desl(ra,lambda X:.0018*ruido(X,90,3)); jpinta(ra,lambda X,N:(mist(np.tile(A(.060,.038,.022),(len(X),1)),(.055,.075,.022),sm(.2,.8,N[:,1])*.6)*(1+.4*ruido(X,70,3))[:,None],.8))
HC=A(-.335,1.560,.02); Rh=rmat((.35,.4,.55)); el=jgrade('elmo',lambda u,v:HC+Rh@(A(.115,.135,.130)*A(S(v*1.75)*S(u*2*pi),C(v*1.75),S(v*1.75)*C(u*2*pi))),48,18); esgarca(el,lambda X:.030+.016*ruido(X,30,2)-np.linalg.norm(J2(X)-(HC+Rh@A(.07,.07,.08)),axis=1)); solid(el,.004,1); ar=jtubo('aro',[HC+Rh@A(S(a)*.119,-.024,C(a)*.134) for a in np.linspace(0,2*pi,41)[:-1]],.0075,8,True)
seta=[jtubo('f',p,[.0052,.0052],7) for p in ([(.20,1.18,.20),(.34,1.26,.46)],[(-.16,1.20,.16),(-.30,1.30,.46)],[(.36,1.45,-.05),(.55,1.72,-.16)])]
tinta('lodo',0,cav=.85); tinta('osso',9,cav=.9); tinta('dente',9,(.175,.125,.058),.35,ruido=(60,.4),mancha=((.06,.035,.018),40,.45,.3,.85),cav=.9); tinta('olho',10,cav=0); tinta('ferro',6,(.070,.052,.042),.65,1,ruido=(40,.45,.3),mancha=((.066,.034,.020),46,.32,.45,.85,.9),mancha2=((.05,.06,.02),12,.52,.2,.8),cav=.9); tinta('haste',9,(.10,.066,.036),.75,ruido=(60,.4),cav=.8)
al=[rampa((.010,.014,.006),(.060,.085,.024),.35),rampa((.016,.012,.006),(.105,.082,.030),.5),rampa((.012,.018,.006),(.085,.125,.030),.45)]; K_=lambda n:int(n*(.35 if RAP else 1))
pelos(co_,K_(1150),lambda p:rg.uniform(.10,.26),.017,al,'corpo',lambda p,n:A(n[0]*.4,-1.,n[2]*.4),1,lambda X:sm(1.0,1.3,X[:,1])*sm(.1,-.1,X[:,2])+.7*sm(-.2,.4,ruido(X,6,6))*(X[:,1]>.30)*(X[:,2]<.22)+.6*(np.abs(X[:,0])>.42),levanta=.10,seg=2,id=7,cai=.8,raiz=True)
pelos(co_,K_(330),lambda p:rg.uniform(.07,.17),.012,al[1:],'corpo',lambda p,n:A(n[0]*.3,1.,n[2]*.3-.1),2,lambda X:sm(1.40,1.52,X[:,1])*(X[:,2]<.16),levanta=.8,seg=2,id=7,cai=.2,raiz=True)
parte(co_,14500,1.,'corpo',(.004,.010),['lodo']); parte(junte('dentes',de),620,1.3,'head',(.001,.002),['dente']); parte(ol,460,1.4,'head',(.001,.002),['olho']); parte(os_,2600,.9,'corpo:chest,uaL,uaR,faL',(.0015,.004),['osso']); parte(ra,1700,.8,'corpo:chest',(.0015,.003),['osso']); parte(junte('elmo',[el,ar]),900,1.1,'uaR',(.0012,.003),['ferro']); parte(junte('setas',seta),120,.6,'chest',(.001,.002),['haste'])
fim(c)

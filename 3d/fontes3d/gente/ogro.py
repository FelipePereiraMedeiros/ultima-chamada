"""Gárgula de Pedra: calha de catedral que desceu do beiral; ainda verte água preta pela bica de chumbo, e uma das asas ficou lá em cima"""
from bicho import *
from roupas import *
import esculpe; from esculpe import parte,luz; luz(.95); esculpe.CORTE[0]=.6
D_='macrodetails/'; c=Corpo('ogro',[(D_+'universal-male-young-maxmuscle-averageweight',1.),(D_+'caucasian-male-young',1.),('torso/torso-vshape-incr',1.),('torso/torso-scale-horiz-incr',.8),('torso/torso-scale-depth-incr',.5),('torso/torso-muscle-pectoral-incr',.9),('torso/torso-muscle-dorsi-incr',1.),('neck/neck-scale-horiz-incr',1.),('neck/neck-scale-depth-incr',.8),('armslegs/l-upperarm-shoulder-muscle-incr',1.),('armslegs/r-upperarm-shoulder-muscle-incr',1.),('armslegs/l-upperarm-muscle-incr',1.),('armslegs/r-upperarm-muscle-incr',1.),('armslegs/l-lowerarm-muscle-incr',1.),('armslegs/r-lowerarm-muscle-incr',1.),('armslegs/l-hand-scale-incr',1.),('armslegs/r-hand-scale-incr',1.),('armslegs/l-foot-scale-incr',.8),('armslegs/r-foot-scale-incr',.8)],2.12,pol=(-13,5,20,30),ang=[(16,26,30),(22,28,32),(26,28,30),(28,24,30)])
e=c.e; zp=c.zp; Ja={s:eixo_braco(c,s) for s in 'LR'}; rg=np.random.default_rng(4)
def pedra(X,N,q=1.):
    n1=ruido(X,5,1); n2=ruido(X,28,2); n3_=ruido(X,110,3); n4=ruido(X,260,4,2); k=np.tile(A(.098,.097,.092),(len(X),1)); k=mist(k,(.052,.052,.052),sm(-.2,.5,n1*.4+n2*.7)*.75); k=mist(k,(.190,.187,.172),sm(.05,.6,-n2*.6+.5*n3_)*.55); k=mist(k,(.27,.262,.235),sm(.35,.7,n4)*.5)
    r=rach(X,7,31,.022)*sm(-.3,.2,ruido(X,4,8)); k*=(1-.85*r)[:,None]; esc=np.clip(ruido(X*A(1,.10,1),30,12)*1.8,0,1)*sm(-.4,.4,ruido(X,3,13)); k=mist(k,(.012,.012,.013),esc*.80)
    baixo=sm(-.1,-.7,N[:,1]); k=mist(k,(.018,.018,.019),baixo*.7); cima=sm(.30,.80,N[:,1]); k=mist(k,(.040,.052,.020),cima*sm(-.1,.35,n2*.6+.5*n3_)*.8); li=sm(.42,.62,ruido(X,62,21)); k=mist(k,(.20,.150,.070),li*sm(.0,.5,ruido(X,6,23))*.45); return k*(1+.22*n3_)[:,None],.88-.40*esc*(1-cima)
def lasca(X): # cinzelado, erosão, fendas e lascas arrancadas
    b=ruido(X,9,40); f=np.floor(ruido(X,14,41)*5)/5; return .0060*f+.0050*ruido(X,20,42)+.0042*np.floor(ruido(X,46,43)*4)/4+.0024*ruido(X,90,45)+.0018*ruido(X,210,44,2)-.0115*rach(X,7,31,.030)*sm(-.3,.2,ruido(X,4,8))-.020*sm(.55,.70,b)
def talha(o,k=1.): desl(o,lambda X:lasca(X)*k); return jpinta(o,pedra)
bd=c.peca('corpo2',lambda q:(q[2]>.93*e or c.braco(q)) and q[2]<zp+.03,2); infla(bd,lambda X:.012+.016*(np.abs(X[:,0])>.19*e),1); talha(bd)
pe_=c.peca('pes',lambda q:q[2]<1.02*e and not c.braco(q),2); infla(pe_,lambda X:.024*sm(.03,.12,X[:,2])+.004,2); talha(pe_)
# ---- cabeça: leão, bode e calha ----
H=np.array([0,c.co[2]+.02,-(c.co[1])-.02]); Fh=Campo(H-A(.34,.36,.34),H+A(.34,.42,.36),.0058); T=lambda x,y,z:H+A(x,y,z)
Fh.elip(T(0,.030,-.075),(.108,.112,.130),.04); Fh.tubo([T(0,-.06,-.10),T(0,-.22,-.12)],(.105,.135),.06); Fh.elip(T(0,-.040,.050),(.082,.062,.095),.04); Fh.tubo([T(0,.035,.02),T(0,.000,.095),T(0,-.020,.150)],(.034,.034,.038),.025,esc=(.9,1,1)); Fh.tubo([T(0,-.115,-.05),T(0,-.140,.035),T(0,-.135,.100)],(.080,.066,.048),.03,esc=(.85,1,1))
for s in (-1,1):
    Fh.tubo([T(s*.012,.050,.075),T(s*.055,.075,.060),T(s*.110,.060,-.005)],(.026,.032,.022),.018); Fh.elip(T(s*.078,-.015,.020),(.034,.030,.048),.025); Fh.elip(T(s*.050,.030,.070),(.026,.017,.030),.008,corta=True); Fh.elip(T(s*.024,-.012,.180),(.013,.011,.016),.006,corta=True); Fh.tubo([T(s*.045,-.040,.120),T(s*.072,-.070,.070),T(s*.082,-.120,.010)],(.018,.018,.016),.012)
    Fh.elip(T(s*.034,-.036,.135),(.036,.030,.040),.018)
    for i in range(4): a=.35+i*.42; Fh.tubo([T(s*.085*C(a*.6),-.05-.045*i,-.02-.02*i),T(s*(.135+.01*i),-.075-.045*i,-.03-.02*i),T(s*(.150+.008*i),-.120-.045*i,-.010-.02*i)],(.034,.028,.008),.018)
Fh.elip(T(0,-.078,.105),(.054,.034,.085),.010,corta=True)
for i in range(3): Fh.tubo([T(-.03+.0*i,.010+.016*i,.118-.012*i),T(0,.016+.016*i,.128-.012*i),T(.03,.010+.016*i,.118-.012*i)],(.004,.0065,.004),.008)
for s in (-1,1): # chifres; o esquerdo quebrado
    P_=[T(s*.070,.095,-.040),T(s*.135,.175,-.075),T(s*.205,.225,-.060),T(s*.245,.215,.015),T(s*.235,.165,.065)]; R_=[.040,.036,.028,.019,.007]
    if s>0: P_,R_=P_[:3],R_[:3]
    Fh.tubo(P_,R_,.022)
Fh.elip(T(.20,.235,-.06),(.035,.022,.05),.004,corta=True); Fh.caixa(T(-.115,.02,.075),(.05,.055,.05),.012,(.3,.5,.4),.004,corta=True)
cb=Fh.malha('cabeca',2); desl(cb,lambda X:.0045*S(np.linalg.norm(X-T(0,.05,-.03),axis=1)*2*pi/.030)*sm(.120,.150,X[:,1]-H[1]+np.abs(X[:,0])*.3)*(np.abs(X[:,0])>.07)); talha(cb,.85)
de=[dente(T(s*x,y,z),(s*.05,q,.1),l,r,(0,0,0)) for s in (-1,1) for x,y,z,q,l,r in ((.040,-.052,.160,-1,.052,.0115),(.016,-.056,.176,-1,.022,.0075),(.052,-.060,.115,-1,.024,.0085),(.036,-.104,.128,1,.058,.0110),(.050,-.100,.080,1,.024,.0085))]; de=junte('dentes',de); jpinta(de,pedra)
br=junte('brasa',[jbola(T(s*.050,.029,.052),.0125,(1.2,.7,.8),12) for s in (-1,1)])
bic=[jtubo('bica',[T(0,-.085,.02),T(0,-.084,.17),T(0,-.090,.265),T(0,-.090,.267),T(0,-.086,.20),T(0,-.085,.10)],[.024,.024,.030,.024,.018,.017],16)]; bic.append(jtubo('aro',[T(S(a)*.0275,-.088+C(a)*.0275,.235) for a in np.linspace(0,2*pi,21)[:-1]],.0045,7,True))
# ---- asa direita inteira; da esquerda sobrou o toco e os ferros ----
E0=1.0*e; esq=lambda *p:A(*p)*A(e,e,e); Fa=Campo((-1.35*e,.60*e,-.70*e),(.52*e,2.10*e,-.06*e),.0085)
def Tm(p): return esq(*p)
sh,el,pu=(-.10,1.36,-.155),(-.42,1.72,-.30),(-.60,1.98,-.34); TI=[(-1.16,1.78,-.46),(-1.20,1.28,-.50),(-.96,.93,-.46),(-.62,.74,-.40)]
Fa.tubo([Tm(sh),Tm((-.26,1.52,-.25)),Tm(el)],np.array((.070,.056,.046))*e,.03); Fa.tubo([Tm(el),Tm((-.52,1.87,-.33)),Tm(pu)],np.array((.046,.038,.040))*e,.02); Fa.tubo([Tm(pu),Tm((-.58,2.07,-.29))],np.array((.024,.004))*e,.02)
MD=[]
for t in TI: m=(A(*pu)+A(*t))/2+A(-.07,.05,-.05); MD.append(m); Fa.tubo([Tm(pu),Tm(m),Tm(t)],np.array((.031,.022,.008))*e,.02); Fa.elip(Tm(m),A(.026,.026,.026)*e,.02)
Fa.tubo([Tm((.10,1.36,-.155)),Tm((.24,1.50,-.25)),Tm((.30,1.56,-.28))],np.array((.072,.060,.058))*e,.03); Fa.caixa(Tm((.36,1.62,-.30)),A(.09,.09,.10)*e,.006,(.4,.3,.9),.004,corta=True)
wo=Fa.malha('asa',2); talha(wo,.8)
fio_=[suave(np.array([pu,m,t]),12) for m,t in zip(MD,TI)]+[suave(np.array([el,(-.34,1.30,-.28),(-.20,.96,-.19)]),12)]; mb=[]
for j in range(4):
    P0,P1=fio_[j],fio_[j+1]; n_=min(len(P0),len(P1))
    def fm(u,v,P0=P0,P1=P1,n_=n_): k=v*(n_-1); i=min(int(k),n_-2); w=k-i; a=P0[i]*(1-w)+P0[i+1]*w; b=P1[i]*(1-w)+P1[i+1]*w; q=a*(1-u)+b*u; s_=S(u*pi); return Tm(q+A(.05*s_*v,.105*s_*v*v,-.055*s_*(.3+v)))
    o=jgrade('mb',fm,30,60); m_=rg.uniform(.35,.8,2); p_=P2(fm(m_[0],m_[1])); esgarca(o,lambda X:.045+.05*ruido(X,16,j+5)-np.linalg.norm(X-p_,axis=1)) if j in (1,2) else None; mod(o,'SUBSURF',levels=1); aplica(o); solid(o,.016,0); desl(o,lambda X:.006*ruido(X,18,6)+.004*S(ruido(X*A(1,1,1),6,7)*14)*.6-.007*rach(X,9,33,.03)+.0015*ruido(X,120,8)); jpinta(o,pedra); mb.append(o)
fr=[jtubo('verg',[Tm(A(.27+.02*i,1.53+.015*i,-.27)+A(0,0,.02*(i-1))),Tm(A(.36+.03*i,1.60+.03*i,-.29+.02*(i-1))),Tm(A(.42+.02*i,1.60+.055*i,-.31+.05*(i-1)))],.0075,7,False,4) for i in range(3)]
# ---- cauda, garras, cinta e pregas talhadas ----
tp=suave(np.array([(0,.95,-.12),(0,.80,-.36),(.02,.52,-.58),(.10,.32,-.78),(.26,.24,-.90),(.36,.33,-.94)])*e,7); XW=lambda X:dict(hips=sm(-.30*e,-.16*e,X[:,2]),xA=(1-sm(-.30*e,-.16*e,X[:,2]))*sm(-.62*e,-.42*e,X[:,2]),xB=(1-sm(-.62*e,-.42*e,X[:,2]))*sm(-.84*e,-.72*e,X[:,2]),xC=1-sm(-.84*e,-.72*e,X[:,2])); Ft=Campo((-.2*e,.12*e,-1.10*e),(.55*e,1.05*e,.0),.0085); Ft.tubo(tp[::3],np.interp(np.linspace(0,1,len(tp[::3])),[0,.3,1],[.085,.058,.024])*e,.02); q=tp[-1]; d=un(tp[-1]-tp[-4])
Ft.tubo([q,q+d*.10],(.040,.004),.02); Ft.tubo([q-d*.02,q+A(-.10,.02,-.02)],(.024,.004),.02); Ft.tubo([q-d*.02,q+A(.10,-.03,.0)],(.024,.004),.02)
for i in range(4,len(tp)-6,4): Ft.tubo([tp[i],tp[i]+un(np.cross(tp[i+1]-tp[i],A(1,0,0)))*-.085*e+A(0,.0,-.0)],(.030,.004),.02)
ca=Ft.malha('cauda',2); talha(ca,.8)
gar=[dente(J2(np.array([p-d*.010]))[0],J2(np.array([d+[0,-.0,-.15]]))[0],.050 if f>1 else .040,.0145,(0,-.010,.006)) for s in 'LR' for p,d,f in dedos(c,s)]
for s in 'LR':
    for i in range(1,6): p=c.J(f'toe{i}-{2 if i==1 else 3}.{s}','t'); gar.append(dente(J2(np.array([p]))[0]+A(0,.006,-.006),(0,-.15,1),.060 if i==1 else .045,.0175 if i==1 else .0135,(0,-.014,0)))
gar=junte('garras',gar); jpinta(gar,lambda X,N:(pedra(X,N)[0]*.45,.6))
base=c.peca('base',lambda q:.80*e<q[2]<1.10*e and not c.braco(q),2,'t'); infla(base,.02,8); sa=saia('sa',base,.99*e,lambda t:.36+.14*max(0,C(t))**2,lambda t:.10,None,9,.024,200,60,.012); infla(sa,lambda X:.012*np.maximum(0,ruido(X*np.array([1,1,.15]),20,3))); O.remove(base); solid(sa,.028,0); mod(sa,'SUBSURF',levels=1); aplica(sa); talha(sa,.9); jpinta(sa,lambda X,N:(lambda kr:(np.clip(kr[0]*A(2.35,2.15,1.80)*(1-.35*sm(.62*e,.50*e,X[:,1]))[:,None],0,1),.92))(pedra(X,N)))
P3=co(sa); ce,rr=contorno(sa,.985*e,.03); ci=jtubo('ci',[(S(a)*(rr(a)+.006),.99*e+.006*S(a*5),-(ce[1]-C(a)*(rr(a)+.006))) for a in np.linspace(0,2*pi,61)[:-1]],.034,12,True); mod(ci,'SUBSURF',levels=2); aplica(ci); talha(ci,.7); jpinta(ci,lambda X,N:(pedra(X,N)[0]*.40,.6))
tinta('pedra',9,cav=1.); tinta('chumbo',6,(.13,.13,.135),.5,1,ruido=(40,.4,.3),mancha=((.24,.25,.235),30,.52,.25,.7,.8),cav=.8); tinta('brasa',12,(.42,.075,.006),.5); tinta('ferro',6,(.050,.032,.024),.7,1,ruido=(50,.5,.3),mancha=((.12,.042,.015),30,.4,.3,.9,.9),cav=.9)
# água preta que escorre da bica
parte(bd,7200,1.,'corpo',(.004,.010),['pedra']); parte(pe_,3000,.8,'pernas',(.004,.010),['pedra']); parte(cb,4300,1.7,'head',(.003,.008),['pedra']); parte(de,500,1.2,'head',(.001,.002),['pedra']); parte(br,110,.4,'head',(.001,.002),['brasa']); parte(junte('bica',bic),420,1.,'head',(.001,.002),['chumbo']); parte(wo,2600,.6,'cA',(.003,.008),['pedra']); parte(junte('membrana',mb),2600,.5,'cA',(.004,.010),['pedra']); parte(junte('verg',fr),160,.6,'cA',(.001,.002),['ferro']); parte(ca,1400,.6,(lambda X:XW(J2(X))),(.003,.008),['pedra']); parte(gar,700,.8,'corpo',(.001,.002),['pedra']); parte(sa,2000,.7,'saia',(.004,.010),['pedra']); parte(ci,500,.7,'hips',(.004,.010),['pedra'])
assa(c)

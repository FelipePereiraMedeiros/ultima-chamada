from esculpe import *
luz(1.)
D_='macrodetails/'; c=Corpo('criatura',[(D_+'caucasian-male-young',.45),(D_+'caucasian-male-old',.30),(D_+'african-male-young',.25),(D_+'universal-male-young-maxmuscle-averageweight',.9),(D_+'universal-male-old-maxmuscle-minweight',.1),
 ('head/head-square',.8),('head/head-scale-vert-incr',.35),('forehead/forehead-trans-forward',.45),('forehead/forehead-scale-vert-incr',.5),('chin/chin-width-incr',.8),('chin/chin-height-incr',.4),('cheek/l-cheek-volume-decr',.9),('cheek/r-cheek-volume-decr',.6),('cheek/l-cheek-bones-incr',.7),('cheek/r-cheek-bones-incr',.4),('nose/nose-flaring-incr',.4),('nose/nose-scale-vert-incr',.25),('nose/nose-hump-incr',.3),('expression/units/caucasian/eyebrows-left-inner-up',.8),('expression/units/caucasian/eyebrows-right-inner-up',.55),('mouth/mouth-angles-down',.45),('mouth/mouth-scale-horiz-incr',.4),('eyes/l-eye-trans-down',.35),('eyes/l-eye-bag-incr',.6),('eyes/r-eye-bag-incr',.6),('neck/neck-scale-horiz-incr',.8),('torso/torso-scale-horiz-incr',.75),('torso/torso-vshape-incr',.9),('torso/torso-muscle-pectoral-incr',.8),('torso/torso-muscle-dorsi-incr',.8),('armslegs/l-upperarm-shoulder-muscle-incr',1.),('armslegs/r-upperarm-shoulder-muscle-incr',1.),('armslegs/l-upperarm-muscle-incr',1.),('armslegs/r-upperarm-muscle-incr',.7),('armslegs/l-lowerarm-muscle-incr',.8),('armslegs/r-lowerarm-muscle-incr',.6),('armslegs/l-hand-scale-incr',.5),('armslegs/r-hand-scale-incr',.35),('armslegs/l-foot-scale-incr',.3),('armslegs/r-foot-scale-incr',.3)],2.03)
e=c.e; zp=c.zp; CZ=np.array([.335,.300,.200]); AM=np.array([.43,.330,.165]); MO=np.array([.175,.098,.060]); VE=np.array([.235,.262,.190]); RO=np.array([.40,.225,.170])
Ja={s:eixo_braco(c,s) for s in 'LR'}; un=lambda v:v/np.linalg.norm(v)
nz=lambda X,s,a=.006:ruido(X,26,s,2)*a
F_=dict(
 bracoE=lambda X:(X-Ja['L'][0])@un(Ja['L'][1]-Ja['L'][0]+np.array([.05,0,0]))-.055+nz(X,1,.012)-(X[:,0]<.14*e)*9*0,
 anteD=lambda X:(X-Ja['R'][1])@un(Ja['R'][2]-Ja['R'][1])-.045+nz(X,2),
 maoE=lambda X:(X-Ja['L'][2])@un(Ja['L'][2]-Ja['L'][1])+.018+nz(X,3,.004),
 peito=lambda X:np.maximum(np.hypot((X[:,0]+.085*e)/1.15,X[:,2]-1.33*e)-.095*e+nz(X,4,.018),X[:,1]*1.),
 ventre=lambda X:np.maximum(np.hypot((X[:,0]-.055*e)/1.05,X[:,2]-1.10*e)-.075*e+nz(X,5,.016),X[:,1]),
 costas=lambda X:np.maximum(np.hypot((X[:,0]-.04*e)/1.3,X[:,2]-1.33*e)-.12*e+nz(X,6,.02),-X[:,1]),
 pescoco=lambda X:X[:,2]-(zp-.012)+.25*X[:,0]*0+nz(X,7,.007))
CORES=dict(bracoE=MO,anteD=VE,maoE=RO,peito=AM,ventre=VE,costas=MO*1.5)
def dentro(n,X):
    v=F_[n](X); 
    if n=='bracoE': return np.where(X[:,0]>.13*e,v,-1.)
    if n=='anteD': return np.where(X[:,0]<-.17*e,v,-1.)
    if n=='maoE': return np.where(X[:,0]>.17*e,v,-1.)
    return -v
Y1=[(0,-9)]
def corte_y(X): x,z=X[:,0],X[:,2]; d=np.minimum(linha(x,z,[(.115*e,1.445*e),(.0,1.335*e)]),np.minimum(linha(x,z,[(-.115*e,1.445*e),(.0,1.335*e)]),linha(x,z,[(0,1.335*e),(.004,1.02*e)]))); return np.where(X[:,1]<.0,d+nz(X,8,.002),9.)
t=c.peca('torso',lambda q:q[2]<zp+.012 and (q[2]>.92*e or c.braco(q)),0); sub(t,2); 
def pele_corpo(o,n=1):
    X=co(o); N=nor(o); k=np.tile(CZ,(len(X),1)); d=np.zeros(len(X))
    for nm,cr_ in CORES.items(): v=dentro(nm,X); w=sm(-.0015,.0015,v)[:,None]; k=k*(1-w)+cr_*w; g=np.exp(-(v/.0032)**2); d-=.0030*g; d+=.0016*np.exp(-((np.abs(v)-.0062)/.0034)**2); k*=(1-g*.6)[:,None]*np.array([1,.86,.86])**g[:,None]; k*=1-.25*np.exp(-(v/.012)**2)[:,None]*np.array([.2,.9,.8])
    y=corte_y(X); g=np.exp(-(y/.0030)**2); d-=.0028*g; d+=.0016*np.exp(-((y-.0065)/.0034)**2); k*=(1-g*.65)[:,None]; k*=1-.3*np.exp(-(y/.013)**2)[:,None]*np.array([.1,.85,.75])
    v=np.abs(ruido(X*np.array([1,1,.6]),38,21,3)); k*=1-(np.exp(-(v/.035)**2)*.30)[:,None]*np.array([.55,.35,.18]); n1=ruido(X,45,3); n2=ruido(X,150,4); k*=1+.22*n1[:,None]; k*=1-(sm(.5,.8,n2)*.3)[:,None]*np.array([.3,.6,.6]); k*=1-(sm(.35,.75,ruido(X,9,9))*.4)[:,None]*np.array([.1,.45,.25]); setco(o,X+N*d[:,None]); pinta(o,k,.52+.08*n1); return o
pele_corpo(t); lin=[]
for nm,p_,c_ in (('bracoE',.017,.026),('anteD',.016,.022),('maoE',.013,.017),('peito',.018,.024),('ventre',.018,.022),('costas',.022,.026)): lin+=pontos(t,lambda X,nm=nm:dentro(nm,X),p_,c_,.0016,None,.0028,sem=len(lin))
lin+=pontos(t,lambda X:np.where(X[:,1]<0,corte_y(X),9.)-.0,.020,.030,.0019,lambda X:X[:,2]>1.0*e,.0032,.12)
# ---- cabeça: dois rostos numa testa só ----
f_t=lambda q:q[:,1]-.058+.10*q[:,0]+ruido(np.c_[q[:,0],q[:,0]*0,q[:,2]],60,3,2)*.004
f_f=lambda q:(q[:,0]-.012)*.88+(q[:,1]+.01)*.36+ruido(q,50,5,2)*.004   # diagonal pela face
f_m=lambda q:-(q[:,1]-(c.by-.026)+.35*np.abs(q[:,0]))+ruido(q,60,6,2)*.004  # queixo de outro
c.by=-.083*e
def sut(q): return [np.where(q[:,2]>-.06,f_t(q),9.) ,np.where((q[:,1]<.054)&(q[:,2]>-.05)&~((np.abs(q[:,0]-.032)<.023)&(np.abs(q[:,1])<.014)),f_f(q),9.),np.where(q[:,2]>-.02,f_m(q),9.)]
def desl(q,X):
    d=np.zeros(len(q))
    for v in sut(q): d+=-.0022*np.exp(-(v/.0022)**2)+.0012*np.exp(-((np.abs(v)-.0048)/.0026)**2)
    return d
cab=lambda q:(q[:,1]>.080-.9*np.maximum(0,np.abs(q[:,0])-.03))&(q[:,1]>.0)|(q[:,2]<-.115)&(q[:,1]>-.085)
cabm=lambda q:np.maximum(sm(-.006,.012,q[:,1]-.080+.9*np.maximum(0,np.abs(q[:,0])-.03)+.006*ruido(q,150,9))*(q[:,1]>.0),sm(-.105,-.122,q[:,2]+.006*ruido(q,150,9))*sm(-.100,-.080,q[:,1]))   # a raiz do cabelo entra aos poucos, sem linha de capacete
sb_=Sobrancelha(c,alt=.0140,arco=.0040,alt_l=.0052,x0=.011,x1=.053,cor=(.035,.028,.024),forca=.6,esq=(.0015,-.0010),fina=.7)
def ext(q,X,k,r):
    b=k/np.array([.38,.32,.22]); w=sm(-.001,.001,f_f(q))[:,None]*(q[:,2]>-.07)[:,None]; m=sm(-.001,.001,f_m(q))[:,None]; te=sm(-.001,.001,f_t(q))[:,None]; base=AM*.95*(1-w)+CZ*.92*w; base=base*(1-m)+np.array([.27,.285,.215])*m; base=base*(1-te)+CZ*1.02*te; k=b*base
    for v in sut(q): g=np.exp(-(v/.0024)**2)[:,None]; k*=1-g*np.array([.45,.62,.62]); k*=1-.3*np.exp(-(v/.010)**2)[:,None]*np.array([.1,.8,.7])
    m_=cabm(q)[:,None]*.99; k=k*(1-m_)+np.array([.0050,.0045,.0048])*m_; return sb_.tinge(q,k),r
r=rosto(c,(.38,.32,.22),idade=.45,labio=(.055,.035,.035),olheira=1.5,barba=.0,rubor=.1,veias=.7,pintas=.7,desloc=desl,extra=ext,pescoco=zp-.02)
espatula(c,r,0.45)
q_=lambda X:c.q(X); lin+=pontos(r,lambda X:sut(q_(X))[1],.0115,.0125,.0010,None,.0014,.2,3)+pontos(r,lambda X:sut(q_(X))[2],.0120,.0125,.0010,None,.0014,.2,4)
gr=[]  # grampos de ferro na testa
gr=pontos(r,lambda X:sut(q_(X))[0],.021,.0195,.0017,None,.0014,.05,5); lin+=pontos(r,lambda X:X[:,2]-(zp-.002),.017,.024,.0017,None,.0022,.15,6)
of=olhos(c,iris=(.60,.42,.08),branco=(.50,.43,.25),sangue=1.,pupila=.9)
casco=couro_cabeludo(c,r,lambda q:cabm(q)>.98,(.0036,.0032,.0034),.0015); raizes=couro_cabeludo(c,r,lambda q:cabm(q)>.30,(.02,.018,.019),.0004); h1,h2,h3=rampa((.0095,.009,.0095),(.024,.021,.023),.30),rampa((.013,.012,.012),(.037,.032,.032),.34),rampa((.035,.033,.032),(.095,.090,.085),.4)
sb_.fios(r,h1,150,.0105,.00100); cilios_fio(c,r,h1,.0055,20)
# ---- calça rasgada e corda ----
tinta('pele',0,cav=.75); tinta('olho',10,cav=0); tinta('casco',1,cav=.3); tinta('linha',4,(.022,.015,.012),.6); tinta('ferro',6,(.13,.12,.12),.45,1,ruido=(60,.4,.3),mancha=((.10,.045,.022),30,.5,.15,.75,.85),desg=((.42,.40,.38),.53,.7)); tinta('cobre',5,(.46,.20,.085),.36,1,ruido=(60,.35,.3),mancha=((.10,.20,.15),24,.54,.12,.7,.8),cav=.85)
tinta('calca',1,(.052,.044,.040),.95,ruido=(16,.45),mancha=((.100,.082,.062),6,.52,.2,.6),desg=((.15,.125,.10),.54,.6),barra=(.30,.75,(.10,.075,.048),.85),cav=.85); tinta('corda',2,(.30,.215,.115),.92,ruido=(70,.4),cav=.95); tinta('faixa',2,(.42,.36,.25),.92,ruido=(30,.3),mancha=((.16,.075,.040),12,.54,.18,.8),cav=.9)
tr=colide(sub(c.peca('corpo',lambda q:True,0,'t'),1)); cal=c.peca('calca',lambda q:.30*e<q[2]<1.045*e and not c.braco(q),2,'t'); infla(cal,.014,5); z=co(cal)[:,2]/e; pano(cal,26,np.clip((z-.97)/.05,0,1),grow=.03,dobra=.6,coli=.006,massa=.4)
esgarca(cal,lambda X:(.40*e+.07*ruido(X,30,2,3)+.045*np.abs(S(np.arctan2(X[:,1],np.abs(X[:,0])-.13)*5))+.07*(X[:,0]>0))-X[:,2]); 
for p_,rr_ in (((-.13*e,-.10,.50*e),.034),((.17*e,-.05,.62*e),.026)): esgarca(cal,lambda X:rr_-np.linalg.norm((X-np.array(p_))*np.array([1,.5,.7]),axis=1)+.014*ruido(X,70,4))
solid(cal,.0035,0); pe_=c.peca('pes',lambda q:q[2]<.66*e and not c.braco(q),2); pele_corpo(pe_); X=co(pe_); k=np.empty(len(X)*4,np.float32); pe_.data.attributes['cor'].data.foreach_get('color',k); k=k.reshape(-1,4)[:,:3]; k=np.where((X[:,0]>0)[:,None],k,k*VE/CZ*1.1); k*=1-(sm(.22,.0,X[:,2]+.08*ruido(X,14,3))*.65)[:,None]*np.array([.55,.65,.78]); pinta(pe_,k,.62)
lin+=pontos(pe_,lambda X:np.where(X[:,0]>0,X[:,2]-.24*e+nz(X,5,.012),9.),.017,.024,.0016,None,.003,sem=9)
ce,rr=contorno(cal,1.0*e); cor_=[]
def torcida(pts,r,n=3,passo=.045):
    pts=np.array(pts); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]; m=int(s[-1]/.006); d=np.linspace(0,s[-1],m); P_=np.c_[[np.interp(d,s,pts[:,i]) for i in range(3)]].T; tg=np.gradient(P_,axis=0); tg/=np.linalg.norm(tg,axis=1)[:,None]; a=np.cross(tg,[0,.1,1.]); a/=np.linalg.norm(a,axis=1)[:,None]; b=np.cross(tg,a); return [tubo('fio',P_+(a*C(d/passo*2*pi+k*2*pi/n)[:,None]+b*S(d/passo*2*pi+k*2*pi/n)[:,None])*r*.56,[r*.60]*m,8) for k in range(n)]
for dz,vol in ((0,0),(.021,.3)): cor_+=torcida([(ce[0]+S(a)*(rr(a)+.013),ce[1]-C(a)*(rr(a)+.013),.985*e+dz+.010*S(a*2+vol)) for a in np.linspace(.12,.12+2*pi,90)],.0095)
for x1,l_ in ((.035,.30),(.075,.22)): yb=ce[1]-rr(0)-.022; cor_+=torcida([(.020,yb+.004,.995*e),(.030,yb-.012,.975*e),(x1,yb-.014,.94*e),(x1+.010,yb-.010,.985*e-l_)],.0088); xx=x1+.010; [FIOS.fita([(xx+.004*S(i),yb-.010+.004*C(i),.985*e-l_+.006),(xx+.012*S(i*2),yb-.012,.985*e-l_-.035)],[.012,.016],(S(i),-1,0),7,rampa((.17,.12,.065),(.32,.24,.14),.9) if i==0 and x1<.05 else len(RAMPAS)-1,'hips') for i in range(4)]
# margarida seca presa à corda: o presente que ele nunca entregou
fx,fz=-.085,1.03*e; fy=ce[1]-rr(-.5)-.022; cor2=tubo('haste',[(fx+.012,fy,fz-.075),(fx+.004,fy-.004,fz-.02),(fx,fy-.012,fz+.020)],.0016,6); mi=bola((fx,fy-.016,fz+.022),.0075,(1,1,.5),14,(-.1,-1,.35)); pt=rampa((.60,.55,.42),(.70,.66,.56),.8); [FIOS.fita([np.array([fx,fy-.016,fz+.022])+np.array([C(a),-.12,S(a)])*.004,np.array([fx,fy-.018,fz+.022])+np.array([C(a),-.10-.25*S(i*3),S(a)])*.016,np.array([fx,fy-.018,fz+.022])+np.array([C(a),.25*C(i*5),S(a)])*.026],[.0045,.0075,.004],(0,-1,.2),14,pt,'hips',dv=(.15,.85),du=(.25,.75),ao=(.9,1)) for i,a in enumerate(np.linspace(0,2*pi,14)[:-1])]
tinta('haste',9,(.10,.12,.045),.8); tinta('miolo',1,(.50,.30,.05),.9,ruido=(300,.5))
# ---- colcha de retalhos no ombro esquerdo ----
def colcha(x):
    import random; random.seed(12); cs=[(.20,.030,.026),(.045,.070,.13),(.34,.27,.17),(.10,.13,.075),(.30,.16,.055),(.24,.10,.10),(.12,.10,.13),(.42,.36,.26)]; n=6
    for i in range(n):
        for j in range(n):
            a=cs[random.randrange(8)]; b=cs[random.randrange(8)]; x.save(); x.translate(i/n,j/n); x.scale(1/n,1/n); x.rectangle(0,0,1,1); x.clip(); x.set_source_rgba(*a,1); x.paint(); t_=random.randrange(5); x.set_source_rgba(*b,1); x.set_line_width(.07)
            if t_==0: [ (x.move_to(k/6,0),x.line_to(k/6,1),x.stroke()) for k in range(7)]
            elif t_==1: [ (x.arc((p_+.5)/4,(q__+.5)/4,.055,0,7),x.fill()) for p_ in range(4) for q__ in range(4)]
            elif t_==2: x.move_to(0,0); x.line_to(1,0); x.line_to(0,1); x.close_path(); x.fill()
            elif t_==3: [ (x.move_to(0,k/6),x.line_to(1,k/6),x.stroke(),x.move_to(k/6,0),x.line_to(k/6,1),x.stroke()) for k in range(0,7,2)]
            else:
                for k in range(8): x.save(); x.translate(.5,.5); x.rotate(k*.785); x.scale(.10,.30); x.arc(0,-1,1,0,7); x.restore(); x.fill()
            x.restore(); x.set_source_rgba(.48,.42,.32,1); x.set_line_width(.0035); x.set_dash([.012,.010]); x.rectangle(i/n+.008,j/n+.008,1/n-.016,1/n-.016); x.stroke(); x.set_dash([]); x.set_source_rgba(.02,.015,.012,.9); x.set_line_width(.003); x.rectangle(i/n,j/n,1/n,1/n); x.stroke()
nu,nv=140,90; colide(t,.004); colide(cal,.004); PN=lambda nu,nv:[1. if k<nu+1 else 0 for k in range((nu+1)*(nv+1))]
b=bvh(t); L_=.66*e; y0=c.J('neck01')[1]+.02
def fq(u,v): # corre do peito, por cima do ombro esquerdo, até as costas direitas
    a=-.55+u*(pi+1.35); r0=.108*e; r=r0+L_*v*.52; x=.030+S(a)*r*(1.08 if S(a)>0 else .80); y=y0-C(a)*r*.86; h=b.ray_cast(Vector((x,y,2.6)),Vector((0,0,-1)))[0] if v<.34 else None; z=max((h.z+.016) if h else -9,zp-.015-.86*L_*v); return (x,y,z+.007*S(a*11)*v)
qu=grade('colcha',fq,nu,nv,(1.28,1.)); pano(qu,64,PN(nu,nv),dobra=3.,massa=.5,coli=.007,q=7); rasga(qu,nu,nv,.05,7); infla(qu,lambda X:.0011*ruido(X,120,3)); solid(qu,.006,0,1)
tinta('colcha',2,(.3,.25,.2),.93,img=(papel('colcha',colcha,2048,2048),1.05,1.05),ruido=(10,.35),mancha=((.09,.065,.042),4,.53,.2,.6),barra=(.55,1.0,(.095,.070,.046),.55),cav=.9); tinta('avesso',2,(.24,.19,.12),.95,ruido=(14,.4),mancha=((.10,.07,.045),6,.52,.2,.6))
# corda que segura a colcha, atravessada no peito
bq=bvh(t,qu); cr2=[]
for t_ in np.linspace(0,1,50): x=(.165-.33*t_)*e; z=(1.47-.42*t_)*e; y=ray(bq,x,z,-.1)-.010; cr2.append([x,y,z])
cr2=np.array(cr2); cr2[:,1]=np.minimum(cr2[:,1],np.convolve(np.pad(cr2[:,1],5,'edge'),np.ones(11)/11,'valid')); cor_+=torcida(cr2,.0080)
# ---- eletrodos de cobre e ataduras ----
cb=[]
for s in (1,-1):
    p=c.J('neck02')+np.array([s*.066*e,.010,-.012]); d=un(np.array([s,.12,.12])); cb+=[tubo('el',[p-d*.012,p+d*.004,p+d*.006,p+d*.016,p+d*.018,p+d*.034,p+d*.036],[.010,.010,.0155,.0155,.0085,.0085,.003],12),anel(p+d*.026,.0105,.0020,18,d)]
for i in range(5):
    z=(1.44-.085*i)*e; y=ray(b,.0,z,.1,1.); p=np.array([0,y,z]); cb+=[tubo('es',[p-[0,.01,0],p+[0,.006,0],p+[0,.008,0],p+[0,.018,0],p+[0,.020,0]],[.017,.017,.013,.013,.004],14)]
    for a in range(4): cb.append(bola(p+np.array([C(a*1.57+.78)*.0125,.0065,S(a*1.57+.78)*.0125]),.0028,seg=8))
Lb=np.linalg.norm(Ja['R'][2]-Ja['R'][1]); fx_=[solid(faixa_braco(c,'R',.42,.92,5.3,.034,lambda k:.0600*e-.026*(k-.4)*e,sem=2),.0014,0)]
for s,z0,z1,n_ in ((1,.055,.20,3.4),(-1,.05,.12,2.0)):
    X=co(pe_); 
    def ft(u,v,s=s,z0=z0,z1=z1,n_=n_):
        t_=u*2*pi*n_; z=(z0+(z1-z0)*u)*e+.030*(v-.5)+.004*S(t_*1.7); b_=PR[s](z,t_); return (b_[0]+S(t_)*.004,b_[1]-C(t_)*.004,z)
    PR=globals().setdefault('PR',{}); 
    def prof(z,a,s=s):
        k=(s*X[:,0]>0)&(np.abs(X[:,2]-z)<.012); q=X[k]; m=q.mean(0); m=np.array([(q[:,0].min()+q[:,0].max())/2,(q[:,1].min()+q[:,1].max())/2]); an=np.arctan2(q[:,0]-m[0],-(q[:,1]-m[1])); w=np.exp(-((np.angle(np.exp(1j*(an-a))))/.2)**2); R_=(w*np.hypot(q[:,0]-m[0],q[:,1]-m[1])).sum()/w.sum(); return m[0]+S(a)*R_,m[1]-C(a)*R_
    PR[s]=prof; fx_.append(solid(grade('pe',ft,int(30*n_),5,(.3*n_,.03)),.0014,0))
gar=[]
for s in 'LR': gar+=[cone(p-d*.013,p+d*.006,.0072 if f==1 else .0062,10,.0022,3) for p,d,f in dedos(c,s)]
# ---- cabelo escorrido, metade no rosto ----
ob=(bvh(r,casco),bvh(t,qu)); CM=dict(zc=.050,tras=.70,lado=.50,raio=.010,ao0=.7)
beira=lambda X:(lambda q:np.exp(-((q[:,1]-.086+.9*np.maximum(0,np.abs(q[:,0])-.03))/.016)**2)*(q[:,2]>-.10))(c.q(X))
H=Massa(); talhado(H,cabelo_mechas,c,raizes,98,1,lambda q:.40 if q[1]>-.0 else .24,[h1,h1,h1,h2,h3],ob,.0125,4,risca=-.018,vol=.020,onda=(.009,.20),frente=.30,junta=.9,avulsos=0,seg=10,folga=.004,fat=1.9,perfil=MECHA,filtro=lambda X:1+1.2*(X[:,1]>c.co[1]+.12*e)+1.5*beira(X),**CM)
talhado(H,cabelo_mechas,c,raizes,44,1,lambda q:.17,[h1,h1,h2],ob,.0120,14,risca=-.018,vol=.013,onda=(.006,.16),frente=.45,fat=1.8,perfil=MECHA,junta=.85,avulsos=0,seg=7,folga=.003,filtro=lambda X:beira(X)+1e-6,**CM)
talhado(H,cabelo_mechas,c,raizes,62,1,.21,[h1,h1,h1,h2],ob,.0170,23,risca=-.018,vol=.012,onda=(.006,.18),frente=.2,fat=1.8,perfil=MECHA,junta=.6,avulsos=0,seg=7,folga=.003,filtro=lambda X:(lambda q:1.*(q[:,1]>.070))(c.q(X))+1e-6,**CM)   # coroa: cobre o alto da cabeça
hd=bvh(r); rq=np.random.default_rng(2); Pq,Nq=espalha(raizes,150,3,lambda X:(lambda q:np.exp(-((q[:,1]-.080+.9*np.maximum(0,np.abs(q[:,0])-.03))/.007)**2)*(q[:,2]>-.09)+.7*np.exp(-((q[:,1]+.080)/.010)**2)*(q[:,2]<-.1))(c.q(X)))
for p,nn in zip(Pq,Nq): fio(p-nn*.0005,nn*.55+np.array([np.sign(p[0]+.018)*.5+rq.normal()*.3,.25,.1 if p[2]>c.co[2] else -.9]),nn,rq.uniform(.018,.055),.0009,h1,(np.sign(p[0]+.018)*.4+rq.normal()*.5,.3,-1.5),seg=3)   # penugem da testa e da nuca
O.remove(raizes)
parte(r,8200,2.5,'corpo',(.0015,.004),['pele'],leve=.60); parte(of,1100,2.,'head',(.0008,.002),['olho'],leve=.7); tinta('talha',13,cav=.5); hal,hba=H.fecha('mechas',0.0025,it=1); parte(hal,6400,1.3,'cabelo',(.006,.013),['talha'],baixo=hba,leve=.5); parte(casco,800,.5,'head',(.002,.005),['casco']); parte(t,9500,1.25,'corpo',(.002,.005),['pele'],leve=.34); parte(pe_,3200,.9,'pernas',(.002,.005),['pele'],leve=.38); parte(cal,4200,.95,'calca',(.0016,.0032),['calca']); parte(qu,5200,1.05,lambda X:dict(chest=np.ones(len(X))*.72,uaL=.28*sm(.10,.24,X[:,0])*1.,cA=.35*sm(1.35*e,1.0*e,X[:,2])*sm(-.02,.08,X[:,1]),hips=.45*sm(1.2*e,.85*e,X[:,2])),(.0026,.005),['colcha','avesso'])
parte(junte('linha',lin),3900,.9,'corpo',(.0006,.0012),['linha']); parte(junte('grampos',gr),700,1.,'head',(.0006,.0012),['ferro']); parte(junte('cordas',cor_),4600,1.,'tronco',(.001,.002),['corda']); parte(junte('cobre',cb),1500,1.1,lambda X:dict(head=(X[:,2]>zp-.02)*1.,chest=(X[:,2]<=zp-.02)*1.),(.0008,.0016),['cobre']); parte(junte('faixas',fx_),2400,1.,'corpo',(.0007,.0014),['faixa']); parte(junte('unhas',gar),320,1.,'corpo',(.0008,.0016),['haste']); parte(cor2,60,1.,'hips',(.001,.002),['haste']); parte(mi,80,1.,'hips',(.001,.002),['miolo'])
O.remove(tr); assa(c)

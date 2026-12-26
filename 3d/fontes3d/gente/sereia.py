from roupas import *
D_='macrodetails/'; c=Corpo('sereia',[(D_+'caucasian-female-young',.60),(D_+'asian-female-young',.40),(D_+'universal-female-young-averagemuscle-averageweight',.6),(D_+'universal-female-young-averagemuscle-minweight',.4),
 ('eyes/l-eye-scale-incr',.9),('eyes/r-eye-scale-incr',.9),('eyes/l-eye-trans-out',.35),('eyes/r-eye-trans-out',.35),('head/head-invertedtriangular',.55),('cheek/l-cheek-bones-incr',.6),('cheek/r-cheek-bones-incr',.6),('nose/nose-scale-horiz-decr',.55),('nose/nose-scale-vert-decr',.25),('nose/nose-compression-compress',.35),('nose/nose-point-up',.3),('mouth/mouth-lowerlip-volume-incr',.55),('mouth/mouth-upperlip-volume-incr',.45),('mouth/mouth-scale-horiz-incr',.15),('chin/chin-triangle',.35),('neck/neck-scale-vert-incr',.5),('neck/neck-scale-horiz-decr',.25),('expression/units/caucasian/mouth-part-later',.0)],1.74)
e=c.e; zp=c.zp; rg=np.random.default_rng(8); PELE=np.array([.300,.400,.360]); E1=np.array([.020,.115,.120]); E2=np.array([.16,.36,.27]); E3=np.array([.40,.44,.30])
def esc_f(q): ax=np.abs(q[:,0])/e; y=q[:,1]/e; return sm(.052,.070,ax+.10*np.abs(y+.02)+.012*ruido(q,70,3))+sm(.052,.068,y+.008*ruido(q,80,5))+sm(-.105,-.120,y+.012*ruido(q,50,4))*sm(.02,.045,ax)
def ext(q,X,k,r):
    ax=np.abs(q[:,0])/e; y=q[:,1]/e; f=q[:,2]>-.05; w=np.clip(esc_f(q),0,1)[:,None]*.85; n=ruido(X,30,8)[:,None]; k=k*(1-w)+(E1*1.3*(1-sm(-.3,.6,n))+E2*sm(-.3,.6,n))*w
    s=sm(.55,.72,ruido(X,260,15,2))*np.exp(-(((ax-.040)/.022)**2+((y+.022)/.014)**2))*f; k=k*(1-s[:,None])+np.array([.035,.16,.155])*s[:,None]  # sardas de escama
    o=(np.exp(-(((ax-.036)/.023)**2+((y-.001)/.014)**2))*f*.65)[:,None]; k=k*(1-o)+np.array([.020,.085,.105])*o
    for i in range(3): # guelras
        d=np.abs((y+.158-.014*i)+.35*(ax-.040)); g=(np.exp(-(d/.0016)**2)*sm(.018,.026,ax)*sm(.058,.048,ax))[:,None]; k=k*(1-g)+np.array([.20,.045,.055])*g
    return k,r-.12
def desl(q,X):
    ax=np.abs(q[:,0])/e; y=q[:,1]/e; d=0
    for i in range(3): t=(y+.158-.014*i)+.35*(ax-.040); m=sm(.018,.026,ax)*sm(.058,.048,ax); d=d+m*(-.0026*np.exp(-(t/.0018)**2)+.0024*np.exp(-((t-.0045)/.0030)**2))
    return d
r=rosto(c,PELE,idade=.0,labio=(.115,.115,.150),olheira=.45,rubor=.15,veias=.35,pintas=.0,extra=ext,desloc=desl,pescoco=zp-.045,rug=.30)
of=olhos(c,iris=(.020,.33,.36),branco=(.050,.090,.100),sangue=0,pupila=1.35); hb=rampa((.012,.045,.045)); cilios(c,r,hb,.0095,14); sobrancelha(c,r,hb,n=26,alt=.0170,arco=.0072,esp=.55,comp=.010)
tinta('pele',0,cav=.6); tinta('escama',11,cav=.6); tinta('olho',10,cav=0); tinta('unha',9,(.05,.12,.12),.2); tinta('casco',1,cav=.3); faixas(r,lambda X,uv:(esc_f(c.q(X))>.55).astype(int))
bd=c.peca('pele2',lambda q:(q[2]>.90*e or c.braco(q)) and q[2]<zp+.02,2); Ja={s:eixo_braco(c,s) for s in 'LR'}
def esc_c(X,ny):
    o=.42*ruido(X,15,6,3)+.95*sm(1.17*e,1.02*e,X[:,2])+.45*sm(.02,.12,X[:,1])
    for s in 'LR': a,b,w=Ja[s]; q=1 if s=='L' else -1; m=q*X[:,0]>.16*e; t=np.clip(((X-a)@(w-a))/((w-a)@(w-a)),0,1.4); o=np.where(m,o-.95*sm(1.17*e,1.02*e,X[:,2])+.85*sm(.45,.80,t)*sm(1.25,1.0,t)+.45*sm(.22,.0,t),o)
    return o
def corescama(X): n=ruido(X,20,8)[:,None]; m=ruido(X,60,9)[:,None]; k=E1*(1-sm(-.4,.5,n))+E2*sm(-.4,.5,n); return k*(1-.35*sm(.2,.8,m))+E3*.35*sm(.2,.8,m)
X=co(bd);N=nor(bd); w=sm(.30,.50,esc_c(X,N[:,1]))[:,None]; k=cor_pele(bd,PELE,forca=.5); v=np.abs(ruido(X*np.array([1,1,.55]),48,33,3)); g=(np.exp(-(v/.04)**2)*.35)[:,None]; k=k*(1-g)+np.array([.10,.22,.24])*g; k=k*(1-w)+corescama(X)*w; pinta(bd,k,.32-.06*w[:,0]); faixas(bd,lambda X,uv:(esc_c(X,np.array([p.normal[1] for p in bd.data.polygons]))>.40).astype(int))
gar=[cone(p-d*.010,p+d*.013+[0,0,-.003],.0042,9,.0006,4) for s in 'LR' for p,d,f in dedos(c,s)]
# ---- cauda: desce em S, dobra no chão e abre a nadadeira atrás ----
ce,rr=contorno(bd,1.0*e,.02); K=np.array([[0,ce[1],1.02],[0,ce[1]+.004,.88],[0,ce[1]-.030,.70],[0,ce[1]-.035,.50],[0,ce[1]+.000,.30],[0,ce[1]+.090,.150],[.03,ce[1]+.26,.082],[.10,ce[1]+.45,.066],[.19,ce[1]+.62,.060],[.27,ce[1]+.74,.075]])*np.array([1,1,e]); 
cam=suave(K,14); s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(cam,axis=0),axis=1))]; s_/=s_[-1]; cz=lambda t:np.array([np.interp(t,s_,cam[:,i]) for i in range(3)])
Rx=lambda t:np.interp(t,[0,.08,.16,.30,.46,.60,.74,.88,1.],[.150,.172,.180,.150,.112,.088,.064,.040,.026])*e; Ry=lambda t:np.interp(t,[0,.08,.16,.30,.46,.60,.74,.88,1.],[.118,.138,.140,.124,.100,.078,.054,.032,.014])*e
def base_(t): p=cz(t); g=cz(min(1,t+.01))-cz(max(0,t-.01)); g/=np.linalg.norm(g); lx=np.array([1.,0,0])-g*g[0]; lx/=np.linalg.norm(lx); fr=-np.cross(lx,g); return p,g,lx,fr
def fcauda(u,v): p,g,lx,fr=base_(v); a=u*2*pi; ondul=1+.012*S(v*60)*(v>.5); return tuple(p+lx*S(a)*Rx(v)*ondul+fr*C(a)*Ry(v)*ondul*(1.0 if C(a)>0 else .95))
ca=grade('cauda',fcauda,120,260,(1.0,1.7)); X=co(ca); k=corescama(X); vv=np.repeat(np.linspace(0,1,261),121); uu=np.tile(np.linspace(0,1,121),261); ven=np.clip(C(uu*2*pi),0,1)**2; k=k*(1-.45*ven[:,None])+E3*1.05*.45*ven[:,None]; bn=sm(.45,.9,S(vv*46+1.6*ruido(X,9,3)))*(1-ven); k=k*(1-.55*bn[:,None])+np.array([.008,.045,.055])*.55*bn[:,None]; pinta(ca,k,.26)
# nadadeiras com raios
nad=[]
def nadadeira(raiz,dirs,L,nome,n=40,m=26,rec=.10,sem=0):
    """raiz(u), dirs(u): leque de raios; franja recortada"""
    def f(u,v): p=np.array(raiz(u)); d,nn=dirs(u); l=(L(u) if callable(L) else L)*(1-rec*(.5+.5*C(u*n*1.0*pi/2.5))); return tuple(p+d*l*v+nn*(.010*S(u*n*pi/2.5)*v+.05*l*S(v*2.2+u*5)*v))
    o=grade(nome,f,n*4,m,(.3,.3)); X=co(o); u=np.tile(np.linspace(0,1,n*4+1),m+1); v=np.repeat(np.linspace(0,1,m+1),n*4+1); raio_=np.abs(S(u*n*pi/2.5+pi/2))**4; infla(o,lambda P:.0022*raio_*(1-v)); k=(E1*1.1)[None]*(1-v[:,None])+np.array([.26,.50,.42])*v[:,None]; k=k*(1-.55*raio_[:,None])+np.array([.012,.07,.075])*.55*raio_[:,None]; pinta(o,k,.24); solid(o,.0016,0); nad.append(o)
p,g,lx,fr=base_(1.); up=np.array([0,0,1.])
for s in (1,-1): nadadeira(lambda u,s=s:p-g*.02+lx*s*.012*u,lambda u,s=s:((lambda a:(g*C(a)+lx*s*S(a)+up*(.10+.22*u))/np.linalg.norm(g*C(a)+lx*s*S(a)+up*(.10+.22*u)))(.12+1.15*u),up),lambda u:.36*(.62+.55*S(pi*min(1,.25+u*.75))),'caudal',44,30,.12)
for s in (1,-1): nadadeira(lambda u,s=s:(lambda t:(lambda b:b[0]+b[2]*s*Rx(t)*.93-b[3]*.02)(base_(t)))(.075+.10*u),lambda u,s=s:(lambda d:(d/np.linalg.norm(d),np.array([0,1.,0])))(np.array([s*.85,.40,-.75+.2*u])),lambda u:.20*(1-.45*u),'pelvica',22,18,.10)
nadadeira(lambda u:(lambda t:(lambda b:b[0]-b[3]*Ry(t)*.92)(base_(t)))(.10+.42*u),lambda u:(lambda b:((-b[3]*.9+b[1]*.55)/np.linalg.norm(-b[3]*.9+b[1]*.55),np.array([1.,0,0])))(base_(.10+.42*u)),lambda u:.085*S(pi*(.12+.8*u))**.6,'dorsal',46,10,.22)
for s,q in (('L',1),('R',-1)): # barbatanas nos antebraços
    a,b,w=Ja[s]; d=(w-b)/np.linalg.norm(w-b); lado=np.array([q*.62,.75,0]); lado-=d*(d@lado); lado/=np.linalg.norm(lado); nadadeira(lambda u:b+d*np.linalg.norm(w-b)*(.10+.70*u)+lado*.030*(1-.35*u),lambda u:((lado*.9-d*.85)/np.linalg.norm(lado*.9-d*.85),np.cross(d,lado)),lambda u:.085*S(pi*(.15+.75*u))**.7,'ant',18,10,.16)
hd=bvh(r)
for s in (1,-1): # orelhas em leque
    p0=c.co+np.array([s*.074*e,.085*e,-.008*e]); h=hd.ray_cast(Vector(p0+[s*.2,0,0]),Vector((-s,0,0)))[0]; p0=np.array(h)-[s*.004,0,0]; nadadeira(lambda u,s=s:p0+np.array([0,.004,-.020+.040*u]),lambda u,s=s:(lambda d:(d/np.linalg.norm(d),np.array([0,1.,0])))(np.array([s*.80,.62,-.55+1.75*u])),lambda u:.085*(.55+.6*S(pi*min(1,.15+u*.72))),'orelha',14,12,.20)
# ---- o que ela guardou dos navios: rede, conchas, alianças, bússola ----
sb=copia(bd,'sb'); apaga(sb,np.abs(co(sb)[:,0])>.155*e); bq=bvh(sb,ca); O.remove(sb); rede=[]; 
tinta('rede',2,(.115,.085,.050),.8,ruido=(50,.4)); tinta('concha',9,(.50,.36,.29),.32,ruido=(50,.2),mancha=((.62,.50,.42),40,.5,.2,.5),cav=.9); tinta('craca',9,(.36,.35,.30),.85,ruido=(120,.3),cav=.95); tinta('coral',9,(.42,.075,.050),.55,ruido=(160,.35),desg=((.70,.28,.20),.53,.7),cav=.9); tinta('perola',10,(.62,.60,.56),.12,cav=.2); tinta('ouro',5,(.60,.42,.17),.27,1,ruido=(60,.3,.3),mancha=((.06,.16,.13),22,.54,.14,.7,.85),cav=.8); tinta('vela',2,(.33,.30,.225),.9,ruido=(12,.25),mancha=((.13,.16,.11),5,.5,.2,.7),barra=(.70,1.05,(.09,.125,.085),.8),cav=.9)
def nop(t,z): h=bq.ray_cast(Vector((S(t)*.5,ce[1]-C(t)*.5,z)),Vector((-S(t),C(t),0)))[0]; return np.array(h) if h else np.array([S(t)*.14,ce[1]-C(t)*.12,z])
def pr(a,b): z=(1.06-.42*b+.10*C(a-.6))*e; p=nop(a,z); return p+np.array([S(a),-C(a),0])*.006
n=16
for i in range(n):
    for m_ in (1,-1): rede.append(tubo('fio',[pr((i+m_*b*4.2)/n*2*pi,b*(1+.10*S(i*2.1))) for b in np.linspace(0,.93,20)],.0022,5))
rede.append(tubo('borda',[pr(a,0) for a in np.linspace(0,2*pi,70)[:-1]],.0058,8,True))
tr=colide(sub(c.peca('corpo',lambda q:True,0,'t'),1)); vl=tronco(c,'vela',1.12,1.40,.007,3,4,False); X=co(vl); lim=lambda X:(1.315*e+.020*C(X[:,0]*40)-.10*np.maximum(0,X[:,0])/.15*.5); apaga(vl,(X[:,2]>1.325*e+.05*sm(.02,.16,X[:,0]/e)-.03*sm(.02,.16,-X[:,0]/e))|(X[:,2]<(1.165+.03*S(X[:,0]*38)+.02*ruido(X,40,3))*e)); borda(vl,4); X=co(vl); infla(vl,lambda P:.004*S(P[:,2]*150+P[:,0]*55+2*ruido(P,16,4))*.8+.002); solid(vl,.003,0) # faixa de pano de vela
cn=[];per=[];ou=[];crq=[];cor=[]
def leque(p,n_,R,cima=(0,0,1)):
    n_=np.array(n_,float); n_/=np.linalg.norm(n_); up_=np.array(cima,float); up_-=n_*(n_@up_); up_/=np.linalg.norm(up_); l=np.cross(up_,n_)
    o=grade('concha',lambda u,v:(lambda a,q:tuple(p-up_*R*.45+(l*S(a)*q+up_*C(a)*q)*(1+.03*C(a*13))+n_*(R*.42*S(min(1,v)*pi*.62)*C(a*.8)+R*.050*C(a*13)*v)))((u-.5)*2.5,R*(.06+.94*v)),52,14); fora(o,n_); solid(o,R*.05,0); return o
bv2=bvh(bd,vl)
for s in (1,-1): h=bv2.ray_cast(Vector((s*.078*e,-1,1.265*e)),Vector((0,1,0)))[0]; cn.append(leque(np.array(h)+[0,-.004,.0],(s*.25,-1,.15),.066*e))
for i,(a,b,R) in enumerate(((.3,.0,.026),(-.5,.03,.022),(1.1,.02,.030),(-1.4,.0,.020),(2.0,.03,.024),(-2.4,.02,.028))): p=pr(a,b); cn.append(leque(p+np.array([S(a),-C(a),0])*.004,(S(a),-C(a),.1),R))
for i in range(15): a=i*2.399; b=.25+.70*rg.random(); p=pr(a,b); (ou if i%3 else per).append(anel(p+np.array([S(a),-C(a),-.3])*.008,.0085,.0016,18,(S(a+.8),-C(a+.8),.3)) if i%3 else bola(p+np.array([S(a),-C(a),0])*.004,.0075,seg=12))
bz=bvh(bd,vl); q=[(x_,ray(bz,x_,z_,-.08)-.006,z_) for x_,z_ in ((lambda t:(.062*t,zp-.030-.155*(1-t*t)**.6))(t) for t in np.linspace(-1,1,36))]; ou+=corrente(q,.0085,.0011); p=np.array(q[18])+[0,-.004,-.024]; ou+=[tubo('bus',[p+[0,.004,0],p+[0,-.001,0],p+[0,-.0045,0],p+[0,-.0055,0]],[.019,.0225,.0215,.017],28),anel(p+[0,-.006,0],.0195,.0022,30),anel(p+[0,-.002,.026],.0055,.0014,14)]; vid=bola(p+[0,-.0052,0],.0165,(1,1,.22),20,(0,-1,0)); ou.append(cone(p+[-.004,-.0095,.012],p+[.003,-.0095,-.011],.0018,6))
for i in range(4): t=-.55+.36*i; k_=np.array(q[int((t+1)/2*35)]); per.append(bola(k_+[0,-.003,-.010],.0055,seg=12))
def cracas(P_,N_,R0): 
    for p,nn in zip(P_,N_): R=R0*rg.uniform(.6,1.3); crq.append(tubo('cr',[p-nn*R*.2,p+nn*R*.45,p+nn*R*1.0,p+nn*R*.80],[R*1.05,R*.85,R*.52,R*.24],9))
P_,N_=espalha(ca,60,3,lambda X:(X[:,2]>.10)*(X[:,1]>ce[1]-.02)*np.exp(-((X[:,2]-.55)/.3)**2)*(ruido(X,8,4)>.1)); cracas(P_,N_,.0085); P_,N_=espalha(bd,34,5,lambda X:np.exp(-(np.linalg.norm(X-(Ja['L'][0]+[.015,.0,.012]),axis=1)/.045)**2)); cracas(P_,N_,.0062)
# ---- coroa de coral ----
zk=c.co[2]+.066*e; cy=c.co[1]+.090*e
def cir(t,f=.0,z=0): h=hd.ray_cast(Vector((S(t)*.4,cy-C(t)*.4,zk+z)),Vector((-S(t),C(t),0)))[0]; return np.array(h)+np.array([S(t),-C(t),0])*f
def ramo(p,d,L,R,nv):
    q=[p]; d=np.array(d,float)
    for i in range(6): d/=np.linalg.norm(d); q.append(q[-1]+d*L/6); d=d+rg.normal(size=3)*.20+np.array([0,0,.10])
    cor.append(tubo('coral',q,[R*(1-.45*i/6) for i in range(7)],8)); cor.append(bola(q[-1],R*.72,seg=8))
    if nv: [ramo(q[i],d+rg.normal(size=3)*.9+np.array([0,0,.2]),L*.55,R*.68,nv-1) for i in (2,4)]
for i in range(13): t=i/13*2*pi; h=.105*(.55+.45*C(t)*(C(t)>0)+.22*(i%2)); ramo(cir(t,.004),(S(t)*.35,-C(t)*.35,1.),h,.0062,2 if C(t)>-.2 else 1)
cor.append(tubo('aro',[cir(t,.006,.004*S(t*6)) for t in np.linspace(0,2*pi,60)[:-1]],.0062,8,True)); per+=[bola(cir(t,.013,.002),.0062 if i%2 else .0085,seg=12) for i,t in enumerate(np.linspace(-1.5,1.5,13))]
# ---- cabelo molhado, comprido, com alga ----
cab=lambda q:(q[:,1]>.060*e-.70*np.maximum(0,np.abs(q[:,0])-.030))&((q[:,1]>.032)|(np.abs(q[:,0])>.06))&((q[:,1]>.0)|(q[:,2]<-.085))&(q[:,1]>-.095); casco=couro_cabeludo(c,r,cab,(.010,.040,.040),.003)
h1,h2,h3=rampa((.006,.030,.032),(.020,.105,.095),.24),rampa((.005,.020,.026),(.014,.060,.070),.24),rampa((.018,.050,.020),(.075,.140,.040),.32); ob=(bvh(r,casco),bvh(bd,vl)); cabelo_liso(c,casco,900 if not RAP else 320,lambda q:.72 if q[1]>-.0 else .52,[h1,h1,h2,h3],ob,.0185,6,risca=.0,zc=.045,tras=.55,vol=.007,onda=.20,seg=12,lado=.75,fren=.34,folga=.004)
def PC(X): # cauda: quadril, coxas e pernas em sequência
    z=X[:,2]/e; a=sm(.92,.66,z); b=sm(.52,.26,z); y=sm(ce[1]+.10,ce[1]+.45,X[:,1]); o=dict(hips=1-a,ulL=a*(1-b)*.5,ulR=a*(1-b)*.5,llL=a*b*.5,llR=a*b*.5); return o
def PJ(X): m=X[:,2]>1.13*e; h=(X[:,2]>zp+.02)*1.; o={n:v*(~m) for n,v in PC(X).items()}; o['head']=h; o['chest']=(m&(h<.5))*1.; return o
def PN(X):
    o=PJ(X)
    for s in 'LR': a,b_,w=Ja[s]; k=(dseg(X,b_,w)<.13)&(np.abs(X[:,0])>.20*e)&(X[:,2]>.90*e); o={n:np.where(k,0,v) for n,v in o.items()}; o['fa'+s]=k*1.
    return o
def PQ(X): o=PJ(X); a=Ja['L'][0]; k=(np.linalg.norm(X-a,axis=1)<.10); o={n:np.where(k,0,v) for n,v in o.items()}; o['uaL']=k*1.; return o
parte(r,7600,2.6,'corpo',(.0015,.004),['pele','escama']); parte(of,1300,2.2,'head',(.0008,.002),['olho']); parte(casco,900,.5,'head',(.002,.005),['casco']); parte(bd,6400,1.2,'corpo',(.0015,.004),['pele','escama']); parte(junte('unhas',gar),360,1.,'corpo',(.0008,.002),['unha']); parte(ca,5200,1.05,PC,(.0015,.004),['escama'],det='uv')
nd=junte('nadadeiras',nad); tinta('nadadeira',0,cav=.5); parte(nd,8200,.95,PN,(.0009,.0018),['nadadeira']); parte(junte('rede',rede),4200,.6,PC,(.0006,.0012),['rede']); parte(vl,1500,.9,'chest',(.0018,.0035),['vela']); parte(junte('conchas',cn),2600,1.1,PJ,(.0008,.0016),['concha']); parte(junte('perolas',per),1200,.9,PJ,(.0006,.0012),['perola']); parte(junte('ouro',ou),2800,1.,PJ,(.0006,.0012),['ouro']); parte(vid,90,1.,'chest',(.0006,.0012),['perola']); parte(junte('cracas',crq),1700,.9,PQ,(.0008,.0016),['craca']); parte(junte('corais',cor),4200,1.1,'head',(.0008,.0016),['coral'])
O.remove(tr); assa(c)

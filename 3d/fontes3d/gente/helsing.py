from esculpe import *
luz(1.)
D_='macrodetails/'; c=Corpo('helsing',[(D_+'caucasian-male-old',.62),(D_+'caucasian-male-young',.38),(D_+'universal-male-old-maxmuscle-averageweight',.55),(D_+'universal-male-young-averagemuscle-averageweight',.45),
 ('head/head-square',.45),('nose/nose-hump-incr',.35),('nose/nose-scale-horiz-incr',.45),('nose/nose-point-width-incr',.5),('nose/nose-volume-incr',.3),('chin/chin-width-incr',.5),('cheek/l-cheek-volume-decr',.35),('cheek/r-cheek-volume-decr',.35),('eyebrows/eyebrows-angle-down',.35),('expression/units/caucasian/eyebrows-left-down',.35),('expression/units/caucasian/eyebrows-right-down',.55),('expression/units/caucasian/eye-right-slit',.35),('eyes/l-eye-bag-incr',.7),('eyes/r-eye-bag-incr',.7),('ears/l-ear-scale-incr',.3),('ears/r-ear-scale-incr',.3),('neck/neck-scale-horiz-incr',.4)],1.77)
PELE=(.36,.215,.150)
# cicatriz que atravessa a sobrancelha e o olho cego (o direito dele)
CIC=[(-.044,.042),(-.036,.022),(-.034,.004),(-.031,-.018),(-.037,-.040)]
def desl(q,X): d=linha(q[:,0],q[:,1],CIC); f=q[:,2]>-.04; return np.where(f,-.0013*np.exp(-(d/.0016)**2)+.0007*np.exp(-((d-.0035)/.0014)**2),0)
def ext(q,X,cor,r): d=linha(q[:,0],q[:,1],CIC); w=(np.exp(-(d/.0022)**2)*(q[:,2]>-.04))[:,None]; cor=cor*(1-w)+np.array([.50,.24,.20])*w; s=(sm(.02,.055,q[:,1])*.35)[:,None]; return cor*(1-s*np.array([.1,.12,.1])),r-.12*w[:,0]
r=rosto(c,PELE,idade=.62,labio=(.30,.13,.105),olheira=.7,barba=.35,rubor=.95,veias=.0,corbarba=(.62,.60,.60),pintas=1.,desloc=desl,extra=ext)
espatula(c,r,0.45)
o1=olhos(c,iris=(.075,.13,.19),branco=(.44,.38,.33),sangue=.8,pupila=.8)
X=co(o1); k=np.empty(len(X)*4,np.float32); o1.data.attributes['cor'].data.foreach_get('color',k); k=k.reshape(-1,4)[:,:3]; m=(X[:,0]<0)[:,None]; pinta(o1,np.where(m,np.clip(k*.35+.24,0,1)*np.array([.95,1.,1.05]),k),.08)
cab=lambda q:(q[:,2]<-.030-.4*np.maximum(0,q[:,1]-.0))&(q[:,1]>-.075)&(q[:,1]<.050)
casco=couro_cabeludo(c,r,cab,(.12,.11,.10),.002)
g1,g2,g3=rampa((.16,.145,.13),(.46,.44,.41),.55),rampa((.07,.060,.052),(.24,.215,.19),.55),rampa((.28,.265,.25),(.60,.585,.56),.55)
H=Massa(); so=Sobrancelha(c,alt=.0125,arco=.0048,alt_l=.0055,cor=(.16,.14,.125),forca=.8); so.fios(r,g2,150,.0095,.0012); cilios(c,r,g2,.006)
bb=barba_talhada(H,c,r,(.055,.048,.042),(.30,.285,.265),78,.066); pinta(bb,np.tile([.10,.092,.085],(len(bb.data.vertices),1)),.8)
ob=(bvh(r,casco),); talhado(H,cabelo_liso,c,casco,90,lambda q:.13 if q[1]<.05 else .05,[g1,g2,g1],ob,.014,3,zc=.06,tras=.5,vol=.007,onda=.35,seg=7,peso='head',fat=2.1,alt=.45,clar=.75,perfil=MECHA)
# ---- materiais ----
tinta('pele',0); tinta('olho',10,cav=0); tinta('casco',1,cav=.3)
def twe(x):
    import random; random.seed(3)
    for i in range(40):
        for j in range(40):
            a=(i+j)%2; g=.030+.035*random.random(); x.set_source_rgba(g*1.25,g*1.05,g*.72,1); x.move_to(i/40,j/40); x.line_to((i+1)/40,(j+(1 if a else 0))/40); x.line_to((i+1)/40,(j+(1.55 if a else .55))/40); x.line_to(i/40,(j+.55)/40); x.close_path(); x.fill()
    x.set_line_width(.010)
    for k in (.25,.75): x.set_source_rgba(.16,.055,.03,.75); x.move_to(k,0); x.line_to(k,1); x.stroke(); x.set_source_rgba(.10,.075,.03,.6); x.move_to(0,k); x.line_to(1,k); x.stroke()
tinta('tweed',1,(.045,.040,.030),.92,img=(papel('tweed',twe),9,9),ruido=(12,.3),cav=.8)
tinta('sobretudo',4,(.058,.034,.021),.56,ruido=(11,.45,.35),mancha=((.040,.021,.013),5,.50,.18,.75),mancha2=((.10,.064,.040),17,.60,.10,.45),desg=((.27,.165,.095),.525,.85),barra=(.10,.62,(.135,.100,.068),.9),cav=.8)
tinta('forro',2,(.085,.030,.022),.8,ruido=(20,.3)); tinta('camisa',2,(.36,.315,.24),.85,ruido=(14,.25),mancha=((.20,.15,.09),6,.55,.2,.5),cav=.8); tinta('calca',1,(.040,.034,.028),.9,ruido=(18,.4),barra=(.35,.7,(.10,.078,.052),.6)); tinta('bota',4,(.045,.024,.014),.48,ruido=(22,.45),desg=((.17,.10,.055),.52,.85),mancha=((.11,.085,.06),8,.55,.15,.55),barra=(.0,.22,(.12,.092,.062),.9))
tinta('couro',4,(.052,.026,.014),.5,ruido=(26,.4),desg=((.18,.105,.055),.52,.8)); tinta('latao',5,(.50,.36,.15),.38,1,ruido=(60,.35,.3),mancha=((.09,.065,.035),25,.52,.2,.7),cav=.8); tinta('aco',5,(.36,.36,.38),.34,1,ruido=(40,.3,.3),mancha=((.09,.055,.035),30,.56,.15,.7,.8)); tinta('madeira',9,(.20,.115,.055),.7,ruido=(70,.5),desg=((.42,.29,.17),.52,.7)); tinta('ponta',9,(.050,.032,.022),.6,ruido=(80,.5)); tinta('vidro',10,(.10,.20,.23),.07,cav=0); tinta('la',1,(.13,.014,.012),.95,ruido=(30,.35),mancha=((.07,.02,.016),9,.52,.2,.6),cav=.95); tinta('feltro',1,(.060,.036,.022),.92,ruido=(13,.4),mancha=((.13,.095,.062),4,.54,.2,.6),desg=((.16,.11,.07),.53,.7),cav=.6); tinta('papel',2,(.42,.33,.20),.9,ruido=(40,.3)); tinta('prata',5,(.66,.66,.68),.24,1,ruido=(70,.2,.2))
# ---- roupa ----
tr=colide(sub(c.peca('corpo',lambda q:True,0,'t'),1)); e=c.e
cal=c.peca('calca',lambda q:.10*e<q[2]<1.08*e and not c.braco(q),1,'t'); infla(cal,.010,6); z=co(cal)[:,2]/e; pano(cal,22,np.clip((z-.98)/.06,0,1)+(z<.40)*1.,grow=.05,dobra=.4,coli=.005)
col=tronco(c,'colete',.95,1.50,.013,3,12,False); cam=copia(col,'camisa'); infla(cam,-.006); abre_frente(col,lambda z:np.interp(z,[1.27*e,1.44*e,1.5*e],[0,.060,.10]),1.27*e,1.6*e); colide(col,.004)
cas=tronco(c,'casaco',1.03,1.50,.030,2,8); pano(cas,28,pinos(c,cas,1),afiar=0,grow=.05,dobra=1.6,massa=.55,coli=.006); ab=lambda z:np.interp(z/e,[1.03,1.15,1.36,1.47],[.060,.062,.085,.070]); 
zc=co(cas)[np.abs(co(cas)[:,0])<.15][:,2].min()+.02; base=copia(cas,'base'); abre_frente(cas,ab,0,1.53*e); uvcil(cas,c)
aba=saia('aba',base,zc,zc-.24,lambda t:.20+.10*max(0,-C(t))+.03*abs(S(t)),lambda v:.42+.20*v,8,.016,180,70,.004); colide(cal,.004); pano(aba,42,[1. if k<181 else 0 for k in range(len(aba.data.vertices))],dobra=2.2,massa=.6,coli=.006); O.remove(base)
solid(aba,.0045,0,1); solid(cas,.0045,0,1); colide(cas,.005)
lap=lapelas(c,cas,ab,lambda z:np.interp(z/e,[1.10,1.22,1.36,1.375,1.39,1.47],[.012,.055,.085,.055,.062,.058]),1.10*e,1.475*e,.004)
esc=esclavina(c,'esclavina',cas,.215,.62,.086,150,34,.42,30,5.,.6,.002); afia(cas,.6,.026,sm(.21,.26,np.abs(co(cas)[:,0])),.014); solid(esc,.0070,0,1); colide(esc,.005)
# cachecol de tricô: duas voltas e uma ponta caída
bc=bvh(cas,esc,col,cam); y0=c.J('neck01')[1]+.004; cach=[]; 
def corda(pts,r,nome,cost=1): 
    o=tubo(nome,pts,r,20); X=co(o); return o
pts=[]
for a in np.linspace(-.5,2*pi*1.85,120): k=a/(2*pi*1.85); rr_=.088+.010*S(a*2)+.004*k; pts.append((S(a)*rr_*1.06,y0-C(a)*rr_*.98-.006,c.zp-.002+.030*k*1.2-.022*C(a)*.9))
cach.append(corda(pts,[.027]*120,'v')); 
pn=[]; 
for t in np.linspace(0,1,40): x=-.045-.022*t; z=c.zp-.020-.36*t; y=ray(bc,x,z,-.12)-.017; pn.append((x,y,z))
yy=np.convolve(np.pad([p[1] for p in pn],5,'edge'),np.ones(11)/11,'valid'); pn=[(p[0],y,p[2]) for p,y in zip(pn,yy)]; o=tubo('ponta',pn,[.034]*40,20); X=co(o); my=np.interp(-X[:,2],[-p[2] for p in pn],[p[1] for p in pn]); X[:,1]=my+(X[:,1]-my)*.36; setco(o,X); cach.append(o)
la=junte('cachecol',cach); sub(la,2); X=co(la); N=nor(la); 
an=np.arctan2(X[:,0],-(X[:,1]-y0)); fio=np.where(X[:,2]>c.zp-.055,an*.093,X[:,2]); infla(la,lambda P_:.0022*S(fio*2*pi/.0095)*.7*np.abs(S((X[:,2]*.7+N[:,0]*.02+X[:,0]*.4)*2*pi/.012))**.6)
for i in range(16): x=pn[-1][0]-.030+.060*i/15; FIOS.fita([(x,pn[-1][1]-.004,pn[-1][2]+.012),(x+.002,pn[-1][1]-.008,pn[-1][2]-.022),(x-.001,pn[-1][1]-.004,pn[-1][2]-.055)],[.009]*3,(0,-1,0),7,rampa((.13,.022,.016),(.20,.035,.024),.95) if i==0 else len(RAMPAS)-1,'chest')
# colarinho da camisa
P=c.P; nk=P[np.unique(np.concatenate([c.F[k] for k in c.body if abs(c.cen[k][2]-c.zp-.02)<.02 and abs(c.cen[k][0])<.09]))]
# bandoleira: tira, estacas com cabo enrolado e frascos de água benta
bd=bvh(cas,col,lap); bp=[]; 
for t in np.linspace(0,1,60): x=.150-.292*t; z=1.415*e-.375*t; y=ray(bd,x,z,-.1); bp.append(np.array([x,y-.007,z]))
bp=np.array(bp); bp[:,1]=np.minimum(bp[:,1],np.convolve(np.pad(bp[:,1],7,'edge'),np.ones(15)/15,'valid')); dr=(bp[-1]-bp[0]); dr[1]=0; dr/=np.linalg.norm(dr); pe_=np.array([dr[2],0,-dr[0]]); tira=grade('tira',lambda u,v:tuple(bp[int(round(v*59))]+pe_*(u-.5)*.052+np.array([0,.003*abs(u-.5)*2,0])),6,59,(.052,.47)); fora(tira,(0,-1,0)); solid(tira,.004,1); cour=[tira]; mad=[];pon=[];vid=[];lat=[];enr=[]
up=-pe_ if pe_[2]<0 else pe_
for i,t in enumerate(np.linspace(.10,.90,7)):
    p=bp[int(t*59)]+np.array([0,-.013,0]); d=up*.93+dr*.10; d/=np.linalg.norm(d)
    if i in (2,5): 
        vid.append(tubo('fr',[p-d*.030,p-d*.028,p+d*.012,p+d*.020,p+d*.032],[.004,.0135,.0135,.006,.006],14)); mad.append(tubo('rol',[p+d*.028,p+d*.042],[.0068,.0062],10)); lat.append(anel(p+d*.024,.0072,.0016,18,d)); lat.append(tubo('cz',[p+np.array([0,-.0145,.0])-d*.018,p+np.array([0,-.0145,0])+d*.002],.0014,6)); lat.append(tubo('cz',[p+np.array([.006,-.0135,0])-d*.004,p+np.array([-.006,-.0135,0])-d*.004],.0014,6))
    else:
        mad.append(tubo('est',[p-d*.082,p-d*.060,p+d*.02,p+d*.062,p+d*.064],[.0095,.0112,.0118,.0110,.004],9)); pon.append(cone(p-d*.080,p-d*.132,.0098,9,.0006,4)); enr.append(tubo('fit',[p+d*(.020+.030*a/(2*pi*5))+ (np.cross(d,[0,1.,0])*C(a)+np.cross(d,np.cross(d,[0,1.,0]))*S(a))*.0128 for a in np.linspace(0,2*pi*5,70)],.0026,6))
    q=[p+dr*(.022*C(a))+np.array([0,-.0165*max(0,S(a))+.012*(S(a)<0),0])-d*.004 for a in np.linspace(0,pi,14)]; al=tubo('alca',q,[.0045]*14,8); X=co(al); setco(al,X+np.outer((X-p)@d+.004,d)*2.6); cour.append(al)
# cinto com fivela, o caderno da lista, bolsas
ce,rr=contorno(col,.985*e); cin=grade('cinto',lambda u,v:(lambda t:(ce[0]+S(t)*(rr(t)+.010),ce[1]-C(t)*(rr(t)+.010),.965*e+.045*v))(u*2*pi),120,6,(1.,.05)); solid(cin,.004,1); cour.append(cin); yb=ce[1]-rr(0)-.018; lat+=[tubo('fiv',[(x,yb,.9875*e+z) for x,z in ((-.026,-.028),(.026,-.028),(.026,.028),(-.026,.028))],.0042,8,True),tubo('pin',[(-.024,yb-.002,.9875*e),(.026,yb-.004,.9875*e)],.0026,6)]
def no_corpo(t,z,f): return np.array([ce[0]+S(t)*(rr(t)+f),ce[1]-C(t)*(rr(t)+f),z]),np.array([[C(t),-S(t)*-1*-1,0],[S(t),C(t),0],[0,0,1]])
p,R_=no_corpo(.62,.925*e,.030); R_=np.array(Matrix.Rotation(.62,3,'Z')); cour+=[caixa(p,(.088,.007,.118),.003,R_),caixa(p+R_@np.array([0,-.021,0]),(.088,.007,.118),.003,R_),caixa(p+R_@np.array([.0,-.0245,0]),(.012,.004,.122),.001,R_)]; livro=caixa(p+R_@np.array([-.003,-.0105,0]),(.082,.017,.110),.001,R_); cour.append(caixa(p+R_@np.array([.043,-.0105,0]),(.006,.026,.118),.0025,R_))
R2=np.array(Matrix.Rotation(-.75,3,'Z')); p2,_=no_corpo(-.75,.925*e,.034); cour+=[caixa(p2,(.085,.045,.095),.010,R2,3),caixa(p2+R2@np.array([0,-.004,.022]),(.090,.050,.055),.012,R2,3)]; lat.append(bola(p2+R2@np.array([0,-.031,.004]),.006,(1,1,.5),12,R2@np.array([0,-1.,0])))
# corrente do relógio no colete
bk=bvh(col); q=[]
for t in np.linspace(0,1,30): x=.012+.075*t; z=1.12*e-.030*S(pi*t); q.append((x,ray(bk,x,z,-.12)-.005,z))
lat+=corrente(q,.008,.0011); 
for i in range(6): z=(1.02+.048*i)*e; lat.append(bola((0,ray(bk,0,z,-.12)-.003,z),.0068,(1,1,.5),14,(0,-1,0)))
# aljava nas costas com virotes
yb_=max(ray(bvh(cas),x,1.25*e,.1,1.) for x in (-.08,0,.08))+.055; a,b=np.array([-.13,yb_+.012,1.02*e]),np.array([.085,yb_+.004,1.44*e]); d=(b-a)/np.linalg.norm(b-a); alj=tubo('aljava',[a,a+d*.004,b-d*.03,b],[.030,.040,.047,.050],22); cour.append(alj); cour+= [anel(a+d*.10,.043,.0045,26,d),anel(b-d*.03,.049,.005,26,d)]; pena=[]; e1=np.cross(d,[0,1.,0]); e1/=np.linalg.norm(e1); e2=np.cross(d,e1); rp=rampa((.10,.05,.03),(.30,.26,.20),.7); rp2=rampa((.18,.02,.015),(.30,.05,.03),.7)
for i in range(9):
    a0=i*2.4; r0=.036*math.sqrt((i+.5)/9); s0=b+(e1*C(a0)+e2*S(a0))*r0; t0=s0+d*(.060+.02*S(i*3))+(e1*C(a0)+e2*S(a0))*.010; mad.append(tubo('vir',[s0-d*.05,t0],.0036,7))
    for k in range(3): an=a0+k*2.09; f=e1*C(an)+e2*S(an); FIOS.fita([t0-d*.062+f*.008,t0-d*.030+f*.010,t0-d*.002+f*.008],[.017,.020,.012],np.cross(d,f),14,rp if i%3 else rp2,'chest',ao=(.8,1))
# ---- chapéu surrado ----
hc=np.array([0,c.co[1]+.086,c.co[2]+.046]); inc=np.array(Matrix.Rotation(-.06,3,'X')@Matrix.Rotation(.045,3,'Y')); rg=np.random.default_rng(2)
def asa(u,v): t=u*2*pi; rx,ry=.094+.112*v,.115+.100*v; dz=.022*v**1.6*(S(t)**2*1.9-.65)-.012*v**2*max(0,C(t-.5))+.005*v*S(3*t+.7)+.003*v*S(7*t); return tuple(hc+inc@np.array([S(t)*rx,-C(t)*ry,dz]))
def copa(u,v): t=u*2*pi; h=.128*(1-(1-v)**2.6) if v<.8 else .128; k=1-.10*v-.72*max(0,(v-.72)/.28)**1.6; g=.018*max(0,(v-.72)/.28)**.8; am=1-.16*np.exp(-((abs(((t+pi)%(2*pi))-pi)-.62)/.33)**2)*np.clip((v-.35)/.4,0,1); return tuple(hc+inc@np.array([S(t)*.094*k*am,-C(t)*.115*k*am,h-g*(1 if abs(S(t))<.9 else .8)-.020*max(0,(v-.8)/.2)]))
wa=grade('asa',asa,120,26,(1.,.12)); fora(wa,(0,0,1)); solid(wa,.0042,0); cp=grade('copa',copa,120,44,(.6,.16)); solid(cp,.003,-1); ch=junte('chapeu',[wa,cp]); infla(ch,lambda P_:.0014*ruido(P_,45,3)); fit=grade('fita',lambda u,v:tuple(np.array(copa(u,.10+.22*v))+(np.array(copa(u,.2))-hc-inc@np.array([0,0,.05]))*np.array([1,1,0])*.035),120,6,(.6,.03)); cour2=solid(fit,.002,1); lat.append(bola(np.array(copa(.13,.2))+[.006,-.004,0],.011,(1,1,.35),16,(.7,-.7,.1)))
# mãos: luva sem dedos à esquerda e à direita
lv=[];mm=[]
for s in 'LR':
    m=mao(c,s,2); X=co(m); pinta(m,cor_pele(m,np.array(PELE)*.95,forca=1.2),.55); g=copia(m,'luva'); tip=np.zeros(len(X),bool)
    for f in range(1,6): a=c.J(f'finger{f}-{2 if f>1 else 2}.{s}'); d=c.J(f'finger{f}-{2 if f>1 else 2}.{s}','t')-a; L=np.linalg.norm(d); d/=L; B_=np.linalg.norm(X-a,axis=1); tip|=(((X-a)@d)>.35*L)&(B_<.055)&(dseg(X,a,c.J(f'finger{f}-3.{s}','t'))<.017)
    apaga(g,tip); infla(g,.0024,1); solid(g,.0012,1); lv.append(g); mm.append(m)
    a_,b_,w_=eixo_braco(c,s); d=(w_-b_)/np.linalg.norm(w_-b_); f1=np.cross(d,[0,1.,0]); f1/=np.linalg.norm(f1); f2=np.cross(d,f1); lv.append(solid(grade('pun',lambda u,v:tuple(w_+d*(-.085+.090*v)+(f1*C(u*2*pi)+f2*S(u*2*pi))*(.046-.004*v+.0018*S(u*2*pi*5+v*4)+.004*(v<.12))),50,14,(.3,.09)),.003,1)); lat.append(anel(w_-d*.030,.0475,.0026,34,d))
# botas de cano alto com fivelas
bot=botas(c,.40,dobras=.0040); fi=[]
for s in (1,-1):
    for z0 in (.17,.25,.33):
        X=co(bot); b=X[(s*X[:,0]>0)&(np.abs(X[:,2]-z0*e)<.012)]; m=b.mean(0); rx=np.abs(b[:,0]-m[0]).max()+.004; ry=np.abs(b[:,1]-m[1]).max()+.004; t_=tubo('cor',[(m[0]+S(a)*rx,m[1]-C(a)*ry,z0*e+.004*S(a)) for a in np.linspace(0,2*pi,30)[:-1]],.0035,8,True); X=co(t_); X[:,2]=z0*e+(X[:,2]-z0*e)*3.0; setco(t_,X); fi.append(t_); lat.append(tubo('fv',[(m[0]+s*rx+s*.003,m[1]+dy,z0*e+dz) for dy,dz in ((-.012,-.012),(.012,-.012),(.012,.012),(-.012,.012))],.0024,6,True))
P_=lambda n,L:junte(n,L)
parte(r,8200,2.6,'corpo',(.0015,.004),['pele'],leve=.72); parte(o1,1300,2.2,'head',(.0008,.002),['olho']); tinta('talha',13,cav=.5); hal,hba=H.fecha('mechas',0.0021,it=1); parte(hal,5200,1.7,'head',(.006,.013),['talha'],baixo=hba,leve=.8); parte(casco,700,.5,'head',(.002,.005),['casco']); parte(bb,400,.6,'head',(.002,.005),['casco']); parte(junte('maos',mm),3000,1.2,'corpo',(.0015,.004),['pele']); parte(junte('luvas',lv),2800,1.1,'corpo',(.0015,.003),['couro'])
parte(cas,5200,1.05,'corpo',(.002,.004),['sobretudo','forro']); parte(aba,4200,.95,'saia',(.002,.004),['sobretudo','forro']); parte(lap,900,1.1,'chest',(.002,.004),['sobretudo']); parte(esc,2600,1.0,'chest',(.002,.004),['sobretudo','forro']); parte(col,1900,1.1,'tronco',(.002,.004),['tweed']); parte(cam,500,.8,'chest',(.002,.004),['camisa']); parte(cal,2200,.7,'calca',(.003,.006),['calca']); uvplano(col)
parte(la,5600,1.3,'chest',(.004,.009),['la']); parte(junte('couros',cour),4600,1.15,'tronco',(.0015,.003),['couro']); parte(junte('madeiras',mad),1500,1.2,'chest',(.0012,.0025),['madeira']); parte(junte('pontas',pon),240,1.1,'chest',(.001,.002),['ponta']); parte(junte('enrol',enr),900,1.,'chest',(.0008,.0016),['couro']); parte(junte('vidros',vid),300,1.1,'chest',(.001,.002),['vidro']); parte(junte('latao',lat),4200,1.1,'corpo',(.0008,.0016),['latao']); parte(livro,60,1.,'hips',(.001,.002),['papel']); parte(ch,3000,1.2,'head',(.002,.004),['feltro'],leve=.75); parte(cour2,300,1.2,'head',(.001,.002),['couro']); parte(junte('correias',fi),1300,.9,'pernas',(.001,.002),['couro']); parte(bot,2200,.95,'pernas',(.003,.006),['bota'])
O.remove(tr); assa(c)

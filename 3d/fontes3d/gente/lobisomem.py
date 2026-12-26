from roupas import *
D_='macrodetails/'; c=Corpo('lobisomem',[(D_+'caucasian-male-young',.8),(D_+'caucasian-male-old',.2),(D_+'universal-male-young-maxmuscle-averageweight',.55),(D_+'universal-male-young-maxmuscle-minweight',.45),('armslegs/l-hand-scale-incr',.7),('armslegs/r-hand-scale-incr',.55),('armslegs/l-foot-scale-incr',.6),('armslegs/r-foot-scale-incr',.6),('armslegs/l-hand-fingers-length-incr',.5),('armslegs/r-hand-fingers-length-incr',.2),('torso/torso-vshape-incr',.8),('torso/torso-muscle-dorsi-incr',.8),('torso/torso-muscle-pectoral-incr',.5),('armslegs/l-upperarm-shoulder-muscle-incr',.9),('armslegs/r-upperarm-shoulder-muscle-incr',.9),('armslegs/l-lowerarm-scale-vert-incr',.5),('armslegs/r-lowerarm-scale-vert-incr',.35),('neck/neck-scale-horiz-incr',1.),('neck/neck-scale-depth-incr',1.)],1.90)
e=c.e; zp=c.zp; rg=np.random.default_rng(9); O0=c.co+np.array([0,-.020,-.010]); PT=lambda x,y,z:O0+np.array([x,y,z])*e; Ja={s:eixo_braco(c,s) for s in 'LR'}
# ---- cabeça de lobo, esculpida por volumes ----
def tb(pts,r,ach=1.): o=tubo('t',[PT(*p) for p in pts],[a*e for a in r],22); X=co(o); m=np.mean([PT(*p) for p in pts],0); X[:,2]=m[2]+(X[:,2]-m[2])*ach if False else X[:,2]; return setco(o,X)
el=lambda p,r:bola(PT(*p),e,r,32)
V_=[el((0,.085,.020),(.080,.105,.078)),el((0,.010,.018),(.056,.050,.036)),el((.040,.060,-.030),(.046,.066,.050)),el((-.040,.060,-.030),(.046,.066,.050)),tb([(0,.050,-.010),(0,-.010,-.012),(0,-.070,-.026),(0,-.125,-.036),(0,-.152,-.038)],[.060,.050,.037,.0275,.021]),
 el((.017,-.115,-.046),(.0145,.045,.017)),el((-.017,-.115,-.046),(.0145,.045,.017)),el((0,-.055,.004),(.021,.075,.018)),tb([(0,.090,-.010),(0,.115,-.090),(0,.120,-.190)],[.082,.092,.105]),el((.026,-.003,.034),(.024,.021,.013)),el((-.026,-.003,.034),(.024,.021,.013))]
cb=junte('cabeca',V_); remesh(cb,.0042*e,10); X=co(cb); EY=[PT(s*.0345,-.012,.0105) for s in (1,-1)]; N=nor(cb)
q=(X-O0)/e; ax=np.abs(q[:,0]); d=np.zeros(len(X))
for p in EY: d-=.0105*np.exp(-(np.linalg.norm((X-p)/e*np.array([1,1,1.25]),axis=1)/.0155)**4)
rg_=lambda pts,l,p:p*np.exp(-(linha(ax,q[:,1],suave(np.array(pts)))/l)**2)*(q[:,2]>-.03)
d-=rg_([(.010,-.030),(.017,-.060),(.015,-.095)],.0035,.0022)+rg_([(.018,-.040),(.024,-.070),(.021,-.100)],.0030,.0020)+rg_([(.006,-.010),(.010,-.030),(.004,-.050)],.0030,.0022); d+=ruido(X,60,3,3)*.0016; setco(cb,X+N*d[:,None]); X=co(cb); q=(X-O0)/e; ax=np.abs(q[:,0])
P0,P1,P2=np.array([.045,.034,.026]),np.array([.125,.098,.072]),np.array([.020,.015,.012]); w=sm(-.02,-.09,q[:,1])[:,None]*.6; k=P0*(1-w)+P1*w; b=sm(-.035,-.055,q[:,2])[:,None]*(q[:,1]<.02)[:,None]; k=k*(1-b)+P1*1.2*b; g=np.exp(-((ax/.012)**2+((q[:,2]-.0)/.03)**2))[:,None]*(q[:,1]<.0)[:,None]; k=k*(1-g*.6)+P2*g*.6; 
for p in EY: g=np.exp(-(np.linalg.norm((X-p)/e,axis=1)/.0165)**4)[:,None]; k=k*(1-g)+np.array([.010,.008,.007])*g
g=np.exp(-(((q[:,2]+.058)/.0055)**2))[:,None]*(q[:,1]<-.03)[:,None]; k=k*(1-g)+np.array([.012,.009,.009])*g; pinta(cb,k*(1+.2*ruido(X,90,2)[:,None]),.72)
mj=junte('mandibula',[tb([(0,.045,-.074),(0,-.010,-.092),(0,-.070,-.101),(0,-.116,-.099),(0,-.128,-.096)],[.038,.030,.0215,.0165,.010]),el((0,-.116,-.097),(.016,.016,.011))]); remesh(mj,.0036*e,6); X=co(mj); q=(X-O0)/e; X[:,2]=np.where(q[:,1]<.0,np.minimum(X[:,2],O0[2]+e*(-.086+.0*q[:,1])),X[:,2]); setco(mj,X); liso(mj,3); X=co(mj); N=nor(mj); tp=sm(.4,.8,N[:,2])[:,None]*((X-O0)[:,1]/e<.0)[:,None]; k=np.tile(P1*1.1,(len(X),1)); k=k*(1-tp)+np.array([.10,.018,.022])*tp; pinta(mj,k,.6-.35*tp[:,0])
bo=bola(PT(0,-.045,-.074),e,(.024,.078,.018),24); lg=tubo('lingua',[PT(0,.0,-.082),PT(0,-.050,-.082),PT(.003,-.095,-.081),PT(.007,-.128,-.090),PT(.008,-.139,-.107)],[.016*e,.0165*e,.015*e,.012*e,.006*e],16); X=co(lg); setco(lg,np.c_[X[:,0],X[:,1],np.interp(X[:,1],[-9,9],[0,0])+X[:,2]])
de=[]
for s in (1,-1):
    de+=[cone(PT(s*.0190,-.127,-.050),PT(s*.0205,-.129,-.083),.0062*e,10,.0004,6,(0,-.002,0)),cone(PT(s*.0140,-.121,-.092),PT(s*.0165,-.124,-.066),.0050*e,10,.0004,6)]
    for i in range(6): y=-.108+.017*i; a=.0215+.0022*i; de+=[cone(PT(s*a,y,-.052),PT(s*a,y+.001,-.067-.004*(i==3)),.0046*e,7,.0006,3),cone(PT(s*(a-.004),y+.006,-.093),PT(s*(a-.003),y+.006,-.080),.0040*e,7,.0006,3)]
    for i in range(3): de+=[cone(PT(s*(.0035+.0058*i),-.146+.003*i*i,-.051),PT(s*(.0035+.0058*i),-.148+.003*i*i,-.061),.0030*e,7,.0008,3),cone(PT(s*(.003+.0046*i),-.126+.002*i*i,-.092),PT(s*(.003+.0046*i),-.128+.002*i*i,-.083),.0026*e,7,.0006,3)]
nz=junte('nariz',[el((0,-.163,-.026),(.0170,.0120,.0125)),el((.0085,-.164,-.030),(.0085,.0105,.0085)),el((-.0085,-.164,-.030),(.0085,.0105,.0085))]); remesh(nz,.0016*e,4); X=co(nz); q=(X-O0)/e; d=-.0055*sum(np.exp(-(((q[:,0]-s*.0085)/.0034)**2+((q[:,2]+.029)/.0030)**2)) for s in (1,-1))*(q[:,1]<-.165); infla(nz,lambda P:d+.0004*ruido(P,500,3))
# olhos âmbar com pálpebras
ol=[]; pp=[]
for p in EY:
    o=bola((0,0,0),.0150*e,seg=64); a=co(o)@np.array(Vector((0,0,1)).rotation_difference(Vector((0,-1,0))).to_matrix()).T; u=a/(.0150*e); an=np.arccos(np.clip(-u[:,1],-1,1)); th=np.arctan2(u[:,2],u[:,0]); f=S(th*21+3*S(th*5))*.5+.5; k=np.array([.95,.50,.04])*(.45+.8*f*sm(.9,.3,an)+.2)[:,None]; w=sm(.60,.68,an)[:,None]; k=k*(1-w)+np.array([.16,.09,.05])*w; pu=sm(.20,.15,an)[:,None]; k=k*(1-pu)+.003*pu; rr_=sm(.52,.62,an)[:,None]*(1-w); k=k*(1-.8*rr_); olh=Vector(((p[0]-O0[0])*3.5,-1,-.02)); setco(o,a@np.array(Vector((0,-1,0)).rotation_difference(olh).to_matrix()).T+p+np.array([0,.0030,0])*e); pinta(o,k,.06); ol.append(o); s=np.sign(p[0])
    for up in (1,-1): pp.append(tubo('palp',[p+np.array([s*x*e,(-.0085+.40*x*(x>0)+.05*abs(x))*e,(up*(.0068 if up>0 else .0070)*np.sqrt(max(0,1-(x/.0145)**2))+.18*x+.0006)*e]) for x in np.linspace(-.0145,.0145,16)],[.0016*e+.0014*e*S(t) for t in np.linspace(0,pi,16)],8))
of=junte('olhos',ol)
# orelhas: folha funda, borda rasgada de um lado
or_=[]
for s in (1,-1):
    p0=PT(s*.052,.080,.070); ei=np.array([s*.34,.06,1.]); ei/=np.linalg.norm(ei); la=np.cross(ei,[s*.25,-1.,0]); la/=np.linalg.norm(la); fr=np.cross(la,ei); fr*=-1 if fr[1]>0 else 1
    def fo(u,v,s=s): w=.040*e*(S(min(1,(v*.86+.14))*pi)**.62)*(1-.30*v); x=(u-.5)*2; return tuple(p0+ei*.118*e*v+la*x*w+fr*(-.024*e*(1-x*x)*(1-v)**.6+.010*e*v*v)*1.)
    o=grade('orelha',fo,24,40); fora(o,-fr); X=co(o); 
    if s<0: esgarca(o,lambda X:np.maximum(.010-np.linalg.norm(X-(p0+ei*.074*e+la*.030*e),axis=1),-1))
    solid(o,.0040*e,0,1); X=co(o); pinta(o,np.tile(P0,(len(X),1))*(1+.3*ruido(X,70,3)[:,None]),.8); or_.append(o)
tinta('pelo',1,cav=.55); tinta('couroor',0,(.20,.105,.080),.55,ruido=(40,.25),cav=.8); tinta('olho',10,cav=0); tinta('dente',9,(.52,.44,.28),.28,ruido=(70,.2),mancha=((.26,.17,.07),70,.52,.2,.6),cav=.8); tinta('nariz',4,(.014,.012,.012),.24,cav=.8); tinta('boca',10,(.11,.014,.018),.22,ruido=(60,.3),cav=.6); tinta('garra',9,(.030,.024,.019),.32,ruido=(60,.3),desg=((.20,.16,.11),.54,.6))
# ---- corpo ----
bd=c.peca('corpo2',lambda q:(q[2]>.93*e or c.braco(q)) and q[2]<zp+.03,2); X=co(bd); w=sm(.02,-.05,X[:,1])[:,None]*sm(.16,.08,np.abs(X[:,0])/e)[:,None]*sm(1.0*e,1.1*e,X[:,2])[:,None]; k=P0*(1-w)+P1*w; mh=np.zeros(len(X))
for s in 'LR': mh=np.maximum(mh,sm(-.01,.05,(X-Ja[s][2])@((Ja[s][2]-Ja[s][1])/np.linalg.norm(Ja[s][2]-Ja[s][1])))*(np.abs(X[:,0])>.17*e))
k=k*(1-mh[:,None]*.75)+np.array([.028,.022,.020])*mh[:,None]*.75; k*=1+.25*ruido(X,40,3)[:,None]; infla(bd,lambda P:.0016*ruido(P,55,7)); 
CI=[[(-.10,1.36),(.02,1.29),(.07,1.27)],[(-.09,1.33),(.03,1.26),(.08,1.235)],[(-.08,1.30),(.03,1.23),(.08,1.205)]]; X=co(bd); dd=np.minimum.reduce([linha(X[:,0]/e,X[:,2]/e,suave(np.array(l))) for l in CI]); fz=(X[:,1]<0)*np.exp(-(dd/.0042)**2); k=k*(1-fz[:,None]*.9)+np.array([.26,.085,.065])*fz[:,None]*.9; infla(bd,lambda P:-.0026*fz); pinta(bd,k,.75-.3*mh)
pe_=c.peca('pes',lambda q:q[2]<.60*e and not c.braco(q),2); X=co(pe_); pinta(pe_,np.tile(P0,(len(X),1))*(1+.3*ruido(X,40,3)[:,None]),.8)
gar=[]
for s in 'LR':
    for p,d,f in dedos(c,s): gar.append(cone(p-d*.016,p+d*(.034 if s=='L' else .024)+[0,-.004*(s=='L'),-.010],.0074,11,.0005,7,(0,0,.004)))
for s in 'LR':
    X=co(pe_); q=1 if s=='L' else -1; b=X[(q*X[:,0]>0)&(X[:,2]<.05)]
    for i in range(1,6): p=c.J(f'toe{i}-{2 if i==1 else 3}.{s}','t'); gar.append(cone(p+[0,.012,.006],p+[0,-.026,-.010+.0],.0075 if i==1 else .0060,10,.0006,6,(0,0,.006)))
# ---- calça de passeio, em farrapos, com suspensórios caídos ----
def risca(x):
    for i in range(12): x.set_source_rgba(.085,.075,.060,1); x.set_line_width(.012); x.move_to((i+.5)/12,0); x.line_to((i+.5)/12,1); x.stroke()
tinta('calca',1,(.030,.028,.032),.9,img=(papel('risca',risca),7,7),ruido=(14,.4),mancha=((.075,.055,.038),6,.53,.2,.6),desg=((.13,.11,.09),.54,.6),barra=(.35,.85,(.085,.062,.042),.8),cav=.85); tinta('couro',4,(.055,.028,.015),.52,ruido=(26,.4),desg=((.17,.10,.055),.52,.8)); tinta('ferro',6,(.115,.105,.10),.45,1,ruido=(40,.4,.3),mancha=((.12,.050,.022),18,.47,.16,.8,.88),desg=((.46,.44,.42),.525,.8),cav=.85); tinta('ouro',5,(.62,.43,.17),.26,1,cav=.6); tinta('camisa',2,(.38,.35,.29),.9,ruido=(16,.25),mancha=((.20,.13,.075),6,.50,.2,.7),mancha2=((.13,.030,.022),9,.60,.12,.75),cav=.9)
tr=colide(sub(c.peca('corpo',lambda q:True,0,'t'),1)); cal=c.peca('calca',lambda q:.22*e<q[2]<1.035*e and not c.braco(q),2,'t'); infla(cal,.013,5); z=co(cal)[:,2]/e; pano(cal,26,np.clip((z-.96)/.05,0,1),grow=.03,dobra=.6,coli=.006,massa=.4); uvplano(cal)
esgarca(cal,lambda X:(.36*e+.09*ruido(X,26,2,3)+.055*np.abs(S(np.arctan2(X[:,1],np.abs(X[:,0])-.13)*4))+.13*(X[:,0]<0))-X[:,2])
for p_,rr_ in (((.14*e,-.10,.60*e),.040),((-.16*e,-.06,.76*e),.030),((.10*e,.10,.55*e),.036)): esgarca(cal,lambda X:rr_-np.linalg.norm((X-np.array(p_))*np.array([1,.5,.55]),axis=1)+.016*ruido(X,70,4))
solid(cal,.003,0); ce,rr=contorno(cal,.985*e); cin=grade('cinto',lambda u,v:(lambda t:(ce[0]+S(t)*(rr(t)+.008),ce[1]-C(t)*(rr(t)+.008),.965*e+.042*v))(u*2*pi),110,6); solid(cin,.004,1); yb=ce[1]-rr(0)-.016; fe=[tubo('fiv',[(x,yb,.986*e+z) for x,z in ((-.026,-.026),(.026,-.026),(.026,.026),(-.026,.026))],.0042,8,True)]; cour=[cin]
for s in (1,-1):
    t=s*.75; p=np.array([ce[0]+S(t)*(rr(t)+.016),ce[1]-C(t)*(rr(t)+.016),.985*e]); q=[p+np.array([s*(.004+.045*S(v*pi)),-.012*S(v*pi)-.004,-.36*e*S(v*pi*.5)*(1 if v<.9 else 1)+0]) for v in np.linspace(0,1,24)]; t2=s*2.4; p2=np.array([ce[0]+S(t2)*(rr(t2)+.014),ce[1]-C(t2)*(rr(t2)+.014),.985*e]); q=[p*(1-v)+p2*v+np.array([s*.105*S(v*pi),-.0,-.30*e*S(v*pi)]) for v in np.linspace(0,1,34)]; o=tubo('susp',q,.0145,10); X=co(o); from scipy.spatial import cKDTree; _,ix=cKDTree(np.array(q)).query(X); tg=np.gradient(np.array(q),axis=0); n_=np.array([s*.9,-.3,0]); n_/=np.linalg.norm(n_); dv=X-np.array(q)[ix]; setco(o,X-np.outer(dv@n_,n_)*.84); cour.append(o)
# resto de camisa: um colarinho e uma manga rasgada no braço esquerdo
mg=tronco(c,'camisa',1.10,1.50,.013,2,5); X=co(mg); a,b,w_=Ja['L']; d0=(X-a)@((b-a)/np.linalg.norm(b-a)); m=(X[:,0]<.03*e+.03*ruido(X,24,2))|(X[:,2]<(1.30+.05*ruido(X,20,5)-.35*np.maximum(0,.16-X[:,0]/e))*e)&(X[:,0]<.17*e)|(X[:,0]>.15*e)&(d0>.21*e+.045*ruido(X,28,6)); apaga(mg,m); borda(mg,2); solid(mg,.0026,0)
# ---- grilhões partidos, coleira e a chave que ele mesmo jogou fora ----
def grilhao(p,d,R_,L,g=.0065): f1=np.cross(d,[0,1.,0]); f1/=np.linalg.norm(f1); f2=np.cross(d,f1); o=grade('gr',lambda u,v:tuple(p+d*L*(v-.5)+(f1*C(u*2*pi)+f2*S(u*2*pi))*R_),44,6); solid(o,g,1); return [o,anel(p-d*L*.5,R_+.004,.0042,40,d),anel(p+d*L*.5,R_+.004,.0042,40,d)]
Xb=co(bd)
def medida(X_,p,d,lim=.10): m=np.abs((X_-p)@d)<.008; r_=X_[m]-p; r_=r_-np.outer(r_@d,d); n_=np.linalg.norm(r_,axis=1); r_=r_[n_<lim]; ce_=(r_.max(0)+r_.min(0))/2; return p+ce_,np.linalg.norm(r_-ce_,axis=1).max()
for s,L in (('L',.42),('R',.26)):
    a,b,w_=Ja[s]; d=(w_-b)/np.linalg.norm(w_-b); q=1 if s=='L' else -1; p,R_=medida(Xb,w_-d*.040,d); fe+=grilhao(p,d,R_+.010,.044); k0=p+np.array([q*.72,.55,0])/np.linalg.norm([q*.72,.55,0])*(R_+.022); fe.append(anel(k0,.012,.0038,16,(0,1,.3))); fe+=corrente([k0+np.array([q*(.02+.05*v),.012+.02*v,-L*v]) for v in np.linspace(0,1,16)],.030,.0038,.64)
p,R_=medida(co(pe_),c.J('foot.R')+np.array([0,0,.075]),np.array([0,0,1.]),.12); fe+=grilhao(p,np.array([0,0,1.]),R_+.010,.048); fe+=corrente([p+np.array([-R_-.012-.05*v,.03+.30*v,-.0-(p[2]-.014)*min(1,v*2.2)]) for v in np.linspace(0,1,22)],.032,.0040,.64)
yn=c.J('neck01'); dn=np.array([0,-.22,1.]); dn/=np.linalg.norm(dn); pc_,Rc=medida(co(cb),PT(0,.112,-.135),dn,.2); fe+=grilhao(pc_,dn,Rc+.012,.046,.0075); k0=pc_+np.array([0,-Rc-.022,-.020]); fe.append(anel(k0,.017,.0050,18,(1,0,.1))); fe+=corrente([k0+np.array([.010*S(v*5),-.030*S(v*1.2),-.02-.20*v]) for v in np.linspace(0,1,9)],.032,.0042,.64)
bc=bvh(bd,mg); q=[]; 
for t in np.linspace(-1,1,34): x=.075*t; z=zp-.045-.21*(1-t*t)**.6; y=ray(bc,x,z,-.10)-.030; q.append((x,y,z))
cd=tubo('cordao',q,.0024,6); p=np.array(q[17])+[0,-.004,-.012]; ch=[anel(p,.0115,.0026,18),tubo('hc',[p-[0,0,.011],p-[0,0,.052]],.0028,8),caixa(p-[-.0065,0,.047],(.012,.0035,.0055),.0006),caixa(p-[-.0050,0,.037],(.009,.0035,.0045),.0006)]
# ---- pelagem por região ----
R1=[rampa((.022,.017,.014),(.088,.066,.050),.62),rampa((.016,.013,.011),(.052,.040,.032),.65),rampa((.030,.025,.021),(.155,.125,.098),.6)]; R2=[rampa((.06,.045,.033),(.26,.205,.150),.62),rampa((.045,.033,.025),(.18,.135,.095),.65)]; R3=[rampa((.016,.012,.010),(.058,.044,.036),.6),R1[1]]
nn_=1 if not RAP else .35; K=lambda n:int(n*nn_)
def fcab(p,n): q=(p-O0)/e; return np.array([np.sign(q[0])*min(1,abs(q[0])/.05)*.30,.95,.30 if q[2]>.03 else -.55]) if q[1]<.10 else np.array([q[0]*3,.4,-.9])
livre=lambda X:(lambda q:1.*(q[:,1]>-.142)*(np.minimum.reduce([np.linalg.norm((X-p)/e,axis=1) for p in EY])>.0175)*((q[:,2]>-.052-.3*np.maximum(0,q[:,1]+.02))|(q[:,1]>.035)))((X-O0)/e)
lc=lambda p:(lambda q:.012+.075*float(sm(-.05,.09,q[1]))+.02*float(sm(.02,.06,abs(q[0]))))((p-O0)/e)
pelagem(cb,K(2600),lc,lambda p:.0075+.0125*float(sm(-.06,.08,(p-O0)[1]/e)),R1,'head',fcab,1,lambda X:livre(X)*(1+2.*sm(-.02,-.10,(X[:,1]-O0[1])/e)),levanta=.20,seg=2,ao0=.5)
pelagem(mj,K(260),lambda p:.014+.040*float(sm(-.09,.03,(p-O0)[1]/e)),.014,R2,'head',lambda p,n:np.array([0,.8,-.5]),2,lambda X:1.*((X[:,2]-O0[2])/e<-.093),levanta=.20,seg=2,ao0=.5)
for o,s in zip(or_,(1,-1)): pelagem(o,K(120),.022,.012,R3,'head',lambda p,n:np.array([s*.3,.05,1.]),5+s,lambda X:1.,levanta=.15,seg=2,ao0=.6)
bracos=lambda X:(np.abs(X[:,0])>.165*e)&(X[:,2]<1.44*e)
def fcorpo(p,n):
    for s in 'LR':
        a,b,w_=Ja[s]; q=1 if s=='L' else -1
        if q*p[0]>.165*e and p[2]<1.42*e: d=(b-a) if (p-b)@(w_-b)<0 else (w_-b); return d/np.linalg.norm(d)+np.array([0,.35,0])
    return np.array([p[0]*1.2,.25 if p[1]>0 else 0,-1.])
nao_mao=lambda X:1.-np.maximum.reduce([sm(-.015,.035,(X-Ja[s][2])@((Ja[s][2]-Ja[s][1])/np.linalg.norm(Ja[s][2]-Ja[s][1])))*(np.abs(X[:,0])>.17*e) for s in 'LR'])*.93
crina=lambda X:np.clip(sm(1.22*e,1.42*e,X[:,2])*(1-bracos(X))*(X[:,1]>-.02)+np.exp(-((X[:,0]/.075)**2+((X[:,2]-1.36*e)/.10)**2))*(X[:,1]<0)*1.1,0,1)
corte=lambda X:1-.92*np.exp(-(np.minimum.reduce([linha(X[:,0]/e,X[:,2]/e,suave(np.array(l))) for l in CI])/.007)**2)*(X[:,1]<0)
pelagem(bd,K(3700),lambda p:.062+.022*rg.random(),.0165,R1,'corpo',fcorpo,11,lambda X:nao_mao(X)*(1-.6*crina(X))*corte(X)*(X[:,2]>.98*e*(np.abs(X[:,0])<.2*e)),levanta=.20,seg=2,ao0=.5)
pelagem(bd,K(1500),lambda p:.105+.045*rg.random(),.023,R1+R3,'corpo',fcorpo,12,lambda X:crina(X)*corte(X)*(X[:,1]>-.03),levanta=.34,seg=3,ao0=.4); pelagem(bd,K(560),lambda p:.10+.04*rg.random(),.021,R2,'corpo',fcorpo,13,lambda X:crina(X)*corte(X)*(X[:,1]<=-.03),levanta=.30,seg=3,ao0=.4)
pelagem(pe_,K(1000),.052,.0145,R1,'corpo',lambda p,n:np.array([0,-.25 if p[2]<.09 else .1,-1.]),14,lambda X:1.*(X[:,2]>.02)*(X[:,2]<.56*e),levanta=.18,seg=2,ao0=.5)
def PF(X): # ferros: cada um no seu membro
    o={n:np.zeros(len(X)) for n in ('head','chest','hips','faL','faR','haL','haR','llR')}; z=X[:,2]/e; ch_=(z>1.10)&(np.abs(X[:,0])<.19*e); hp=(z<=1.10)&(z>.90)&(np.abs(X[:,0])<.17*e)&(X[:,1]<0); fl=X[:,0]>.19*e; ll=(~fl)&(z<.45)|(X[:,0]<0)&(z<.40); fr_=~(ch_|hp|fl|ll); o['chest']=ch_*1.; o['hips']=hp*1.; o['faL']=(fl&~ll)*1.; o['llR']=ll*1.; o['faR']=fr_*1.; return o
parte(cb,8200,2.1,'head',(.0015,.004),['pelo']); parte(mj,1700,1.4,'head',(.0012,.003),['pelo']); parte(junte('bocadentro',[bo,lg]),420,1.,'head',(.001,.002),['boca']); parte(junte('dentes',de),1100,1.3,'head',(.0005,.001),['dente']); parte(nz,500,1.5,'head',(.0008,.0016),['nariz']); parte(of,900,1.8,'head',(.0006,.0012),['olho']); parte(junte('palpebras',pp),420,1.,'head',(.0006,.0012),['nariz']); parte(junte('orelhas',or_),900,1.1,'head',(.0012,.003),['pelo','couroor'])
parte(bd,8600,1.1,'corpo',(.002,.005),['pelo']); parte(pe_,2600,.75,'pernas',(.002,.005),['pelo']); parte(junte('garras',gar),1100,1.1,'corpo',(.0008,.0016),['garra']); parte(cal,4400,.95,'calca',(.0015,.003),['calca']); SU=lambda X:(lambda f:dict(hips=1-f,ulL=f*(X[:,0]>0),ulR=f*(X[:,0]<=0)))(np.clip((.93*e-X[:,2])/.22,0,1)*.8); parte(junte('couros',cour),900,.9,SU,(.0014,.0028),['couro']); parte(mg,1600,.9,'corpo',(.0014,.0028),['camisa']); parte(junte('ferros',fe),5200,1.1,PF,(.0009,.0018),['ferro']); parte(cd,200,.6,'chest',(.0006,.0012),['couro']); parte(junte('chave',ch),300,1.2,'chest',(.0006,.0012),['ouro'])
O.remove(tr); assa(c)

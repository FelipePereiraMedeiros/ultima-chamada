from roupas import *
D_='macrodetails/'; c=Corpo('medusa',[(D_+'african-female-young',.42),(D_+'caucasian-female-young',.45),(D_+'caucasian-female-old',.13),(D_+'universal-female-young-maxmuscle-averageweight',.55),(D_+'universal-female-young-averagemuscle-averageweight',.45),
 ('nose/nose-greek-incr',.9),('nose/nose-scale-horiz-decr',.15),('nose/nose-flaring-decr',.3),('head/head-oval',.4),('cheek/l-cheek-bones-incr',.8),('cheek/r-cheek-bones-incr',.8),('cheek/l-cheek-volume-decr',.35),('cheek/r-cheek-volume-decr',.35),('eyes/l-eye-corner2-up',.55),('eyes/r-eye-corner2-up',.55),('eyes/l-eye-scale-incr',.3),('eyes/r-eye-scale-incr',.3),('mouth/mouth-lowerlip-volume-incr',.4),('mouth/mouth-upperlip-volume-incr',.3),('expression/units/caucasian/eyebrows-left-inner-up',.35),('expression/units/caucasian/eyebrows-right-inner-up',.35),('chin/chin-prominent-incr',.25),('neck/neck-scale-horiz-incr',.25)],1.80)
e=c.e; zp=c.zp; rg=np.random.default_rng(4); PELE=np.array([.205,.180,.085]); ES1=np.array([.070,.120,.045]); ES2=np.array([.30,.27,.105])
esc_f=lambda q:sm(.050,.066,np.abs(q[:,0])/e+.10*np.abs(q[:,1]/e+.02)+.010*ruido(q,70,3))+sm(.050,.064,q[:,1]/e+.005*ruido(q,80,5))+sm(-.098,-.112,q[:,1]/e+.012*ruido(q,50,4))*(np.abs(q[:,0])>.022)
def ext(q,X,k,r):
    ax=np.abs(q[:,0])/e; y=q[:,1]/e; f=q[:,2]>-.04; w=np.clip(esc_f(q),0,1)[:,None]*.92; n=ruido(X,34,8)[:,None]; k=k*(1-w)+(ES1*(1-sm(-.2,.6,n))+ES2*sm(-.2,.6,n))*w
    o=(np.exp(-(((ax-.034)/.022)**2+((y-.001)/.0095)**2))*f*.85)[:,None]; k=k*(1-o)+np.array([.018,.014,.010])*o; g=(np.exp(-(((ax-.034)/.020)**2+((y-.0125)/.0035)**2))*f*.8)[:,None]; k=k*(1-g)+np.array([.50,.33,.10])*g; return k,r-.10*w[:,0]
r=rosto(c,PELE,idade=.08,labio=(.150,.050,.035),olheira=.35,rubor=.35,veias=0,pintas=.5,extra=ext,pescoco=zp-.03,rug=.42)
of=olhos(c,iris=(.55,.34,.03),branco=(.50,.44,.28),sangue=.3,fenda=True); hb=rampa((.012,.010,.007)); sobrancelha(c,r,hb,n=36,alt=.0155,arco=.0066,esp=.8,comp=.0105); cilios(c,r,hb,.0095,14)
tinta('pele',0,cav=.65); tinta('escama',11,cav=.7); tinta('olho',10,cav=0); tinta('garra',9,(.030,.026,.018),.22)
faixas(r,lambda X,uv:(esc_f(c.q(X))>.55).astype(int))
# corpo: escamas sobem pelos braços, ombros e colo
bd=c.peca('pele2',lambda q:(q[2]>.98*e or c.braco(q)) and q[2]<zp+.02,2); Ja={s:eixo_braco(c,s) for s in 'LR'}
def esc_c(X,N):
    o=.55*ruido(X,16,6,3)+.35*(N[:,1]>0)*1.+.45*sm(.02,.12,X[:,1]); 
    for s in 'LR': a,b,w=Ja[s]; q=1 if s=='L' else -1; m=q*X[:,0]>.16*e; t=np.clip(((X-a)@(w-a))/((w-a)@(w-a)),0,1.4); o=np.where(m,o+.95*sm(.30,.85,t)+.25*sm(.25,.0,t),o)
    return o
X=co(bd);N=nor(bd); w=sm(.30,.55,esc_c(X,N))[:,None]; n=ruido(X,34,8)[:,None]; k=cor_pele(bd,PELE,forca=.8); k=k*(1-w)+(ES1*(1-sm(-.2,.6,n))+ES2*sm(-.2,.6,n))*w; pinta(bd,k,.46-.1*w[:,0]); faixas(bd,lambda X,uv:(esc_c(X,np.array([p.normal for p in bd.data.polygons]))>.42).astype(int))
gar=[cone(p-d*.011,p+d*.020+[0,0,-.004],.0048,9,.0005,5) for s in 'LR' for p,d,f in dedos(c,s)]
# ---- quíton de linho com ourela de meandro ----
def meandro(x):
    x.set_source_rgba(.055,.075,.050,1); x.rectangle(0,0,1,1); x.fill(); x.set_source_rgba(.52,.37,.13,1); x.set_line_width(.075); n=4
    for i in range(n): x.save(); x.translate(i/n,0); x.scale(1/n,1); p=[(0,.85),(.12,.85),(.12,.15),(.88,.15),(.88,.72),(.40,.72),(.40,.42),(.62,.42)]; x.set_line_width(.10); x.move_to(*p[0]); [x.line_to(*q) for q in p[1:]]; x.stroke(); x.move_to(.12,.85); x.line_to(1,.85); x.stroke(); x.restore()
    x.set_line_width(.06); x.move_to(0,.03); x.line_to(1,.03); x.move_to(0,.97); x.line_to(1,.97); x.stroke()
PO=(.20,.19,.175); lin=dict(ruido=(10,.16),mancha=((.24,.20,.13),4,.54,.2,.5),barra=(.05,.60,PO,.95),cav=.9)
tinta('linho',2,(.44,.395,.295),.86,**lin); tinta('avesso',2,(.27,.235,.165),.9,cav=.8,barra=(.05,.55,PO,.9)); tinta('barra',2,(.1,.1,.1),.7,img=(papel('meandro',meandro),6.4,1/.045),cav=.8); tinta('manto',1,(.36,.165,.030),.88,ruido=(9,.28),mancha=((.17,.075,.02),5,.54,.2,.6),barra=(.10,.70,PO,.8),cav=.9); tinta('mantof',1,(.20,.085,.018),.9)
tinta('bronze',5,(.47,.285,.110),.32,1,ruido=(40,.35,.3),mancha=((.075,.150,.110),13,.55,.13,.7,.85),desg=((.80,.56,.26),.525,.7),cav=.85); tinta('gema',10,(.02,.16,.10),.08,cav=0); tinta('couro',4,(.085,.045,.022),.55,ruido=(26,.4),desg=((.20,.12,.06),.52,.7)); tinta('pedra',9,(.27,.26,.245),.92,ruido=(24,.35),mancha=((.13,.125,.115),9,.5,.2,.7),cav=.9)
tr=colide(sub(c.peca('corpo',lambda q:True,0,'t'),1)); 
tu=tronco(c,'quiton',1.0,1.475,.012,3,8,False); X=co(tu); a_=np.arctan2(X[:,0],-X[:,1]); z=X[:,2]/e
apaga(tu,(np.abs(X[:,0])<.105*e)&(X[:,2]>(1.325+1.05*np.abs(X[:,0]/e))*e*1.)&(X[:,1]<.0)|(np.abs(X[:,0])<.105*e)&(X[:,2]>(1.36+.75*np.abs(X[:,0]/e))*e)&(X[:,1]>=0)|(np.abs(X[:,0])>.178*e)); borda(tu,6); X=co(tu); a_=np.arctan2(X[:,0]*1.0,-X[:,1]); infla(tu,lambda P:.010+.0065*np.sin(a_*26+2.2*np.sin(P[:,2]*21)+1.2*ruido(P,12,3))*sm(1.45,1.36,P[:,2]/e)+.008*sm(1.28,1.18,P[:,2]/e)*sm(1.08,1.12,P[:,2]/e)); uvcil(tu,c,.13); base=copia(tu,'base'); solid(tu,.003,1)
zc=1.035*e; ce,rr=contorno(base,zc+.015); colide(tu,.004)
sa=saia('saia',base,zc,zc-.030,lambda t:.105+.03*abs(S(t)),None,38,.0125,330,84,.010,.8); pano(sa,30,[1. if k<331 else 0 for k in range(331*85)],dobra=.6,massa=.35,coli=.006); solid(sa,.003,0,1); faixas(sa,lambda X,uv:np.where((uv[:,1]<.045),2,np.array([p.material_index for p in sa.data.polygons])))
zb=1.115*e; ce2,rr2=contorno(base,zb+.01); so=saia('sobre',base,zb,lambda t:.215+.065*S(t*4)**2,.085,None,34,.0115,300,40,.016,.75); solid(so,.003,0,1); faixas(so,lambda X,uv:np.where((uv[:,1]<.040),2,np.array([p.material_index for p in so.data.polygons]))); O.remove(base)
# cinto de bronze com serpentes enlaçadas; fíbulas
br=[]; cin=[grade('cinto',lambda u,v:(lambda t:(ce2[0]+S(t)*(rr2(t)+.026),ce2[1]-C(t)*(rr2(t)+.026),zb-.012+.050*v))(u*2*pi),120,8,(1.,.05))]; solid(cin[0],.004,1); yb=ce2[1]-rr2(0)-.036
for s in (1,-1):
    br.append(tubo('sc',[(s*(.012+.040*S(q*1.0)),yb-.006*C(q*3),zb+.013+.026*C(q*1.55)-.004) for q in np.linspace(0,4.6,40)],[.0062*(1-.55*k/39) for k in range(40)],10)); br.append(bola((s*.012,yb-.006,zb+.036),.0095,(1.3,.7,.85),14)); br.append(bola((s*.105*e,-.055,1.462*e),.018,(1,1,.4),20,(s*.2,-1,.6)))
for i in range(26): t=i/26*2*pi; 
gm=[bola((0,yb-.006,zb+.013),.0125,(.8,1.2,.6),16,(0,-1,0))]
for t in np.linspace(.35,2*pi-.35,22): br.append(bola((ce2[0]+S(t)*(rr2(t)+.032),ce2[1]-C(t)*(rr2(t)+.032),zb+.013),.0062,(1,1,.55),12,(S(t),-C(t),0)))
# ---- himation açafrão: cruza do ombro esquerdo ao quadril direito, costas ----
colide(so,.004); colide(sa,.004); bq=bvh(tu,so)
def fm(u,v): # faixa larga em diagonal, frente e costas
    t=-2.55+u*(2*pi-1.2); s_=S(t); z0=(1.27+.215*C(t-1.35))*e; w=.17; z=z0-w*(v-.35)*(1-.0*u); y0=.0; dirc=np.array([S(t),-C(t),0]); h=bq.ray_cast(Vector((dirc*.6+np.array([0,.0,z]))),Vector(-dirc))[0]; R_=np.hypot(h.x,h.y) if h else .13; R_+=.014+.007*S(v*26+u*5)+.004*S(v*47); return (dirc[0]*R_,dirc[1]*R_,z+.006*S(u*20)*v)
hm=grade('himation',fm,150,44,(1.1,.18)); liso(hm,3); solid(hm,.004,0,1)
def fc2(u,v): x=.150*e+.060*(u-.5)*(1+1.2*v)+.012*S(u*20); return (x+.05*v,.105+.050*v+.018*S(u*24)*(.4+v)+.012,1.47*e-.85*v*e)
cd=grade('cauda',fc2,60,90,(.30,.9)); fora(cd,(0,1,0)); solid(cd,.004,0,1)
# venda de linho afrouxada no pescoço
bn=bvh(bd,tu,hm); vd=[]
def fv(u,v): t=u*2*pi+pi; r_=.066+.006*C(t); q=np.array([S(t)*r_*1.02*e,c.J('neck01')[1]+.000-C(t)*r_*1.0*e,zp-.012-.020*C(t)-.016*S(t)*0+.030*(v-.5)]); return tuple(q+np.array([S(t),-C(t),0])*(.004+.004*S(v*pi*3+u*9)))
vd.append(solid(grade('venda',fv,90,12,(.45,.04)),.0022,1))
for q in (0,1): vd.append(solid(grade('pv',lambda u,v,q=q:((.028+.018*q+.020*v)+(u-.5)*.026*(1+.4*v),c.J('neck01')[1]+.080*e+.012*S(v*8+q)+.020*v+.02*q,zp+.005-.24*v*(1-.2*q)),8,30),.002,0))
# ---- braceletes de cobra, tornozeleiras e sandálias ----
for s,(i0,i1),n_ in (('L',(0,1),2.6),('R',(1,2),2.2)):
    a,b=Ja[s][i0],Ja[s][i1]; d=(b-a)/np.linalg.norm(b-a); L=np.linalg.norm(b-a); f1=np.cross(d,[0,1.,0]); f1/=np.linalg.norm(f1); f2=np.cross(d,f1); Xb=co(bd); q=[]
    for k in np.linspace(0,1,60): p=a+d*L*(.42+.42*k); m=np.abs((Xb-p)@d)<.009; rr_=Xb[m]-p; n_r=np.linalg.norm(rr_-np.outer(rr_@d,d),axis=1); R_=np.percentile(n_r[n_r<.085],70)+.0045; A=k*2*pi*n_; q.append(p+(f1*C(A)+f2*S(A))*R_)
    br.append(tubo('cobra',q,[.0030+.0042*min(1,k/14)*(1 if k<54 else 1-.05*(k-54)) for k in range(60)],10)); h=q[-1]; g=q[-1]-q[-3]; g/=np.linalg.norm(g); br.append(bola(h+g*.006,.0088,(.75,.55,1.35),14,g))
pe_=c.peca('pes',lambda q:q[2]<.55*e and not c.braco(q),2); X=co(pe_);N=nor(pe_); w=sm(.30,.55,.75*ruido(X,16,6,3)+.4)[:,None]; n=ruido(X,34,8)[:,None]; k=cor_pele(pe_,PELE,forca=.8); k=k*(1-w)+(ES1*(1-sm(-.2,.6,n))+ES2*sm(-.2,.6,n))*w; k=k*(1-sm(.16,.0,X[:,2])[:,None]*.7)+np.array(PO)*sm(.16,.0,X[:,2])[:,None]*.7; pinta(pe_,k,.5)
san=[]
for s in (1,-1):
    b=X[(s*X[:,0]>0)&(X[:,2]<.03)]; from scipy.spatial import ConvexHull; h=b[ConvexHull(b[:,:2]).vertices][:,:2]; m=h.mean(0); h=m+(h-m)*1.05; n_=len(h); so_=cria('sol',[(*a,-.008) for a in h]+[(*a,.004) for a in h],[tuple(range(n_))[::-1],tuple(range(n_,2*n_))]+[(i,(i+1)%n_,(i+1)%n_+n_,i+n_) for i in range(n_)]); san.append(so_)
    for z0,tl in ((.075,.5),(.125,.15),(.185,-.12),(.245,.12)):
        q=[]; 
        for A in np.linspace(0,2*pi,34)[:-1]:
            zz=z0-tl*.09*C(A)*(z0<.13); m=(s*X[:,0]>0)&(np.abs(X[:,2]-zz)<.009); g=X[m]; o_=np.array([(g[:,0].min()+g[:,0].max())/2,(g[:,1].min()+g[:,1].max())/2]) if z0>.10 else np.array([(g[:,0].min()+g[:,0].max())/2,g[:,1].max()-.055]); an=np.arctan2(g[:,0]-o_[0],-(g[:,1]-o_[1])); w=np.exp(-((np.angle(np.exp(1j*(an-A))))/.22)**2)+1e-9; R_=(w*np.hypot(g[:,0]-o_[0],g[:,1]-o_[1])).sum()/w.sum()+.003; q.append((o_[0]+S(A)*R_,o_[1]-C(A)*R_,zz))
        san.append(tubo('tira',q,.0040,8,True))
# ---- serpentes ----
hd=bvh(r); ce3=np.array([0,c.co[1]+.092*e,c.co[2]+.012*e]); cob=[]; cbs=[]; olh=[]; ling=[]
pals=[((.055,.105,.030),(.24,.25,.065),(.022,.040,.014)),((.11,.075,.030),(.33,.25,.10),(.040,.024,.012)),((.030,.075,.055),(.16,.25,.16),(.012,.028,.022))]
def cobra(p,n,L,R,k):
    d=n.copy(); q=[p-n*.012]; ph=rg.uniform(0,6.3); f1=np.cross(n,[0,0,1.]); f1/=np.linalg.norm(f1)+1e-9; f2=np.cross(n,f1); m=34; ob_=np.array([0,c.co[1]+.06,zp-.05])
    for i in range(m):
        t=i/m; w=f1*S(ph+t*7.5)*.95+f2*C(ph*1.7+t*6)*.60; g=np.array([0,0,-1.])*(1.15*t if n[2]<.55 else .55*t*t)+np.array([0,0,.75])*max(0,t-.72)*2.2; fr=np.array([0,-1.,0])*max(0,t-.6)*(1.6 if n[1]<.3 else -.6); d=d*.80+(n*.32*(1-t)+w*.30+g*.26+fr*.22); d/=np.linalg.norm(d); x=q[-1]+d*L/m
        h=hd.find_nearest(Vector(x),.2)
        if h[0] is not None:
            nn=np.array(h[1]); s_=(x-np.array(h[0]))@nn; 
            if s_<R*1.25: x=x+nn*(R*1.25-s_)
        if x[1]<c.co[1]+.030 and abs(x[0])<.062 and x[2]<c.co[2]+.05: x[0]=np.sign(x[0] or 1)*(.062+.4*(abs(x[0])*.2))
        q.append(x)
    q=np.array(q); s_=np.linspace(0,1,len(q)); raio=R*(.92+.12*S(s_*5))*np.where(s_>.86,np.interp(s_,[.86,.91,1.],[1.,.62,.60]),1); o=tubo('cob',q,list(raio),12); X=co(o); from scipy.spatial import cKDTree; _,ix=cKDTree(q).query(X); tg=np.gradient(q,axis=0); tg/=np.linalg.norm(tg,axis=1)[:,None]; cima=np.array([0,0,1.])-tg*tg[:,2:3]; cima/=np.linalg.norm(cima,axis=1)[:,None]+1e-9; up=((X-q[ix])*cima[ix]).sum(1)/R; a,b,e_=pals[k%3]; seg_=np.sum(np.linalg.norm(np.diff(q,axis=0),axis=1)); dist=ix/len(q)*seg_; ban=S(dist*2*pi/.030+1.5*S(dist*60)); K=np.where((up>.15)[:,None],np.array(a)+(np.array(e_)-np.array(a))*sm(.1,.5,ban)[:,None],np.array(b)); pinta(o,K,.34)
    h=q[-1]; g=tg[-1]*.75+np.array([0,-.35,.05]); g/=np.linalg.norm(g); lado=np.cross(g,[0,0,1.]); lado/=np.linalg.norm(lado); up_=np.cross(lado,g); base=np.stack([lado,up_,g],1)
    H=bola((0,0,0),1.,seg=16); Y=co(H); z=Y[:,2]; w=1.05-.42*sm(.0,1.,z)-.25*sm(-.3,-1.,z)+.16*np.exp(-((z+.25)/.3)**2); Z=np.c_[Y[:,0]*w*R*1.28,Y[:,1]*(.70-.16*sm(.1,1,z))*R*1.10+.10*R*np.exp(-((z-.15)/.25)**2)*(Y[:,1]>0),z*R*2.05]; b_=np.exp(-(((np.abs(Y[:,0])-.52)/.2)**2+((z-.22)/.24)**2))*(Y[:,1]>.1); Z[:,1]+=b_*R*.16; bo=np.abs(Y[:,1]+.16)<.05; Z[:,0]*=1-.05*bo; setco(H,h+g*R*1.35+Z@base.T); K=np.where((Y[:,1]>-.15)[:,None],np.array(a)*1.05,np.array(b)); K=K*(1-.75*np.exp(-((Y[:,1]+.16)/.05)**2)*(z>-.2))[:,None]; pinta(H,K,.3); H.data.polygons.foreach_set('use_smooth',[True]*len(H.data.polygons))
    for s in (1,-1): p_=h+g*R*1.35+base@np.array([s*R*.74,R*.40,R*.50]); ol=bola(p_,R*.215,seg=12); olh.append(ol)
    if k%3!=1: t0=h+g*R*3.3; ling.append(tubo('li',[t0,t0+g*R*1.0-up_*R*.2],[R*.10,R*.07],6)); [ling.append(tubo('li2',[t0+g*R*1.0-up_*R*.2,t0+g*R*1.8+lado*s*R*.42-up_*R*.35],[R*.07,R*.02],5)) for s in (1,-1)]
    cbs.append(H); return [o]
i=0
for lat,m in ((1.35,3),(1.02,7),(.70,10),(.38,11),(.05,9),(-.25,7)):
    for j in range(m):
        t=(j+.5*(i%2))/m*2*pi+lat; n=np.array([S(t)*C(lat),-C(t)*C(lat),S(lat)])
        if n[1]<-.45 and lat<.62: continue
        if lat<.2 and n[1]<-.05: continue
        h=hd.ray_cast(Vector(ce3+n*.4),Vector(-n))[0]
        if h is None: continue
        cob+=cobra(np.array(h),n,rg.uniform(.22,.36)*(1.25 if lat<.5 else 1),.0118*rg.uniform(.85,1.18),i); i+=1
diz('serpentes',i); dia=[tubo('diad',[np.array(hd.ray_cast(Vector((S(t)*.4,ce3[1]-C(t)*.4,c.co[2]+.056*e-.004*C(t))),Vector((-S(t),C(t),0)))[0])+np.array([S(t),-C(t),0])*.005 for t in np.linspace(-1.35,1.35,50)],.0050,10)]; br+=dia
def f_di(u,v): t=(u-.5)*1.5; h=hd.ray_cast(Vector((S(t)*.4,ce3[1]-C(t)*.4,c.co[2]+.056*e)),Vector((-S(t),C(t),0)))[0]; return tuple(np.array(h)+np.array([S(t),-C(t),0])*(.007+.006*v)+np.array([0,0,(.034*(1-(abs(u-.5)*2)**1.6))*v-.004]))
br.append(solid(grade('frontal',f_di,40,8),.0025,1)); gm.append(bola(np.array(f_di(.5,.45))+[0,-.003,0],.0085,(.8,1.2,.6),14,(0,-1,.1)))
# lascas de pedra: a barra do vestido já endureceu
P_,N_=espalha(sa,70,2,lambda X:(X[:,2]<.24)*(.24-X[:,2])); ped=[bola(p+n*.001,rg.uniform(.006,.016),(1.2,.9,.42),8,n) for p,n in zip(P_,N_)]; [setco(o,co(o)+ruido(co(o),160,k_)[:,None]*.003) for k_,o in enumerate(ped)]
tinta('olhoc',12,(.75,.42,.03),.1,cav=0); tinta('lingua',4,(.16,.015,.020),.3,cav=0)
PS=lambda X:(lambda f,l:dict(hips=1-f,ulL=f*l,ulR=f*(1-l)))(np.clip((1.0*e-X[:,2])/.8,0,1)*.60,.5+.5*np.tanh(X[:,0]/.08))
def PB(X):
    o=dict(head=(X[:,2]>zp+.02)*1.); m=X[:,2]<=zp+.02; b=np.zeros(len(X),bool)
    for s in 'LR':
        a,b_,w=Ja[s]; q=1 if s=='L' else -1; k=m&(q*X[:,0]>.17*e)&(np.minimum(dseg(X,a,b_),dseg(X,b_,w))<.075)&(X[:,2]<1.42*e); f=((X-b_)@((w-b_)/np.linalg.norm(w-b_))>0); o['fa'+s]=(k&f)*1.; o['ua'+s]=(k&~f)*1.; b|=k
    m&=~b; o['chest']=(m&(X[:,2]>1.2*e))*1.; o['hips']=(m&(X[:,2]<=1.2*e))*1.; return o
parte(r,7800,2.6,'corpo',(.0015,.004),['pele','escama']); parte(of,1300,2.2,'head',(.0008,.002),['olho']); parte(bd,6400,1.2,'corpo',(.0015,.004),['pele','escama']); parte(pe_,2400,.8,'pernas',(.0015,.004),['pele']); parte(junte('garras',gar),420,1.,'corpo',(.0008,.002),['garra'])
parte(tu,3200,1.1,'tronco',(.004,.008),['linho']); parte(sa,5600,.9,PS,(.005,.010),['linho','avesso','barra']); parte(so,3600,.95,PS,(.005,.010),['linho','avesso','barra']); parte(hm,2600,1.,'tronco',(.002,.004),['manto','mantof']); parte(cd,1500,.7,'capa',(.002,.004),['manto','mantof']); parte(junte('vendas',vd),800,1.,'chest',(.0014,.0028),['linho'])
parte(junte('bronzes',br),4600,1.3,PB,(.0008,.0016),['bronze']); parte(junte('gemas',gm),260,1.,PB,(.0008,.0016),['gema']); parte(cin[0],500,1.,'hips',(.001,.002),['couro']); parte(junte('sandalias',san),1500,.8,'pernas',(.0015,.003),['couro']); parte(junte('cabecinhas',cbs),9000,1.6,'head',(.0008,.0016),['escama']); parte(junte('cobras',cob),10500,1.15,'head',(.0022,.0044),['escama']); parte(junte('olhosc',olh),900,.6,'head',(.0004,.0008),['olhoc']); parte(junte('linguas',ling),500,.6,'head',(.0004,.0008),['lingua']); parte(junte('pedras',ped),900,.8,PS,(.001,.002),['pedra'])
O.remove(tr); assa(c)

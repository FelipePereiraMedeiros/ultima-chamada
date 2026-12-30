from esculpe import *
luz(1.)
D_='macrodetails/'; c=Corpo('mumia',[(D_+'african-female-young',.55),(D_+'african-female-old',.25),(D_+'caucasian-female-old',.20),(D_+'universal-female-young-minmuscle-minweight',.55),(D_+'universal-female-old-averagemuscle-minweight',.45),
 ('cheek/l-cheek-volume-decr',1.),('cheek/r-cheek-volume-decr',1.),('cheek/l-cheek-bones-incr',1.),('cheek/r-cheek-bones-incr',1.),('cheek/l-cheek-inner-decr',.8),('cheek/r-cheek-inner-decr',.8),('nose/nose-volume-decr',.5),('nose/nose-flaring-decr',.5),('mouth/mouth-lowerlip-volume-decr',.5),('mouth/mouth-upperlip-volume-decr',.5),('eyes/l-eye-corner2-up',.45),('eyes/r-eye-corner2-up',.45),('eyes/l-eye-push1-in',.5),('eyes/r-eye-push1-in',.5),('neck/neck-scale-vert-incr',.55),('neck/neck-scale-horiz-decr',.45),('forehead/forehead-temple-decr',.8),('head/head-oval',.5)],1.78)
e=c.e; zp=c.zp; rg=np.random.default_rng(5); PELE=np.array([.105,.060,.034]); OU=np.array([.72,.47,.16])
fo=lambda q:sm(.05,.22,ruido(q*np.array([1,1.2,1]),46,7,3)+.55*np.exp(-(((np.abs(q[:,0])/e-.020)/.036)**2+((q[:,1]/e-.028)/.050)**2))-.40*sm(-.03,-.075,q[:,1]/e)+.10)*(q[:,2]>-.055)  # restos da folha de ouro
def ext(q,X,k,r):
    ax=np.abs(q[:,0])/e; y=q[:,1]/e; f=q[:,2]>-.05; n=ruido(X,180,4,2); k=k*(.75+.55*np.clip(n,-1,1)[:,None]*.5+.25); w=fo(q)[:,None]; k=k*(1-w)+OU*(.85+.15*n[:,None])*w
    d=np.minimum(linha(ax,y,[(.010,-.003),(.022,.0085),(.038,.0095),(.052,.001),(.072,.004)]),linha(ax,y,[(.050,.0005),(.040,-.0075),(.024,-.0075),(.012,-.004)])); g=(np.exp(-(d/.0024)**4)*f)[:,None]; k=k*(1-g)+np.array([.008,.012,.022])*g; d=linha(ax,y,[(.014,.026),(.034,.032),(.058,.022)]); g=(np.exp(-(d/.0022)**4)*f)[:,None]; k=k*(1-g)+np.array([.008,.018,.045])*g; return k,np.where(w[:,0]>.5,.34,r+.12)
def desl(q,X): n=np.abs(ruido(X*np.array([1,1,.6]),130,14,3)); return -.0016*np.exp(-(n/.07)**2)*(1-fo(q))-.004*np.exp(-(((np.abs(q[:,0])/e-.050)/.016)**2+((q[:,1]/e+.040)/.028)**2))+.0009*fo(q)
r=rosto(c,PELE,idade=.6,labio=(.07,.035,.022),olheira=.6,rubor=0,veias=0,pintas=.6,extra=ext,desloc=desl,pescoco=zp-.03,rug=.62); espatula(c,r,0.45); of=olhos(c,iris=(.05,1.0,.85),branco=(.10,.32,.30),pupila=.45,sangue=0)
faixas(r,lambda X,uv:(fo(c.q(X))>.5).astype(int)); tinta('pele',9,cav=.9); tinta('folha',5,None,.34,1,cav=.6); tinta('olho',10,cav=0)
# ---- ataduras: o corpo inteiro enrolado, membro por membro ----
LI=np.array([.40,.325,.205]); bd=c.peca('ataduras',lambda q:q[2]<zp+.035 and not (abs(q[0])<.05*e and q[2]>zp+.03),2); sub(bd,1); X=co(bd);N=nor(bd); Ja={s:eixo_braco(c,s) for s in 'LR'}; Pe={s:(c.J('upperleg01.'+s),c.J('lowerleg01.'+s),c.J('foot.'+s)) for s in 'LR'}
t=np.zeros(len(X)); a_=np.zeros(len(X)); reg=np.zeros(len(X),int)
def eixos(m,a,b,k,passo,incl,sem):
    d=(b-a)/np.linalg.norm(b-a); f1=np.cross(d,[0,1.,0]); f1/=np.linalg.norm(f1); f2=np.cross(d,f1); v=X[m]-a; an=np.arctan2(v@f2,v@f1); t[m]=(v@d+incl*S(an+sem))/passo+an/(2*pi)+sem*3.7; a_[m]=an; reg[m]=k
m=np.ones(len(X),bool); eixos(m,np.array([0,0,1.5*e]),np.array([0,0,.9*e]),0,.044,.030,0)
k_=1
for s in 'LR':
    q=1 if s=='L' else -1; a,b,w=Ja[s]; arm=(q*X[:,0]>.150*e)&(np.minimum(dseg(X,a,b),dseg(X,b,w+ (w-b)*.8))<.10)&(X[:,2]>.70*e); d1=(X-b)@((w-b)/np.linalg.norm(w-b)); d0=(X-a)@((b-a)/np.linalg.norm(b-a)); eixos(arm&(d1<0)&(d0>-.02),a,b,k_,.036,.016,k_); eixos(arm&(d1>=0),b,w,k_+1,.030,.013,k_+1); k_+=2
    h,j,p=Pe[s]; leg=(q*X[:,0]>.0)&(X[:,2]<.86*e)&~((np.abs(X[:,0])>.2*e)&(X[:,2]>.7*e)); eixos(leg&(X[:,2]>j[2]),h,j,k_,.046,.022,k_); eixos(leg&(X[:,2]<=j[2]),j,p,k_+1,.038,.018,k_+1); k_+=2
n1=ruido(X,20,3); t+=.22*n1; fr=t-np.floor(t); idb=np.floor(t)+reg*31; hsh=lambda i,s=0:(S(i*127.1+s*311.7)*43758.5453)%1; h=.0042*fr**.55*sm(1.,.94,fr)+.0009*S(fr*2*pi*3+2*n1)+.0010*ruido(X,55,9,2)*1.; falta=(hsh(idb,2)<.10)&(ruido(X,17,21,2)>.10)|(ruido(X,11,33,3)>.62); fal=falta*(1-1.*((reg==0)&(X[:,2]>1.08*e)&(X[:,1]<.03)))
ded=np.zeros(len(X)); 
for s in 'LR':
    for p,d,f in dedos(c,s): ded=np.maximum(ded,sm(.050,.030,np.linalg.norm(X-p,axis=1)))
fal=np.maximum(fal,ded); infla(bd,lambda P:np.where(fal>.5,.0008,.0052)+h*(1-fal)); tom=(.72+.55*hsh(idb,1))[:,None]*(1-.55*sm(.88,1.,fr)-.45*sm(.10,.0,fr))[:,None]; k=LI*tom*(1+.18*ruido(X,90,6)[:,None]); mn=sm(.10,.50,ruido(X,7,15,3))[:,None]; k=k*(1-.55*mn)+np.array([.17,.095,.045])*.55*mn; y_=sm(.35,.0,X[:,2])[:,None]*.6; k=k*(1-y_)+np.array([.36,.235,.115])*y_; k=k*(1-fal[:,None])+PELE*(.8+.3*ruido(X,120,2)[:,None])*fal[:,None]; pinta(bd,k,.93-.25*fal); FL=fal
fa_=np.array([np.mean([FL[v] for v in p.vertices]) for p in bd.data.polygons]); faixas(bd,lambda X_,uv:(fa_>.5).astype(int)); tinta('faixa',2,cav=.95)
gar=[cone(p-d*.010,p+d*.010+[0,0,-.002],.0042,9,.0010,4) for s in 'LR' for p,d,f in dedos(c,s)]; tinta('unha',5,(.62,.41,.14),.35,1,mancha=((.05,.03,.018),60,.52,.1,.8))
# tiras soltas
sl=[]; bb=bvh(bd)
def tira(p,d,L,w,sem,dob=.4):
    d=np.array(d,float); g=np.array([0,0,-1.]); l=np.cross(d,g); l/=np.linalg.norm(l)+1e-9; q=[np.array(p,float)]; dd=d/np.linalg.norm(d)
    for i in range(26): dd=dd*.80+g*.22+l*.05*S(i*.55+sem); dd/=np.linalg.norm(dd); x=q[-1]+dd*L/26; h_=bb.find_nearest(Vector(x),.06); 
    q=[np.array(p,float)]; dd=d/np.linalg.norm(d)
    for i in range(26):
        dd=dd*.80+g*.22+l*.06*S(i*.55+sem)+d*.02; dd/=np.linalg.norm(dd); x=q[-1]+dd*L/26; h_=bb.find_nearest(Vector(x),.08)
        if h_[0] is not None: nn=np.array(h_[1]); s_=(x-np.array(h_[0]))@nn; x=x+nn*max(0,.010-s_)
        q.append(x)
    q=np.array(q); o=grade('tira',lambda u,v:tuple(q[int(round(v*26))]+l*(u-.5)*w*(1+.10*S(v*9+sem))+np.cross(l,[0,0,1.])*.006*S(v*14+sem+u*2)),5,26); X_=co(o); vv=np.repeat(np.linspace(0,1,27),6); pinta(o,LI*(.55+.55*hsh(sem*3.3))*(1-.35*vv[:,None])*(1+.2*ruido(X_,90,3)[:,None]),.93); solid(o,.0014,0); sl.append(o); fim=q[-1]; d2=q[-1]-q[-3]; d2/=np.linalg.norm(d2); [FIOS.fita([fim-d2*.004+l*(j_-1)*w*.33,fim+d2*.018+l*(j_-1)*w*.36,fim+d2*.036+l*(j_-1)*w*.3],[w*.33]*3,np.cross(l,d2),7,RF,DONO[sem],ao=(.8,1)) for j_ in range(3)]; return q
DONO=['haL','faL','faR','haR','ulR','ulL','chest']; RF=rampa((.24,.185,.11),(.32,.25,.155),.95); LOC=[]
for i,(p,d,L,w) in enumerate(((Ja['L'][2]+[.02,.0,.03],(.7,.25,-.2),.52,.028),(Ja['L'][1]+[.035,.02,0],(.8,.5,-.1),.38,.030),(Ja['R'][1]+[-.04,.02,.03],(-.8,.5,0),.46,.030),(Ja['R'][2]+[-.03,.02,.05],(-.7,.5,-.1),.34,.026),((-.09,-.10,.62*e),(-.3,-.8,0),.40,.034),((.13,.06,.50*e),(.6,.7,0),.34,.032),((.05,.11,1.28*e),(.3,.9,0),.62,.036))): tira(p,d,L,w,i)
# ---- saiote de linho plissado, aberto, com avental dourado ----
tinta('linho',2,(.47,.40,.275),.85,ruido=(8,.2),mancha=((.22,.14,.075),4,.50,.2,.7),barra=(.05,.55,(.30,.20,.10),.85),cav=.9); tinta('avesso',2,(.28,.22,.14),.9,cav=.8)
AZ,TU,VM=(.018,.055,.20),(.030,.32,.30),(.33,.045,.025)
def colar(x):
    x.set_source_rgba(.62,.41,.14,1); x.paint(); n=8; H=[.10,.085,.17,.05,.085,.17,.05,.085,.16]; y=.01; cs=[AZ,TU,VM,TU,AZ,VM,AZ,TU,AZ]
    for i,h_ in enumerate(H):
        m=44 if h_>.12 else 60
        for j in range(m):
            x.set_source_rgba(*(cs[i] if (j+i)%3 else cs[(i+4)%9]),1)
            if h_>.12: x.save(); x.translate((j+.5)/m,y+h_*.5); x.scale(.40/m,h_*.43); x.arc(0,0,1,0,7); x.restore(); x.fill()
            else: x.rectangle((j+.10)/m,y+h_*.10,.80/m,h_*.78); x.fill()
        y+=h_+.004
tinta('ouro',5,(.68,.45,.155),.28,1,ruido=(50,.3,.3),mancha=((.09,.055,.028),18,.54,.15,.7,.75),desg=((.95,.72,.34),.525,.6),cav=.85); tinta('esmalte',5,(.68,.45,.155),.3,1,cav=.8); 
def tin_est(nome,png,rx,ry): # contas de vidro e pedra, engastadas
    tinta(nome,10,(.5,.33,.11),.30,img=(png,rx,ry),imgrug=.22,ruido=(120,.25),mancha=((.10,.062,.03),14,.56,.15,.65),cav=.75)
tin_est('usekh',papel('usekh',colar),1.,1.)
def listra(x):
    x.set_source_rgba(.62,.41,.14,1); x.paint()
    for i in range(12): x.set_source_rgba(*AZ,1); x.rectangle(0,(i+.10)/12,1,.48/12); x.fill()
tin_est('nemes',papel('nemes',listra),1.,1.)
def avental(x):
    x.set_source_rgba(.62,.41,.14,1); x.paint(); 
    for j in range(16):
        for i in range(4): x.set_source_rgba(*(AZ,TU,VM,TU)[(i+j)%4],1); x.save(); x.translate((i+.5+.5*(j%2))/4%1.0,(j+.5)/16); x.scale(.105,.027); x.move_to(-1,-1); x.curve_to(-1,.6,-.4,1,0,1.1); x.curve_to(.4,1,1,.6,1,-1); x.close_path(); x.restore(); x.fill()
tin_est('penas',papel('penas',avental),1.,1.)
tr=colide(sub(c.peca('corpo',lambda q:True,0,'t'),1)); zc=1.00*e; qd=copia(bd,'qd'); apaga(qd,np.abs(co(qd)[:,0])>.185*e); ce,rr=contorno(qd,zc,.02); sa=saia('saiote',qd,zc,lambda t:zc-.16*e-.10*max(0,C(t)),lambda t:.10+.04*max(0,-C(t)),lambda v:.55+.35*v,46,.0085,300,70,.012,.8); pano(sa,24,[1. if k<301 else 0 for k in range(301*71)],dobra=.5,massa=.3,coli=.006); rasga(sa,300,70,.10,6); solid(sa,.0028,0,1)
yb=ce[1]-rr(0)-.020; av=grade('avental',lambda u,v:((u-.5)*(.085+.055*v),yb-.006-.030*v+.010*C((u-.5)*pi)*-1+.004*S(v*20)*0,zc+.030-.52*e*v),20,50); solid(av,.005,1); ou=[]; ou.append(tubo('fr',[((u_-.5)*2*(.0425+.0275*v_),yb-.009-.030*v_,zc+.030-.52*e*v_) for u_,v_ in [(0,v) for v in np.linspace(0,1,14)]+[(1,v) for v in np.linspace(1,0,14)]],.0042,8)); 
for i in range(7): x_=-.062+.0207*i; ou.append(tubo('pg',[(x_,yb-.040,zc+.030-.52*e),(x_,yb-.041,zc+.012-.52*e),(x_,yb-.041,zc-.004-.52*e)],[.0016,.0050,.0008],8))
ou.append(solid(grade('cinta',lambda u,v:(lambda t:(ce[0]+S(t)*(rr(t)+.017),ce[1]-C(t)*(rr(t)+.017),zc-.008+.040*v+.008*C(t)))(u*2*pi),120,6),.004,1))
# colar usekh largo sobre os ombros
bc=bvh(bd); y0=c.J('neck01')[1]
def fu(u,v): t=-pi+.02+u*(2*pi-.04); R_=.062+.140*v; x=S(t)*R_*1.10*e; y=y0-C(t)*R_*.92*e; h=bc.ray_cast(Vector((x,y,2.4)),Vector((0,0,-1)))[0]; zt=zp-.012-.50*v*.14*e-.035*v*max(0,C(t)); z=max((h.z+.008) if h else -9,zt) if v<.85 else (h.z+.008 if h and h.z>zt-.05 else zt); return (x,y,z)
us=grade('usekh',fu,150,30); liso(us,8); infla(us,.003); solid(us,.005,1); X_=co(us)
ou+= [tubo('bo',[np.array(fu(u,1.))+[0,0,.004] for u in np.linspace(0,1,90)],.0045,8)]
sc_=[]; p=np.array([0,ray(bvh(us,bd),0,1.335*e,-.12)-.010,1.335*e]) # escaravelho alado no peito
sc_.append(bola(p+[0,-.004,-.003],.0175,(.92,.60,1.18),20)); sc_.append(bola(p+[0,-.004,.0195],.0095,(1.15,.75,.75),16)); ou.append(tubo('md',[p+[0,-.014,.014],p+[0,-.0145,-.005],p+[0,-.011,-.022]],.0012,6)); ou.append(anel(p+[0,.002,.040],.0115,.0030,22)); ou.append(bola(p+[0,.002,.040],.0095,(1,.5,1),14))
for s in (1,-1):
    for k_ in range(3): ou.append(tubo('pt',[p+[s*.012,.0,.010-.012*k_],p+[s*.024,-.004,.018-.018*k_],p+[s*.028,-.002,.030-.026*k_]],[.0024,.0020,.0012],6))
    for k_ in range(6): a0=.15+.19*k_; L=.085-.007*k_; ou.append(tubo('asa',[p+[s*.014,.002,.004],p+[s*(.014+L*.6*C(a0*.5)),.002+.020*(L*.6),.004+L*.55*S(a0)-.010*k_+.012],p+[s*(.014+L*C(a0*.5)),.006,.004+L*.75*S(a0)-.014*k_+.010]],[.0030,.0052,.0016],7))
# selos de barro partidos, pendurados por cordões
se=[]; co_=[]
for i,(t_,L) in enumerate(((-.95,.16),(-.55,.24),(.60,.19),(1.0,.13),(2.4,.2),(-2.5,.18))):
    a=np.array(fu((t_+pi-.02)/(2*pi-.04),1.)); p=a+np.array([S(t_)*.015,-C(t_)*.020,-L]); h=bc.ray_cast(Vector((p[0]*3,y0-C(t_)*.6,p[2])),Vector((-p[0]*2,C(t_)*.6,0)).normalized())[0]; 
    if h: d_=np.array([S(t_),-C(t_),0]); p=np.array(h)+d_*.014
    co_.append(tubo('cd',[a,(a+p)/2+np.array([S(t_),-C(t_),0])*.010,p+[0,0,.016]],.0016,5)); o=bola(p,.0205,(1,.80,.40),18,(S(t_),-C(t_),0)); setco(o,co(o)+ruido(co(o),90,i)[:,None]*.0022); X_=co(o); apaga(o,((X_-p)@np.array([C(t_)*.7,S(t_)*.7,.7]))>.0085+.004*ruido(X_,140,i+3)); fecha(o); se.append(o)
tinta('barro',9,(.20,.095,.050),.9,ruido=(80,.4),desg=((.34,.19,.11),.53,.6),cav=.9); tinta('cordao',2,(.16,.11,.06),.9)
# ---- nemes com serpente e abutre ----
hd=bvh(r); cy=c.co[1]+.090*e; ch=np.array([0,cy,c.co[2]+.012*e])
def cas_(t,fi,f): d=np.array([S(t)*C(fi),-C(t)*C(fi),S(fi)]); h=hd.ray_cast(Vector(ch+d*.4),Vector(-d))[0]; return (np.array(h) if h else ch+d*.09)+d*f
def f_ne(u,v): # coifa: da testa às abas, cobrindo a nuca
    t=(u-.5)*2*pi; lim=np.interp(abs(t),[0,.6,1.15,1.6,2.2,pi],[.50,.44,.16,-.35,-.75,-.80]); fi=pi/2-(pi/2-lim)*v; p=cas_(t,fi,.012+.010*S(v*pi*.5)); return tuple(p)
ne=grade('coifa',f_ne,150,50); X_=co(ne); u_=np.tile(np.linspace(0,1,151),51); v_=np.repeat(np.linspace(0,1,51),151); infla(ne,lambda P:.0016*S(v_*2*pi*11)); 
nl=[]
for s in (1,-1): # abas que caem sobre os ombros até o peito
    def f_ab(u,v,s=s): k=v**.9; x=s*(.074+.048*u+.030*S(min(1,v*1.7)*pi*.5)*(.3+u)-.040*u*max(0,v-.55)); z=c.co[2]+.030*e-(.375*e)*v+.018*u*(1-v); y=cy-.030-.095*k*(1-.35*u)+.030*u; hh=bvh_us.ray_cast(Vector((x,-1,z)),Vector((0,1,0)))[0]; y=min(y,hh.y-.008) if hh else y; return (x*e,y-.0015*S(v*2*pi*15),z)
    bvh_us=bvh(us,bd,r); o=grade('aba',f_ab,16,110); liso(o,2,.4); solid(o,.006,0); nl.append(o)
def f_tr(u,v): t=pi+(u-.5)*1.7*(1-.55*v); p=np.array([S(t)*.085*(1-.45*v),cy-C(t)*.092+.020*S(v*pi)-.02*v,c.co[2]-.030*e-.30*e*v]); return tuple(p+[0,.0016*S(v*2*pi*13),0])
nl.append(solid(grade('rabicho',f_tr,24,90),.006,0)); solid(ne,.004,1); nm=junte('nemes',[ne,*nl])
ou.append(tubo('fronte',[np.array(cas_(t,np.interp(abs(t),[0,.6,1.15,1.6],[.47,.41,.13,-.35]),.018)) for t in np.linspace(-1.6,1.6,60)],.0062,10))
p=np.array(cas_(0,.55,.020)); q=[p+np.array([0,-.030*S(a*1.2)-.010*a,.052*a+.018*S(a*3.1)]) for a in np.linspace(-.35,1.35,26)]; ur=[tubo('naja',q,[.0062+.0135*np.exp(-((k-15)/4.6)**2)+(.0015 if k<20 else 0) for k in range(26)],14)]; X_=co(ur[0]); m=q[15]; w_=np.exp(-((X_[:,2]-m[2])/.022)**2); X_[:,1]=X_[:,1]*(1-.55*w_)+.55*w_*np.interp(X_[:,2],[a[2] for a in q],[a[1] for a in q]); setco(ur[0],X_); hq=q[-1]; ur.append(bola(hq+[0,-.008,.002],.0095,(.85,1.45,.72),16)); ou+=ur; gm=[bola(hq+[s*.0062,-.013,.004],.0026,seg=8) for s in (1,-1)]+[bola(m+[0,-.0085,0],.0062,(.8,.5,1.5),12)]; tinta('gema',12,(.03,.75,.62),.1,cav=0)
# braceletes e tornozeleiras
Xb=co(bd)
def bracel(a,b,t0,t1,f=.006):
    d=(b-a)/np.linalg.norm(b-a); L=np.linalg.norm(b-a); f1=np.cross(d,[0,1.,0]); f1/=np.linalg.norm(f1); f2=np.cross(d,f1); pr=[]
    for t_ in (t0,t1): p_=a+d*L*t_; m=np.abs((Xb-p_)@d)<.008; rr_=Xb[m]-p_; rr_=rr_-np.outer(rr_@d,d); n_=np.linalg.norm(rr_,axis=1); ok=n_<.10; ce_=rr_[ok].mean(0); pr.append((p_+ce_,np.percentile(np.linalg.norm(rr_[ok]-ce_,axis=1),88)+f))
    o=grade('br',lambda u,v:tuple((pr[0][0]*(1-v)+pr[1][0]*v)+(f1*C(u*2*pi)+f2*S(u*2*pi))*(pr[0][1]*(1-v)+pr[1][1]*v)),44,8); return solid(o,.0035,1),[anel(pr[k][0],pr[k][1]+.002,.0032,40,d) for k in (0,1)]
bj=[]
for a,b,t0,t1 in ((Ja['L'][1],Ja['L'][2],.62,.88),(Ja['R'][1],Ja['R'][2],.66,.90),(Ja['L'][0],Ja['L'][1],.42,.56),(Ja['R'][0],Ja['R'][1],.42,.56),(Pe['L'][1],Pe['L'][2],.74,.90),(Pe['R'][1],Pe['R'][2],.74,.90)): o,an_=bracel(a,b,t0,t1); bj.append(junte('br',[o]+list(an_)))
PH=lambda X:dict(head=sm(zp-.10,zp+.03,X[:,2]),chest=1-sm(zp-.10,zp+.03,X[:,2])); PS=lambda X:(lambda f,l:dict(hips=1-f,ulL=f*l,ulR=f*(1-l)))(np.clip((1.0*e-X[:,2])/.8,0,1)*.60,.5+.5*np.tanh(X[:,0]/.08))
def PO(X):
    o=dict(head=(X[:,2]>zp+.05)*1.); m=X[:,2]<=zp+.05; b=np.zeros(len(X),bool)
    for s in 'LR':
        a,b_,w=Ja[s]; q=1 if s=='L' else -1; k=m&(q*X[:,0]>.18*e)&(np.minimum(dseg(X,a,b_),dseg(X,b_,w))<.085)&(X[:,2]<1.40*e); f=((X-b_)@((w-b_)/np.linalg.norm(w-b_))>0); o['fa'+s]=(k&f)*1.; o['ua'+s]=(k&~f)*1.; b|=k; k=m&~b&(q*X[:,0]>0)&(X[:,2]<.40*e); o['ll'+s]=k*1.; b|=k
    m&=~b; o['chest']=(m&(X[:,2]>1.12*e))*1.; o['hips']=(m&(X[:,2]<=1.12*e))*1.; return o
FIOS.w=[('corpo' if w=='fim' else w) for w in FIOS.w]
parte(r,7800,2.6,'corpo',(.0015,.004),['pele','folha'],leve=.72); parte(of,1300,2.2,'head',(.0008,.002),['olho'],leve=.8); parte(bd,13500,1.35,'corpo',(.002,.005),['faixa','pele']); parte(junte('unhas',gar),320,1.,'corpo',(.0008,.002),['unha']); [parte(o_,220,.8,DONO[i_],(.001,.002),['faixa']) for i_,o_ in enumerate(sl)]; parte(sa,4600,.9,PS,(.0016,.0032),['linho','avesso']); parte(av,420,1.3,'hips',(.0016,.0032),['penas']); parte(us,1800,1.4,'chest',(.002,.004),['usekh']); parte(nm,5200,1.4,PH,(.0018,.0036),['nemes']); parte(junte('ouro',ou),6200,1.2,PO,(.0008,.0016),['ouro']); parte(junte('escaravelho',sc_),420,1.3,'chest',(.0008,.0016),['gema2']) if False else None
tinta('lapis',10,(.020,.10,.24),.14,cav=.4); parte(junte('escaravelho',sc_),420,1.3,'chest',(.0008,.0016),['lapis']); parte(junte('gemas',gm),200,.8,'head',(.0006,.0012),['gema']); [parte(o_,[620,300,300][i_//2],1.,q_,(.001,.002),['ouro']) for i_,(o_,q_) in enumerate(zip(bj,['faL','faR','uaL','uaR','llL','llR']))]; parte(junte('selos',se),700,1.,'chest',(.001,.002),['barro']); parte(junte('cordoes',co_),200,.6,'chest',(.0006,.0012),['cordao'])
O.remove(tr); assa(c)

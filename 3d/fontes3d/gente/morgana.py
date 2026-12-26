from roupas import *
D_='macrodetails/'; c=Corpo('morgana',[(D_+'caucasian-female-young',.72),(D_+'caucasian-female-old',.28),(D_+'universal-female-young-averagemuscle-minweight',.8),(D_+'universal-female-young-maxmuscle-minweight',.2),
 ('cheek/l-cheek-bones-incr',.95),('cheek/r-cheek-bones-incr',.95),('cheek/l-cheek-volume-decr',.7),('cheek/r-cheek-volume-decr',.7),('head/head-scale-vert-incr',.2),('chin/chin-triangle',.45),('chin/chin-prominent-incr',.35),('nose/nose-hump-incr',.30),('nose/nose-scale-horiz-decr',.45),('nose/nose-scale-vert-incr',.25),('eyes/l-eye-corner2-up',.8),('eyes/r-eye-corner2-up',.8),('eyebrows/eyebrows-angle-up',.0),('expression/units/caucasian/eyebrows-left-extern-up',.6),('expression/units/caucasian/eyebrows-right-extern-up',.6),('expression/units/caucasian/eyebrows-left-down',.35),('expression/units/caucasian/eyebrows-right-down',.2),('mouth/mouth-lowerlip-volume-incr',.3),('neck/neck-scale-vert-incr',.45)],1.79)
e=c.e; zp=c.zp; rg=np.random.default_rng(3); PELE=(.44,.285,.215); VR=np.array([.05,.62,.34])
def ext(q,X,k,r):
    ax=np.abs(q[:,0])/e; y=q[:,1]/e; f=q[:,2]>-.055; n=ruido(X,90,4,3)
    w=np.exp(-((y-.004-.10*np.maximum(0,ax-.03)**1.2)/(.0125+.10*np.maximum(0,ax-.03)))**4)*sm(.078,.060,ax)*f*np.clip(.85+.5*n,0,1); w=(w*.88)[:,None]; k=k*(1-w)+np.array([.012,.030,.028])*w # faixa de tinta nos olhos
    for x0,z0,z1 in ((0,-.093,-.118),(.010,-.095,-.112)): w=(np.exp(-((ax-x0)/.0022)**2)*sm(z1,z1+.003,y)*sm(z0,z0-.003,y)*f*.9)[:,None]; k=k*(1-w)+np.array([.012,.030,.028])*w
    d=np.minimum(np.hypot(ax,(y-.047)),9); w=np.maximum(np.exp(-((np.hypot(ax,y-.045)-.0068)/.0010)**2),np.exp(-(np.hypot(ax-.0135,(y-.0465))/.0018)**2)); w=np.maximum(w,np.exp(-(np.hypot(ax-.0195,(y-.050))/.0014)**2)); w=(w*f)[:,None]; k=k*(1-w)+VR*w; return k,r
r=rosto(c,PELE,idade=.16,labio=(.075,.012,.022),olheira=.5,rubor=.3,veias=.12,pintas=.35,extra=ext,pescoco=zp-.03,rug=.43)
of=olhos(c,iris=(.05,.42,.20),branco=(.50,.47,.42),sangue=.3,pupila=.8); hb=rampa((.008,.007,.008)); sobrancelha(c,r,hb,n=36,alt=.0150,arco=.0078,esp=.85,comp=.0115,ang0=7); cilios(c,r,hb,.0100,15)
cab=lambda q:(q[:,1]>.060*e-.75*np.maximum(0,np.abs(q[:,0])-.026)+.0*q[:,2])&((q[:,1]>.030)|(np.abs(q[:,0])>.06))&((q[:,1]>.0)|(q[:,2]<-.085))&(q[:,1]>-.095)
casco=couro_cabeludo(c,r,cab,(.012,.011,.012),.004)
tinta('pele',16,cav=.65); tinta('olho',10,cav=0); tinta('casco',1,cav=.3); tinta('unha',9,(.012,.014,.014),.18)
# feitiços roubados, escritos na pele
def runas(x):
    import random; random.seed(21); x.set_line_cap(cr.LINE_CAP_ROUND)
    for j in range(9):
        y=(j+.5)/9
        for i in range(7):
            cx=(i+.5)/7; s=.040; x.set_line_width(.0095); x.set_source_rgba(.05,.62,.34,1); p=[(cx+s*a,y+s*b) for a in (-.8,0,.8) for b in (-1,0,1)]; q=random.sample(range(9),4); x.move_to(*p[q[0]]); [x.line_to(*p[k]) for k in q[1:]]; x.stroke()
            if random.random()<.45: x.arc(*p[random.randrange(9)],s*.45,0,7); x.stroke()
            if random.random()<.4: x.arc(*p[random.randrange(9)],s*.16,0,7); x.fill()
        x.set_line_width(.0035); x.move_to(0,(j+1)/9); x.line_to(1,(j+1)/9); x.stroke()
br=c.peca('bracos',lambda q:(c.braco(q) or q[2]>1.22*e) and q[2]<zp+.02,2); X=co(br); k=cor_pele(br,PELE,forca=.6); 
for s in 'LR':
    for p,d,f in dedos(c,s): m=np.exp(-(np.linalg.norm(X-p,axis=1)/.040)**2)[:,None]; k=k*(1-m*.85)+np.array([.014,.026,.026])*m*.85 # dedos enegrecidos de tanto mexer com brasa e tinta
    a,b,w=eixo_braco(c,s)
pinta(br,k,.46); uvcil(br,c); tinta('tatu',16,img=(papel('runas',runas),1/.36,1/.36),imgrug=.4,cav=.65)
Ja={s:eixo_braco(c,s) for s in 'LR'}
def emruna(X):
    o=np.zeros(len(X),int)
    for s in 'LR': a,b,w=Ja[s]; q=1 if s=='L' else -1; d=(w-b)/np.linalg.norm(w-b); d1=(b-a)/np.linalg.norm(b-a); o|=((q*X[:,0]>.15*e)&((X-a)@d1>.09)&((X-w)@d<-.012)).astype(int)
    return o
faixas(br,lambda X,uv:emruna(X)); gar=[cone(p-d*.010,p+d*.024+[0,0,-.006],.0045,9,.0005,5,(0,0,.002)) for s in 'LR' for p,d,f in dedos(c,s)]
# ---- vestido de veludo verde-negro ----
vd=(.012,.034,.030)
def fios_(x):
    x.set_line_width(.010)
    for i in range(4):
        for j in range(4):
            cx,cy=(i+.5*(j%2))/4,(j+.5)/4
            for ox in (0,1):
                x.set_source_rgba(.33,.25,.105,1); x.move_to(cx+ox,cy-.11); x.curve_to(cx+ox+.09,cy-.04,cx+ox+.05,cy+.05,cx+ox,cy+.12); x.curve_to(cx+ox-.05,cy+.05,cx+ox-.09,cy-.04,cx+ox,cy-.11); x.stroke(); x.move_to(cx+ox,cy-.05); x.line_to(cx+ox,cy+.12); x.stroke(); [ (x.move_to(cx+ox,cy+.0+.03*k),x.line_to(cx+ox+m*.045,cy-.03+.03*k),x.stroke()) for k in range(3) for m in (1,-1)]
tinta('veludo',3,vd,.72,ruido=(9,.35),img=(papel('ramo',fios_),6,6),imgmet=1,imgrug=.4,barra=(.02,.45,(.045,.040,.028),.8),cav=.8); tinta('liso',3,(.010,.022,.020),.75,ruido=(12,.35),barra=(.02,.45,(.045,.040,.028),.8)); tinta('forro',13,(.050,.012,.045),.42,ruido=(12,.3),barra=(.02,.4,(.03,.026,.02),.7)); tinta('ouro',5,(.42,.30,.115),.36,1,ruido=(60,.35,.3),mancha=((.06,.045,.025),22,.53,.18,.75),cav=.85); tinta('couro',4,(.030,.020,.014),.5,ruido=(26,.4),desg=((.13,.085,.05),.52,.8)); tinta('chifre',9,(.145,.098,.058),.55,ruido=(26,.45),mancha=((.050,.032,.020),12,.48,.2,.75),desg=((.42,.34,.235),.525,.85),cav=.8); tinta('gema',12,(.05,.72,.36),.1,cav=0); tinta('osso',9,(.44,.37,.25),.5,ruido=(50,.3),cav=.85); tinta('pagina',2,(.38,.30,.18),.9,ruido=(300,.4)); tinta('corda',2,(.10,.075,.045),.9)
tr=colide(sub(c.peca('corpo',lambda q:True,0,'t'),1)); 
cp=tronco(c,'corpete',1.0,1.43,.006,3,6,False); X=co(cp); apaga(cp,(X[:,1]<.02)&(X[:,2]>1.30*e+.55*np.abs(X[:,0]))|(X[:,2]>1.415*e)); uvcil(cp,c,.13); d_=co(cp); infla(cp,lambda X:.0020*np.maximum(0,C(np.arctan2(X[:,0],-X[:,1])*7))**10); colide(cp,.004)
zc=1.02*e; ce,rr=contorno(cp,zc+.01); sa=saia('saia',cp,zc,lambda t:zc-.018+.30*max(0,-C(t-.62))**2,lambda t:.15+.34*max(0,-C(t))**1.5+.05*abs(S(t)),lambda v:.02+.30*sm(.18,.55,v),9,.014,210,96,.006,1.05,giro=.62,tras=.10)
X=co(sa); X[:,2]=np.maximum(X[:,2],.012); setco(sa,X); chao=caixa((0,0,-.02),(4,4,.04)); colide(chao,.002); pano(sa,40,[1. if k<211 else 0 for k in range(len(sa.data.vertices))],dobra=.7,massa=.42,coli=.006); rasga(sa,210,96,.045,5); uvs=sa.data.uv_layers['uv'].data; um=max(l.uv[0] for l in uvs); solid(sa,.0035,0,1); faixas(sa,lambda X,uv:np.where((uv[:,0]<.018)|(uv[:,0]>um-.018),2,np.array([p.material_index for p in sa.data.polygons])))
pn=c.peca('pernas',lambda q:q[2]<1.0*e and not c.braco(q),1); pinta(pn,cor_pele(pn,PELE,forca=.6),.46); bot=botas(c,.42,folga=.004,sola=.005,salto=.040,dobras=.0032); 
# corpete: espinha dourada, colar de ossos de corvo
bc=bvh(cp,br); ou=[]; 
for i in range(9): z=(1.04+.028*i)*e; y=ray(bc,0,z,-.12); w=.018+.010*abs(S(i*1.2)); ou.append(tubo('esp',[(-w,ray(bc,-w,z+.010,-.1)-.004,z+.010),(-w*.4,y-.005,z+.002),(0,y-.007,z-.004),(w*.4,y-.005,z+.002),(w,ray(bc,w,z+.010,-.1)-.004,z+.010)],[.0014,.0028,.0040,.0028,.0014],8))
gm=[bola((0,ray(bc,0,1.31*e,-.12)-.004,1.31*e),.0115,(.8,1.25,.6),16,(0,-1,0))]; ou.append(anel((0,ray(bc,0,1.31*e,-.12)-.003,1.31*e),.0125,.0024,24,(0,1,0),(.85,1.3)))
os_=[]
for t in np.linspace(-1,1,17): x=.080*t; z=zp-.028-.050*(1-t*t)**.7; y=ray(bc,x,z,-.06); p=np.array([x,y-.006,z]); L=.022+.030*(1-abs(t)); os_.append(tubo('osso',[p,p+[0,-.004,-L*.15],p+[.002*t,-.003,-L*.5],p+[.003*t,-.001,-L*.92],p+[.003*t,-.001,-L]],[.0022,.0038,.0024,.0036,.0014],8))
# cinto de livrinhos e frascos roubados
cin=[]; it=[]; pg=[]
for dz,rr2 in ((0,.004),(.016,.007)): cin.append(tubo('ci',[(ce[0]+S(a)*(rr(a)+rr2+.006),ce[1]-C(a)*(rr(a)+rr2+.006),zc+.004+dz+.016*S(a+1)) for a in np.linspace(0,2*pi,70)[:-1]],.0062,8,True))
for i,(t,h,w) in enumerate(((-.95,.075,.052),(-.45,.060,.044),(-1.55,.085,.058),(1.75,.066,.050),(2.3,.078,.054))):
    R_=np.array(Matrix.Rotation(t+.15*S(i),3,'Z')@Matrix.Rotation(.12*C(i*2),3,'Y')); p=np.array([ce[0]+S(t)*(rr(t)+.038+.02*(abs(t)>1)),ce[1]-C(t)*(rr(t)+.038),zc-.060-h*.5-.03*S(i*2)]); it+=[caixa(p+R_@np.array([0,s*.0115,0]),(w,.003,h),.0012,R_) for s in (1,-1)]+[caixa(p+R_@np.array([-w*.5,0,0]),(.004,.026,h),.0018,R_)]; pg.append(caixa(p+R_@np.array([.002,0,0]),(w-.006,.020,h-.006),.0008,R_)); ou+=corrente([(ce[0]+S(t)*(rr(t)+.012),ce[1]-C(t)*(rr(t)+.012),zc),p+[0,0,h*.5]],.010,.0012); ou.append(caixa(p+R_@np.array([w*.42,-.0135,0]),(.010,.002,.012),.0008,R_)); ou.append(anel(p+R_@np.array([0,-.0135,0]),.009,.0011,18,R_@np.array([0,1.,0])))
fr=[]
for i,t in enumerate((.35,.75,1.2)): p=np.array([ce[0]+S(t)*(rr(t)+.026),ce[1]-C(t)*(rr(t)+.026),zc-.050-.018*i]); gm.append(tubo('fr',[p+[0,0,-.022],p+[0,0,-.020],p+[0,0,.008],p+[0,0,.014]],[.004,.0095,.0095,.004],12)); it.append(tubo('ro',[p+[0,0,.014],p+[0,0,.026]],[.0045,.0052],8)); ou+=corrente([(ce[0]+S(t)*(rr(t)+.012),ce[1]-C(t)*(rr(t)+.012),zc),p+[0,0,.026]],.008,.0010)
# braceletes
for s in 'LR':
    a,b,w=Ja[s]; d=(w-b)/np.linalg.norm(w-b); d1=(b-a)/np.linalg.norm(b-a); q=1 if s=='L' else -1; Xb=co(br)
    def raio(o_,d_): m=np.abs((Xb-o_)@d_)<.008; r_=Xb[m]-o_; r_=r_-np.outer(r_@d_,d_); n_=np.linalg.norm(r_,axis=1); return n_[n_<.08].max(),r_[n_<.08].mean(0)
    for k,(o_,d_) in enumerate(((w-d*.018,d),(w-d*.030,d),(a+d1*.075,d1))): R_,m_=raio(o_,d_); ou.append(anel(o_+m_,R_+.0022,.0030 if k<2 else .0048,34,d_)) 
# ---- manto de corvo ----
es=esclavina(c,'mantelete',junte('ap',[copia(cp,'x1'),copia(br,'x2')]),.235,.42,.072,130,30,.50,26,1.4,.4); O.remove(O['ap']); pinta(es,np.tile([.010,.014,.015],(len(es.data.vertices),1)),.8); tinta('mantelete',1,cav=.4); solid(es,.003,0)
p1,p2,p3=rampa((.006,.007,.009),(.016,.042,.044),.5),rampa((.005,.006,.008),(.026,.018,.050),.48),rampa((.010,.010,.012),(.036,.038,.042),.6)
X0=co(es); P_,N_=espalha(es,760 if not RAP else 300,3,lambda X:1.); y0=c.J('neck01')[1]; od=np.argsort(P_[:,2])
for i in od:
    p,n=P_[i],N_[i]; 
    if n@(p-np.array([0,y0,p[2]-.1]))<0: n=-n
    o_=np.array([p[0],p[1]-y0,0]); o_/=np.linalg.norm(o_)+1e-9; d=o_*.45+np.array([0,0,-1.]); d-=n*(d@n)*.85; d/=np.linalg.norm(d); d+=rg.normal(size=3)*.12; L=.088*rg.uniform(.75,1.3)*(1+.5*(zp-.02-p[2]>.12)); w=L*.36; q=[p+n*.002]; dd=d+n*.22; 
    for k in range(3): q.append(q[-1]+dd/np.linalg.norm(dd)*L/3); dd=dd+np.array([0,0,-.12])-n*.10
    FIOS.fita(q,[w*.8,w,w,w*.85],n+rg.normal(size=3)*.16,14,(p1,p1,p2,p3)[rg.integers(4)],'corpo-' if abs(p[0])<.15 else 'corpo',ao=(.4,1),curva=.35,var=.3)
for lay,(m,L0,inc) in enumerate(((30,.215,.42),(26,.165,.65),(22,.12,.9))): # gola em leque
    for i in range(m):
        t=pi+(i/(m-1)-.5)*2*2.05; e_=abs(t-pi)/2.05; o_=np.array([S(t),-C(t),0]); p=np.array([S(t)*.088*e,y0-C(t)*.076*e,zp-.030-.022*e_]); L=L0*(1-.38*e_**2)*rg.uniform(.9,1.1); dd=np.array([0,0,1.])+o_*inc*.55; q=[p]; 
        for k in range(4): q.append(q[-1]+dd/np.linalg.norm(dd)*L/4); dd=dd+o_*.16*inc
        FIOS.fita(q,[L*.20,L*.27,L*.28,L*.27,L*.22],-o_+rg.normal(size=3)*.12,14,(p1,p2,p1,p3)[rg.integers(4)],'chest',ao=(.45,1),curva=.2,var=.3)
for s in (1,-1): # duas asas que caem nas costas
    for i in range(60 if not RAP else 30): v=i/60; p=np.array([s*(.105+.03*S(i*2.4)+.02*v),y0+.115+.10*v,1.30*e-.62*v*e]); L=.15; FIOS.fita([p,p+[s*.010,.012,-L*.5],p+[s*.016,.016,-L]],[.040,.052,.044],(s*.25,1,.1),14,(p1,p2,p1)[i%3],'capa',ao=(.5,1),curva=.3,var=.3)
# ---- galhada ----
hd=bvh(r,casco); gl=[]; zk=c.co[2]+.078*e; cy=c.co[1]+.092*e
def cir(t,f=.0,z=0): h=hd.ray_cast(Vector((S(t)*.4,cy-C(t)*.4,zk+z)),Vector((-S(t),C(t),0)))[0]; return np.array(h)+np.array([S(t),-C(t),0])*f
def ramo(p,d,L,R,curva,n=9,fim=.12): 
    q=[np.array(p,float)]; d=np.array(d,float); d/=np.linalg.norm(d)
    for k in range(n): q.append(q[-1]+d*L/n); d=d+np.array(curva)/n; d/=np.linalg.norm(d)
    q=np.array(q); gl.append(tubo('gal',q,[R*(1-(1-fim)*(k/n)**1.2) for k in range(n+1)],12)); return q
for s in (1,-1):
    p=cir(s*.80,-.004,.012); g=ramo(p,(s*.75,-.05,1),.40,.0125,(s*-.9,.65,1.1),14,.30); ramo(g[3],(s*.55,-.85,.55),.115,.0085,(0,-.3,1.4)); ramo(g[7],(s*.95,-.35,.55),.150,.0085,(s*-.5,-.2,1.6)); ramo(g[10],(s*.85,.35,.7),.130,.0075,(s*-.3,.2,1.2)); ramo(g[12],(s*-.35,-.35,1),.095,.0062,(0,0,.8)); gl.append(tubo('roseta',[p+np.array([C(a)*.0155,S(a)*.0155*.8,.006+.003*S(a*5)]) for a in np.linspace(0,2*pi,20)[:-1]],.0045,7,True))
    for k,(i,L) in enumerate(((5,.055),(9,.075))): q=g[i]; ou+=corrente([q-[0,0,.010],q-[0,0,.010+L]],.0075,.0009); (gm if k else os_).append(tubo('pd',[q-[0,0,.010+L],q-[0,0,.018+L],q-[0,0,.034+L]],[.0015,.0050,.0006],7))
ou.append(tubo('tiara',[cir(t,.007,-.010-.016*max(0,C(t))**8) for t in np.linspace(0,2*pi,64)[:-1]],.0036,8,True)); ou.append(tubo('tiara2',[cir(t,.007,-.002-.010*max(0,C(t))**8) for t in np.linspace(0,2*pi,64)[:-1]],.0022,8,True)); gm.append(bola(cir(0,.010,-.020),.0088,(.75,1.3,.6),14,(0,-1,.2)))
# ---- cabelo negro com uma mecha branca ----
k1,k2,kb=rampa((.007,.007,.009),(.028,.030,.038),.30),rampa((.010,.009,.012),(.045,.046,.060),.32),rampa((.30,.29,.28),(.58,.57,.55),.40)
ob=(bvh(r,casco),bvh(es)); n0=FIOS.k; cabelo_liso(c,casco,760 if not RAP else 280,lambda q:.60 if q[1]>-.0 else .42,[k1,k1,k2],ob,.0185,6,risca=.012,zc=.045,tras=.62,vol=.009,onda=.13,seg=10,lado=.65,fren=.22,folga=.006)
for i in range(16): p0=cir(.42+.02*S(i*3),.004,-.012+.022*(i/16)); pts,N=anda(p0,(.6,-.2,.2),.58,11,lambda P,d,t:d*.4+np.array([.30*(t<.15)-.05,(-.10 if t<.3 else -.02),-1.])*.6,ob,.009+.004*rg.random(),.35); FIOS.fita(pts,[.012]+[.015]*8+[.012,.009,.006],N,7,kb,'cabelo',ao=(.7,1),curva=.35,var=.2)
def PS(X):
    z=X[:,2]/e; f=np.clip((1.0-z)/.42,0,1)**.8*(1-.55*sm(.10,.40,X[:,1]))*.94; l=.5+.5*np.tanh(X[:,0]/.06); g=sm(.55,.15,z)*.5; return dict(hips=1-f,ulL=f*l*(1-g),ulR=f*(1-l)*(1-g),llL=f*l*g,llR=f*(1-l)*g)
apaga(pn,(co(pn)[:,0]<.0)&(co(pn)[:,2]>.42*e))
parte(r,7800,2.6,'corpo',(.0015,.004),['pele']); parte(of,1300,2.2,'head',(.0008,.002),['olho']); parte(casco,900,.5,'head',(.002,.005),['casco']); parte(br,5200,1.35,'corpo',(.0015,.004),['pele','tatu']); parte(pn,1500,.6,'pernas',(.0015,.004),['pele']); parte(junte('unhas',gar),420,1.,'corpo',(.0008,.002),['unha']); parte(cp,2600,1.3,'tronco',(.0016,.0032),['veludo']); parte(sa,5200,.95,PS,(.002,.004),['veludo','forro','ouro']); parte(bot,1100,.7,'pernas',(.003,.006),['couro']); parte(es,1200,.4,'corpo',(.002,.004),['mantelete'])
parte(junte('ouro',ou),6200,1.1,lambda X:PW(X),(.0007,.0014),['ouro']); parte(junte('gemas',gm),800,1.,lambda X:PW(X),(.0007,.0014),['gema']); parte(junte('ossos',os_),1300,1.,lambda X:PW(X),(.0007,.0014),['osso']); parte(junte('livros',it),700,1.1,'hips',(.0008,.0016),['couro']); parte(junte('paginas',pg),260,.8,'hips',(.0008,.0016),['pagina']); parte(junte('cintos',cin),700,.9,'hips',(.001,.002),['couro']); parte(junte('galhada',gl),2600,1.5,'head',(.001,.002),['chifre'])
def PW(X):
    o=dict(head=(X[:,2]>zp+.02)*1.); m=X[:,2]<=zp+.02; b=np.zeros(len(X),bool)
    for s in 'LR':
        a,b_,w=Ja[s]; q=1 if s=='L' else -1; k=m&(X[:,2]>1.13*e)|m&(q*X[:,0]>.24*e)&(X[:,1]>-.2); k&=(q*X[:,0]>.165*e)&(np.minimum(dseg(X,a,b_),dseg(X,b_,w))<.075); f=((X-b_)@((w-b_)/np.linalg.norm(w-b_))>0); o['fa'+s]=(k&f)*1.; o['ua'+s]=(k&~f)*1.; b|=k
    m&=~b; o['chest']=(m&(X[:,2]>1.18*e))*1.; o['hips']=(m&(X[:,2]<=1.18*e))*1.; return o
O.remove(tr); O.remove(chao); assa(c)

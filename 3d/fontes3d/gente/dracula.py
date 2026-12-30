from esculpe import *
import gente; luz(1.)
D_='macrodetails/'; c=Corpo('dracula',[(D_+'caucasian-male-old',.42),(D_+'caucasian-male-young',.58),(D_+'universal-male-old-averagemuscle-averageweight',.25),(D_+'universal-male-young-maxmuscle-averageweight',.75),(D_+'height/male-old-averagemuscle-minweight-maxheight',.25),
 ('cheek/l-cheek-bones-incr',.9),('cheek/r-cheek-bones-incr',.9),('cheek/l-cheek-volume-decr',.75),('cheek/r-cheek-volume-decr',.75),('chin/chin-width-incr',.35),('head/head-rectangular',.35),('nose/nose-hump-incr',.40),('nose/nose-point-down',.25),('nose/nose-scale-vert-incr',.35),('nose/nose-point-width-decr',.5),('head/head-scale-vert-incr',.30),('chin/chin-prominent-incr',.5),('chin/chin-bones-incr',.4),('ears/l-ear-shape-pointed',1.),('ears/r-ear-shape-pointed',1.),('ears/l-ear-scale-vert-incr',.7),('ears/r-ear-scale-vert-incr',.7),('eyebrows/eyebrows-angle-down',.8),('expression/units/caucasian/eyebrows-left-down',.5),('expression/units/caucasian/eyebrows-right-down',.5),('mouth/mouth-angles-down',.5),('mouth/mouth-upperlip-volume-decr',.5),('mouth/mouth-lowerlip-volume-decr',.4),('forehead/forehead-temple-decr',.5)],1.86)
PELE=(.315,.290,.282); c.P0=c.P
ZL=lambda ax:np.where(ax<.012,.074,np.interp(ax,[.012,.030,.046,.058,.066,.075,.09],[.074,.084,.078,.050,.012,-.012,-.03])) # bico de viúva
cab=lambda q:(q[:,1]>ZL(np.abs(q[:,0])))|(q[:,2]<-.118)&(q[:,1]>-.09)
r=rosto(c,PELE,idade=.16,labio=(.20,.085,.085),olheira=.8,barba=.0,rubor=.12,veias=.25,pintas=.2,rug=.42)
espatula(c,r,.45)
of=olhos(c,iris=(.75,.010,.008),branco=(.46,.36,.31),sangue=1.,pupila=.75); casco=couro_cabeludo(c,r,cab,(.012,.012,.014),.002)
FI=rampa((.010,.009,.010),(.05,.045,.045),.45); so=Sobrancelha(c,alt=.0125,arco=.0055,alt_l=.0050,cor=(.02,.017,.017),forca=.95)
k=np.empty(len(r.data.vertices)*4,np.float32); r.data.attributes['cor'].data.foreach_get('color',k); pinta(r,so.tinge(c.q(co(r)),k.reshape(-1,4)[:,:3].astype(float)),.42); so.fios(r,FI,150,.0075,.0011); cilios_fio(c,r,FI,.006,18)
# ---- cafetã de brocado ----
tr=colide(sub(c.peca('corpo',lambda q:True,0,'t'),1))
cal=tronco(c,'cafta',1.0,1.50,.020,2,8); cam=copia(cal,'camisa'); infla(cam,-.010); pano(cal,26,pinos(c,cal,1),grow=.04,dobra=.6,massa=.35,coli=.005)
zc=co(cal)[np.abs(co(cal)[:,0])<.15][:,2].min()+.03
tu=saia('tunica',cal,zc,zc-.10,.10,None,9,.008,120,40,.004); colide(tu,.003)
sa=saia('cafta_saia',cal,zc,zc-.045,lambda t:.21+.05*max(0,-C(t)),lambda v:.03+.27*v**.8,10,.012,200,80,.012); pano(sa,44,[1. if k<201 else 0 for k in range(len(sa.data.vertices))],dobra=.8,massa=.45,coli=.006); colide(cal,.004); colide(sa,.004)
def bro(x):
    def roma(cx,cy,s):
        for k in range(2):
            x.save(); x.translate(cx,cy); x.scale(s*(1 if k==0 else .62),s*(1.35 if k==0 else .85)); x.move_to(0,-1); x.curve_to(.75,-.45,.78,.35,0,1); x.curve_to(-.78,.35,-.75,-.45,0,-1); x.restore(); x.set_source_rgba(*( (.34,.10,.10,1) if k==0 else (.20,.05,.055,1))); x.set_line_width(.016); x.stroke() if k==0 else x.fill()
        x.set_source_rgba(.30,.085,.085,1)
        for i in range(-2,3):
            for j in range(-3,4):
                if abs(i)/2.6+abs(j)/3.6<.92: x.arc(cx+i*s*.17+(j%2)*s*.085,cy+j*s*.17,s*.045,0,7); x.fill()
        for a in range(-2,3): x.save(); x.translate(cx,cy-s*1.35); x.rotate(a*.42); x.move_to(0,0); x.curve_to(s*.12,-s*.25,s*.05,-s*.45,0,-s*.55); x.curve_to(-s*.05,-s*.45,-s*.12,-s*.25,0,0); x.fill(); x.restore()
    for ox in (-1,0,1):
        for oy in (-1,0,1): roma(.25+ox,.27+oy,.135); roma(.75+ox,.77+oy,.135)
    x.set_source_rgba(.26,.07,.07,1); x.set_line_width(.014)
    for ox in (-1,0,1):
        for oy in (-1,0,1):
            for m in (1,-1): x.move_to(.25+ox,.52+oy); x.curve_to(.25+ox+m*.12,.60+oy,.25+ox+m*.30,.62+oy,.25+ox+m*.25,.77+oy-.0); x.curve_to(.25+ox+m*.2,.9+oy,.25+ox+m*.05,.95+oy,.25+ox,1.02+oy); x.stroke()
est=papel('brocado',bro)
tinta('brocado',13,(.020,.0028,.005),.46,ruido=(9,.20),img=(est,7.2,5.2),imgmet=0,imgrug=.34,mancha=((.012,.005,.006),5,.52,.18,.5),cav=.7)
tinta('forro',13,(.018,.012,.014),.5,ruido=(14,.3)); tinta('galao',5,(.60,.40,.15),.42,1,ruido=(90,.35,.3),mancha=((.05,.035,.02),20,.5,.2,.7),cav=.85)
tinta('tunica',13,(.020,.018,.022),.42,ruido=(20,.3),barra=(.05,.25,(.05,.04,.03),.6))
tinta('pele',0); tinta('olho',10,cav=0); tinta('casco',1,cav=.3)
for o in (cal,sa): 
    if o is cal: uvcil(o,c)
solid(sa,.004,0,1); faixas(sa,lambda X,uv:np.where((uv[:,0]<.022)|(uv[:,0]>2*pi*0+max(uv[:,0].max()-.022,0))|(uv[:,1]<.028),2,np.array([p.material_index for p in sa.data.polygons])))
solid(cal,.003,0)
# camisa de linho: pregas verticais no peito e colarinho alto que abre em duas pontas
sub(cam,1); apaga(cam,(co(cam)[:,2]<1.16*c.e)|(np.abs(co(cam)[:,0])>.13)); setco(cam,co(cam)+nor(cam)*(.0030*np.abs(S(co(cam)[:,0]*pi/.0145))**.5*(co(cam)[:,1]<0))[:,None]); forma(cam,.003,.02)
abz=lambda z:np.interp(z/c.e,[1.225,1.30,1.42,1.50],[0,.030,.066,.085]); abre_frente(cal,abz,1.225*c.e,1.56*c.e); borda(cal,40)
P=c.P; nb=P[np.unique(np.concatenate([c.F[k] for k in c.body if abs(c.cen[k][2]-c.zp-.025)<.02 and abs(c.cen[k][0])<.08]))]; nc=nb.mean(0); na=np.arctan2(nb[:,0]-nc[0],-(nb[:,1]-nc[1])); nr=np.hypot(nb[:,0]-nc[0],nb[:,1]-nc[1]); pr=lambda t:(lambda w:(w*nr).sum()/w.sum())(np.exp(-((np.angle(np.exp(1j*(na-t))))/.25)**2))
def fg(u,v): t=.05+u*(2*pi-.10); f=max(0,C(t)); r=pr(t)+.006+.010*(1-v)**2+.016*v**2*f**6; return (nc[0]+S(t)*r*(1+.10*v*f**8),nc[1]-C(t)*r,c.zp-.030-.030*f**3*(1-v)+.052*v+.012*v*f**10)
gola=solid(grade('gola',fg,110,16,(.45,.07)),.0028,1); forma(gola,.003,.012)
tinta('cetim',13,(.013,.0125,.014),.34,ruido=(20,.2),desg=((.07,.066,.066),.53,.5)); tinta('linho',2,(.34,.32,.295),.8,ruido=(24,.12),mancha=((.24,.21,.18),7,.58,.2,.4),cav=.9)
# alamares de ouro velho no peito
bv=bvh(cal); al=[]; zs=np.linspace(1.205*c.e,zc+.055,5)
for i,z in enumerate(zs):
    w=.080-.020*i/4
    for s in (1,-1):
        for dz in (0,.008):
            pts=[]; 
            for t in np.linspace(0,1,15): x=s*w*t; zz=z+dz*(1-2*abs(t-.5))*1.2-.012*t*t; y=ray(bv,x,zz,-.1); pts.append((x,y-.0035,zz))
            al.append(tubo('al',pts,.0024,8))
        xe=s*w; 
        for a0 in (0,2.1,4.2): al.append(tubo('la',[(xe+s*(.008+.010*C(a))*C(a0)-(.007*S(a))*S(a0)+s*.004,ray(bv,xe,z-.012,-.1)-.0038,z-.012+(.008+.010*C(a))*S(a0)+.007*S(a)*C(a0)) for a in np.linspace(0,2*pi,15)[:-1]],.0018,6,True))
    al.append(bola((0,ray(bv,0,z,-.12)-.007,z),.0085,(1,1,.75),16,(0,-1,0)))
# cinto e o dragão enrolado (a Ordem do Dragão)
ce,rr=contorno(cal,zc+.012); cin=solid(grade('cinto',lambda u,v:(lambda t:(ce[0]+S(t)*(rr(t)+.013),ce[1]-C(t)*(rr(t)+.013),zc-.018+.062*v))(u*2*pi),120,8,(1.,.06)),.005,1)
yb=ce[1]-rr(0)-.027; dg=[]; cz=zc+.014
pts=[(C(a)*.043*(1+.05*S(a*7)),yb-.004+.003*S(a*3),cz+S(a)*.043) for a in np.linspace(1.95,1.95+2*pi*.97,60)]; dg.append(tubo('dr',pts,[.0105*(1-t)**.55*(.55+.45*min(1,t*7))+.0012 for t in np.linspace(0,1,60)],10))
h=np.array(pts[0]); dg+=[bola(h+[.004,-.003,.004],.0125,(1.35,.8,.85),16),cone(h+[.004,-.006,.010],h+[-.012,-.004,.028],.0045,8),cone(h+[.010,-.004,.008],h+[.004,-.002,.030],.0045,8)]
for a in np.linspace(2.4,6.6,15): dg.append(cone((C(a)*.049,yb-.004,cz+S(a)*.049),(C(a+.12)*.064,yb-.003,cz+S(a+.12)*.064),.0042,6))
for s in (1,-1):
    for k in range(3): dg.append(tubo('asa',[(s*.012,yb,cz+.006),(s*(.030+.006*k),yb-.006,cz+.018-.016*k),(s*(.030+.004*k),yb-.003,cz-.006-.012*k)],[.003,.0024,.001],6))
dg+=[caixa((0,yb-.002,cz),(.012,.006,.052)),caixa((0,yb-.002,cz+.006),(.036,.006,.011))]
ouro=junte('ouro',al+dg)
# ---- mão direita nua com garras; mão esquerda de aço ----
md=mao(c,'R',2); X=co(md); k=cor_pele(md,np.array(PELE)*.92,forca=1.2); gar=[]
for p,d,f in dedos(c,'R'): m=np.exp(-(np.linalg.norm(X-p,axis=1)/.016)**2)[:,None]; k=k*(1-m*np.array([.35,.55,.55])); gar.append(cone(p-d*.012,p+d*.016+np.array([0,0,-.004]),.0050,10,.0004,6))
pinta(md,k,.5); 
me=mao(c,'L',2,.30); infla(me,.0030,2); X=co(me); a_,b_,w_=eixo_braco(c,'L'); aco=[me]
for f in range(1,6):
    for j in (1,2,3):
        a,b=c.J(f'finger{f}-{j}.L'),c.J(f'finger{f}-{j}.L','t'); d=(b-a)/np.linalg.norm(b-a); L=np.linalg.norm(b-a)
        for t0 in ((.05,.55) if j<3 else (.05,)): p=a+d*L*t0; aco.append(tubo('fal',[p,p+d*L*.28,p+d*L*.50],[.0098-.0004*j,.0112-.0006*j,.0094-.0006*j],12))
    p,d,_=dedos(c,'L')[f-1]; aco.append(cone(p-d*.010,p+d*.022+np.array([0,-.004,0]),.0082,10,.0006,6))
dv=(w_-b_)/np.linalg.norm(w_-b_); e1=np.cross(dv,[0,1.,0]); e1/=np.linalg.norm(e1); e2=np.cross(dv,e1); Lb=np.linalg.norm(w_-b_)
for i in range(6):
    t0=.30+.115*i; aco.append(solid(grade('pl',lambda u,v:(lambda t,r:b_+dv*Lb*(t0+.15*v)+(e1*C(t)+e2*S(t))*r)(u*2*pi,.060-.0135*(t0+.15*v-.3)/.7*1.6+.007*(1-v)+.004*max(0,C(u*2*pi))**6),44,6),.0022,1))
aco.append(solid(grade('cotov',lambda u,v:(lambda t,r:b_+dv*Lb*(.13+.20*v+.05*C(t)**2)+(e1*C(t)+e2*S(t))*r)(u*2*pi,.074-.010*v+.004*S(u*16*pi)**2),64,8),.0026,1)); aco=junte('aco',aco)
# medalhão da Ordem do Dragão: o único vermelho aceso do corpo
lap=lapelas(c,cal,abz,lambda z:np.interp(z/c.e,[1.20,1.30,1.40,1.405,1.47],[.010,.040,.062,.040,.046]),1.215*c.e,1.47*c.e,.004,.010); forma(lap,.003,.012); bh=bvh(cal,cam,gola); co_=[]
for t_ in np.linspace(-1,1,61): x=.074*t_; z=c.zp-.004-.125*(1-abs(t_)**1.7); y=ray(bh,x,z,-.1); co_.append((x,y-.007,z))
co_=np.array(co_); co_[:,1]=np.convolve(np.pad(co_[:,1],3,'edge'),np.ones(7)/7,'valid')-.002; pm=co_[30]+np.array([0,-.006,-.030]); md_=[]
fo=lambda a:.030*(1+.10*C(4*a)); md_.append(solid(grade('med',lambda u,v:tuple(pm+np.array([S(u*2*pi)*fo(u*2*pi)*v*.86,-.0085*(1-v**3)-.002*S(v*pi*3),C(u*2*pi)*fo(u*2*pi)*v*1.18])),64,12),.003,0))
md_+=[anel(pm+[0,-.008,0],.0185,.0026,36,(0,1,0),(1,1.22)),anel(pm+[0,-.002,0],.0275,.0020,44,(0,1,0),(.95,1.25)),cone(pm+[0,-.003,-.034],pm+[0,-.002,-.056],.0062,8,.0008)]
for a in np.linspace(0,2*pi,17)[:-1]: md_.append(bola(pm+np.array([S(a)*.0232,-.0075,C(a)*.0285]),.0021,seg=8))
fin=junte('fina',[*corrente(co_,.0125,.0017),*md_]); rub=bola(pm+np.array([0,-.0085,0]),.0165,(1,.55,1.22),32)
# ---- capa de couro negro, forro de sangue, gola alta aberta em ponta ----
nu,nv=230,130; cp,tp=capa(c,'manto',cal,1.50*c.e,1.98,.30,1.10,nu,nv,r0=.088); pano(cp,46,pinocapa(nu,cp),dobra=5.,massa=.6,coli=.007,q=7)
n_=len(co(cp)); iu=np.arange(n_)%(nu+1)/nu; iv=np.arange(n_)//(nu+1)/nv; pr=(1-2*np.abs(S(pi*(8.5*iu+.35*S(iv*2.2+iu*9))))**.7)*np.clip(iv*3,0,1)*.024*(.35+.65*iv); setco(cp,co(cp)+nor(cp)*pr[:,None]); afia(cp,.45,.045,None,.014); plana(cp,.80,8,10); rasga(cp,nu,nv,.085,4); forma(cp,.006,.035,1.,1.15); solid(cp,.010,0,1)
esc=esclavina(c,'ombreira',cal,.185,.62,.074,170,40,.34,30,14.,.6,.002); n_=len(co(esc)); iu=np.arange(n_)%171/170; iv=np.arange(n_)//171/40; setco(esc,co(esc)+nor(esc)*(S(2*pi*7*iu+iv*1.2)*.006*iv)[:,None]); liso(esc,3); forma(esc,.005,.03); solid(esc,.009,0,1)
def golao(u,v):
    a=(u-.5)*2; t=a*2.32; w=abs(a); H=.150+.075*sm(.45,.86,w)-.150*sm(.88,1.,w); r=.078+.020*v+(.060+.060*sm(.35,.85,w))*v**1.7; x=S(t)*r*1.12; y=c.J('neck01')[1]+.004+C(t)*r*.95-.020*v*sm(.5,.9,w); z=c.zp-.040-.020*sm(.55,1,w)+H*v**.92-.022*v**3*(1-w); return (x,y,z)
go=grade('golao',golao,120,34,(.6,.2)); plana(go,.9,4,8); forma(go,.005,.03); solid(go,.0080,0,1)
for o in (cal,sa,tu): afia(o,1.,.022); 
for o in (cal,): plana(o,.88,6,10)
for o in (cal,sa,tu): forma(o,.005,.024)
tinta('manto',4,(.0125,.0120,.0135),.40,ruido=(16,.30),desg=((.075,.070,.072),.53,.55),barra=(.0,.26,(.030,.026,.022),.7),cav=.6); tinta('mantof',13,(.105,.102,.112),.46,ruido=(12,.3),barra=(.0,.25,(.03,.012,.01),.7),cav=.8)
bot=botas(c,.30); forma(bot,.004,.015); tinta('bota',4,(.016,.013,.012),.38,ruido=(20,.4)); tinta('couro',4,(.030,.018,.013),.5,ruido=(24,.4),desg=((.10,.06,.035),.53,.6))
tinta('aco',5,(.19,.19,.205),.36,1,ruido=(26,.35,.3),mancha=((.040,.024,.018),14,.52,.15,.75,.8),desg=((.50,.50,.52),.52,.8),cav=.8); tinta('ferro',6,(.075,.072,.075),.46,1,ruido=(40,.4,.3),mancha=((.055,.026,.016),22,.53,.14,.7,.85),desg=((.36,.35,.35),.52,.8),cav=.8); tinta('rubi',10,(.22,.0,.008),.08,cav=0); tinta('unha',9,(.070,.052,.042),.3,ruido=(90,.4)); tinta('prata',5,(.62,.42,.16),.28,1,ruido=(90,.3,.2),mancha=((.05,.035,.02),24,.52,.2,.7),cav=.85)
# ---- cabelo penteado para trás, talhado em mechas; entrada grisalha nas têmporas ----
ce=np.array([0,c.co[1]+.095]); ob=(bvh(r,casco),); H=Massa()
def cam_(P,d,t,q):
    z=P[2]-c.co[2]; s=np.sign(q[0]) or 1; o_=np.array([P[0],P[1]-ce[1],0]); o_/=np.linalg.norm(o_)+1e-9
    if q[1]>.045 and z>.035: return np.array([s*.18+q[0]*1.5,1.,.42 if P[1]<ce[1]-.055 else -.25-6*max(0,P[1]-ce[1])])
    if P[1]<ce[1]+.035: return np.array([o_[0]*.02,.80,-.42])
    return np.array([-P[0]*3.,.10,-1.])
PF=([0,.12,.55,.85,1],[.85,1.,1.,.75,.08]); topo=lambda q:.19 if q[1]>.03 else .135
for cor0,cor1,n_,f_ in (((.003,.003,.004),(.040,.038,.041),95,lambda X:1.*(np.abs(X[:,0])<.060)),((.018,.017,.018),(.20,.196,.20),34,lambda X:1.*(np.abs(X[:,0])>=.060)*(X[:,1]<ce[1]+.01)*(X[:,2]<c.co[2]+.045)),((.003,.003,.004),(.040,.038,.041),80,lambda X:1.*(np.abs(X[:,0])>=.045)*((X[:,1]>=ce[1]+.01)|(X[:,2]>=c.co[2]+.045)))): penteado(H,c,casco,n_,topo,cam_,ob,lambda q:.027,lambda q:.0115,cor0,cor1,n_,.0005,.0045,14,5,filtro=f_,torce=.12,cola=.65,lisa=9,var=.3,perfil=PF,recua=.020)
hal,hba=H.fecha('cabelo',.0022,it=1)
tinta('talha',13,cav=.5)
# ---- partes ----
parte(r,9000,2.7,'corpo',(.0015,.004),['pele'],leve=.72); parte(of,1300,2.2,'head',(.0008,.002),['olho'],leve=.8); parte(casco,500,.35,'head',(.002,.005),['casco']); parte(hal,5600,2.0,'head',(.006,.013),['talha'],baixo=hba,leve=.5); parte(md,2600,1.3,'corpo',(.0015,.004),['pele']); parte(junte('garras',gar),420,1.2,'haR',(.001,.003),['unha'])
parte(aco,4600,1.4,'corpo',(.002,.004),['aco']); parte(cal,5200,1.05,'corpo',(.0014,.0028),['brocado']); parte(sa,4600,.95,'saia',(.0018,.0035),['brocado','forro','galao']); parte(tu,900,.5,'saia',(.003,.006),['tunica']); parte(junte('gola',[gola,cam]),1700,1.3,'chest',(.0014,.003),['linho'])
parte(ouro,5200,1.5,'tronco',(.001,.002),['galao']); parte(cin,500,1.1,'hips',(.002,.004),['couro']); parte(lap,900,1.3,'chest',(.002,.004),['cetim']); parte(rub,300,1.6,'chest',(.001,.002),['rubi']); parte(fin,3600,1.2,'chest',(.0007,.0014),['prata']); parte(cp,5600,.70,'capa',(.006,.0085),['manto','mantof']); parte(esc,2600,1.,'chest',(.005,.0075),['manto','mantof']); parte(go,1500,1.2,'chest',(.0022,.0042),['manto','mantof']); parte(bot,1300,.7,'pernas',(.004,.008),['bota'])
O.remove(tr); assa(c)

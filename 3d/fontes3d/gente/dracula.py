from roupas import *
D_='macrodetails/'; c=Corpo('dracula',[(D_+'caucasian-male-old',.80),(D_+'caucasian-male-young',.20),(D_+'universal-male-old-averagemuscle-minweight',.75),(D_+'universal-male-young-maxmuscle-minweight',.25),(D_+'height/male-old-averagemuscle-minweight-maxheight',.25),
 ('cheek/l-cheek-bones-incr',.9),('cheek/r-cheek-bones-incr',.9),('cheek/l-cheek-volume-decr',.95),('cheek/r-cheek-volume-decr',.95),('nose/nose-hump-incr',.75),('nose/nose-point-down',.55),('nose/nose-scale-vert-incr',.35),('nose/nose-point-width-decr',.5),('head/head-scale-vert-incr',.30),('chin/chin-prominent-incr',.5),('chin/chin-bones-incr',.4),('ears/l-ear-shape-pointed',1.),('ears/r-ear-shape-pointed',1.),('ears/l-ear-scale-vert-incr',.7),('ears/r-ear-scale-vert-incr',.7),('eyebrows/eyebrows-angle-down',.8),('expression/units/caucasian/eyebrows-left-down',.5),('expression/units/caucasian/eyebrows-right-down',.5),('mouth/mouth-angles-down',.5),('mouth/mouth-upperlip-volume-decr',.5),('mouth/mouth-lowerlip-volume-decr',.4),('forehead/forehead-temple-decr',.5)],1.86)
PELE=(.40,.325,.285); c.P0=c.P
ZL=lambda ax:np.where(ax<.012,.074,np.interp(ax,[.012,.030,.046,.058,.066,.075,.09],[.074,.084,.078,.050,.012,-.012,-.03])) # bico de viúva
cab=lambda q:(q[:,1]>ZL(np.abs(q[:,0])))|(q[:,2]<-.118)&(q[:,1]>-.09)
r=rosto(c,PELE,idade=1.15,labio=(.26,.085,.085),olheira=1.1,barba=.28,rubor=.25,veias=.55,corbarba=(.62,.66,.72),pintas=.6)
of=olhos(c,iris=(.75,.010,.008),branco=(.46,.36,.31),sangue=1.,pupila=.75); casco=couro_cabeludo(c,r,cab,(.30,.29,.29),.003)
br=rampa((.22,.215,.215),(.56,.55,.53),.45); br2=rampa((.12,.115,.12),(.38,.37,.365),.48); esc_=rampa((.12,.11,.11),(.45,.44,.43),.5)
sobrancelha(c,r,esc_,n=52,alt=.0135,arco=.0050,esp=1.35,comp=.017,ang0=4); cilios(c,r,rampa((.05,.04,.04)),.006)
# ---- cafetã de brocado ----
tr=colide(sub(c.peca('corpo',lambda q:True,0,'t'),1))
cal=tronco(c,'cafta',1.0,1.50,.020,2,8); pano(cal,26,pinos(c,cal,1),grow=.04,dobra=.6,massa=.35,coli=.005)
zc=co(cal)[np.abs(co(cal)[:,0])<.15][:,2].min()+.03
tu=saia('tunica',cal,zc,zc-.10,.10,None,9,.008,120,40,.004); colide(tu,.003)
sa=saia('cafta_saia',cal,zc,zc-.045,lambda t:.21+.05*max(0,-C(t)),lambda v:.03+.27*v**.8,10,.012,200,80,.012); pano(sa,44,[1. if k<201 else 0 for k in range(len(sa.data.vertices))],dobra=.8,massa=.45,coli=.006); colide(cal,.004); colide(sa,.004)
def bro(x):
    def roma(cx,cy,s):
        for k in range(2):
            x.save(); x.translate(cx,cy); x.scale(s*(1 if k==0 else .62),s*(1.35 if k==0 else .85)); x.move_to(0,-1); x.curve_to(.75,-.45,.78,.35,0,1); x.curve_to(-.78,.35,-.75,-.45,0,-1); x.restore(); x.set_source_rgba(*( (.62,.40,.15,1) if k==0 else (.17,.012,.018,1))); x.set_line_width(.016); x.stroke() if k==0 else x.fill()
        x.set_source_rgba(.66,.44,.17,1)
        for i in range(-2,3):
            for j in range(-3,4):
                if abs(i)/2.6+abs(j)/3.6<.92: x.arc(cx+i*s*.17+(j%2)*s*.085,cy+j*s*.17,s*.045,0,7); x.fill()
        for a in range(-2,3): x.save(); x.translate(cx,cy-s*1.35); x.rotate(a*.42); x.move_to(0,0); x.curve_to(s*.12,-s*.25,s*.05,-s*.45,0,-s*.55); x.curve_to(-s*.05,-s*.45,-s*.12,-s*.25,0,0); x.fill(); x.restore()
    for ox in (-1,0,1):
        for oy in (-1,0,1): roma(.25+ox,.27+oy,.135); roma(.75+ox,.77+oy,.135)
    x.set_source_rgba(.52,.33,.12,1); x.set_line_width(.014)
    for ox in (-1,0,1):
        for oy in (-1,0,1):
            for m in (1,-1): x.move_to(.25+ox,.52+oy); x.curve_to(.25+ox+m*.12,.60+oy,.25+ox+m*.30,.62+oy,.25+ox+m*.25,.77+oy-.0); x.curve_to(.25+ox+m*.2,.9+oy,.25+ox+m*.05,.95+oy,.25+ox,1.02+oy); x.stroke()
est=papel('brocado',bro)
tinta('brocado',1,(.080,.007,.011),.66,ruido=(9,.28),img=(est,7.2,5.2),imgmet=1,imgrug=.42,mancha=((.035,.012,.010),5,.52,.18,.6),barra=(.05,.34,(.055,.040,.030),.85),cav=.75)
tinta('forro',13,(.018,.012,.014),.5,ruido=(14,.3)); tinta('galao',5,(.60,.40,.15),.42,1,ruido=(90,.35,.3),mancha=((.05,.035,.02),20,.5,.2,.7),cav=.85)
tinta('tunica',13,(.020,.018,.022),.42,ruido=(20,.3),barra=(.05,.25,(.05,.04,.03),.6))
tinta('pele',0); tinta('olho',10,cav=0); tinta('casco',1,cav=.3)
for o in (cal,sa): 
    if o is cal: uvcil(o,c)
solid(sa,.004,0,1); faixas(sa,lambda X,uv:np.where((uv[:,0]<.022)|(uv[:,0]>2*pi*0+max(uv[:,0].max()-.022,0))|(uv[:,1]<.028),2,np.array([p.material_index for p in sa.data.polygons])))
solid(cal,.003,0)
# gola em pé, baixa, com galão
P=c.P; nb=P[np.unique(np.concatenate([c.F[k] for k in c.body if abs(c.cen[k][2]-c.zp-.025)<.02 and abs(c.cen[k][0])<.08]))]; nc=nb.mean(0); na=np.arctan2(nb[:,0]-nc[0],-(nb[:,1]-nc[1])); nr=np.hypot(nb[:,0]-nc[0],nb[:,1]-nc[1]); pr=lambda t:(lambda w:(w*nr).sum()/w.sum())(np.exp(-((np.angle(np.exp(1j*(na-t))))/.25)**2))
def fg(u,v): t=.16+u*(2*pi-.32); r=pr(t)+.012+.012*(1-v)**2-.002*v; return (nc[0]+S(t)*r,nc[1]-C(t)*r,c.zp-.028+.070*v+.010*(1-C(t))*.5)
gola=solid(grade('gola',fg,90,14,(.45,.07)),.004,1); faixas(gola,lambda X,uv:np.where((uv[:,1]>.056),1,0))
# alamares de ouro velho no peito
bv=bvh(cal); al=[]; zs=np.linspace(c.zp-.055,zc+.045,8)
for i,z in enumerate(zs):
    w=.085-.028*i/7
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
# ---- coroa de ferro ----
bh=bvh(r); cr_=[]; zk=c.co[2]+.071
def cir(t,z,f): h=bh.ray_cast(Vector((S(t)*.4,c.co[1]+.095-C(t)*.4,z)),Vector((-S(t),C(t),0)))[0]; p=np.array(h) if h else np.array([S(t)*.08,0,z]); return p+np.array([S(t),-C(t),0])*f
def arco(u,v): t=u*2*pi; return cir(t,zk-.010+.020*(1-C(t))*.0+.030*v-.006*C(t)*-1,.011+.004*v)
cr_.append(solid(grade('aro',arco,96,6),.004,1)); 
for z_ in (0,1): cr_.append(tubo('fr',[arco(u,z_) for u in np.linspace(0,1,73)[:-1]],.0036,8,True))
pon=[]
for i in range(11):
    t=i/11*2*pi; al_=.105 if i==0 else (.062 if i%2 else .082)*(1-.25*(1-C(t))/2); p=np.array(arco(t/(2*pi),.8)); f=np.array([S(t),-C(t),0]); q=p+f*.016+np.array([0,0,al_]); cr_.append(cone(p-[0,0,.004],q,.0105 if i%2 else .0125,6,.0008,6,f*.006)); 
    if i%2==0: pon.append(p-[0,0,.016]+f*.004)
coroa=junte('coroa',cr_); rub=[bola(p,.0068,(1,1,.6),14,p-np.array([0,c.co[1]+.09,p[2]])) for p in pon]
# aliança dela, numa corrente fina
co_=[]; 
for t in np.linspace(-1,1,41): x=.058*t; z=c.zp-.012-.115*(1-t*t)**.6; y=ray(bv,x,z,-.1); co_.append((x,min(y,ray(bv,x,z-.01,-.1))-.012,z))
fin=junte('fina',[*corrente(co_,.0075,.0009),anel(np.array(co_[20])+[0,-.004,-.012],.0098,.0019,26,(0.25,1,0))])
# ---- manto de lã pesada e gola de lobo ----
nu,nv=190,120; cp,tp=capa(c,'manto',cal,1.42*c.e,1.72,.26,1.12,nu,nv,r0=.092); pano(cp,64,pinocapa(nu,cp),dobra=1.6,massa=.6,coli=.007,q=7); rasga(cp,nu,nv,.075,4); solid(cp,.005,0,1)
tinta('manto',1,(.022,.021,.024),.92,ruido=(16,.45),mancha=((.060,.055,.050),4,.55,.2,.5),barra=(.02,.50,(.075,.062,.048),.9),cav=.6); tinta('mantof',3,(.060,.010,.014),.85,ruido=(12,.4),barra=(.02,.45,(.05,.035,.028),.8))
bcal=bvh(cal)
def fur(u,v):
    t=(u-.5)*2*2.62; a=v*2*pi; r=.106+.030*(1-abs(u-.5)*.8); x0=S(t)*r*(1.40-.28*max(0,abs(t)-1.6)); y0=.030+C(t)*r*1.10; h=bcal.ray_cast(Vector((x0,y0+c.J('neck01')[1]*0,1.9)),Vector((0,0,-1)))[0]; z=(h.z if h else c.zp-.04); fr=max(0,abs(t)-1.75); z-=fr*.02; g=(.052-.016*abs(u-.5)*2)*(1-.5*max(0,abs(u-.5)*2-.9)*10); return (x0+S(t)*C(a)*g,y0+C(t)*C(a)*g,z+.016+S(a)*g*.72)
gl=grade('golafur',fur,90,16); liso(gl,3); 
if np.mean([p.normal.z*(p.center.z-1.5) for p in gl.data.polygons])<0: gl.data.flip_normals()
pinta(gl,np.tile([.10,.095,.09],(len(gl.data.vertices),1))*(1+.5*ruido(co(gl),40,2))[:,None],.95); tinta('lobo',1,cav=.4)
l1,l2,l3=rampa((.050,.045,.042),(.34,.32,.30),.7),rampa((.030,.027,.026),(.16,.15,.145),.75),rampa((.11,.10,.09),(.55,.53,.50),.7)
cn=np.array([0,.03,0]); pelagem(gl,2300 if not RAP else 900,  .066,.027,[l1,l1,l2,l3],'chest',lambda p,n:np.array([p[0]*1.1,(p[1]-.02)*1.1,-.075]),1,levanta=.42,seg=2)
pun=[]
a_,b_,w_=eixo_braco(c,'R'); d=(w_-b_)/np.linalg.norm(w_-b_); f1=np.cross(d,[0,1.,0]); f1/=np.linalg.norm(f1); f2=np.cross(d,f1); pu=grade('punho',lambda u,v:w_+d*(-.055+.048*v)+(f1*C(u*2*pi)+f2*S(u*2*pi))*(.043+.007*S(v*pi)),30,6); 
if np.mean([np.dot(np.array(p.normal),np.array(p.center)-w_-d*np.dot(np.array(p.center)-w_,d)) for p in pu.data.polygons])<0: pu.data.flip_normals()
pinta(pu,np.tile([.10,.095,.09],(len(pu.data.vertices),1)),.95); pelagem(pu,360,.036,.020,[l1,l2,l3],'faR',lambda p,n:d,3,levanta=.4,seg=2)
bot=botas(c,.30); tinta('bota',4,(.016,.013,.012),.38,ruido=(20,.4)); tinta('couro',4,(.030,.018,.013),.5,ruido=(24,.4),desg=((.10,.06,.035),.53,.6))
tinta('aco',5,(.19,.19,.205),.36,1,ruido=(26,.35,.3),mancha=((.040,.024,.018),14,.52,.15,.75,.8),desg=((.50,.50,.52),.52,.8),cav=.8); tinta('ferro',6,(.075,.072,.075),.46,1,ruido=(40,.4,.3),mancha=((.055,.026,.016),22,.53,.14,.7,.85),desg=((.36,.35,.35),.52,.8),cav=.8); tinta('rubi',10,(.22,.0,.008),.08,cav=0); tinta('unha',9,(.070,.052,.042),.3,ruido=(90,.4)); tinta('prata',5,(.72,.62,.42),.25,1)
# ---- cabelo: comprido, ralo na testa, caindo sobre a pele de lobo ----
rg=np.random.default_rng(11); glg=infla(copia(gl,'glg'),.034); ob=(bvh(r,casco),bvh(glg,cal)); O.remove(glg); Pp,Nn=espalha(casco,980 if not RAP else 260,2); cxy=np.array([0,c.co[1]+.095])
for i,(p,n) in enumerate(zip(Pp,Nn)):
    q=c.q(p[None])[0]; fr=q[2]>-.05; lado=np.sign(p[0]) or 1; L=rg.uniform(.25,.36)*(1 if q[1]>-.02 else .8); al_=c.co[2]
    def campo(P,d,t,lado=lado,fr=fr):
        z=P[2]-al_; o_=np.array([P[0],P[1]-cxy[1],0]); o_/=np.linalg.norm(o_)+1e-9
        if z>.040: w=np.array([lado*.35*(abs(P[0])>.012),.9,.05 if P[1]<cxy[1]-.02 else -.8])
        else: w=np.array([o_[0]*.05,.10*(P[1]<cxy[1]+.03),-1.])
        return d*.35+w*.65
    pts,N=anda(p,np.array([lado*.15,.9,.25]),L,9,campo,ob,.0035+.0055*rg.random(),.45); w=.0175*rg.uniform(.7,1.25); FIOS.fita(pts,[w*.75]+[w]*6+[w*.85,w*.7,w*.5],N,7,[br,br,br2][i%3],'cabelo',ao=(.55,1),curva=.35)
# bigode caído e cavanhaque
by=c.by; bh2=bvh(r)
for s in (-1,1):
    for i in range(30):
        u=rg.random(); x=s*(.004+.018*u); z=c.co[2]+by+.0125+rg.normal()*.0018-.002*u; y=ray(bh2,x,z,-.1); L=.060+.045*(1-u)*rg.random()+.02; pts,N=anda((x,y,z),(s*.95,-.15,-.10),L,6,lambda P,d,t,s=s:d*.4+np.array([s*.55*(t<.3),.10,-1.*min(1,.25+t*2.5)])*.6,(bh2,),.0035,.5); FIOS.fita(pts,[.006,.0085,.0085,.0075,.006,.004,.002],N,7,[br,br2][i%2],'head',ao=(.7,1),curva=.4)
for i in range(46):
    x=rg.normal()*.011; z=c.co[2]+by-.024-rg.random()*.014; y=ray(bh2,x,z,-.1); pts,N=anda((x,y,z),(x*4,-.55,-.7),  .020+.014*rg.random(),4,lambda P,d,t:d*.6+np.array([-P[0]*14,-.05,-.9])*.5,(bh2,),.003); FIOS.fita(pts,[.007,.0085,.007,.005,.002],N,7,[br,br2][i%2],'head',ao=(.6,1),curva=.4)
# ---- partes ----
parte(r,9000,2.7,'corpo',(.0015,.004),['pele'],leve=.72); parte(of,1300,2.2,'head',(.0008,.002),['olho'],leve=.8); parte(casco,1100,.6,'head',(.002,.005),['casco']); parte(md,2600,1.3,'corpo',(.0015,.004),['pele']); parte(junte('garras',gar),420,1.2,'haR',(.001,.003),['unha'])
parte(aco,4600,1.4,'corpo',(.002,.004),['aco']); parte(cal,5200,1.05,'corpo',(.0014,.0028),['brocado']); parte(sa,4600,.95,'saia',(.0018,.0035),['brocado','forro','galao']); parte(tu,900,.5,'saia',(.003,.006),['tunica']); parte(gola,700,1.4,'chest',(.0015,.003),['brocado','galao'])
parte(ouro,5200,1.5,'tronco',(.001,.002),['galao']); parte(cin,500,1.1,'hips',(.002,.004),['couro']); parte(coroa,2200,1.7,'head',(.0015,.003),['ferro']); parte(junte('rubis',rub),420,1.2,'head',(.001,.002),['rubi']); parte(fin,2600,.9,'chest',(.0007,.0014),['prata']); parte(cp,4200,.62,'capa',(.0022,.0042),['manto','mantof']); parte(gl,900,.5,'chest',(.004,.01),['lobo']); parte(pu,200,.5,'faR',(.003,.006),['lobo']); parte(bot,1300,.7,'pernas',(.004,.008),['bota'])
O.remove(tr); assa(c)

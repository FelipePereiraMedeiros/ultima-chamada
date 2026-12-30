from esculpe import *
luz(1.)
from rostos import ALVOS,ALTURA
import random
c=Corpo('noiva',ALVOS['noiva'],ALTURA['noiva'])   # os ossos do rosto estão em rostos.py
e=c.e; zp=c.zp; rg=np.random.default_rng(6); PELE=(.33,.335,.35)
cab=lambda q:(q[:,1]>.062*e-.62*np.maximum(0,np.abs(q[:,0])-.030))&(q[:,2]<.06)&((q[:,1]>.035)|(np.abs(q[:,0])>.06))&((q[:,1]>.0)|(q[:,2]<-.085))&(q[:,1]>-.095)|(q[:,1]>.066*e)
def ext(q,X,k,r):
    ax=np.abs(q[:,0])/e; y=q[:,1]/e; f=q[:,2]>-.03
    # lágrimas de rímel antigas
    w=np.zeros(len(q))
    for x0,l,g in ((.027,.050,.0011),(.034,.066,.0014),(.040,.038,.0010),(.022,.030,.0009)): xx=x0+.0022*S(y*190+x0*900)+.05*np.maximum(0,-y-.02)*(x0-.028)*8; w=np.maximum(w,np.exp(-((ax-xx)/g)**2)*sm(-.008-l,-.008-l*.45,y)*sm(-.008,-.013,y))
    w=(w*f*.75)[:,None]; k=k*(1-w)+np.array([.030,.026,.030])*w; o=(np.exp(-(((ax-.0325)/.021)**2+((y-.000)/.0135)**2))*f*.62)[:,None]; k=k*(1-o)+np.array([.060,.036,.050])*o
    v=np.abs(ruido(X*np.array([1,1,.55]),48,33,3)); z=X[:,2]; w=(np.exp(-(v/.045)**2)*sm(c.co[2]+.0,zp-.02,z)*.75)[:,None]; k=k*(1-w)+np.array([.11,.10,.17])*w; m_=cab(q)[:,None]*.85; k=k*(1-m_)+np.array([.030,.010,.008])*m_; return sb_.tinge(q,k),r
sb_=Sobrancelha(c,alt=.0175,arco=.0058,alt_l=.0030,x0=.012,x1=.047,cor=(.12,.050,.036),forca=.5,esq=(.0010,-.0006))
r=rosto(c,PELE,idade=.12,labio=(.17,.055,.075),olheira=.8,rubor=.10,veias=.25,pintas=.15,extra=ext,pescoco=zp-.03,rug=.42)
espatula(c,r,0.45)
of=olhos(c,iris=(.42,.46,.40),branco=(.46,.45,.42),sangue=.9,pupila=.55,raio=.0142); hl=rampa((.012,.008,.008)); sb_.fios(r,rampa((.05,.018,.012),(.09,.034,.022)),120,.0066,.00072,ang0=4); cilios_fio(c,r,hl,.0098,32)
casco=couro_cabeludo(c,r,cab,(.045,.014,.010),.004); a1,a2,a3=rampa((.062,.020,.013),(.125,.040,.024),.42),rampa((.045,.015,.011),(.085,.029,.019),.44),rampa((.085,.028,.017),(.20,.074,.042),.42)
# ---- pele do colo e das mãos ----
tinta('pele',0,cav=.7); tinta('olho',10,cav=0); tinta('casco',1,cav=.3); tinta('unha',9,(.10,.055,.075),.25)
co_=c.peca('colo',lambda q:1.20*e<q[2]<zp+.02 and not (c.braco(q) and abs(q[0])>.24*e),2); mm=[mao(c,s,2) for s in 'LR']; 
for o in (co_,*mm):
    X=co(o); k=cor_pele(o,PELE,forca=.5); v=np.abs(ruido(X*np.array([1,1,.55]),48,33,3)); w=(np.exp(-(v/.045)**2)*.6)[:,None]; k=k*(1-w)+np.array([.12,.11,.18])*w
    if o is not co_:
        for s in 'LR':
            for p,d,f in dedos(c,s): m=np.exp(-(np.linalg.norm(X-p,axis=1)/.026)**2)[:,None]; k=k*(1-m*.75)+np.array([.085,.060,.085])*m*.75
    pinta(o,k,.48)
gar=[cone(p-d*.010,p+d*.010+[0,0,-.002],.0042,9,.0014,4) for s in 'LR' for p,d,f in dedos(c,s)]
# ---- vestido ----
def flores(x,cor=(.40,.33,.215),n=5,cl=(.50,.43,.30)):
    random.seed(8)
    for i in range(n):
        for j in range(n):
            cx,cy=(i+.5+.5*(j%2))/n%1,(j+.5)/n; s=.36/n
            for ox in (-1,0,1):
                x.save(); x.translate(cx+ox,cy); x.set_source_rgba(*cl,1)
                for k in range(8): x.save(); x.rotate(k*.785); x.scale(s*.16,s*.42); x.arc(0,-1.1,1,0,7); x.restore(); x.fill()
                x.set_source_rgba(*cor,1); x.arc(0,0,s*.16,0,7); x.fill(); x.set_line_width(.10*s); x.set_source_rgba(*cl,1)
                for m in (1,-1): x.move_to(0,s); x.curve_to(m*s*.9,s*1.1,m*s*1.3,s*.2,m*s*.95,-s*.3); x.stroke(); [ (x.save(),x.translate(m*s*(1.05+.12*S(q)),s*(.7-.4*q)),x.rotate(m*(.6+q*.3)),x.scale(s*.10,s*.24),x.arc(0,0,1,0,7),x.restore(),x.fill()) for q in range(3)]
                x.restore()
seda=(.40,.345,.245); SJ=dict(mancha=((.20,.135,.070),3.2,.50,.20,.75),mancha2=((.085,.055,.035),8,.60,.12,.6),cav=.85)
tinta('corpete',13,seda,.46,img=(papel('corpete',flores),7,7),ruido=(9,.18),**SJ); tinta('saia',13,(.385,.33,.235),.5,ruido=(6,.22),barra=(.03,.62,(.085,.062,.042),.95),**SJ); tinta('avesso',2,(.20,.155,.10),.9,ruido=(9,.4),barra=(.03,.6,(.05,.038,.028),.9)); tinta('renda',2,(.50,.445,.335),.85,ruido=(60,.5),mancha=((.22,.15,.085),5,.52,.2,.7),barra=(.03,.55,(.09,.065,.045),.95),cav=.95); tinta('fita',13,(.13,.018,.026),.42,ruido=(14,.3),cav=.9)
tinta('ferrugem',6,(.115,.060,.035),.75,1,ruido=(30,.5,.3),mancha=((.13,.048,.018),18,.45,.15,.8,.9)); tinta('cera',9,(.56,.49,.36),.32,ruido=(30,.12),cav=.7); tinta('chama',12,(1.,.52,.14),.5,cav=0); tinta('ouro',5,(.62,.44,.19),.26,1); tinta('perola',10,(.60,.55,.47),.16,ruido=(200,.1),cav=.3); tinta('rosaseca',1,(.13,.022,.026),.75,ruido=(120,.4),desg=((.30,.12,.085),.53,.8),cav=.95); tinta('folhaseca',1,(.085,.075,.036),.8,ruido=(120,.4),cav=.9)
tr=colide(sub(c.peca('corpo',lambda q:True,0,'t'),1)); zd=lambda x:1.315*e+.030*np.clip(np.abs(x)/.13,0,1)**2
cp=tronco(c,'corpete',1.0,1.40,.0045,3,5,False); X=co(cp); apaga(cp,(X[:,2]>zd(X[:,0])+.004*S(X[:,0]*160))); X=co(cp); N=nor(cp); d=.0022*np.maximum(0,C(np.arctan2(X[:,0],-X[:,1])*9))**8; infla(cp,lambda q:d); uvcil(cp,c,.13); solid(cp,.0025,1)
# mangas de renda, justas, rasgadas no punho
mg=c.peca('mangas',lambda q:c.braco(q) or (abs(q[0])>.185*e and q[2]>1.30*e),2,'t'); X=co(mg); m=np.zeros(len(X),bool)
for s in 'LR':
    a,b,w=eixo_braco(c,s); q=1 if s=='L' else -1; d=(b-a)/np.linalg.norm(b-a); m|=(q*X[:,0]>0)&((X-a)@d<.050+.010*S(X[:,1]*90)); d2=(w-b)/np.linalg.norm(w-b); m|=(q*X[:,0]>.16*e)&((X-b)@d2>np.linalg.norm(w-b)*(1.0+.10*ruido(X,40,3)))
apaga(mg,m); infla(mg,.0055,3); uvcil(mg,c); tinta('rendamanga',15,(.50,.445,.335),.8,ruido=(20,.25),mancha=((.24,.17,.10),6,.52,.2,.6),cav=0)
# saia-sino sobre armação de crinolina, com rasgo que mostra os arcos
zc=1.045*e; ce,rr=contorno(cp,zc,.02); perfil=lambda v:.012+.40*(1-(1-v)**2.1)**.85; H=zc-.035
def fs(u,v): t=u*2*pi; R=rr(t)+perfil(v)*(1+.10*max(0,-C(t))); g=.010*S(t*17+1.5*S(t*3))*min(1,v*5)*(1-.4*v)+.014*S(t*7+2)*v+.004*S(t*41)*min(1,v*8)*(1-v); return (ce[0]+S(t)*(R+g),ce[1]-C(t)*(R+g)*.97+.05*max(0,-C(t))*v,zc+.004-H*v)
nu,nv=260,110; sa=grade('saia',fs,nu,nv,(1.8,1.)); 
RX=lambda X:np.hypot((np.arctan2(X[:,0],-(X[:,1]-ce[1]))-.62)*.42,(X[:,2]-.30*e)/1.35)-.155*e+.030*ruido(X,24,5,3) # rasgo na frente, à esquerda dela
esgarca(sa,lambda X:np.maximum(-RX(X),(.050+.045*ruido(X,17,8,3))-X[:,2])); solid(sa,.004,0,1)
bab=[]; bf=[]
for i,(v0,L,n) in enumerate(((.12,.20,66),(.36,.21,84),(.60,.235,100))):
    def fb(u,v,v0=v0,L=L,n=n): t=u*2*pi; vv=v0+v*L; p=np.array(fs(u,min(1,vv))); R=np.array([S(t),-C(t),0]); k=.010+.030*v**.8+.0085*S(t*n+2.*S(t*5))*(.25+v)+.010*S(t*9+i)*v; q=p+R*k; q[2]+=.010*S(t*13+i*2)*v; return tuple(q)
    b=grade('bab',fb,n*8,16,(2.2,.22)); esgarca(b,lambda X:np.maximum(-RX(X)-.012,(np.array([fs(.5,v0+L)[2]]*len(X))+.050*np.clip(ruido(X,21,20+i,3),0,1))-X[:,2])); solid(b,.0022,0); bab.append(b)
    q=[np.array(fs(u,v0))+np.array([S(u*2*pi),-C(u*2*pi),0])*.014 for u in np.linspace(0,1,220)[:-1]]; f=tubo('friso',[p+[0,0,.003*S(k*.9)] for k,p in enumerate(q)],.0060,8,True); bf.append(f)
arc=[]
for z0 in (.10,.24,.38,.52,.66,.80): v=(zc-z0*e)/H; arc.append(tubo('arco',[(lambda p:(ce[0]+(p[0]-ce[0])*.955,ce[1]+(p[1]-ce[1])*.955,p[2]))(fs(u,v)) for u in np.linspace(0,1,70)[:-1]],.0042,7,True))
for k in range(10): u=k/10+.03; arc.append(tubo('fit',[(lambda p:(ce[0]+(p[0]-ce[0])*.955,ce[1]+(p[1]-ce[1])*.955,p[2]))(fs(u,v)) for v in np.linspace(.05,.93,24)],.0030,6))
ang=grade('anagua',lambda u,v:(lambda p,t:(ce[0]+(p[0]-ce[0])*(.62-.10*v)+.012*S(t*15)*v*S(t),ce[1]+(p[1]-ce[1])*(.62-.10*v),p[2]))(np.array(fs(u,v*.95)),u*2*pi),90,24,(1.,1.)); 
# decote de babado (berta), faixa e laço
bt=[]
bco=bvh(co_,mg,cp)
for k,(L,z0) in enumerate(((.105,.012),(.070,.018))):
    def fbt(u,v,L=L,z0=z0):
        t=u*2*pi; x=S(t)*.200*e*(1-.10*abs(C(t))**2); y=ce[1]-C(t)*(.112 if C(t)>0 else .102)*e; z=1.318*e+.040*abs(S(t))**3+z0-L*v; n=np.array([S(t),-C(t)*1.1,0]); w=.012+.030*v**.8+.0085*S(t*46+k*2)*(.3+v); h=bco.find_nearest(Vector((x,y,z)),.3); return tuple(np.array(h[0])+np.array(h[1])*(w)*.6+n*w*.6+[0,0,.006*S(t*9)*v])
    b=grade('berta',fbt,380,12,(1.4,.1)); esgarca(b,lambda X:(1.318*e+z0-L+.020*np.clip(ruido(X,30,40+k,3),0,1)+.040*np.abs(X[:,0]/.2)**3)-X[:,2]); solid(b,.0020,0); bt.append(b)
fx=grade('faixa',lambda u,v:(lambda t:(ce[0]+S(t)*(rr(t)+.0085+.003*S(v*pi*3)),ce[1]-C(t)*(rr(t)+.0085+.003*S(v*pi*3)),zc-.012+.058*v+.010*C(t)))(u*2*pi),110,12,(1.,.06)); solid(fx,.002,1); yb=ce[1]+rr(pi)+.030; la=[fx]
for s in (1,-1):
    la.append(solid(grade('laco',lambda u,v,s=s:(s*(.012+.105*S(u*pi)**.8*(.8+.2*v)),yb+.016+.026*C(u*2*pi-1.2),zc+.018+(v-.5)*(.030+.055*S(u*pi))-.030*S(u*pi)),30,8),.002,0)); la.append(solid(grade('ponta',lambda u,v,s=s:(s*(.010+.050*v)+(u-.5)*(.045+.035*v),yb+.022+.13*v**.8+.008*S(v*9+u*3),zc+.01-.52*v),10,40),.002,0))
la.append(bola((0,yb+.018,zc+.018),.020,(1.1,.8,.95),16))
# cordão do espartilho na frente e mancha antiga
lac=[]; bv=bvh(cp)
for i in range(8):
    z=(1.075+.029*i)*e
    for s in (1,-1): p=[(s*(.017-.034*t),ray(bv,s*(.017-.034*t),z+.029*e*t,-.12)-.0028,z+.029*e*t) for t in np.linspace(0,1,8)]; lac.append(tubo('cd',p,.0017,6)); lac.append(anel((s*.018,ray(bv,s*.018,z,-.12)-.0012,z),.0036,.0011,12))
# ---- coroa de velas derretidas e rosas secas ----
hd=bvh(r,casco); zk=c.co[2]+.072*e; cy=c.co[1]+.088*e; cera=[];cha=[];ros=[];fol=[]
def cir(t,f=.0,z=0): h=hd.ray_cast(Vector((S(t)*.4,cy-C(t)*.4,zk+z)),Vector((-S(t),C(t),0)))[0]; return np.array([h.x,h.y,h.z])+np.array([S(t),-C(t),0])*f
ros.append(tubo('galho',[cir(t,.010+.003*S(t*7),.004*S(t*5)) for t in np.linspace(0,2*pi,60)[:-1]],.0055,8,True)); fol.append(ros.pop())
def rosa(p,n,R,k0=0,m=13):
    n=np.array(n,float); n/=np.linalg.norm(n); a=np.cross(n,[0,0,1.]); a/=np.linalg.norm(a); b=np.cross(n,a); L=[]
    for i in range(m):
        t0=i*2.4+k0; r0=R*(.16+.84*(i/m)**.75)
        def fp(u,v,t0=t0,r0=r0,i=i): t=t0+(u-.5)*(2.3-.7*i/m); q=r0*(.50+.62*v+.10*v*v); h=R*(.62*(1-(i/m))+.45*v-.55*v*v*(i/m)); return tuple(p+(a*C(t)+b*S(t))*q+n*(h+R*.05*S(u*9+i)*v))
        L.append(solid(grade('pet',fp,8,6),R*.045,0))
    return L
for i in range(9):
    t=i/9*2*pi+.35; n=np.array([S(t),-C(t),.55]); ros+=rosa(cir(t,.013),n,.0185+.004*S(i*5),i)
    for q in (-.16,.17): p=cir(t+q,.012,.004*S(i)); d=np.array([S(t+q*3),-C(t+q*3),.2-.8*(i%2)]); s_=np.cross(d,n); s_/=np.linalg.norm(s_); fol.append(solid(grade('fo',lambda u,v:tuple(p+d*.040*v+s_*(u-.5)*.022*S(min(1,v*1.02)*pi)**.7+n*(.004+.006*S(v*3)+.006*abs(u-.5))),4,8),.0006,0))
for i,(t,h) in enumerate(((0,.115),(.62,.085),(-.62,.10),(1.35,.070),(-1.35,.060),(2.3,.080),(-2.3,.095))):
    p=cir(t,.006,.004); n=np.array([S(t),-C(t),0])*.10+np.array([0,0,1.]); n/=np.linalg.norm(n); cera.append(tubo('vela',[p-n*.012,p+n*h*.9,p+n*h,p+n*(h-.004)],[.0105,.0098,.0088,.004],14)); 
    for k in range(6): a=k*1.05+i; q=p+np.array([C(a),S(a),0])*.0102; L=h*rg.uniform(.25,.85); cera.append(tubo('pingo',[q+n*(h-.002),q+n*(h-L*.6),q+n*(h-L),q+n*(h-L-.003)],[.0022,.0030,.0040,.001],7))
    cera.append(bola(p+n*.004,.019,(1,1,.36),14)); cha.append(tubo('ch',[p+n*(h+.004),p+n*(h+.010),p+n*(h+.018),p+n*(h+.034)],[.0016,.0050,.0044,.0003],8)); fol.append(tubo('pav',[p+n*h,p+n*(h+.007)],.0009,5))
# buquê morto amarrado à cintura, de cabeça para baixo
q0=np.array(fs(-.085,.26))+np.array([-.02,-.060,.0]); 
for i in range(9): a=i*2.4; rr_=.030*math.sqrt(i/9); p=q0+np.array([C(a)*rr_*1.5,S(a)*rr_*.7-.010,-.105-.030*S(i*3)]); ros+=rosa(p,(C(a)*.6,-.45,-1),.021,i,10); fol.append(tubo('cb',[q0+np.array([C(a)*.006,S(a)*.006,.055]),q0,p],.0024,6))
la+=[anel(q0+[0,0,.004],.013,.0045,18,(0,0,1)),tubo('ft',[q0+[0,-.010,.004],np.array(fs(-.083,.15))+[0,-.035,.01],np.array(fs(-.080,.05))+[0,-.022,.0],np.array(fs(-.08,.0))+[0,-.008,.004]],.0042,7)]
al=[]; a,b=c.J('finger4-1.L'),c.J('finger4-1.L','t'); d=(b-a)/np.linalg.norm(b-a); al.append(anel(a+d*.45*np.linalg.norm(b-a),.0092,.0014,22,d)); 
per=[]; bn=bvh(co_)
for t in np.linspace(-1,1,33): x=.056*t; z=zp-.030-.030*(1-t*t)**.7; y=ray(bn,x,z,-.05); per.append(bola((x,y-.0062,z),.0042,seg=10))
# ---- cabelo ondulado, solto até a cintura ----
ob=(bvh(r,casco),bvh(co_,cp,mg,*bt)); HM=Massa(); talhado(HM,cabelo_mechas,c,casco,125,1,lambda q:.64 if q[1]>.0 else .50,[a1,a1,a2,a3],ob,.0160,5,zc=.045,tras=.75,lado=.75,vol=.016,onda=(.021,.21),frente=.14,seg=14,raio=.013,junta=.8,folga=.005,avulsos=0,fat=2.1,sul=5,ns=34,perfil=MECHA,ao0=.7,filtro=lambda X:1+1.2*(X[:,1]>c.co[1]+.12*e))
hd_=bvh(r,casco)
for k in range(30): # penugem que escapa na testa e na têmpora
    t=(rgp:=np.random.default_rng(k)).uniform(-1.25,1.25); h=hd_.ray_cast(Vector((S(t)*.4,c.co[1]+.09*e-C(t)*.4,c.co[2]+(.066-.036*abs(t)/1.25)*e)),Vector((-S(t),C(t),0)))
    if h[0] is not None: fio(h[0],np.array([S(t)*.9+rgp.normal()*.3,-.35,.25+rgp.normal()*.4]),h[1],.030*rgp.uniform(.4,1.3),.0007,a2,(S(t)*.5+rgp.normal()*.5,.3,-1.6),seg=4)
# ---- véu ----
nu,nv=110,120; VL=1.52*e
def fv(u,v): t=pi+(u-.5)*2.9*(1-.2*v); p=cir(t,.016,.020) if v==0 else None; k=v**.7; b=cir(t,.016,.020); return tuple(b+np.array([S(t)*(.10*k+.16*v),-C(t)*(.09*k+.34*v)+.02,.030*S(min(1,v*7)*pi)-VL*v*(1-.06*v)])+np.array([.012*S(u*37)*k,.014*C(u*31)*k,0]))
cr=grade('coll',lambda u,v:fs(u,v),60,20); infla(cr,.045); colide(cr,.004); colide(mg,.004); colide(co_,.004); cs=copia(casco,'cc'); infla(cs,.014); colide(cs,.004); ve=grade('veu',fv,nu,nv,(1.9,1.6)); fora(ve,(0,1,0)); pano(ve,46,[1. if k<nu+1 else 0 for k in range((nu+1)*(nv+1))],dobra=.12,massa=.12,coli=.005,q=5); rasga(ve,nu,nv,.13,9); [O.remove(x) for x in (cr,cs)]
tinta('veu',15,(.50,.46,.37),.75,ruido=(8,.25),mancha=((.26,.19,.115),3.5,.52,.2,.6),barra=(.05,.55,(.13,.095,.065),.8),cav=0)
PS=lambda X:(lambda f,l:dict(hips=1-f,ulL=f*l,ulR=f*(1-l)))(np.clip((1.0*e-X[:,2])/.9,0,1)*.34,.5+.5*np.tanh(X[:,0]/.12))
PV=lambda X:(lambda h,b,d:dict(head=h,chest=(1-h)*(1-b),cA=(1-h)*b*(1-d),cB=(1-h)*b*d))(sm(zp-.05,zp+.06,X[:,2]),sm(1.40*e,1.08*e,X[:,2]),sm(1.05*e,.55*e,X[:,2]))
parte(r,7600,2.6,'corpo',(.0015,.004),['pele'],leve=.72); parte(of,1100,2.2,'head',(.0008,.002),['olho'],leve=.7); tinta('talha',13,cav=.5); hal,hba=HM.fecha('mechas',0.003,it=1); parte(hal,9000,1.2,'cabelo',(.006,.013),['talha'],baixo=hba,leve=.5); parte(casco,900,.6,'head',(.002,.005),['casco']); parte(co_,2200,1.3,'corpo',(.0015,.004),['pele']); parte(junte('maos',mm),3200,1.2,'corpo',(.0015,.004),['pele']); parte(junte('unhas',gar),360,1.,'corpo',(.0008,.002),['unha'])
parte(cp,2600,1.4,'tronco',(.0016,.0032),['corpete']); parte(mg,1900,.5,'corpo',(.002,.004),['rendamanga'],det='uv'); parte(sa,4800,.85,PS,(.0022,.004),['saia','avesso']); parte(junte('babados',bab),9000,.72,PS,(.0014,.0028),['renda']); parte(junte('frisos',bf),2200,.7,PS,(.001,.002),['fita']); parte(junte('arcos',arc),2600,.6,PS,(.001,.002),['ferrugem']); parte(ang,700,.4,PS,(.003,.006),['avesso']); parte(junte('berta',bt),4200,1.,'corpo',(.0014,.0028),['renda'])
parte(junte('lacos',la),1700,.9,'hips',(.0014,.0028),['fita']); parte(junte('cordoes',lac),1100,1.,'tronco',(.0006,.0012),['fita']); parte(junte('cera',cera),2300,1.4,'head',(.0008,.0016),['cera']); parte(junte('chamas',cha),300,.8,'head',(.0006,.0012),['chama']); parte(junte('rosas',ros),5600,1.1,lambda X:dict(head=(X[:,2]>1.3*e)*1.,hips=(X[:,2]<=1.3*e)*1.),(.0007,.0014),['rosaseca']); parte(junte('folhas',fol),1500,1.,lambda X:dict(head=(X[:,2]>1.3*e)*1.,hips=(X[:,2]<=1.3*e)*1.),(.0007,.0014),['folhaseca']); parte(junte('alianca',al),160,1.4,'haL',(.0006,.0012),['ouro']); parte(junte('perolas',per),1100,1.,'chest',(.0006,.0012),['perola']); parte(ve,2600,.42,PV,(.003,.006),['veu'],det='uv')
O.remove(tr); assa(c)

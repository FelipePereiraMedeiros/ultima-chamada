"""crânio colossal do Abismo (js/render/craniofera.js): fera antiga de focinho curto, chifres anelados (um partido), meio enterrada; esculpido, reduzido, com o tom das cavidades e a normal do original em cada vértice"""
from bicho import *
import base64
from scipy.spatial import cKDTree
G_=1.12; rg=np.random.default_rng(7); L_=lambda pts,j:[tuple(np.array(p)+rg.normal(size=3)*j) for p in pts]
def quebra(a,b,n,j):
    """linha quebrada de a até b, com desvios"""
    a,b=A(*a),A(*b); return [tuple(a+(b-a)*i/n+(rg.normal(size=3)*j if 0<i<n else 0)) for i in range(n+1)]
F=Campo((-3.75,-1.9,-3.3),(3.75,2.45,2.35),.034)
# caixa do cérebro baixa e comprida, crista no alto, testa larga
F.elip((0,.30,-1.45),(1.12,.92,1.35),.1); F.elip((0,.50,-.45),(1.16,.60,.80),.3); F.tubo([(0,1.00,-.35),(.02,1.36,-1.2),(0,1.38,-2.0),(0,.95,-2.75)],(.14,.17,.18,.20),.22); F.elip((0,-.55,-1.4),(.75,.5,1.1),.3)
for s in (-1,1):
    F.tubo([(s*.14,.50,.50),(s*.58,.72,.54),(s*1.14,.60,.26),(s*1.50,.14,-.10),(s*1.48,-.38,-.02)],(.23,.25,.25,.16,.18),.09)       # sobrancelha até a maçã do rosto
    F.tubo([(s*.86,-.70,.62),(s*1.46,-.50,.06),(s*1.86,-.36,-.75),(s*1.80,-.28,-1.35),(s*1.25,-.20,-2.0)],(.25,.27,.16,.15,.24),.10,esc=(1.35,.80,1))  # arco da face
F.elip((0,-.52,.62),(.80,.66,1.05),.18); F.tubo([(0,.42,.45),(0,.26,.95),(0,.06,1.42)],(.30,.25,.15),.14); F.elip((0,-1.00,.80),(.90,.36,1.15),.12)
for s in (-1,1): F.tubo([(s*.52,-.05,.92),(s*.70,-.62,1.32),(s*.70,-1.12,1.44)],(.12,.22,.25),.12)          # raiz da presa
for s in (-1,1): F.elip((s*1.12,.02,-.48),(.46,.55,.13),.08)
for s in (-1,1):
    F.elip((s*.85,.06,.42),(.48,.45,.70),.035,corta=True,rot=(0,s*.28,s*.10)); F.elip((s*.70,.0,-.10),(.34,.32,.55),.1,corta=True,rot=(0,s*-.3,0))      # órbita e o fundo dela
    F.elip((s*1.36,.12,-1.22),(.32,1.0,.58),.08,corta=True); F.elip((s*.86,-.60,1.02),(.10,.08,.2),.04,corta=True); F.elip((s*1.14,-.86,.25),(.28,.26,.5),.12,corta=True)
# nariz aberto em pera, com o osso do meio partido
F.elip((-.17,-.44,1.60),(.25,.33,.85),.05,corta=True); F.elip((.17,-.44,1.60),(.25,.33,.85),.05,corta=True); F.elip((0,-.16,1.62),(.20,.32,.72),.06,corta=True); F.tubo([(0,-.74,.9),(.02,-.60,1.36),(.03,-.38,1.10)],(.06,.045,.04),.05)
F.elip((0,-1.62,.45),(.58,.55,1.15),.08,corta=True)
# dentes de cima: gastos, tortos, com falhas
DT=[]
def d(F,x,y,z,l,r,inc=(0,0),r2=None,k=.02,esc=(1,1,1)): DT.append([(x,y-.06,z),(x+inc[0],y-l,z+inc[1]),r]); F.tubo([(x,y+.12,z),(x+inc[0]*.5,y-l*.5,z+inc[1]*.5),(x+inc[0],y-l,z+inc[1])],(r*.92,r,r*(r2 or .72)),k,esc=esc,n=3)
for x,l,r in ((-.43,.36,.12),(-.18,.44,.135),(.08,.31,.13),(.47,.40,.115)): d(F,x,-1.17,1.88-.45*x*x,l,r,(rg.normal()*.05,.07),.82) if 0 else None
F.elip((.285,-1.34,1.86),(.09,.13,.12),.03,corta=True)
F.tubo([(-.73,-1.05,1.44),(-.76,-1.26,1.52)],(.26,.25),.05); F.tubo([(.73,-1.10,1.46),(.79,-1.42,1.56)],(.22,.19),.03); DT+=[[(-.76,-1.32,1.52),(-.80,-1.7,1.56),.2],[(-.80,-1.7,1.56),(-.80,-2,1.5),.14],[(.74,-1.25,1.5),(.79,-1.5,1.56),.2]]; F.elip((.86,-1.62,1.62),(.26,.16,.26),.01,corta=True,rot=(.4,0,.5))
for s in (-1,1):
    for i in range(5):
        if (s,i) in ((1,1),(-1,3)): F.elip((s*(.86+.02*i),-1.28,1.06-.31*i),(.10,.13,.10),.03,corta=True); continue
        d(F,s*(.85+.025*i),-1.16,1.06-.31*i,.26+.07*rg.random(),.145,(s*.02,rg.normal()*.03),.86)
# rombo na testa e rachaduras largas que descem dele
F.elip((.50,1.02,.14),(.21,.26,.34),.012,corta=True,rot=(.5,.3,.5)); F.elip((.72,.98,.0),(.20,.15,.34),.012,corta=True,rot=(.4,.1,-.3)); F.elip((.36,.98,-.04),(.13,.24,.24),.012,corta=True); F.elip((.55,.62,-.45),(.42,.38,.55),.03,corta=True)
# chifres: o esquerdo dá a volta para a frente; o direito partiu
HE=[(-.80,.78,-.95),(-1.45,1.42,-1.30),(-2.30,1.66,-1.45),(-3.02,1.22,-1.05),(-3.24,.48,-.25),(-3.02,.02,.62),(-2.62,.12,1.30),(-2.42,.50,1.62)]; RE=(.50,.46,.41,.355,.285,.21,.12,.03)
HD=[(.80,.78,-.95),(1.45,1.44,-1.32),(2.20,1.74,-1.52),(2.72,1.62,-1.42)]; RD=(.50,.46,.41,.37)
F.tubo(HE,RE,.10,n=6); F.tubo(HD,RD,.10,n=6)
for s in (-1,1): F.tubo([(s*.80,.80,-.93),(s*1.05,1.05,-1.08)],(.57,.55),.12)
for c,r,q in (((2.95,1.95,-1.35),(.42,.30,.5),(.3,.2,.7)),((2.98,1.35,-1.65),(.36,.34,.3),(.8,.1,.2)),((2.80,1.60,-1.05),(.30,.16,.25),(.1,.4,.9)),((-2.30,.62,1.70),(.12,.10,.12),(0,0,.5))): F.elip(c,r,.015,corta=True,rot=q)
F.tubo([(2.72,1.60,-1.42),(2.35,1.70,-1.48)],(.15,.10),.03,corta=True)
o=F.malha('cr',2)
def anel(H,R,fim):
    q=suave(np.c_[np.array(H,float),R],10); c=q[:,:3]; cp=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; K=cKDTree(c)
    def f(X):
        D,i=K.query(X); s=cp[i]+.05*ruido(X,3,4); w=(D<q[i,3]*1.35)*sm(.62,.80,cp[i])*sm(fim,fim-.7,cp[i]); ph=(np.maximum(s,0)**1.08/.29)%1; return w*q[i,3]*(.21*(np.where(ph<.65,ph/.65,(1-ph)/.35))-.09)
    return f
aE,aD=anel(HE,RE,5.6),anel(HD,RD,9)
def rel(X):
    x,y,z=X.T; corno=(np.abs(x)>1.25)*(y>.75)+(x<-2.1); so=lambda v,w:np.clip(1-np.abs(v)/w,0,1)
    zz=lambda t:.055*(2*np.abs((t*3.1)%1-.5)*2-1)+.02*S(t*37)
    cor=so(z+.50+.25*x*x+zz(x),.06)*(y>.6)*(np.abs(x)<.95); sag=so(x-.03-zz(z),.04)*(y>.8)*(z<-.5)*(z>-2.4)*0; nas=so(z-.62-.18*np.abs(x)-zz(x*1.7)*.6,.055)*(y>.15)*(np.abs(x)<.45); zig=so(z+.35+zz(y*1.6)*.8,.055)*(y<-.05)*(y>-.8)*(np.abs(x)>1.4)
    f=1-np.clip(corno,0,1); return aE(X)+aD(X)+f*(-.070*np.maximum(np.maximum(cor,sag),np.maximum(nas,zig))+.022*ruido(X,3.2,5)-.035*sm(.42,.62,ruido(X,4.5,8)))+.008*ruido(X,11,6)
desl(o,rel)
# inclina, afunda e centraliza
T=lambda X,r,t,e=G_:(X*e)@rmat(r).T+np.array(t)
def poe(o,r,t,e=G_): return setco(o,(lambda Y:np.c_[Y[:,0],-Y[:,2],Y[:,1]])(T(jco(o),r,t,e)))
poe(o,(.05,0,-.085),(.02,1.84,.36))
# mandíbula caída, enterrada: só a frente e as pontas dos dentes saem do chão
M_=Campo((-1.5,-.75,-1.2),(1.5,1.1,1.5),.034); arco=[(-1.12,-.25,-1.0),(-1.0,-.08,-.1),(-.74,.0,.62),(-.30,.04,.98),(.30,.02,1.0),(.76,-.06,.62),(1.02,-.2,-.1),(1.12,-.4,-1.0)]; M_.tubo(arco,(.26,.27,.28,.27,.27,.28,.27,.26),.05,esc=(1,.8,1)); 
for x,l,r in ((-.40,.26,.10),(-.16,.32,.11),(.10,.22,.11),(.36,.30,.10)): M_.elip((x,.16,1.0-x*x*.5),(r*1.25,.16,r*1.4),.06)
M_.tubo([(-.72,.05,.72),(-.78,.22,.80)],(.25,.24),.05); M_.tubo([(.74,.02,.70),(.84,.34,.86)],(.20,.17),.03); M_.elip((.95,.52,.95),(.25,.14,.28),.01,corta=True,rot=(.3,0,-.5))
for s in (-1,1):
    for i in range(3): M_.tubo([(s*(.92+.04*i),.0,.30-.31*i),(s*(.93+.04*i),.24-.03*i,.30-.31*i)],(.14,.12),.02)
mb=M_.malha('mb',2); desl(mb,lambda X:.035*ruido(X,3.5,3)-.03*sm(.4,.6,ruido(X,5,8))+.008*ruido(X,11,2)); poe(mb,(.05,.10,.10),(.06,-.13,1.96),1.05)
# ponta do chifre partido, caída ao lado
Q=Campo((-.5,-.5,-1.3),(1.1,.6,1.3),.034); HP=[(0,.0,-1.0),(.10,.06,-.35),(.28,.05,.35),(.62,.0,.95)]; RP=(.35,.29,.20,.035); Q.tubo(HP,RP,.03,n=6); Q.elip((-.1,.25,-1.05),(.35,.25,.3),.015,corta=True,rot=(.5,.2,.4)); Q.elip((.2,-.1,-1.12),(.2,.3,.22),.015,corta=True); hp=Q.malha('hp',2); aP=anel(HP,RP,2.1); desl(hp,lambda X:aP(X)+.008*ruido(X,11,2)); poe(hp,(.10,.30,.0),(2.62,.17,1.35),1.12)
o=junte('cr',[o,mb,hp])
import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<-.10],context='VERTS'); bm.to_mesh(o.data); bm.free(); o.data.update()
Y=jco(o); print('caixa',Y.min(0).round(2),Y.max(0).round(2),'raio',np.hypot(Y[:,0],Y[:,2]).max().round(2),len(o.data.polygons))
Z0=lambda P_:T(np.array(P_,float),(.05,0,-.085),(.02,1.84,.36)); Z1=lambda P_:T(np.array(P_,float),(.05,.10,.10),(.06,-.13,1.96),1.05); Z2=lambda P_:T(np.array(P_,float),(.10,.30,.0),(2.62,.17,1.35),1.12)
alto=copia(o,'alto'); vg=o.vertex_groups.new(name='w'); w=np.clip(.12+.75*sm(.9,-1.2,Y[:,2])+.5*sm(.35,.0,Y[:,1])-.1*(Y[:,2]>1.6),.1,1); [vg.add([int(i) for i in np.where(np.round(w*20)==q)[0]],q/20,'REPLACE') for q in range(1,21)]
mod(o,'DECIMATE',ratio=2850/len(o.data.polygons),vertex_group='w',vertex_group_factor=1.); aplica(o); b=bvh(alto); XA=co(alto); NA=nor(alto); ka=cKDTree(XA); X=co(o); N=NA[ka.query(X,k=4)[1]].mean(1); N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
cv=np.array([((XA[q].mean(0)-x)@n)/.03 if len(q) else 0 for x,n,q in zip(X,N,ka.query_ball_point(X,.14))])   # >0 no fundo de fenda, <0 na quina gasta
D=np.random.default_rng(1).normal(size=(90,3)); D/=np.linalg.norm(D,axis=1)[:,None]; t=[]
for x,n in zip(X,N): t.append(1-sum(1 for v in D if b.ray_cast(Vector(x+n*.03),Vector(un(v+n*1.02)),1.5)[0])/90)
t=np.array(t); Y=jco(o); t=np.clip(sm(.10,.92,t)**1.25*np.clip(1-.55*cv,.25,1.3),.01,1); M=J2(N); f=np.array([p.vertices[:] for p in o.data.polygons]); E_=4.8; e=lambda a:base64.b64encode(a.tobytes()).decode()
Yl=((Y-np.array((.02,1.84,.36)))@rmat((.05,0,-.085)))/G_; x_,y_,z_=Yl.T; na=lambda c,r:((np.abs(x_)-c[0])/r[0])**2+((y_-c[1])/r[1])**2<1; t*=np.where(na((.85,.06),(.54,.50)),.12+.88*sm(-.10,.50,z_),1)*np.where(na((0,-.36),(.40,.50)),.2+.8*sm(.75,1.5,z_),1)
# parte: 0 osso, 1 chifre, 2 dente
pt=np.zeros(len(Y),int)
for H,R,Z,i0 in ((HE,RE,Z0,7),(HD,RD,Z0,7),(HP,RP,Z2,0)): q=suave(np.c_[np.array(H,float),R],10)[i0:]; D_,i=cKDTree(Z(q[:,:3])).query(Y); pt[D_<q[i,3]*G_*1.4]=1
for L,Z in ((DT,Z0),([[(x,.22,1.0-x*x*.5),(x,.18+l,1.06-x*x*.5),r] for x,l,r in ((-.40,.26,.10),(-.16,.32,.11),(.10,.22,.11),(.36,.30,.10))]+[[(-.76,.22,.8),(-.86,.50,.92),.2],[(-.86,.5,.92),(-.92,.92,.84),.14],[(.78,.2,.78),(.84,.4,.86),.2]],Z1)):
    for a_,b_,r in L: D_,_=dseg(Y,Z(a_),Z(b_)); pt[D_<r*1.30]=2
# rachaduras e suturas: fitas escuras e finas coladas na malha final (linha em ziguezague a -> b, vista de fora na direção v)
bl=bvh(o); FX,FN,FT,FF=[],[],[],[]
def fenda(a_,b_,v,l,zig=.05,passo=.07,Z=Z0):
    a_,b_,v=Z(a_),Z(b_),un(v); n=max(3,int(np.linalg.norm(b_-a_)/passo)); lado=un(np.cross(b_-a_,v)); q=[]
    for i in range(n+1):
        p=a_+(b_-a_)*i/n+(lado*zig*((-1)**i*.35+rg.normal()*.75) if 0<i<n else 0)+v*1.2; h=bl.ray_cast(Vector(P2(p)),Vector(P2(-v)),2.4)
        if h[0] is not None: m=J2(np.array(h[1])[None])[0]; q.append((J2(np.array(h[0])[None])[0],m if m@v>0 else -m))
    for i in range(len(q)):
        if len(q)<3: return
        p,m=q[i]; d_=un(q[min(i+1,len(q)-1)][0]-q[max(i-1,0)][0]); w_=un(np.cross(d_,m))*l*.62*(1-i/(len(q)-1))**.6*rg.uniform(.7,1.3)*.5+1e-4; k=len(Y)+len(FX)
        FX.extend([p+m*.014-w_,p+m*.014+w_]); FN.extend([m,m]); FT.extend([.05,.05])
        if i and np.linalg.norm(p-q[i-1][0])<.32: FF.extend([(k-2,k,k-1),(k-1,k,k+1)])
fr,ci=(0,.15,1),(0,1,.25)
fenda((.34,.95,.10),(-.52,.70,.4),(0,.8,.7),.085); fenda((-.20,.80,.4),(-.42,1.05,-.6),ci,.05); fenda((.44,.80,.40),(.30,.30,.70),fr,.075); fenda((.74,.90,.10),(1.42,.35,.0),(.5,.5,.8),.07)
fenda((-.60,-.18,1.2),(-1.0,-.95,.9),(-.45,.1,1),.07); fenda((-.75,-.50,1.1),(-1.25,-.62,.45),(-.7,.2,.8),.045); fenda((.62,-1.02,1.6),(.58,-.35,1.2),(.4,.1,1),.065); fenda((-.30,-1.12,1.9),(-.38,-.72,1.7),fr,.055); fenda((1.75,-.30,-.2),(1.35,-.62,.3),(.8,.1,.7),.055)
fenda((-1.72,-.15,-.75),(-1.66,-.62,-.55),(-1,.1,.2),.05,.07); fenda((-.10,.30,1.3),(-.36,.40,.55),(-.5,1,.6),.04); fenda((-.95,.75,-1.6),(-.3,1.2,-.7),(-.5,1,0),.07); fenda((-1.0,.1,-1.6),(-.6,.9,-2.2),(-1,.4,-.3),.08); fenda((1.0,.0,-1.8),(.5,.95,-1.9),(1,.5,-.2),.07)
fenda((.10,.10,1.3),(.04,-.35,1.4),(0,.1,1),.07,.07,.085,Z1); fenda((-.62,.2,.9),(-.45,-.1,1.1),(-.4,.2,1),.05,.05,.08,Z1)
FF=[t_ if np.cross(np.array(FX)[t_[1]-len(Y)]-np.array(FX)[t_[0]-len(Y)],np.array(FX)[t_[2]-len(Y)]-np.array(FX)[t_[0]-len(Y)])@FN[t_[0]-len(Y)]>0 else t_[::-1] for t_ in FF]
k9=len(Y); print('fitas',len(FF)); Y=np.r_[Y,FX]; M=np.r_[M,FN]; t=np.r_[t,FT]; f=np.r_[f,FF]; pt=np.r_[pt,np.zeros(len(FX),int)]
# dentes da frente, um a um: gastos em bisel, de tamanho e giro desiguais
def solto(a_,m_,b_,r,ch=(1.12,.82),ponta=.55,Z=Z0,n=8):
    global Y,M,t,f,pt; c=suave(np.array([Z(a_),Z(m_),Z(b_)]),2)[[0,1,2,3,4]]; g=rg.uniform(-.25,.25); R_=np.array([1.,1.06,1.0,.84,ponta])*r; V,NV,TV=[],[],[]; d0=un(c[-1]-c[0]); ex=un(np.cross(A(0,1,0),A(0,0,1)+.0)); ex=A(np.cos(g),0,np.sin(g)); bis=rg.normal(size=2)*.22; W=[(i,j) for i in range(5) for j in range(n)]
    for i,j in W+[(4,j) for j in range(n)]+[(5,0)]:
        k=min(i,4); d_=un(c[min(k+1,4)]-c[max(k-1,0)]); u=un(ex-d_*(ex@d_)); w=np.cross(d_,u); an=2*pi*j/n; o_=u*np.cos(an)*ch[0]+w*np.sin(an)*ch[1]; ri=R_[k]*(1+.07*np.sin(j*2.4+a_[0]*9+i)); p=c[k]+(o_*ri if i<5 else 0)+(d_*(o_@(u*bis[0]+w*bis[1]))*r*1.6 if i>=4 else 0)+(d_*r*.10 if i==5 else 0); top=len(V)>=5*n
        V.append(p); NV.append(d_ if top else un(o_+d_*(.12*k))); TV.append(.55 if top else (.10,.45,.85,1,1)[k])
    k0=len(Y); T_=[]
    for i in range(4):
        for j in range(n): a1,b1=k0+i*n+j,k0+i*n+(j+1)%n; T_+=[(a1,b1,a1+n),(b1,b1+n,a1+n)]
    T_+=[(k0+5*n+j,k0+5*n+(j+1)%n,k0+6*n) for j in range(n)]; V=np.array(V); NV=np.array(NV); T_=[q if np.cross(V[q[1]-k0]-V[q[0]-k0],V[q[2]-k0]-V[q[0]-k0])@NV[q[0]-k0]>0 else q[::-1] for q in T_]
    Y=np.r_[Y,V]; M=np.r_[M,NV]; t=np.r_[t,TV]; f=np.r_[f,T_]; pt=np.r_[pt,np.full(len(V),2)]
for x,l,r in ((-.43,.44,.145),(-.14,.56,.165),(.13,.36,.14),(.46,.50,.145)): z=1.97-.45*x*x; e_=rg.normal()*.04; solto((x,-1.12,z-.04),(x+e_*.4,-1.2-l*.5,z+.04),(x+e_,-1.2-l,z+.05),r)
solto((-.74,-1.15,1.48),(-.80,-1.62,1.62),(-.80,-2.05,1.52),.215,(1,1),.38)
for x,l,r in ((-.42,.30,.12),(-.15,.38,.13),(.13,.24,.125),(.40,.36,.12)): z=1.02-.5*x*x; e_=rg.normal()*.04; solto((x,.08,z),(x+e_*.5,.22+l*.4,z+.03),(x+e_,.22+l,z+.02),r,Z=Z1)
solto((-.74,.10,.76),(-.86,.52,.93),(-.93,.98,.86),.20,(1,1),.30,Z1)
# fora o que ninguém vê (e o de fora primeiro, para o de dentro nem ser pintado): nem o jogador em volta (olho a 1,6 m) nem o céu, que faz a sombra
from mathutils.bvhtree import BVHTree
bt=BVHTree.FromPolygons([tuple(v) for v in Y],[tuple(map(int,q)) for q in f]); OL=np.array([(rr*S(a),h,rr*C(a)) for a in np.linspace(0,2*pi,28,endpoint=False) for rr,h in ((5.6,1.7),(7.5,1.9),(11,1.7))]+[(30*S(a)*.7,30,30*C(a)*.7) for a in np.linspace(0,2*pi,8,endpoint=False)]+[(0,30,0)])
def visto(q):
    v=Y[q]; n=un(np.cross(v[1]-v[0],v[2]-v[0])); c=v.mean(0)
    for p in (c,*(v*.85+c*.15)):
        p=p+n*.004
        for o_ in OL:
            d_=o_-p
            if d_@n>0 and bt.ray_cast(Vector(p),Vector(un(d_)),40)[0] is None: return True
    return False
f=np.array([q for q in f if visto(q)]); f=f[np.argsort(-np.linalg.norm((Y[f].mean(1)-A(0,1.5,0))*A(1,.8,1),axis=1),kind='stable')]; us,iv=np.unique(f,return_inverse=True); f=iv.reshape(-1,3); Y,M,t,pt=Y[us],M[us],t[us],pt[us]
print('partes',np.bincount(pt))
open('/home/claude/ua-arte/3d/js/render/craniofera.js','w').write("/* crânio colossal do Abismo: gerado por fontes3d/gente/cranio_abismo.py; mesmo formato do crânio de nichos */\nimport { malhaB64 } from './cranio.js';\nlet g = null;\n/* parte de cada vértice: 0 osso, 1 chifre, 2 dente */\nexport const PARTE = '%s';\nexport const cranioFera = () => (g ||= malhaB64('%s', '%s', '%s', '%s', %s));\n"%(''.join(map(str,pt)),e(np.round(Y/E_*32767).astype('<i2')),e(np.round(M*127).astype('i1')),e(np.round(t*255).astype('u1')),e(f.astype('<u2')),E_)); print(len(Y),len(f))

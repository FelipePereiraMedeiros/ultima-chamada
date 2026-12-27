"""oficina das criaturas: corpo esculpido por campo de distância (uniões suaves), no sistema do jogo (y para cima, z para a frente),
e o mesmo assado, fios e gravação dos campeões (gente.py)"""
import gente
from gente import *
from roupas import rasga, esgarca, papel, corrente, pontos, borda
from skimage import measure
P2=lambda p:np.array([p[0],-p[2],p[1]],float)            # jogo -> Blender
J2=lambda X:np.c_[X[:,0],X[:,2],-X[:,1]]                  # Blender -> jogo
A=lambda *p:np.array(p,float)
un=lambda v:np.asarray(v,float)/(np.linalg.norm(v)+1e-12)
jco=lambda o:J2(co(o)); jnor=lambda o:J2(nor(o))
def dseg(P,a,b): v=b-a; t=np.clip(((P-a)@v)/(v@v+1e-12),0,1); return np.linalg.norm(P-a-t[...,None]*v,axis=-1),t
class Campo:
    """grade de distâncias; une/corta primitivas só na caixa de cada uma"""
    def __init__(s,lo,hi,h=.008): s.lo=np.array(lo,float); s.h=h; s.n=np.ceil((np.array(hi)-s.lo)/h).astype(int)+1; s.D=np.full(s.n,.2,np.float32); s.ax=[s.lo[i]+np.arange(s.n[i])*h for i in range(3)]
    def op(s,f,lo,hi,k,corta=False):
        m=k+.02+2*s.h; a=np.maximum(0,np.floor((np.array(lo)-m-s.lo)/s.h).astype(int)); b=np.minimum(s.n,np.ceil((np.array(hi)+m-s.lo)/s.h).astype(int)+1)
        if (b<=a).any(): return s
        G=np.stack(np.meshgrid(*[s.ax[i][a[i]:b[i]] for i in range(3)],indexing='ij'),-1).astype(np.float32); d=f(G); sl=tuple(slice(a[i],b[i]) for i in range(3)); D=s.D[sl]
        if corta: d=-d; h=np.maximum(k-np.abs(D-d),0)/max(k,1e-6); s.D[sl]=np.maximum(D,d)+h*h*k*.25
        else: h=np.maximum(k-np.abs(D-d),0)/max(k,1e-6); s.D[sl]=np.minimum(D,d)-h*h*k*.25
        return s
    def tubo(s,pts,r,k=.03,esc=(1,1,1),n=5,corta=False):
        """membro: curva suave com raio por ponto; esc achata a seção"""
        e=np.array(esc,float); p=np.array(pts,float); r=np.broadcast_to(np.asarray(r,float),(len(p),)); q=suave(np.c_[p,r],n) if len(p)>2 else np.c_[p,r]; rr=q[:,3]; c=q[:,:3]*e; m=rr.max()/e.min()
        def f(G):
            g=G*e; d=np.full(g.shape[:-1],9.,np.float32)
            for i in range(len(c)-1): a,t=dseg(g,c[i],c[i+1]); d=np.minimum(d,a-(rr[i]+(rr[i+1]-rr[i])*t))
            return d/e.max()**.5
        return s.op(f,q[:,:3].min(0)-m,q[:,:3].max(0)+m,k,corta)
    def elip(s,c,r,k=.03,rot=None,corta=False):
        c=np.array(c,float); r=np.array(r,float); R=np.eye(3) if rot is None else rmat(rot); m=r.max()
        def f(G): q=(G-c)@R; k0=np.linalg.norm(q/r,axis=-1); k1=np.linalg.norm(q/(r*r),axis=-1)+1e-6; return k0*(k0-1)/k1
        return s.op(f,c-m,c+m,k,corta)
    def caixa(s,c,b,k=.01,rot=None,rd=.01,corta=False):
        c=np.array(c,float); b=np.array(b,float)-rd; R=np.eye(3) if rot is None else rmat(rot); m=np.linalg.norm(b)+rd
        def f(G): q=np.abs((G-c)@R)-b; return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-rd
        return s.op(f,c-m,c+m,k,corta)
    def malha(s,nome,it=1,n=0):
        v,f,_,_=measure.marching_cubes(s.D,0); v=v*s.h+s.lo; o=cria(nome,np.c_[v[:,0],-v[:,2],v[:,1]],[tuple(map(int,t)) for t in f]); c=np.array([p.normal for p in o.data.polygons]); m=nor(o); X=co(o)
        if (np.einsum('ij,ij->i',X-X.mean(0),m)).mean()<0: o.data.flip_normals(); o.data.update()
        if it: liso(o,it,.5)
        return sub(o,n) if n else o
def rmat(r): cx,cy,cz=np.cos(r); sx,sy,sz=np.sin(r); return np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
def jtubo(nome,pts,r,n=8,fechado=False,liso_=0): p=np.array(pts,float); r=np.broadcast_to(np.asarray(r,float),(len(p),)); q=suave(np.c_[p,r],liso_) if liso_ else np.c_[p,r]; return fora_(tubo(nome,np.c_[q[:,0],-q[:,2],q[:,1]],np.maximum(q[:,3],2e-4),n,fechado))
def fora_(o): return o
def jbola(p,r,esc=(1,1,1),seg=18,dir=None): return bola(P2(p),r,(esc[0],esc[2],esc[1]),seg,None if dir is None else P2(dir))
def dente(p,d,l,r,curva=(0,0,0),n=9): p=np.array(p,float); d=un(d)*l; c=np.array(curva,float); return jtubo('dente',[p-d*.18,p,p+d*.35+c*.25,p+d*.7+c*.65,p+d+c],[r*.9,r,r*.82,r*.46,r*.05],n,False,3)
def jgrade(nome,f,nu,nv,m=None): return grade(nome,lambda u,v:tuple(P2(f(u,v))),nu,nv,m)
def desl(o,f): X=jco(o); return setco(o,co(o)+nor(o)*np.asarray(f(X))[:,None])
def jpinta(o,f): X=jco(o); r=f(X,jnor(o)); return pinta(o,*r) if isinstance(r,tuple) else pinta(o,r)
def rach(X,esc,sem,w=.04):
    """rachaduras: 1 no fundo da fenda"""
    v=np.abs(ruido(X,esc,sem,3)); return np.clip(1-v/w,0,1)
def mist(k,c,w): return k*(1-np.asarray(w)[:,None])+np.array(c)*np.asarray(w)[:,None]
PELOS_C=[None]
class Bicho:
    """ossos: [nome, pai, x, y, z] no sistema do jogo; envol: osso -> [(a, b, raio)] para os pesos"""
    e=1.
    def __init__(s,nome,tipo,ossos,envol,alt,escala=1.,cabo=None,eixo=(0,0,1),p=5.,**ex):
        s.nome=nome; s.alt=alt; s.ossos={o[0]:list(o[2:]) for o in ossos}; gente.NOMES[:]=[o[0] for o in ossos]; gente.ID.clear(); gente.ID.update({n:i for i,n in enumerate(gente.NOMES)}); s.cabo=P2(cabo or (0,0,0)); s.eixo=P2(eixo); s.extra=dict(tipo=tipo,pai={o[0]:o[1] for o in ossos},escala=escala,**ex); s.env=envol; s.p=p; gente.Pesos=PesosB; PELOS_C[:]=[s]
class PesosB:
    def __init__(s,c): s.c=c
    def __call__(s,t,X,N):
        ID=gente.ID; o=np.zeros((len(X),len(gente.NOMES))); Y=J2(X)
        if callable(t):
            for n,v in t(Y).items(): o[:,ID[n]]=v
            return o/(o.sum(1)[:,None]+1e-9)
        if t in ID: o[:,ID[t]]=1; return o
        so=t.split(':')[1].split(',') if ':' in t else None
        for n,L in s.c.env.items():
            if so and n not in so: continue
            for a,b,r in L: d,_=dseg(Y,np.array(a,float),np.array(b,float)); o[:,ID[n]]=np.maximum(o[:,ID[n]],1/(np.maximum(d-r,0)+.012)**s.c.p)
        return o/o.sum(1)[:,None]
def jfita(pts,larg,norm,id,rp,peso,**k): FIOS.fita(np.c_[np.array(pts)[:,0],-np.array(pts)[:,2],np.array(pts)[:,1]],larg,P2(norm) if np.ndim(norm)==1 else np.c_[norm[:,0],-norm[:,2],norm[:,1]],id,rp,peso,**k)
def pelos(o,n,comp,larg,rp,peso,campo,sem=0,filtro=None,levanta=.3,seg=2,id=8,ao0=.45,cai=.25,raiz=False):
    """tufos deitados sobre a pele: campo(p,n) dá o rumo; comp e larg podem ser função do ponto"""
    P_,N_=espalha(o,n,sem,(lambda X:filtro(J2(X))) if filtro else None); P_=J2(P_); N_=J2(N_); rg=np.random.default_rng(sem+99)
    for p,m in zip(P_,N_):
        d=np.array(campo(p,m),float); d=d-m*(d@m); d=un(un(d)+rg.normal(size=3)*.16); L=(comp(p) if callable(comp) else comp)*rg.uniform(.75,1.25); w=(larg(p) if callable(larg) else larg)*rg.uniform(.85,1.2); q=[p-m*.003]; v=un(d+m*levanta)
        for k in range(seg): v=un(v+np.array([0,-cai/seg,0])+(-m*levanta*.35 if k else 0)); q.append(q[-1]+v*L/seg)
        ps=(lambda W:(lambda X:{n:np.full(len(X),v) for n,v in W.items()}))({n:float(v) for n,v in zip(gente.NOMES,gente.Pesos(PELOS_C[0])(peso,P2(p)[None],None)[0]) if v>.02}) if raiz else peso
        jfita(q,np.linspace(1,.8,seg+1)*w,m,id,rp[rg.integers(len(rp))],ps,ao=(ao0,1),t=(0,rg.uniform(.7,1)))
def HUMANO(alt=1.,qu=.97,pe=1.18,ca=1.55,om=(.19,1.47),co_=(.283,1.18),pu=(.335,.93),zp=.02,qd=.10,jo=(.11,.51)):
    """esqueleto de gente com os nomes do jogo; medidas em metros antes de escala"""
    B=[['root',None,0,0,0],['hips','root',0,qu,0],['chest','hips',0,pe,0],['head','chest',0,ca,0]]
    for s,q in (('R',-1),('L',1)): B+=[['ua'+s,'chest',q*om[0],om[1],0],['fa'+s,'ua'+s,q*co_[0],co_[1],-.006],['ha'+s,'fa'+s,q*pu[0],pu[1],zp],['ul'+s,'hips',q*qd,qu-.03,0],['ll'+s,'ul'+s,q*jo[0],jo[1],.01]]
    B+=[['cA','chest',0,ca-.13,-.14],['cB','cA',0,1.0,-.24],['cC','cB',0,.56,-.30],['xA','hips',0,qu,-.12],['xB','xA',0,.8,-.4],['xC','xB',0,.7,-.7]]; return [[b[0],b[1],*[round(v*alt,4) for v in b[2:]]] for b in B]
def cranio(F,c,e=1.,mand=True,k=.012,abre=.0):
    """crânio humano esculpido em volta de c (centro das órbitas) olhando para +z"""
    T=lambda x,y,z:(c[0]+x*e,c[1]+y*e,c[2]+z*e); r=lambda *a:tuple(v*e for v in a); K=k*e
    F.elip(T(0,.052,-.075),r(.073,.066,.094),K); F.elip(T(0,.045,-.022),r(.062,.050,.050),K*2); F.elip(T(0,.020,-.110),r(.066,.052,.058),K*2)
    for s in (-1,1):
        F.elip(T(s*.050,-.012,-.022),r(.020,.018,.030),K); F.tubo([T(s*.054,-.022,-.012),T(s*.066,-.024,-.045),T(s*.066,-.020,-.080)],r(.0085,.0062,.0070),K*.7); F.tubo([T(s*.012,.021,.006),T(s*.033,.026,.006),T(s*.055,.012,-.012)],r(.0070,.0085,.0075),K); F.tubo([T(s*.055,.012,-.012),T(s*.057,-.010,-.012)],r(.0075,.0085),K*.7)
        F.elip(T(s*.063,-.034,-.078),r(.014,.022,.018),K)
    F.elip(T(0,-.042,-.020),r(.034,.024,.029),K*1.6); F.tubo([T(q*.0305,-.058,z) for q,z in ((-1.02,-.030),(-.86,-.008),(-.5,.007),(0,.0125),(.5,.007),(.86,-.008),(1.02,-.030))],r(*[.0085]*7),K*.9)
    for s in (-1,1): F.tubo([T(s*.051,-.016,-.010),T(s*.033,-.044,-.006)],r(.0105,.0085),K*1.3)
    F.tubo([T(0,.018,.004),T(0,.000,.013)],r(.0070,.0052),K); F.elip(T(0,-.040,-.055),r(.040,.030,.040),K)
    for s in (-1,1): F.elip(T(s*.031,-.001,.004),r(.0195,.0170,.030),K*.45,corta=True); F.elip(T(s*.078,.018,-.030),r(.017,.034,.034),K*1.6,corta=True); F.elip(T(s*.044,-.045,-.008),r(.013,.016,.018),K,corta=True)
    F.elip(T(0,-.029,.012),r(.0118,.0135,.020),K*.3,corta=True); F.elip(T(0,-.015,.014),r(.0066,.0150,.018),K*.3,corta=True); F.tubo([T(0,-.022,.004),T(0,-.040,.010)],r(.0014,.0018),K*.15)
    if mand:
        a=abre; g=lambda x,y,z:T(x,y-a*(z+.09)*9*.12,z)
        for s in (-1,1): F.tubo([g(s*.058,-.030,-.064),g(s*.053,-.072,-.058)],r(.010,.0125),K,esc=(1.5,1,.72)); F.tubo([g(s*.053,-.076,-.056),g(s*.041,-.092,-.026),g(s*.024,-.098,-.002),g(0,-.100,.008)],r(.0115,.0125,.0125,.0130),K)
        F.elip(g(0,-.106,.008),r(.016,.010,.010),K); F.tubo([g(q*.029,-.088,z) for q,z in ((-1.02,-.032),(-.86,-.010),(-.5,.004),(0,.0095),(.5,.004),(.86,-.010),(1.02,-.032))],r(*[.0075]*7),K*.9)
def dentes_cranio(c,e=1.,abre=0.,falta=(4,)):
    L=[]
    for i in range(12):
        a=(i-5.5)*.19; x=.0305*S(a)*1.02; z=-.022+.034*C(a)
        for up in (1,0):
            if (i*2+up) in falta: continue
            y=-.0675 if up else -.0795-abre*(z+.09)*9*.12; h=.0085 if up else .0080; L.append(jbola((c[0]+x*e*(1 if up else .95),c[1]+y*e,c[2]+(z-(0 if up else .002))*e),e,(.0037,h,.0036),8))
    return L
def fim(c): assa(c)

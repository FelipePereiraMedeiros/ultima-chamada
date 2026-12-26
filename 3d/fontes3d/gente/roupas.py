"""peças de roupa e adornos que servem a mais de um corpo; o corte, a cor e o caimento vêm de quem chama"""
from gente import *
import cairocffi as cr
def eixo_braco(c,s): return c.J('upperarm01.'+s),c.J('lowerarm01.'+s),c.J('wrist.'+s)
def uvcil(o,c,R=.16,Rb=.055):
    """uv em metros, enrolado no tronco e em cada braço, para estampas"""
    X=co(o); e=c.e; bra=np.zeros(len(X),int); ax={}
    for k,s in ((1,'L'),(2,'R')):
        a,b,w=eixo_braco(c,s); ax[k]=(a,b,w); q=1 if s=='L' else -1; d=np.minimum(_dseg(X,a,b),_dseg(X,b,w)); bra[(d<.095*e)&(q*(X[:,0]-a[0])>-.005+.35*np.maximum(0,X[:,2]-a[2]+.06))]=k
    A=np.arctan2(X[:,0],-(X[:,1]-.01))*R; V_=X[:,2].copy(); per=np.full(len(X),2*pi*R)
    for k in (1,2):
        a,b,w=ax[k]; m=bra==k; d=(w-a)/np.linalg.norm(w-a); e1=np.cross(d,[0,1.,0]); e1/=np.linalg.norm(e1); e2=np.cross(d,e1); r=X[m]-a; t=r@d; mid=np.where(t[:,None]<np.linalg.norm(b-a),a+(b-a)*np.clip(t/np.linalg.norm(b-a),0,1)[:,None],b+(w-b)*np.clip((t-np.linalg.norm(b-a))/np.linalg.norm(w-b),0,1.3)[:,None]); r2=X[m]-mid; A[m]=np.arctan2(r2@e1,r2@e2)*Rb+3.; V_[m]=-t; per[m]=2*pi*Rb
    me=o.data; uv=me.uv_layers.get('uv') or me.uv_layers.new(name='uv'); 
    while len(me.uv_layers)>1: me.uv_layers.remove([l for l in me.uv_layers if l.name!='uv'][0])
    uv=me.uv_layers['uv'].data
    for p in me.polygons:
        a0=None
        for li in p.loop_indices:
            v=me.loops[li].vertex_index; a=A[v]
            if a0 is None: a0=a
            pp=per[v]; a-=round((a-a0)/pp)*pp if abs(a-a0)<1.5 else 0; uv[li].uv=(a,V_[v])
    return o
def _dseg(X,a,b): v=b-a; t=np.clip(((X-a)@v)/(v@v),0,1); return np.linalg.norm(X-a-t[:,None]*v,axis=1)
def tronco(c,nome,z0,z1,folga,n=2,it=10,mangas=True,ate=None):
    """casca do tronco (e dos braços até a fração ate do antebraço), ainda por simular"""
    e=c.e; f=lambda q:(z0*e<q[2]<z1*e and not c.braco(q)) or (mangas and c.braco(q)); o=c.peca(nome,f,n,'t')
    if mangas and ate is not None:
        X=co(o); m=np.zeros(len(X),bool)
        for s in 'LR': a,b,w=eixo_braco(c,s); q=1 if s=='L' else -1; d=(w-b)/np.linalg.norm(w-b); L=np.linalg.norm(w-b); m|=(q*X[:,0]>.16*e)&(((X-b)@d)>ate*L)
        apaga(o,m)
    if mangas: # guarda de que ponto do corpo cada pedaço nasceu: é ele quem decide o osso, e a manga não gruda no flanco
        for n_,v_ in (('ox',co(o)),('nv',nor(o))): o.data.attributes.new(n_,'FLOAT_VECTOR','POINT').data.foreach_set('vector',v_.astype(np.float32).ravel())
    return infla(o,folga,it)
def pinos(c,o,z0=None,z1=1.45,mangas=True,punho=.05):
    X=co(o); e=c.e; p=np.clip((X[:,2]/e-z1)/.03,0,1); 
    if z0 is not None: zb=X[np.abs(X[:,0])<.15*e][:,2].min(); p=np.maximum(p,np.clip(1-np.abs(X[:,2]-zb)/.03,0,1)*(np.abs(X[:,0])<.2*e))
    if mangas:
        for s in 'LR': a,b,w=eixo_braco(c,s); q=1 if s=='L' else -1; m=q*X[:,0]>.16*e; d=(w-b)/np.linalg.norm(w-b); t=(X-b)@d; p=np.maximum(p,m*(t>t[m].max()-.02)*1.)
    return np.clip(p,0,1)
def contorno(o,z,t=.02):
    X=co(o); a=X[(np.abs(X[:,2]-z)<t)&(np.abs(X[:,0])<.24)]; ce=np.array([0,(a[:,1].min()+a[:,1].max())/2]); an=np.arctan2(a[:,0]-ce[0],-(a[:,1]-ce[1])); rd=np.hypot(a[:,0]-ce[0],a[:,1]-ce[1])
    def rr(q): w=np.exp(-((np.angle(np.exp(1j*(an-q))))/.12)**2); return (w*rd).sum()/w.sum()
    return ce,rr
def saia(nome,base,z,compr,roda,abre=None,dob=11,amp=.012,nu=170,nv=60,folga=.018,pot=.9,giro=0,tras=0):
    """saia nascida do contorno em z. t=0 é a frente. abre(v): meia-abertura na frente (None: fechada). roda(t) ou número: quanto abre na barra"""
    ce,rr=contorno(base,z); R0=np.mean([rr(a) for a in np.linspace(-pi,pi,12)])
    def f(u,v):
        ab=abre(v) if abre else 0; t=ab+u*(2*pi-2*ab)+giro; r=rr(t)+folga+(roda(t) if callable(roda) else roda)*v**pot+amp*S(t*dob)*min(1,v*3); L=compr(t) if callable(compr) else compr; tr=tras*max(0,-C(t))*v**1.5
        return (ce[0]+S(t)*r,ce[1]-C(t)*r+tr,z+.012-L*v)
    Lm=compr(pi) if callable(compr) else compr; return grade(nome,f,nu,nv,(2*pi*(R0+.1),Lm))
def solda(o,d=.0005): mod(o,'WELD',merge_threshold=d); return aplica(o)
def capa(c,nome,apoio,compr,arco=1.95,queda=.32,larg=1.,nu=170,nv=130,altura=1.75,recuo=0.,r0=.082):
    """manto preso nos ombros"""
    bc=bvh(apoio); e=c.e; pc=c.J('neck01'); pc=np.array([0,pc[1]+.01,0]); 
    def topo(u): t=(u-.5)*2*arco; r=(r0+.075*abs(u-.5)*2*larg)*e; x=pc[0]+S(t)*r*1.25; y=pc[1]+recuo+C(t)*r; h=bc.ray_cast(Vector((x,y,altura*e)),Vector((0,0,-1)))[0]; return np.array([x,y,(h.z if h else c.zp-.03)+.012]),t
    tp=[topo(i/nu) for i in range(nu+1)]; zz=np.array([p[0][2] for p in tp]); zz=np.convolve(np.pad(zz,6,'edge'),np.ones(13)/13,'valid')
    def f(u,v): k=int(round(u*nu)); p,t=tp[k]; w=v**.75; L=compr(u) if callable(compr) else compr; return (p[0]+S(t)*(.10*w+queda*v)*larg+(u-.5)*.25*v*larg,p[1]+max(C(t),-.05)*.05*w+.20*w+.13*v+.018*S(u*42)*v,zz[k]+.03*S(min(1,v*8)*pi)-L*v*(1-.08*v))
    return fora(grade(nome,f,nu,nv,(1.6*larg,compr(.5) if callable(compr) else compr)),(0,1,.15)),tp
def pinocapa(nu,o): n=len(o.data.vertices); return [1.0 if k<nu+1 else (.5 if k<2*(nu+1) else 0) for k in range(n)]
def rasga(o,nu,nv,prof,sem=0,lados=0.,esc=1.):
    """barra desfiada: apaga faces abaixo de uma linha irregular (malha ainda em grade nu x nv)"""
    rg=np.random.default_rng(sem); x=np.linspace(0,1,nu); y=np.zeros(nu)
    for f,a in ((5,1),(11,.8),(23,.6),(47,.45),(90,.3)): y+=a*S(x*f*esc*2*pi+rg.uniform(0,6.3))*rg.uniform(.6,1.3)
    y=(y-y.min())/np.ptp(y); y=y**1.6; k=np.arange(nu*nv); i,j=k%nu,k//nu; return apaga(o,(j/nv)>1-prof*y[i]-1e-9,True)
def ray(b,x,z,d=None,y0=-1.): h=b.ray_cast(Vector((float(x),y0,float(z))),Vector((0,1 if y0<0 else -1,0)))[0]; return h.y if h else d
def botas(c,zt,folga=.006,sola=.007,salto=.019,dobras=.0026,grosso=.0045,vox=.0046):
    from scipy.spatial import ConvexHull; L=[]; e=c.e
    for s in (1,-1):
        o=c.peca('bota',lambda q:s*q[0]>0 and q[2]<(zt+.03)*e,0); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.holes_fill(bm,edges=[x for x in bm.edges if x.is_boundary],sides=0); bm.to_mesh(o.data); bm.free(); infla(o,lambda p:folga+.004*(p[:,2]<.07*e)); remesh(o,vox*e,26); infla(o,grosso); X=co(o); X[:,2]=np.maximum(X[:,2],.004); b=X[X[:,2]<.05*e]; setco(o,X); apaga(o,co(o)[:,2]>zt*e)
        k=co(o); k[:,:2]+=nor(o)[:,:2]*(dobras*S(k[:,2]*150/e+3*S(k[:,1]*40))*np.exp(-((k[:,2]/e-.115)/.045)**2))[:,None]; setco(o,k); solid(o,.003,1); p=b[:,:2]; h=p[ConvexHull(p).vertices]; m=h.mean(0); h=m+(h-m)*1.03
        def laje(h,z0,z1): n=len(h); q=cria('sola',[(*a,z0) for a in h]+[(*a,z1) for a in h],[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]); mod(q,'BEVEL',width=.002,segments=2,limit_method='ANGLE'); return aplica(q)
        L+=[o,laje(h,-sola,.007)]; yb=h[:,1].max(); q=h[h[:,1]>yb-.072*e]; 
        if salto and len(q)>3: q=np.r_[[[q[:,0].min(),yb-.072*e]],[[q[:,0].max(),yb-.072*e]],q]; q=q[ConvexHull(q).vertices]; L.append(laje(q,-sola-salto,-sola))
    return junte('bota',L)
def fecha(o):
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.holes_fill(bm,edges=[x for x in bm.edges if x.is_boundary],sides=0); bm.to_mesh(o.data); bm.free(); return o
def mao(c,lado,n=2,corte=.35,extra=0):
    """mão nua ou base de luva"""
    wg=[x for x in c.W if x.startswith(('wrist','finger','metacarpal')) and x.endswith(lado)]; p=np.zeros(len(c.V))
    for x in wg:
        if c.W[x]: a=np.array(c.W[x]); p[a[:,0].astype(int)]+=a[:,1]
    L=[k for k in c.body if p[c.F[k]].min()>corte]; o=malha('mao',c.P,[c.F[k] for k in L],c.T,[c.FT[k] for k in L]); return sub(o,n) if n else o
def dedos(c,s):
    """pontas e direção dos dedos: lista de (ponta, direção, cima)"""
    L=[]
    for f in range(1,6): a,b=c.J(f'finger{f}-3.{s}'),c.J(f'finger{f}-3.{s}','t'); d=(b-a)/np.linalg.norm(b-a); L.append((b,d,f))
    return L
def cor_pele(o,base,sem=3,nos=None,c=None,forca=1.):
    X=co(o); n1=ruido(X,60,sem); n2=ruido(X,190,sem+1); k=np.tile(np.array(base,float),(len(X),1)); k*=1-np.clip(n1,0,1)[:,None]*.35*forca*(1-np.array([1.05,.88,.84])); k*=1-(sm(.55,.8,n2)*.4*forca)[:,None]*(1-np.array([.66,.52,.46])); return k
def papel(nome,f,w=1024,h=1024):
    """desenha uma estampa com fundo transparente e devolve o caminho; f(x) em unidades 0..1, y para baixo"""
    s=cr.ImageSurface(cr.FORMAT_ARGB32,w,h); x=cr.Context(s); x.scale(w,h); f(x); a=np.frombuffer(s.get_data(),np.uint8).reshape(h,w,4).astype(np.float32); al=a[...,3:4]; r=np.where(al>0,a[...,:3]*255/np.maximum(al,1),0)[...,::-1]; from PIL import Image; p=f'/tmp/est_{nome}.png'; Image.fromarray(np.dstack([r,al]).clip(0,255).astype(np.uint8)).save(p); return p
def costura(pts,passo=.012,comp=.010,r=.0011,b=None,norm=None):
    """pontos de linha grossa atravessando um caminho"""
    L=[]; pts=np.array(pts); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]; 
    for d in np.arange(passo*.5,s[-1],passo):
        p=np.array([np.interp(d,s,pts[:,i]) for i in range(3)]); q=np.array([np.interp(min(d+.002,s[-1]),s,pts[:,i]) for i in range(3)])-p; q/=np.linalg.norm(q)+1e-9; n=norm(p) if norm else np.array([0,-1.,0]); l=np.cross(q,n); l/=np.linalg.norm(l)+1e-9; l=l+q*.25*(-1)**int(d/passo); L.append(tubo('pt',[p-l*comp*.5-n*.0012,p-l*comp*.3+n*.0009,p+n*.0016,p+l*comp*.3+n*.0009,p+l*comp*.5-n*.0012],[r*.7,r,r,r,r*.7],6))
    return L
def corrente(pts,elo=.013,r=.0016,larg=.62):
    """elos de verdade, alternando o giro"""
    pts=np.array(pts,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]; L=[]; passo=elo*.72; k=0
    for d in np.arange(0,s[-1],passo):
        p=np.array([np.interp(d,s,pts[:,i]) for i in range(3)]); q=np.array([np.interp(min(d+.004,s[-1]),s,pts[:,i]) for i in range(3)])-np.array([np.interp(max(d-.004,0),s,pts[:,i]) for i in range(3)]); q/=np.linalg.norm(q)+1e-9; a=np.cross(q,[0,1.,.1]); a/=np.linalg.norm(a)+1e-9; b=np.cross(q,a); l=a if k%2 else b; L.append(tubo('elo',[p+q*C(t)*elo*.5+l*S(t)*elo*.5*larg for t in np.linspace(0,2*pi,13)[:-1]],r,6,True)); k+=1
    return L
def pelagem(o,n,comp,larg,rp,peso,campo,sem=0,filtro=None,levanta=.35,seg=3,id=8,obst=(),ao0=.35):
    """tufos sobre uma superfície; campo(p,n)->direção do pelo; comp pode ser função(p)"""
    P,N=espalha(o,n,sem,filtro); rg=np.random.default_rng(sem+9)
    for p,nn in zip(P,N):
        d=np.array(campo(p,nn),float); d-=nn*(d@nn)*.9; d/=np.linalg.norm(d)+1e-9; d=d+rg.normal(size=3)*.18; L=(comp(p) if callable(comp) else comp)*rg.uniform(.7,1.25); w=(larg(p) if callable(larg) else larg)*rg.uniform(.8,1.2); q=[p-nn*.003]; dd=d*(1-levanta)+nn*levanta; dd/=np.linalg.norm(dd)
        for k in range(seg): q.append(q[-1]+dd*L/seg); dd=dd+d*.35+np.array([0,0,-.10]); dd/=np.linalg.norm(dd)
        r=rp[rg.integers(len(rp))] if hasattr(rp,'__len__') else rp; FIOS.fita(q,np.linspace(1.15,.55,seg+1)*w,nn+rg.normal(size=3)*.15,id,r,peso,ao=(ao0,1))
def borda(o,it=8):
    """alisa só o contorno de um corte"""
    bm=bmesh.new(); bm.from_mesh(o.data)
    for _ in range(it):
        nv={}
        for v in bm.verts:
            if v.is_boundary:
                L=[x.other_vert(v).co for x in v.link_edges if x.is_boundary]
                if len(L)==2: nv[v]=v.co*.5+(L[0]+L[1])*.25
        for v,p in nv.items(): v.co=p
    bm.to_mesh(o.data); bm.free(); return o
def abre_frente(o,ab,z0,z1,xm=0.):
    """recorta a frente da peça: ab(z) é a meia-abertura"""
    X=co(o); return borda(apaga(o,(X[:,1]<-.02)&(np.abs(X[:,0]-xm)<ab(X[:,2]))&(X[:,2]>z0)&(X[:,2]<z1)&(np.abs(X[:,0])<.16)))
def lapelas(c,apoio,ab,W,z0,z1,esp=.0035,sobe=.013,lados=(1,-1)):
    b=bvh(apoio); L=[]
    for s in lados:
        def f(u,v,s=s): z=z0+(z1-z0)*v; x=s*(ab(z)-.006+W(z)*u); y=ray(b,x,z); y=ray(b,x*.96,z-.01,-.09) if y is None else y; return (x,y-.004-sobe*S(pi*min(1,u*1.02))**.6*min(1,(1-v)*6+.4),z+.012*u)
        L.append(solid(grade('lap',f,20,80,(.09,z1-z0)),esp,1))
    return junte('lapela',L)
def esclavina(c,nome,apoio,L,ab=.25,r0=.085,nu=150,nv=34,cai=.45,quadros=36,dobra=.8,massa=.4,amp=.006,arco=None,pino=None):
    """capa curta de ombros, solta sobre a peça de baixo"""
    e=c.e; y0=c.J('neck01')[1]+.012; b=bvh(apoio)
    def f(u,v):
        t=ab+u*(2*pi-2*ab) if arco is None else arco[0]+(arco[1]-arco[0])*u; r=(r0+.008+L*v*.80)*e; x=S(t)*r*1.12; y=y0-C(t)*r*.86; h=b.ray_cast(Vector((x,y,2.2)),Vector((0,0,-1)))[0] if v<.30 else None; z=(h.z+.014) if h else c.zp-.005*e-cai*L*v*e; return (x,y,max(z,c.zp-.005*e-cai*L*v*e)+amp*S(t*13)*v)
    o=grade(nome,f,nu,nv,(1.2,L)); pano(o,quadros,pino(nu,nv) if pino else [1. if k<nu+1 else 0 for k in range(len(o.data.vertices))],dobra=dobra,massa=massa,coli=.006); return o
def barba(c,rst,rp,n,comp,area,larg=.011,sem=5,cai=.7,cola=.35,id=8,curl=.0,seg=4):
    """fios no rosto; area(q)->0..1; comp(q) ou número"""
    P,N=espalha(rst,n,sem,lambda X:area(c.q(X))); b=bvh(rst); rg=np.random.default_rng(sem); Q=c.q(P)
    for p,nn,q in zip(P,N,Q):
        L=(comp(q) if callable(comp) else comp)*rg.uniform(.7,1.2); d0=nn*.45+np.array([0,-.10,-cai])+rg.normal(size=3)*.16; ph=rg.uniform(0,6)
        pts,NN=anda(p-nn*.001,d0,L,seg,lambda P_,d,t:d*.65+np.array([curl*S(ph+t*7),-.04+curl*C(ph+t*6),-cai])*.35+np.array([-P_[0]*1.2,0,0])*t,(b,),.0025,cola); FIOS.fita(pts,np.linspace(larg,larg*.55,seg+1),NN,id,rp[rg.integers(len(rp))],'head',ao=(.5,1),curva=.4)
AREA_BARBA=lambda c,sobe=0.:(lambda q:(q[:,2]>-.085)*np.clip((c.by+.012+sobe+np.clip((np.abs(q[:,0])-.030)/.04,0,1)*.045-q[:,1])/.006,0,1)*np.clip((q[:,1]-c.by+.085)/.02,0,1)*(1-np.exp(-((q[:,0]/.024)**4+((q[:,1]-c.by)/.0085)**4)))) # mandíbula e queixo, sem os lábios
AREA_BIGODE=lambda c:(lambda q:np.exp(-((q[:,0]/.027)**4+((q[:,1]-c.by-.0135)/.0055)**4))*(q[:,2]>0))
def cabelo_liso(c,casco,n,L,rps,obst,larg=.016,sem=2,risca=0.,zc=.040,tras=.9,folga=.0035,vol=.006,peso='cabelo',seg=14,onda=0.,fren=0.,cola=.45,lado=.35):
    """cabelo comprido: nasce no casco, vai para trás/lados e cai. L(q) comprimento; risca: x da divisão; fren>0 deixa mechas virem para a frente"""
    rg=np.random.default_rng(sem); P,N=espalha(casco,n,sem); Q=c.q(P); ce=np.array([0,c.co[1]+.095*c.e]); z0=c.co[2]
    for i,(p,nn,q) in enumerate(zip(P,N,Q)):
        s=np.sign(p[0]-risca) or 1; l=(L(q) if callable(L) else L)*rg.uniform(.82,1.12); ph=rg.uniform(0,6.3); fr=rg.random()<fren and q[2]>-.10
        def campo(P_,d,t,s=s,ph=ph,fr=fr):
            z=P_[2]-z0; lado_=lado*(1 if P_[1]<ce[1]-.015 else .12); o_=np.array([P_[0],P_[1]-ce[1],0]); o_/=np.linalg.norm(o_)+1e-9
            if z>zc: w=np.array([s*lado_,tras*(.35 if fr else 1),.05 if P_[1]<ce[1]-.02 else -.8])
            else: w=np.array([o_[0]*.05,(.08 if not fr else -.10)*(P_[1]<ce[1]+.03),-1.])
            if P_[1]<ce[1]-.02 and z<.0: w=w+np.array([s*.9*max(0,.062-abs(P_[0]-risca))/.062,0,0])
            w=w+onda*np.array([S(ph+t*9),C(ph*1.7+t*8),0]); return d*.35+w*.65
        pts,NN=anda(p,np.array([s*.2,.8*tras,.25]),l,seg,campo,obst,folga+vol*rg.random(),cola); w=larg*rg.uniform(.7,1.3); W=np.full(seg+1,w); W[0]*=.75; W[-3:]*=[.85,.7,.45]; FIOS.fita(pts,W,NN,7,rps[rg.integers(len(rps))],peso,ao=(.5,1),curva=.35)
def uvplano(o,k=1.):
    """uv em metros vista de frente/lado, para peças sem uv próprio"""
    me=o.data; uv=me.uv_layers.get('uv') or me.uv_layers.new(name='uv')
    for p in me.polygons:
        q=max(range(3),key=lambda i:abs(p.normal[i]))
        for li in p.loop_indices: v=me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv=((v.y*k,v.z*k),(v.x*k,v.z*k),(v.x*k,v.y*k))[q]
    return o
dseg=_dseg

def pontos(o,f,passo=.013,comp=.016,r=.0012,filtro=None,larg=.0016,jit=.25,sem=0):
    """pontos de sutura ao longo de f(X)=0 sobre a superfície"""
    X=co(o); N=nor(o); v=f(X); k=np.where((np.abs(v)<larg)&(filtro(X) if filtro else True))[0]; rg=np.random.default_rng(sem); k=rg.permutation(k); us=[]; L=[]
    for i in k:
        p=X[i]
        if us and np.min(np.linalg.norm(np.array(us)-p,axis=1))<passo: continue
        us.append(p); h=.002; g=np.array([(f((p+a)[None])-f((p-a)[None]))[0] for a in np.eye(3)*h]); n=N[i]; g=g-n*(g@n); g/=np.linalg.norm(g)+1e-9; t=np.cross(n,g); g=g+t*rg.normal()*jit; g/=np.linalg.norm(g); c_=comp*rg.uniform(.8,1.25); L.append(tubo('pt',[p-g*c_*.54-n*.0020,p-g*c_*.36+n*(.0010+r*.6),p+g*c_*.36+n*(.0010+r*.6),p+g*c_*.54-n*.0020],[r*.8,r*1.15,r*1.15,r*.8],5))
    return L
def esgarca(o,f):
    """apaga onde f(X)>0 (barras rasgadas)"""
    return apaga(o,f(co(o))>0)
def faixa_braco(c,s,t0,t1,voltas,larg,r,incl=.4,sem=0):
    """atadura enrolada no antebraço"""
    a,b,w=eixo_braco(c,s); d=(w-b)/np.linalg.norm(w-b); L=np.linalg.norm(w-b); f1=np.cross(d,[0,1.,0]); f1/=np.linalg.norm(f1); f2=np.cross(d,f1); rg=np.random.default_rng(sem)
    def f(u,v): t=u*2*pi*voltas; k=t0+(t1-t0)*u; q=b+d*L*k+d*larg*(v-.5)+d*.006*S(t*.7+sem); R=(r(k) if callable(r) else r)+.0016*(u*voltas%1)+.0012*S(v*pi)+.0008*S(t*5+v*9); return tuple(q+(f1*C(t)+f2*S(t)*1.0)*R)
    return grade('faixa',f,int(34*voltas),6,(2*pi*.05*voltas,larg))

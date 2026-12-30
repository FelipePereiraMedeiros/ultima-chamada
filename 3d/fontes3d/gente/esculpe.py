"""acabamento de escultura: planos com quina, dobra afiada, luz pintada e cabelo em massa sólida com sulcos (nada de tiras)"""
from pelos import *
import scipy.sparse as sp
def _arestas(o): e=np.empty(len(o.data.edges)*2,int); o.data.edges.foreach_get('vertices',e); return e.reshape(-1,2)
def _viz(o):
    e=_arestas(o); n=len(o.data.vertices); A=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr(); return sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A,e
def _passos(o,e,raio): X=co(o); return int(np.clip((raio/max(1e-4,np.median(np.linalg.norm(X[e[:,0]]-X[e[:,1]],axis=1))))**2,1,260))
def _borra(A,x,n):
    for _ in range(n): x=.5*x+.5*(A@x)
    return x
def afia(o,k=1.,raio=.02,masc=None,lim=.02):
    """aumenta a dobra que já existe: afasta a superfície da versão borrada dela mesma"""
    A,e=_viz(o); X=co(o); N=nor(o); d=((X-_borra(A,X.copy(),_passos(o,e,raio)))*N).sum(1); d=lim*np.tanh(d*k/lim); d=_borra(A,d,2)
    if masc is not None: d=d*masc
    return setco(o,X+N*d[:,None])
def plana(o,quina=.90,itn=8,itv=14,masc=None):
    """alisa dentro de cada plano e guarda a quina entre eles (filtro bilateral de normais): o corte de espátula do escultor"""
    mod(o,'TRIANGULATE') if any(len(p.vertices)!=3 for p in o.data.polygons) and not o.data.uv_layers else None
    if o.modifiers: aplica(o)
    me=o.data; nf=len(me.polygons); X=co(o); X0=X.copy(); lt=np.empty(nf,int); me.polygons.foreach_get('loop_total',lt); lv=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',lv); lf=np.repeat(np.arange(nf),lt); le=np.empty(len(me.loops),int); me.loops.foreach_get('edge_index',le); od=np.argsort(le,kind='stable'); a=le[od]; ig=np.where(a[1:]==a[:-1])[0]; F1,F2=lf[od[ig]],lf[od[ig+1]]
    N=np.empty(nf*3); me.polygons.foreach_get('normal',N); N=N.reshape(-1,3); ar=np.empty(nf); me.polygons.foreach_get('area',ar)
    M=sp.coo_matrix((np.ones(len(lv)),(lf,lv)),(nf,len(X))).tocsr(); cn=np.maximum(np.asarray(M.sum(0)).ravel(),1)
    for _ in range(itn):
        w=np.maximum(0,(N[F1]*N[F2]).sum(1)-quina)**2; S_=N*(ar*(1-quina)**2)[:,None]; np.add.at(S_,F1,N[F2]*(w*ar[F2])[:,None]); np.add.at(S_,F2,N[F1]*(w*ar[F1])[:,None]); N=S_/(np.linalg.norm(S_,axis=1)[:,None]+1e-12)
    for _ in range(itv):
        C_=(M@X)/lt[:,None]; h=((C_[lf]-X[lv])*N[lf]).sum(1); D=np.zeros_like(X); np.add.at(D,lv,N[lf]*h[:,None]); X=X+D/cn[:,None]
    m=1 if masc is None else np.asarray(masc)[:,None]; return setco(o,X0+(X-X0)*m)
def forma(o,fino=.004,largo=.022,ff=1.,fl=1.):
    """luz pintada: quina clara, vão escuro, em duas escalas; tinta() lê o atributo 'forma'"""
    A,e=_viz(o); X=co(o); N=nor(o); r=np.zeros(len(X))
    for raio,k in ((fino,.55*ff),(largo,.75*fl)):
        n=_passos(o,e,raio); d=((X-_borra(A,X.copy(),n))*N).sum(1); s=np.percentile(np.abs(d),88)+1e-6; r+=k*np.tanh(d/s*.9)*min(1,s/(raio*.03))
    a=o.data.attributes.get('forma') or o.data.attributes.new('forma','FLOAT','POINT'); a.data.foreach_set('value',r.astype(np.float32)); return o
def _reamostra(P,n): s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; t=np.linspace(0,s[-1],n); return np.array([np.interp(t,s,P[:,i]) for i in range(3)]).T
def mecha(pts,NN,w,h,cor0,cor1,sul=5,fase=0.,torce=0.,perfil=([0,.18,.55,.85,1],[.55,1.,.95,.55,.04]),val=1.,ns=26,m=17):
    """uma mecha talhada: dorso arredondado com sulcos fundos, base chata, ponta fina"""
    P=_reamostra(suave(pts,4),ns); N=_reamostra(np.asarray(NN),ns); tg=np.gradient(P,axis=0); tg/=np.linalg.norm(tg,axis=1)[:,None]+1e-9; N=N-tg*(N*tg).sum(1)[:,None]; N/=np.linalg.norm(N,axis=1)[:,None]+1e-9; L=np.cross(tg,N); t=np.linspace(0,1,ns); a=torce*t; L,N=L*C(a)[:,None]+N*S(a)[:,None],N*C(a)[:,None]-L*S(a)[:,None]
    x=np.linspace(-1,1,m); W=w*np.interp(t,*perfil); H=h*np.interp(t,[0,.2,.7,1],[.6,1,.8,.05]); g=np.abs(S(pi*sul*.5*(x[None]+.10*S(t*5+fase)[:,None])+fase))**.55; top=(np.maximum(0,1-x**2)**.55)[None]*(.45+.55*g)
    V_=np.concatenate([P[:,None]+L[:,None]*(x[None,:,None]*W[:,None,None]*.5)+N[:,None]*(top*H[:,None])[...,None], P[:,None]+L[:,None]*(x[None,::-1][:,1:-1:4,None]*W[:,None,None]*.42)-N[:,None]*(H*.35)[:,None,None]],1); k=V_.shape[1]
    F_=[(j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i) for j in range(ns-1) for i in range(k)]+[tuple(range(k))[::-1],tuple((ns-1)*k+i for i in range(k))]
    c_=np.zeros((ns,k)); c_[:,:m]=g*(.45+.55*sm(0,.30,t))[:,None]*(1-.35*x[None]**2); K=(np.array(cor0)*(1-c_[...,None])+np.array(cor1)*c_[...,None])*val; return V_.reshape(-1,3),F_,K.reshape(-1,3)
class Massa:
    """junta mechas num bloco só: alto = mechas com sulco; baixo = casca única soldada, que é o que o jogo desenha"""
    def __init__(s): s.v=[];s.f=[];s.k=[];s.n=0
    def poe(s,*a,**k): v,f,c_=mecha(*a,**k); s.v.append(v); s.f+=[tuple(i+s.n for i in q) for q in f]; s.k.append(c_); s.n+=len(v)
    def fecha(s,nome,voxel=.003,rug=.42,it=2):
        o=cria(nome,np.concatenate(s.v),s.f); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); pinta(o,np.concatenate(s.k),rug); b=copia(o,nome+'_b'); remesh(b,voxel,it); diz(nome,len(o.data.polygons),'casca',len(b.data.polygons)); return o,b
def penteado(M,c,casco,n,L,campo,obst,larg,alt,cor0,cor1,sem=2,folga=.002,vol=.004,seg=12,sul=5,cola=.5,torce=.5,filtro=None,lisa=5,var=.22,perfil=None,recua=0.):
    """mechas grandes a partir do couro. campo(P,d,t,q0)->direção; L(q), larg(q), alt(q): número ou função da raiz"""
    P,N,gi=pontos_raiz(casco,n,sem,filtro); rg=np.random.default_rng(sem); f=lambda x,q:float(x(q) if callable(x) else x)
    for i in gi:
        p,nn=P[i],N[i]; q=c.q(p[None])[0]; p=p-junta_dir(np.array(campo(p,nn,0,q),float),nn)*recua; pts,NN=anda(p-nn*.002,campo(p,nn,0,q),f(L,q)*rg.uniform(.88,1.1),seg,lambda P_,d,t,q=q:np.array(campo(P_,d,t,q))*.6+d*.4,obst,folga+vol*rg.random(),cola)
        for _ in range(lisa): pts[1:-1]=(pts[:-2]+2*pts[1:-1]+pts[2:])/4; NN[1:-1]=(NN[:-2]+2*NN[1:-1]+NN[2:])/4
        k={} if perfil is None else dict(perfil=perfil); M.poe(pts,NN,f(larg,q)*rg.uniform(.8,1.2),f(alt,q)*rg.uniform(.85,1.2),cor0,cor1,sul=sul,fase=rg.uniform(0,6),torce=rg.normal()*torce,val=1+rg.normal()*var*.5,**k)
# ---------- as mesmas chamadas de sempre, já com acabamento ----------
_pano,_parte=pano,parte; PESC=[]
def _apaga_forma(o,m): a=o.data.attributes['forma'].data; v=np.empty(len(a),np.float32); a.foreach_get('value',v); a.foreach_set('value',(v*m).astype(np.float32)); return o
def pano(o,*a,**k): k_=k.pop('afiar',.55); _pano(o,*a,**k); return afia(o,k_,.026,None,.014) if k_ else o
CORTE=[0]
def parte(o,*a,**k):
    n=len(o.data.vertices)
    if CORTE[0] and 6000<n<400000: d=max(o.dimensions); afia(o,CORTE[0],min(.03,d*.05),None,min(.012,d*.012)); plana(o,.88,6,9)
    if not o.data.attributes.get('forma') and 60<n<400000: d=max(o.dimensions); forma(o,min(.004,d*.03),min(.024,d*.12))
    if o.data.attributes.get('forma') and PESC and o.data.attributes.get('cor') and (k.get('mats') or (len(a)>4 and a[4]) or [''])[0]=='pele': _apaga_forma(o,1-sm(PESC[0]-.06,PESC[0]+.0,co(o)[:,2])*(np.abs(co(o)[:,0])<.13)) if not o.name.startswith('rosto') else None
    return _parte(o,*a,**k)
def espatula(c,r,k=.45,quina=.93,forca=.85,escuro=1.):
    """rosto em planos; poupa pálpebra, boca e narina"""
    q=c.q(co(r))/c.e; ax=np.abs(q[:,0]); ol=np.exp(-(((ax-.031)/.020)**2+((q[:,1]-.001)/.014)**2)); bo=np.exp(-((ax/.030)**2+((q[:,1]-c.by/c.e)/.013)**2)); m=np.where(q[:,2]>-.06,1-np.clip(np.maximum(ol,bo)*1.6,0,1),.5); z=co(r)[:,2]; PESC[:]=[c.zcorte]; m=m*sm(c.zcorte+.015,c.zcorte+.075,z)
    afia(r,k,.013,m,.005); plana(r,quina,10,16,m*forca); forma(r,.0022,.011,.55*escuro,.85*escuro); return _apaga_forma(r,sm(c.zcorte+.015,c.zcorte+.075,z))
def talhado(M,fn,*a,fat=2.2,alt=.42,sul=4,ns=20,m=13,clar=1.,torce=.1,perfil=None,cor=None,**k):
    """roda qualquer função que faz tiras (cabelo_mechas, barba, pelo...) e troca cada tira por uma mecha sólida no bloco M"""
    rg=np.random.default_rng(5); velho=FIOS.fita
    def pega(pts,larg,norm,id,rp,peso,**_):
        c0,c1,_r,_m=RAMPAS[rp]; w=float(np.max(larg))*fat; q=np.asarray(pts,float); N_=np.broadcast_to(np.asarray(norm,float),q.shape).copy()
        if cor is not None: b_=np.asarray(cor(q[0]),float); c0,c1=b_*.55,b_*1.45
        kw={} if perfil is None else dict(perfil=perfil); M.poe(q,N_,w,w*alt,np.array(c0)*.55*clar,np.array(c1)*1.15*clar,sul=sul,fase=rg.uniform(0,6),torce=rg.normal()*torce,val=1+rg.normal()*.13,ns=ns,m=m,**kw)
    FIOS.fita=pega
    try: fn(*a,**k)
    finally: FIOS.fita=velho
    return M
MECHA=([0,.12,.55,.85,1],[.85,1.,1.,.72,.06]); TUFO=([0,.25,.6,1],[.8,1.,.75,.05])
def barba_talhada(M,c,r,cor0,cor1,n=70,comp=.060,larg=.019,alt=.0095,area=None,bigode=16,sem=3,sul=5):
    """barba em mechas que escorrem da face para o queixo e fecham em ponta; o bigode abre do meio para os lados"""
    a=area or AREA_BARBA(c,.006); q=c.q(co(r)); m=a(q)>.35; base=copia(r,'barbabase'); apaga(base,~m); infla(base,.0012); b=(bvh(r),); e=c.e
    def cam(P,d,t,q0): return np.array([-P[0]*(2.+5*t),-.10-.25*t*(abs(P[0])<.04),-1.])
    penteado(M,c,base,n,lambda q0:comp*(.62+.55*np.clip((c.by-q0[1])/.05,0,1))*e,cam,b,larg*e,alt*e,cor0,cor1,sem,.0005,.004,12,sul,filtro=lambda X:a(c.q(X)),torce=.25,cola=.45,lisa=4,var=.3,perfil=([0,.15,.5,.8,1],[.8,1.,1.,.62,.05]),recua=.004)
    rg=np.random.default_rng(sem)
    for s in (1,-1):
        for i in range(bigode//2):
            u=(i+.5)/(bigode//2); x=s*(.001+.018*u)*e; z=c.co[2]+c.by+(.0125-.002*u)*e; y=ray(b[0],x,z,-.1)
            pts,NN=anda((x,y,z),(s*1.,-.2,-.05),(.052-.012*u)*e,10,lambda P,d,t,s=s:d*.5+np.array([s*1.1*(1-t),.15,-.10-1.2*t])*.5,b,.002,.4); M.poe(pts,NN,.0135*e,.0085*e,cor0,cor1,sul=4,fase=rg.uniform(0,6),torce=.1*s,val=1+rg.normal()*.12,ns=20,m=13,perfil=([0,.2,.6,1],[.6,1.,.8,.05]))
    for i in range(13): # queixo cheio, sem buraco sob o lábio
        x=(i-6)*.0052*e; z=c.co[2]+c.by-(.0125+.008*(i%2))*e; y=ray(b[0],x,z,-.1); pts,NN=anda((x,y,z),(x*4,-.35,-1.),comp*.95*e,10,lambda P,d,t:d*.45+np.array([-P[0]*9,-.10+.15*t,-1.])*.55,b,.0045,.3); M.poe(pts,NN,.0165*e,.0095*e,cor0,cor1,sul=sul,fase=rg.uniform(0,6),torce=rg.normal()*.2,val=1+rg.normal()*.12,perfil=([0,.2,.6,1],[.75,1.,.8,.05]))
    return base

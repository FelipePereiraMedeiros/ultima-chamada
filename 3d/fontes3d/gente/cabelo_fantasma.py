"""cabelo do Fantasma: a calota antiga encolhe e vira couro; por cima, mechas opacas penteadas para trás, com risca, volume e fios soltos.
python3 cabelo_fantasma.py <pasta com modelos.json/bin> <pasta real3d de destino>   grava fantasma.bin e m/fantasma.bin"""
import sys,json,struct,os,numpy as np,bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from PIL import Image
de,para=sys.argv[1:3]; J=json.load(open(de+'/modelos.json')); B=open(de+'/modelos.bin','rb').read(); j=dict(J['fantasma']); v,o=j['nv'],j.pop('o'); C=[]
for t,k in ((np.uint16,4),(np.int8,4),(np.uint16,2),(np.float32,2)): x=np.frombuffer(B,t,v*k,o).reshape(v,k); C.append(x.copy()); o+=x.nbytes
ix=np.frombuffer(B,np.uint32,j['ni'],o).copy(); o+=ix.nbytes; S_=[np.frombuffer(B,np.uint8,v*4,o+v*4*i).reshape(v,4).copy() for i in (0,1)]; lv=j.pop('leve'); li=np.frombuffer(B,np.uint32,lv['n'],lv['o']).copy()
lo,hi=np.array(j['lo']),np.array(j['hi']); P=lo+C[0][:,:3]/65535*(hi-lo); hi=hi+np.array([0,.03,.0]); j['hi']=hi.tolist(); C[0][:,:3]=np.round((P-lo)/(hi-lo)*65535)   # a caixa cresce para o volume novo caber
N=C[1][:,:3]/127.
g=next(g for g in j['grupos'] if g[0]=='cabelo'); T=ix[g[1]:g[1]+g[2]].reshape(-1,3); usa=np.unique(T); bv=BVHTree.FromPolygons([tuple(p) for p in P],[tuple(t) for t in T]); X=P[usa]; ce=(X.max(0)+X.min(0))/2; print('cabelo',X.min(0).round(3),X.max(0).round(3))
rg=np.random.default_rng(5); A=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); ar=np.linalg.norm(A,axis=1); nt=A/ar[:,None]; cz=P[T].mean(1); fora=(nt*(cz-ce)).sum(1)>0; pr=ar*fora
# ponto do atlas sem relevo nem sombra, para as mechas novas
f=lambda n:np.asarray(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../real3d/t',n)).convert('RGB')).astype(float); fn,fa=f('f_n.webp'),f('f_ao.webp'); u=C[2][usa]/65535.; a_=lambda I:I[np.clip((u[:,1]*I.shape[0]).astype(int),0,I.shape[0]-1),np.clip((u[:,0]*I.shape[1]).astype(int),0,I.shape[1]-1)]; e_=np.abs(a_(fn)[:,:2]-128).sum(1)+(255-a_(fa)[:,0])*.6; uv0=C[2][usa][e_.argmin()]; print('atlas',a_(fn)[e_.argmin()],a_(fa)[e_.argmin()])
topo=X[:,1].max(); frente=X[:,2].max(); RISCA=.022
def campo(p):
    s=1. if p[0]>RISCA else -1.; h=(p[1]-ce[1])/(topo-ce[1]); fr=(p[2]-ce[2])/(frente-ce[2])
    d=np.array([s*(.55*max(0,h)*(fr>-.2)+.05),.35*(fr>.6)-.35*(1-max(0,h))-.55*(fr<-.35),-1.*(fr>-.75)-.15]); return d/np.linalg.norm(d)
def mecha(p,n,L,w,seg,alt,solto=0.):
    q=[p]; nn=[n]; d=campo(p); ph=rg.uniform(0,6.3); on=rg.uniform(.10,.30)
    for k in range(seg):
        t=(k+1)/seg; c=campo(q[-1]); la=np.cross(c,nn[-1]); d=d*.4+(c+la*on*np.sin(ph+t*4))*.6; 
        if solto: d=d+np.array([0,-1.5*t,.9])*solto
        d-=nn[-1]*(d@nn[-1])*(0 if solto else .9); d/=np.linalg.norm(d); x=q[-1]+d*L/seg; h=bv.find_nearest(Vector(x),.05)
        if h[0] is not None:
            m=np.array(h[1]); m*=np.sign(m@(x-ce)) or 1; b=np.array(h[0]); al=alt*np.sin(np.pi*min(1,t*.92+.08))**.8+.0004
            if not solto: x=b+m*al
            elif (x-b)@m<.002: x=b+m*.002
            nn.append(m)
        else: nn.append(nn[-1])
        q.append(x)
    q,nn=np.array(q),np.array(nn); q[0]-=n*.0015; tg=np.gradient(q,axis=0); tg/=np.linalg.norm(tg,axis=1)[:,None]; l=np.cross(tg,nn); l/=np.linalg.norm(l,axis=1)[:,None]; t=np.linspace(0,1,seg+1); W=w*np.interp(t,[0,.2,.6,1],[.55,1,.8,.05]); s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; ph=rg.random()
    VV=[];NN=[];UU=[]
    for e in (-1,0,1): VV.append(q+l*(W*.5*e)[:,None]+nn*(W*(.24 if e==0 else -.10))[:,None]); m=nn+l*e*.75; NN.append(m/np.linalg.norm(m,axis=1)[:,None]); UU.append(np.c_[ph+W*.5*e+0*s_,s_+ph])
    VV,NN,UU=[np.stack(a,1).reshape(-1,a[0].shape[1]) for a in (VV,NN,UU)]; F=[]
    for k in range(seg):
        for e in (0,1): a,b=k*3+e,k*3+e+1; F+=[(a,b,b+3),(a,b+3,a+3)]
    F=np.array(F); fn_=np.cross(VV[F[0,1]]-VV[F[0,0]],VV[F[0,2]]-VV[F[0,0]])
    if fn_@nn[0]<0: F=F[:,::-1]
    return VV,NN,UU,F
def penteado(n,seg,larg,soltos):
    r=[]; k=rg.choice(len(T),n,p=pr/pr.sum()); b=0; O=[[],[],[],[]]
    P0=[]
    for i in k: w=rg.dirichlet((1,1,1)); P0.append((w@P[T[i]],nt[i],0))
    for i in range(soltos): c=np.where(fora&((cz[:,2]>frente-.030)&(cz[:,1]>topo-.040)|((cz[:,1]<X[:,1].min()+.02)&(cz[:,2]<ce[2]))))[0]; i=rg.choice(c); P0.append((cz[i],nt[i],1))
    for p,m,s in P0:
        fr=(p[2]-ce[2])/(frente-ce[2])
        if s: R=mecha(p,m,rg.uniform(.022,.050),.0014,seg,.0,.55 if fr>.4 else .30)
        else: R=mecha(p,m,rg.uniform(.050,.085),larg*rg.uniform(.6,1.3),seg,.0035+.0055*max(0,fr)*rg.random()+.002*rg.random())
        for a,x in zip(O,R[:3]): a.append(x)
        O[3].append(R[3]+b); b+=len(R[0])
    return [np.concatenate(a) for a in O]
def poe(O):
    global C,S_,P; b=len(C[0]); V_,N_,U_,F=O; n=len(V_); q=np.clip((V_-lo)/(hi-lo),0,1); C[0]=np.r_[C[0],np.c_[np.round(q*65535),np.full(n,65535)].astype(np.uint16)]; C[1]=np.r_[C[1],np.c_[np.round(N_*127),np.zeros(n)].astype(np.int8)]; C[2]=np.r_[C[2],np.tile(uv0,(n,1)).astype(np.uint16)]; C[3]=np.r_[C[3],U_.astype(np.float32)]; S_[0]=np.r_[S_[0],np.tile(np.array([3,0,0,0],np.uint8),(n,1))]; S_[1]=np.r_[S_[1],np.tile(np.array([255,0,0,0],np.uint8),(n,1))]; return (F+b).ravel().astype(np.uint32)
print('4o canal',C[0][usa[:5],3],C[1][usa[:5],3],'osso',S_[0][usa[0]],S_[1][usa[0]])
cheio=poe(penteado(480,5,.0095,40)); leve=poe(penteado(200,4,.0130,20))
X2=X-N[usa]*.0035; C[0][usa,:3]=np.round(np.clip((X2-lo)/(hi-lo),0,1)*65535)   # a calota vira couro
def refaz(L,gs,novo):
    out=[];n=[];b=0
    for nome,i,q in gs:
        x=L[i:i+q]; x=np.r_[x,novo] if nome=='cabelo' and novo is not None else x; out.append(x); n.append([nome,b,len(x)]); b+=len(x)
    return np.concatenate(out),n
IX,G=refaz(ix,j['grupos'],cheio); L1,G1=refaz(li,lv['niveis'][0],leve); L2,G2=refaz(li,lv['niveis'][1],None); G2n=[[a,b+len(L1),c] for a,b,c in G2]
def grava(nome,ix,li,gr,niv):
    todos=np.concatenate([ix,li]); us,novo=np.unique(todos,return_inverse=True); c={**j,'nv':len(us),'ni':len(ix),'grupos':gr,'o':0}; t=np.uint16 if len(us)<65536 else np.uint32
    if t is np.uint16: c['i2']=1
    if niv: c['leve']={'n':len(li),'niveis':niv}
    b=b''.join(x[us].tobytes() for x in (*C,*S_))+novo.astype(t).tobytes(); b+=b'\0'*(-len(b)%4); h=json.dumps({'fantasma':c},separators=(',',':')).encode(); h+=b' '*(-len(h)%4); a=para+'/'+nome; print(nome,os.path.getsize(a),end=' > '); open(a,'wb').write(struct.pack('<I',len(h))+h+b); print(os.path.getsize(a),'tri',len(ix)//3,'vert',len(us))
grava('fantasma.bin',IX,np.r_[L1,L2],G,[G1,G2n]); grava('m/fantasma.bin',L1,np.zeros(0,np.uint32),G1,None)

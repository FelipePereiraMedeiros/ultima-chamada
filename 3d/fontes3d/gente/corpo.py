"""corpo base do MakeHuman (CC0): aplica alvos, arma o esqueleto e devolve malhas por grupo já em metros, z para cima"""
import numpy as np, json, os, bpy
from mathutils import Matrix, Vector, Quaternion, Euler
D='/home/claude/ext/mhsrc/makehuman/data/'
def load():
    V=[];T=[];F=[];FT=[];G=[];g=''
    for l in open(D+'3dobjs/base.obj'):
        p=l.split()
        if not p: continue
        if p[0]=='v': V.append([float(a) for a in p[1:4]])
        elif p[0]=='vt': T.append([float(a) for a in p[1:3]])
        elif p[0]=='g': g=p[1]
        elif p[0]=='f':
            q=[a.split('/') for a in p[1:]]; F.append([int(a[0])-1 for a in q]); FT.append([int(a[1])-1 for a in q]); G.append(g)
    return np.array(V),np.array(T),F,FT,np.array(G)
def target(V,name,w):
    for l in open(D+'targets/'+name+'.target'):
        if l[0]=='#': continue
        p=l.split()
        if len(p)==4: V[int(p[0])]+=w*np.array([float(p[1]),float(p[2]),float(p[3])])
def corpo(alvos):
    V,T,F,FT,G=load()
    for n,w in alvos: target(V,n,w)
    return V,T,F,FT,G
def esqueleto(V):
    s=json.load(open(D+'rigs/default.mhskel')); J={k:V[np.array(v)].mean(0) for k,v in s['joints'].items()}
    B={n:dict(h=J[b['head']],t=J[b['tail']],p=b['parent']) for n,b in s['bones'].items()}
    W=json.load(open(D+'rigs/default_weights.mhw'))['weights']; return B,W
def posar(V,B,W,pose):
    """pose: osso -> (eixo no mundo, graus) lista; gira em torno da cabeça do osso, herdando do pai"""
    M={}
    def mat(n):
        if n in M: return M[n]
        b=B[n]; P=mat(b['p']) if b['p'] else np.eye(4); R=np.eye(4)
        for ax,deg in pose.get(n,[]):
            q=np.array(Matrix.Rotation(np.radians(deg),4,Vector(ax))); R=q@R
        h=np.eye(4);h[:3,3]=b['h'];hi=np.eye(4);hi[:3,3]=-b['h']
        M[n]=P@h@R@hi; return M[n]
    X=np.c_[V,np.ones(len(V))]; O=np.zeros((len(V),3)); S=np.zeros(len(V))
    for n,l in W.items():
        if n not in B: continue
        m=mat(n)
        if not l: continue
        a=np.array(l); i=a[:,0].astype(int); w=a[:,1]; O[i]+=w[:,None]*(X[i]@m.T)[:,:3]; S[i]+=w
    z=S<1e-6; O[~z]/=S[~z][:,None]; O[z]=V[z]; return O,M
def zup(V): return np.c_[V[:,0],-V[:,2],V[:,1]]*0.1
def malha(nome,V,F,T=None,FT=None,col=None):
    u=sorted({i for f in F for i in f}); m={a:i for i,a in enumerate(u)}
    me=bpy.data.meshes.new(nome); me.from_pydata([tuple(V[i]) for i in u],[],[[m[i] for i in f] for f in F]); me.update()
    if T is not None:
        uv=me.uv_layers.new(name='uv').data; k=0
        for f in FT:
            for i in f: uv[k].uv=T[i]; k+=1
    o=bpy.data.objects.new(nome,me); (col or bpy.context.scene.collection).objects.link(o)
    for p in me.polygons: p.use_smooth=True
    return o

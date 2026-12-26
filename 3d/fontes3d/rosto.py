"""cabeça sem máscara: pele densa com cor por vértice, sobrancelhas, cílios e barba por fazer"""
from roupa import *
from scipy.spatial import cKDTree
bpy.ops.wm.open_mainfile(filepath='/tmp/r2.blend'); O=bpy.data.objects
def massa(n):
    d=np.zeros((len(V),3)); target(d,'expression/units/caucasian/'+n,1.); return np.linalg.norm(d,axis=1)
nb=np.unique(np.concatenate([F[k] for k in body])); pts=P[nb]; kd=cKDTree(pts)
def mapa(n,p=1): m=massa(n)[nb]; m=m/m.max(); return m**p
lab=mapa('mouth-eversion'); lid=[mapa(f'eye-{s}-closure') for s in ('left','right')]
o=O['pele']; me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); 
co_=np.array([v.co for v in me.vertices]); ei=lambda n: np.unique(np.concatenate([F[k] for k in range(len(F)) if G[k]==n])); eo=[P[ei(n)].mean(0) for n in ('helper-l-eye','helper-r-eye')]
cen=(eo[0]+eo[1])/2; lado=eo[0]-eo[1]; lado/=np.linalg.norm(lado); frente=np.array([-.02,-.99,.03]); frente-=lado*frente@lado; frente/=np.linalg.norm(frente); cima=np.cross(frente,lado); cima*=np.sign(cima[2])
L_=lambda p:np.c_[(p-cen)@lado,(p-cen)@cima,(p-cen)@frente]
q=L_(co_); _h=O['cabelo'].data; _bh=__import__('mathutils.bvhtree',fromlist=['BVHTree']).BVHTree.FromPolygons([tuple(v.co) for v in _h.vertices],[tuple(p.vertices) for p in _h.polygons]); vn0=np.array([v.normal for v in me.vertices]); sob=np.zeros(len(co_))
for i in np.where(q[:,1]>-.02)[0]:
    h=_bh.ray_cast(Vector(co_[i]-vn0[i]*.004),Vector(vn0[i]),.05); sob[i]=1. if h[0] else 0.
adj=[[] for _ in co_]
for e_ in me.edges: a_,b_=e_.vertices; adj[a_].append(b_); adj[b_].append(a_)
for _ in range(6): sob=np.minimum(sob,np.array([np.mean([sob[j] for j in l_]) if l_ else 0 for l_ in adj]))
co_=co_-vn0*(.011*sob)[:,None]; me.vertices.foreach_set('co',co_.ravel()); me.update(); w,ix=kd.query(co_,3); iv=1/(w+1e-5); iv/=iv.sum(1)[:,None]; amo=lambda a:(a[ix]*iv).sum(1)
labm=amo(lab); boca=L_(pts[lab>.55]).mean(0); print('boca',boca.round(3),'olhos',L_(np.array(eo)).round(3), 'verts',len(co_))
np.savez('/tmp/rosto.npz',q=q,lab=labm,lid=np.c_[amo(lid[0]),amo(lid[1])])
G2=lambda x,y,sx,sy:np.exp(-(((np.abs(q[:,0])-x)/sx)**2+((q[:,1]-y)/sy)**2))*(q[:,2]>-.03)
base=np.array([.47,.265,.175]); cor=np.tile(base,(len(q),1)); mul=lambda m,c:cor.__imul__(1-m[:,None]*(1-np.array(c)))
by=boca[1]; nz=np.exp(-((q[:,0]/.017)**2+((q[:,1]+.040)/.014)**2))
mul(G2(.036,-.034,.020,.017)*.55,[1.12,.72,.66]); mul(nz*.6,[1.15,.70,.64]); mul(G2(.031,-.013,.017,.007)*.55,[.70,.58,.66]); mul(G2(.031,.006,.019,.011)*.45,[.72,.58,.60])
labio=np.clip((labm-.30)/.30,0,1)*(np.abs(q[:,0])<.030)*(np.abs(q[:,1]-by)<.016); 
barba=np.clip(1-np.abs(q[:,0])/.075,0,1)**.3*np.clip((by+.030-q[:,1])/.012,0,1)*np.clip((q[:,1]-by+.085)/.03,0,1)*(1-labio); big=np.exp(-((q[:,0]/.026)**4+((q[:,1]-by-.013)/.0055)**2)); barba=np.clip(np.maximum(barba,big*.9)*(1-np.exp(-((np.abs(q[:,0])/.012)**2+((q[:,1]-by+.016)/.004)**2))*.4),0,1)*(q[:,2]>-.075)
mul(barba*.62,[.52,.58,.70]); mul(labio*.8,[.86,.46,.46]); cor=np.clip(cor,0,1)
rug=.50-.10*nz-.07*np.exp(-((q[:,0]/.03)**2+((q[:,1]-.045)/.02)**2))-.12*labio+.10*barba
# pelos: tiras finas que seguem a pele
from mathutils.bvhtree import BVHTree
bt=BVHTree.FromPolygons([tuple(c) for c in co_],[tuple(p.vertices) for p in me.polygons]); mundo=lambda x,y,z:cen+lado*x+cima*y+frente*z; rg=np.random.default_rng(7); PV=[];PN=[];PI=[]
def pelo(p,d,n,comp,larg,curva,seg=3):
    b=len(PV); t=np.cross(d,n); t/=np.linalg.norm(t)
    for k in range(seg+1):
        u=k/seg; c=p+d*comp*u+n*curva*np.sin(u*np.pi*.5)*comp; w_=larg*(1-u*.85)
        PV.extend([c-t*w_,c+t*w_]); PN.extend([n+d*.25]*2)
    for k in range(seg): a=b+k*2; PI.extend([(a,a+1,a+3),(a,a+3,a+2)])
for s in (-1,1):
    for i in range(430):
        u=rg.random()**.9; esp=(.0044*(1-u)**.6+.0012)*(1 if u<.75 else (1-u)/.25+.1); y0=.0165+.0062*np.sin(min(1,u*1.35)*np.pi*.62)-.006*max(0,u-.6)/.4; x=.0125+.041*u; y=y0+rg.normal()*esp*.36; h=bt.ray_cast(Vector(mundo(s*x,y,.12)),Vector(-frente))
        if not h[0]: continue
        n=np.array(h[1]); n*=np.sign(n@frente); ang=np.radians(72*(1-u)**1.6+8-26*u+rg.normal()*9); d=lado*s*np.cos(ang)+cima*np.sin(ang); d-=n*(d@n); d/=np.linalg.norm(d); pelo(np.array(h[0])+n*.0002,d,n,.0058+.003*rg.random(),.00013,.10+.14*rg.random())
# cílios: na borda da pálpebra (a dobra que mais fecha)
for e,(s,m_) in enumerate(zip((1,-1),lid)):
    c=eo[e]; b=L_(pts)-L_(c[None])[0]; k=np.where((m_>.62)&(np.abs(b[:,0])<.019)&(b[:,2]>0))[0]; print('borda',len(k),b[k].min(0).round(4),b[k].max(0).round(4))
    if len(k)<5: continue
    o_=np.argsort(b[k,0]); bx,by_,bz=b[k][o_].T; f=[np.polyfit(bx,v_,4) for v_ in (by_,bz)]
    for i in range(150):
        x=rg.uniform(bx.min(),bx.max()); p=c+lado*x+cima*(np.polyval(f[0],x)-.0002)+frente*np.polyval(f[1],x); fora_=np.sign(x)*abs(x/.015); d=frente*.85+cima*.30+lado*fora_*.55+rg.normal(size=3)*.10; d/=np.linalg.norm(d); n=cima-d*(cima@d); n/=np.linalg.norm(n); pelo(p,d,n,.0052+.002*rg.random(),.00009,.42)
# gravação: igual aos módulos, com cor e rugosidade por vértice no fim
me.calc_loop_triangles(); vn=np.array([v.normal for v in me.vertices]); tr=np.array([t.vertices for t in me.loop_triangles]); fc=L_(co_[tr].mean(1)); tr=tr[(fc[:,1]>-.20)]
n1=len(co_); X=np.r_[co_,np.array(PV)]; N=np.r_[vn,np.array(PN)/np.linalg.norm(PN,axis=1)[:,None]]; tp=np.array(PI)+n1; cc=np.r_[cor,np.tile([.018,.011,.008],(len(PV),1))]; rr=np.r_[rug,np.full(len(PV),.5)]
usa=np.unique(np.r_[tr.ravel(),tp.ravel()]); mp=np.full(len(X),-1); mp[usa]=np.arange(len(usa)); X,N,cc,rr=X[usa],N[usa],cc[usa],rr[usa]; tr,tp=mp[tr],mp[tp]
rd=rg.normal(size=(48,3)); rd/=np.linalg.norm(rd,axis=1)[:,None]; ao=np.ones(len(X)); np_=len(np.unique(tr))
obst=BVHTree.FromPolygons([tuple(c) for c in co_],[tuple(p.vertices) for p in me.polygons]); cb=O['cabelo'].data; ob2=BVHTree.FromPolygons([tuple(v.co) for v in cb.vertices],[tuple(p.vertices) for p in cb.polygons]); cs=O['camisa'].data; ob3=BVHTree.FromPolygons([tuple(v.co) for v in cs.vertices],[tuple(p.vertices) for p in cs.polygons])
for i in np.unique(tr):
    d=rd+N[i]*1.02; d/=np.linalg.norm(d,axis=1)[:,None]; h=0
    for r in d:
        x=[b.ray_cast(Vector(X[i]+N[i]*.0012),Vector(r),.06)[3] for b in (obst,ob2,ob3)]; x=[a for a in x if a]
        if x: h+=1-(min(x)/.06)**.7
    ao[i]=1-h/48
Y=np.c_[X[:,0],X[:,2],-X[:,1]]; M=np.c_[N[:,0],N[:,2],-N[:,1]]; lo,hi=Y.min(0),Y.max(0); nv=len(Y); uv=np.zeros((nv,2),'<f4'); lq=L_(X); 
az=np.arctan2(lq[:,0],lq[:,2]+.09); uv[:,0]=az*.10; uv[:,1]=lq[:,1]; idx=np.r_[tr.ravel(),tp.ravel()].astype('<u4'); c8=np.round(np.c_[np.sqrt(np.clip(cc,0,1)),rr]*255).astype('u1')
open('/home/claude/realista/cena/rosto.bin','wb').write(b''.join([np.c_[np.round((Y-lo)/(hi-lo)*65535),np.round(np.clip(ao,0,1)*65535)].astype('<u2').tobytes(),np.c_[np.round(M/np.linalg.norm(M,axis=1)[:,None]*127),np.zeros(nv)].astype('i1').tobytes(),np.zeros((nv,2),'<u2').tobytes(),uv.tobytes(),idx.tobytes(),c8.tobytes()]))
json.dump(dict(nv=nv,ni=len(idx),lo=lo.tolist(),hi=hi.tolist(),ao=1,cor=1,grupos=[['rosto',0,int(tr.size)],['pelo',int(tr.size),int(tp.size)]]),open('/home/claude/realista/cena/rosto.json','w')); print('rosto',nv,len(idx)//3)

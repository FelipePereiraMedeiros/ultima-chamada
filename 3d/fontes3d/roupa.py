import sys; sys.path.insert(0,'.')
import bpy, bmesh, numpy as np, math, time
from mathutils import Vector
from corpo import *; from ver import *
t0=time.time(); rng=np.random.default_rng(5)
bpy.ops.wm.read_factory_settings(use_empty=True)
A=[('macrodetails/caucasian-male-young',.62),('macrodetails/caucasian-male-old',.38),('macrodetails/universal-male-young-averagemuscle-minweight',.3),('macrodetails/universal-male-young-averagemuscle-averageweight',.42),('macrodetails/universal-male-old-averagemuscle-averageweight',.28),
 ('cheek/l-cheek-bones-incr',.5),('cheek/r-cheek-bones-incr',.5),('cheek/l-cheek-volume-decr',.6),('cheek/r-cheek-volume-decr',.6),('expression/units/caucasian/eye-left-opened-up',.75),('expression/units/caucasian/eye-right-opened-up',.75)]
V,T,F,FT,G=corpo(A); B,W=esqueleto(V)
# pose neutra igual ao repouso do esqueleto do jogo: braços caídos, mão direita fechada no cabo
def alinha(u,v): u=np.array(u)/np.linalg.norm(u); v=np.array(v)/np.linalg.norm(v); ax=np.cross(u,v); return (tuple(ax/np.linalg.norm(ax)),float(np.degrees(np.arctan2(np.linalg.norm(ax),u@v)))),np.array(Matrix.Rotation(np.arctan2(np.linalg.norm(ax),u@v),3,Vector(ax)))
pose={}
for s,q in (('L',1),('R',-1)):
    h=B['upperarm01.'+s]['h']; e=B['lowerarm01.'+s]['h']; w=B['wrist.'+s]['h']; r1,Ru=alinha(e-h,(q*.30,-.95,-.02)); pose['upperarm01.'+s]=[r1]; r2,_=alinha(w-e,Ru.T@np.array((q*.20,-.97,.10))); pose['lowerarm01.'+s]=[r2]
for f in range(2,6):
    for j in range(1,4): pose[f'finger{f}-{j}.L']=[((0,0,1),-(9+f*2.2+j*3))]
def mao_pega(s,ang,pol):
    J0=lambda n,k='h': B[n][k].copy(); f2,f5,w=J0(f'finger2-1.{s}'),J0(f'finger5-1.{s}'),J0(f'wrist.{s}'); d=(f2+f5)/2-w; d/=np.linalg.norm(d); lad=f2-f5; lad/=np.linalg.norm(lad); n=np.cross(d,lad); n/=np.linalg.norm(n); th=J0(f'finger1-3.{s}')-w; n=n if np.dot(n,th)<0 else -n
    for f in range(2,6):
        for j in (1,2,3): b=f'finger{f}-{j}.{s}'; dr=J0(b,'t')-J0(b); ax=np.cross(dr/np.linalg.norm(dr),-n); pose[b]=[(tuple(ax/np.linalg.norm(ax)),ang[f-2][j-1])]
    t1,t2,t3=(f'finger1-{j}.{s}' for j in (1,2,3)); dt=J0(t2)-J0(t1); a1=np.cross(dt/np.linalg.norm(dt),-n); a1/=np.linalg.norm(a1); pose[t1]=[(tuple(a1),pol[0]),(tuple(d),pol[1])]
    for b,a in ((t2,pol[2]),(t3,pol[3])): dr=J0(b,'t')-J0(b); ax=np.cross(dr/np.linalg.norm(dr),-lad); pose[b]=[(tuple(ax/np.linalg.norm(ax)),a)]
    mcp=[J0(f'finger{f}-1.{s}') for f in range(2,6)]; ex=mcp[0]-mcp[3]; ex=ex/np.linalg.norm(ex)+d*.16; ex/=np.linalg.norm(ex); dn=n-ex*np.dot(n,ex); dn/=np.linalg.norm(dn); return np.mean(mcp,0)-dn*(.0145+.0150)/.1-d*.17, ex
CABO,EIXO=mao_pega('R',[(30,48,51),(61,34,75),(67,13,78),(59,8,49)],(-13,11,43,76))
P,M=posar(V,B,W,pose)
R=zup(V); P=zup(P); body=[k for k in range(len(F)) if G[k]=='body']; pe=lambda Z:Z[np.unique(np.concatenate([F[k] for k in body]))][:,2].min()
R[:,2]-=pe(R); P[:,2]-=pe(P); np.savez('/tmp/pose.npz',R=R,P=P)
C=lambda k,Z=R: Z[F[k]].mean(0)
tights=[k for k in range(len(F)) if G[k]=='helper-tights']; skirt=[k for k in range(len(F)) if G[k]=='helper-skirt']
def sel(L): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active=L[0]
def aplica(o):
    d=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(d)); o.modifiers.clear(); a=o.data; o.data=me; bpy.data.meshes.remove(a)
    for p in me.polygons: p.use_smooth=True
    return o
def mod(o,t,**k):
    m=o.modifiers.new(t,t)
    for a,b in k.items(): setattr(m,a,b)
    return m
def co(o): a=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',a); return a.reshape(-1,3)
def setco(o,a): o.data.vertices.foreach_set('co',a.ravel()); o.data.update()
def nor(o): a=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('normal',a); return a.reshape(-1,3)
def infla(o,d,it=0,f=.5):
    if it: mod(o,'SMOOTH',factor=f,iterations=it); aplica(o)
    setco(o,co(o)+nor(o)*(d(co(o))[:,None] if callable(d) else d)); return o
def peca(nome,faces,Z=P): return malha(nome,Z,[F[k] for k in faces],T,[FT[k] for k in faces])
def tecido(o,frames,pin=None,grow=0.0,coli=.004,massa=.3,tens=15,dobra=.5,q=6,grav=1.0,autoc=False,vento=None):
    c=mod(o,'CLOTH'); s=c.settings; s.quality=q; s.mass=massa; s.tension_stiffness=s.compression_stiffness=tens; s.shear_stiffness=tens*.5; s.bending_stiffness=dobra; s.air_damping=2; s.shrink_min=-grow; s.effector_weights.gravity=grav
    if pin is not None:
        g=o.vertex_groups.new(name='pin'); [g.add([int(i)],float(w),'REPLACE') for i,w in enumerate(pin) if w>0]; s.vertex_group_mass='pin'; s.pin_stiffness=1
    c.collision_settings.distance_min=coli; c.collision_settings.collision_quality=3; c.collision_settings.use_self_collision=autoc; c.collision_settings.self_distance_min=.004; c.point_cache.frame_end=frames+1
    sc=bpy.context.scene; sc.frame_start=1; sc.frame_end=frames+1
    for f in range(1,frames+1): sc.frame_set(f)
    aplica(o); sc.frame_set(1); print(o.name,'sim',len(o.data.vertices),round(time.time()-t0),'s',flush=True)
def colide(o,t=.003): c=mod(o,'COLLISION'); o.collision.thickness_outer=t; o.collision.cloth_friction=12; return o
corpo_=peca('corpo',tights); mod(corpo_,'SUBSURF',levels=1); aplica(corpo_); colide(corpo_)
braco=lambda c: abs(c[0])>.205 and c[2]>.8  # em repouso, fora do tronco
from mathutils.bvhtree import BVHTree
def bvh(o): return BVHTree.FromPolygons([v.co for v in o.data.vertices],[p.vertices for p in o.data.polygons])
def grade(nome,f,nu,nv):
    v=[f(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)]; F_=[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]
    me=bpy.data.meshes.new(nome); me.from_pydata([tuple(map(float,a)) for a in v],[],F_); uv=me.uv_layers.new(name='uv').data
    for p in me.polygons:
        p.use_smooth=True
        for l in p.loop_indices: k=me.loops[l].vertex_index; uv[l].uv=((k%(nu+1))/nu,1-(k//(nu+1))/nv)
    o=bpy.data.objects.new(nome,me); bpy.context.scene.collection.objects.link(o); return o
if __name__=='__main__':
    # calça
    calca=peca('calca',[k for k in tights if .10<C(k)[2]<1.08 and not braco(C(k))]); mod(calca,'SUBSURF',levels=2); aplica(calca); infla(calca,.009,6)
    z=co(calca)[:,2]; tecido(calca,26,pin=np.clip((z-.98)/.06,0,1)+(z<.13)*1.0,grow=.05,dobra=.25)
    # colete
    fr=lambda c: c[1]<0
    colete=peca('colete',[k for k in tights if .97<C(k)[2]<1.42 and not braco(C(k))]); mod(colete,'SUBSURF',levels=3); aplica(colete); infla(colete,.012,14)
    colide(colete,.004)
    casaco=peca('casaco',[k for k in tights if (1.045<C(k)[2]<1.50 and not braco(C(k))) or braco(C(k))]); mod(casaco,'SUBSURF',levels=2); aplica(casaco); infla(casaco,.026,10)
    c=co(casaco); pino=np.clip(1-np.abs(c[:,2]-c[np.abs(c[:,0])<.15][:,2].min())/.03,0,1)*(np.abs(c[:,0])<.2)+np.clip((c[:,2]-1.45)/.03,0,1)
    for s in (1,-1):
        w=P[np.unique(np.concatenate([F[k] for k in tights if braco(C(k)) and s*C(k)[0]>0]))]; e=P[np.unique(np.concatenate([F[k] for k in body]))]; m=R[np.unique(np.concatenate([F[k] for k in tights if braco(C(k)) and s*C(k)[0]>0]))]; f=w[m[:,2]<m[:,2].min()+.02].mean(0); pino=np.maximum(pino,(np.linalg.norm(c-f,axis=1)<.052)*1.0)
    tecido(casaco,30,pin=np.clip(pino,0,1),grow=.05,dobra=.7,massa=.35,coli=.005)
    # aba da sobrecasaca, nascida do contorno da cintura
    cc=co(casaco); zc=cc[np.abs(cc[:,0])<.15][:,2].min()+.012; ct=co(colete); a=ct[np.abs(ct[:,2]-zc)<.02]; ce=a.mean(0); an=np.arctan2(a[:,0]-ce[0],a[:,1]-ce[1]); rd=np.hypot(a[:,0]-ce[0],a[:,1]-ce[1])
    def rr(t): w=np.exp(-((np.angle(np.exp(1j*(an-t))))/.12)**2); return (w*rd).sum()/w.sum()
    def fa(u,v): t=(u-.5)*2*(np.pi-.16-.42*v); r=rr(t)+.018+.20*v**.9+.012*np.sin(t*11)*v; return (ce[0]+np.sin(t)*r,ce[1]+np.cos(t)*r*1.02,zc+.015-.52*v)
    aba=grade('aba',fa,150,46); colide(calca,.004); tecido(aba,40,pin=[1.0 if k<151 else 0 for k in range(len(aba.data.vertices))],grow=.0,dobra=1.0,massa=.4,coli=.006)
    # capa: presa nos ombros, cai por trás dos braços
    colide(casaco,.005); colide(aba,.005); bc=bvh(casaco); pc=P[np.unique(np.concatenate([F[k] for k in body if 1.46<C(k)[2]<1.50 and abs(C(k)[0])<.08]))].mean(0)
    def topo(u):
        t=(u-.5)*2*1.95; r=.082+.075*abs(u-.5)*2; x=pc[0]+np.sin(t)*r*1.25; y=pc[1]+.012+np.cos(t)*r; h=bc.ray_cast(Vector((x,y,1.75)),Vector((0,0,-1)))[0]; return np.array([x,y,(h.z if h else 1.47)+.012]),t
    tp=[topo(i/170) for i in range(171)]
    zz=np.array([p[0][2] for p in tp]); zz=np.convolve(np.pad(zz,6,'edge'),np.ones(13)/13,'valid'); 
    def fc(u,v):
        p,t=tp[int(round(u*170))]; w=v**.75; dx=np.sin(t); dy=np.cos(t); return (p[0]+dx*(.10*w+.32*v)+(u-.5)*.25*v,p[1]+max(dy,-.05)*.05*w+.20*w+.13*v+.018*np.sin(u*42)*v,zz[int(round(u*170))]+.03*np.sin(min(1,v*8)*np.pi)-1.30*v*(1-.08*v))
    capa=grade('capa',fc,170,130); tecido(capa,70,pin=[1.0 if k<171 else (.5 if k<342 else 0) for k in range(len(capa.data.vertices))],grow=.0,dobra=.35,massa=.3,coli=.006,q=7)
    bpy.ops.wm.save_as_mainfile(filepath='/tmp/r1.blend')
    for o,c in ((calca,(.02,.02,.025)),(colete,(.25,.01,.02)),(casaco,(.03,.03,.04)),(aba,(.03,.03,.04)),(capa,(.12,.01,.015))): o.data.materials.clear(); o.data.materials.append(mat(o.name,c,.75))
    b=peca('pele',body); b.data.materials.append(mat('pele',(.55,.36,.27),.5)); mod(b,'SUBSURF',levels=1)
    bpy.data.objects['corpo'].hide_render=True
    foto('/tmp/r1.png',res=(700,1000),alvo=(0,0,.93),dist=3.9,amostras=12)
    foto('/tmp/r1b.png',res=(700,1000),alvo=(0,0,.93),dist=3.9,ang=2.4,amostras=12); print('fim',round(time.time()-t0))

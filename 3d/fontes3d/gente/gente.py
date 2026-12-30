"""oficina dos campeões: corpo do MakeHuman (CC0), roupa simulada, rosto esculpido, fios em cartões, tudo assado numa textura só"""
import sys, os, json, math, time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from corpo import *
SAIDA=os.environ.get('SAIDA','/home/claude/gente_saida')+'/'  # malha crua aqui, arquivos cheios em SAIDA/c; depois pacotes.py
S=np.sin; C=np.cos; pi=np.pi; T0=time.time(); RES=int(os.environ.get('RES','2048')); RAP=int(os.environ.get('RAPIDO','0'))
bpy.ops.wm.read_factory_settings(use_empty=True); O=bpy.data.objects; sc=bpy.context.scene
def diz(*a): print(*a,f'[{time.time()-T0:.0f}s]',flush=True)
# ---------- malha ----------
def sel(L): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active=L[0]
def aplica(o):
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); a=o.data; o.data=me; bpy.data.meshes.remove(a); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); return o
def mod(o,t,**k):
    m=o.modifiers.new(t,t); [setattr(m,a,b) for a,b in k.items()]; return m
def co(o): a=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',a); return a.reshape(-1,3)
def setco(o,a): o.data.vertices.foreach_set('co',np.asarray(a).ravel()); o.data.update(); return o
def nor(o): a=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('normal',a); return a.reshape(-1,3)
def sub(o,n): mod(o,'SUBSURF',levels=n); return aplica(o)
def liso(o,n,f=.5): mod(o,'SMOOTH',factor=f,iterations=n); return aplica(o)
def infla(o,d,it=0,f=.5):
    if it: liso(o,it,f)
    return setco(o,co(o)+nor(o)*(np.broadcast_to(np.asarray(d(co(o))),(len(o.data.vertices),))[:,None] if callable(d) else d))
def bvh(*L):
    v=[];f=[]
    for o in L: b=len(v); v+=[tuple(x) for x in co(o)]; f+=[tuple(i+b for i in p.vertices) for p in o.data.polygons]
    return BVHTree.FromPolygons(v,f)
def cria(nome,v,f,uv=None):
    me=bpy.data.meshes.new(nome); me.from_pydata([tuple(map(float,a)) for a in v],[],f); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if uv is not None:
        u=me.uv_layers.new(name='uv').data
        for l in me.loops: u[l.index].uv=uv[l.vertex_index]
    o=O.new(nome,me); sc.collection.objects.link(o); return o
def grade(nome,f,nu,nv,m=None,fecha=False):
    """superfície por parâmetros; m=(largura, altura) em metros para a trama"""
    v=[f(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)]; F_=[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]; m=m or (1,1)
    return fora(cria(nome,v,F_,[((k%(nu+1))/nu*m[0],(1-(k//(nu+1))/nv)*m[1]) for k in range(len(v))]))
def fora(o,eixo=None):
    """vira a face para o lado de fora; eixo: direção que deve apontar para fora numa folha aberta"""
    c=np.array([p.center for p in o.data.polygons]); n=np.array([p.normal for p in o.data.polygons]); a=np.array([p.area for p in o.data.polygons]); m=(c*a[:,None]).sum(0)/a.sum(); s=((n@np.array(eixo,float) if eixo is not None else (n*(c-m)).sum(1))*a).sum()
    if s<0: o.data.flip_normals()
    return o
def tubo(nome,pts,r,n=8,fechado=False,esc=None):
    """tubo por transporte paralelo, direto em numpy; raio por ponto, pontas fechadas"""
    P=np.asarray(pts,float); m=len(P); n=max(4,n); R=np.broadcast_to(np.asarray(r,float),(m,)); tg=(np.roll(P,-1,0)-np.roll(P,1,0)) if fechado else np.gradient(P,axis=0); tg/=np.linalg.norm(tg,axis=1)[:,None]+1e-12; a=np.cross(tg[0],[0,0,1.] if abs(tg[0][2])<.9 else [1.,0,0]); a/=np.linalg.norm(a); A=[a]
    for k in range(1,m): a=a-tg[k]*(a@tg[k]); a/=np.linalg.norm(a)+1e-12; A.append(a)
    A=np.array(A)
    if fechado: # desfaz a torção acumulada
        f=A[-1]-tg[0]*(A[-1]@tg[0]); f/=np.linalg.norm(f); w=np.arctan2(np.cross(f,A[0])@tg[0],f@A[0]); g=np.linspace(0,w,m); B=np.cross(tg,A); A=A*C(g)[:,None]+B*S(g)[:,None]
    B=np.cross(tg,A); t=np.arange(n)/n*2*pi; V_=(P[:,None]+(A[:,None]*C(t)[None,:,None]+B[:,None]*S(t)[None,:,None])*R[:,None,None]).reshape(-1,3); f=[(k*n+i,k*n+(i+1)%n,((k+1)%m)*n+(i+1)%n,((k+1)%m)*n+i) for k in range(m if fechado else m-1) for i in range(n)]
    if not fechado: f+=[tuple(range(n))[::-1],tuple((m-1)*n+i for i in range(n))]
    return cria(nome,V_,f)
def bola(p,r,esc=(1,1,1),seg=20,dir=None):
    k=max(4,seg//2); t=np.arange(seg)/seg*2*pi; v=[(0,0,-1.)]+[(C(a)*S(f),S(a)*S(f),-C(f)) for f in np.arange(1,k)/k*pi for a in t]+[(0,0,1.)]; F_=[(0,1+(i+1)%seg,1+i) for i in range(seg)]+[(1+j*seg+i,1+j*seg+(i+1)%seg,1+(j+1)*seg+(i+1)%seg,1+(j+1)*seg+i) for j in range(k-2) for i in range(seg)]+[(len(v)-1,1+(k-2)*seg+i,1+(k-2)*seg+(i+1)%seg) for i in range(seg)]; a=np.array(v)*np.array(esc)*r
    if dir is not None: a=a@np.array(Vector(dir).to_track_quat('Z','Y').to_matrix()).T
    return cria('bola',a+np.array(p),F_)
def anel(p,r,g,n=28,eixo=(0,1,0),esc=(1,1),m=8):
    e=np.array(eixo,float); e/=np.linalg.norm(e); a=np.cross(e,[0,0,1.]) if abs(e[2])<.9 else np.cross(e,[1.,0,0]); a/=np.linalg.norm(a); b=np.cross(e,a); return tubo('anel',[np.array(p)+a*C(t)*r*esc[0]+b*S(t)*r*esc[1] for t in np.linspace(0,2*pi,n+1)[:-1]],g,m,True)
def caixa(p,s,chanfro=.002,rot=None,seg=2):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,0)); o=bpy.context.object; setco(o,co(o)*np.array(s)); mod(o,'BEVEL',width=chanfro,segments=seg); aplica(o)
    if rot is not None: setco(o,co(o)@np.array(rot).T)
    setco(o,co(o)+np.array(p)); return o
def cone(p,q,r,n=10,ponta=0.0,seg=6,curva=(0,0,0)):
    p,q=np.array(p,float),np.array(q,float); return tubo('cone',[p+(q-p)*t+np.array(curva)*S(t*pi) for t in np.linspace(0,1,seg+1)],[r*(1-t)+ponta*t+1e-5 for t in np.linspace(0,1,seg+1)],n)
def junte(nome,L):
    if len(L)>1: sel(L); bpy.ops.object.join(); o=bpy.context.object
    else: o=L[0]
    o.name=nome; o.data.name=nome; return o
def apaga(o,m,faces=False):
    bm=bmesh.new(); bm.from_mesh(o.data)
    if faces: bm.faces.ensure_lookup_table(); g=[bm.faces[i] for i in np.where(m)[0]]; bmesh.ops.delete(bm,geom=g,context='FACES')
    else: bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.where(m)[0]],context='VERTS')
    bm.to_mesh(o.data); bm.free(); return o
def copia(o,nome): n=O.new(nome,o.data.copy()); sc.collection.objects.link(n); return n
def solid(o,t,off=0,mo=0):
    while mo and len(o.data.materials)<mo+1: o.data.materials.append(None)
    if not o.data.attributes.get('nv'): a=o.data.attributes.new('nv','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',nor(o).astype(np.float32).ravel()) # de que lado do corpo está, também para o avesso
    mod(o,'WELD',merge_threshold=.0004); mod(o,'SOLIDIFY',thickness=t,offset=off,material_offset=mo,material_offset_rim=mo); return aplica(o)
def remesh(o,v,it=0): mod(o,'REMESH',mode='VOXEL',voxel_size=v); aplica(o); return liso(o,it) if it else o
def ruido(p,esc,sem=0,oit=3):
    """ruído suave em numpy: valores de -1 a 1"""
    r=np.zeros(len(p)); amp=1;tot=0; rg=np.random.default_rng(sem)
    for k in range(oit):
        for _ in range(4): w=rg.normal(size=3); w*=esc/np.linalg.norm(w)*rg.uniform(.6,1.4); r+=amp*S(p@w+rg.uniform(0,6.28)+1.3*S(p@np.roll(w,1)*.7))
        tot+=amp*2; esc*=2.1; amp*=.55
    return np.clip(r/tot,-1,1)
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x)-a)/(b-a),0,1))
def suave(p,n=5):
    p=np.asarray(p,float)
    if len(p)<3: return p
    q=np.r_[[2*p[0]-p[1]],p,[2*p[-1]-p[-2]]]; o=[]
    for i in range(1,len(q)-2):
        a,b,c,d=q[i-1:i+3]
        for t in np.linspace(0,1,n,endpoint=False): o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o+[q[-2]])
def linha(X,Z,pts):
    d=np.full(np.shape(X),9.)
    for a,b in zip(pts[:-1],pts[1:]): a=np.array(a,float);b=np.array(b,float); v=b-a; t=np.clip(((X-a[0])*v[0]+(Z-a[1])*v[1])/(v@v+1e-12),0,1); d=np.minimum(d,np.hypot(X-a[0]-t*v[0],Z-a[1]-t*v[1]))
    return d
# ---------- pano ----------
def colide(o,t=.003,fr=12,n=4200):
    """o pano bate numa cópia leve da peça, não na malha densa"""
    p=copia(o,'_prox'); 
    for m in list(p.modifiers): p.modifiers.remove(m)
    k=len(p.data.polygons)*2
    if k>n*1.3: mod(p,'DECIMATE',ratio=n/k); aplica(p)
    mod(p,'COLLISION'); p.collision.thickness_outer=t; p.collision.cloth_friction=fr; p.hide_render=True; return o
def pano(o,frames,pin=None,grow=0.0,coli=.004,massa=.3,tens=15,dobra=.5,q=6,grav=1.0,autoc=False,vento=None):
    if RAP: frames=max(8,frames//2)
    c=mod(o,'CLOTH'); s=c.settings; s.quality=q; s.mass=massa; s.tension_stiffness=s.compression_stiffness=tens; s.shear_stiffness=tens*.5; s.bending_stiffness=dobra; s.air_damping=2; s.shrink_min=-grow; s.effector_weights.gravity=grav
    if pin is not None:
        g=o.vertex_groups.new(name='pin'); [g.add([int(i)],float(w),'REPLACE') for i,w in enumerate(pin) if w>0]; s.vertex_group_mass='pin'; s.pin_stiffness=1
    c.collision_settings.distance_min=coli; c.collision_settings.collision_quality=3; c.collision_settings.use_self_collision=autoc; c.collision_settings.self_distance_min=.004; c.point_cache.frame_end=frames+1
    sc.frame_start=1; sc.frame_end=frames+1
    for f in range(1,frames+1): sc.frame_set(f)
    aplica(o); sc.frame_set(1); o.vertex_groups.clear(); diz('pano',o.name,len(o.data.vertices)); return o
# ---------- corpo ----------
class Corpo:
    def __init__(s,nome,alvos,altura=1.752,pol=None,ang=None):
        s.nome=nome; V,T,F,FT,G=corpo(alvos); vb=np.unique(np.concatenate([F[k] for k in range(len(F)) if G[k]=='body'])); escala=altura/1.752; V=V*(altura*10/np.ptp(V[vb][:,1])); s.V,s.T,s.F,s.FT,s.G,s.e=V,T,F,FT,G,escala; B,W=esqueleto(V); s.B,s.W=B,W
        def alinha(u,v): u=np.array(u)/np.linalg.norm(u); v=np.array(v)/np.linalg.norm(v); ax=np.cross(u,v); a=np.arctan2(np.linalg.norm(ax),u@v); return (tuple(ax/np.linalg.norm(ax)),float(np.degrees(a))),np.array(Matrix.Rotation(a,3,Vector(ax)))
        pose={}
        for l,q in (('L',1),('R',-1)):
            h=B['upperarm01.'+l]['h']; e=B['lowerarm01.'+l]['h']; w=B['wrist.'+l]['h']; r1,Ru=alinha(e-h,(q*.30,-.95,-.02)); pose['upperarm01.'+l]=[r1]; r2,_=alinha(w-e,Ru.T@np.array((q*.20,-.97,.10))); pose['lowerarm01.'+l]=[r2]
        for f in range(2,6):
            for j in range(1,4): pose[f'finger{f}-{j}.L']=[((0,0,1),-(9+f*2.2+j*3))]
        a_=ang or [(30,48,51),(61,34,75),(67,13,78),(59,8,49)]; pl=pol or (-13,11,43,76); J0=lambda n,k='h':B[n][k].copy(); l='R'; f2,f5,w=J0('finger2-1.R'),J0('finger5-1.R'),J0('wrist.R'); d=(f2+f5)/2-w; d/=np.linalg.norm(d); lad=f2-f5; lad/=np.linalg.norm(lad); n=np.cross(d,lad); n/=np.linalg.norm(n); th=J0('finger1-3.R')-w; n=n if np.dot(n,th)<0 else -n
        for f in range(2,6):
            for j in (1,2,3): b=f'finger{f}-{j}.R'; dr=J0(b,'t')-J0(b); ax=np.cross(dr/np.linalg.norm(dr),-n); pose[b]=[(tuple(ax/np.linalg.norm(ax)),a_[f-2][j-1])]
        t1,t2,t3=(f'finger1-{j}.R' for j in (1,2,3)); dt=J0(t2)-J0(t1); a1=np.cross(dt/np.linalg.norm(dt),-n); a1/=np.linalg.norm(a1); pose[t1]=[(tuple(a1),pl[0]),(tuple(d),pl[1])]
        for b,a in ((t2,pl[2]),(t3,pl[3])): dr=J0(b,'t')-J0(b); ax=np.cross(dr/np.linalg.norm(dr),-lad); pose[b]=[(tuple(ax/np.linalg.norm(ax)),a)]
        mcp=[J0(f'finger{f}-1.R') for f in range(2,6)]; ex=mcp[0]-mcp[3]; ex=ex/np.linalg.norm(ex)+d*.16; ex/=np.linalg.norm(ex); dn=n-ex*np.dot(n,ex); dn/=np.linalg.norm(dn); cabo=np.mean(mcp,0)-dn*.295-d*.17
        P,M=posar(V,B,W,pose); s.M=M; R=zup(V); P=zup(P); bd=[k for k in range(len(F)) if G[k]=='body']; vb=np.unique(np.concatenate([F[k] for k in bd])); s.dz=P[vb][:,2].min(); R[:,2]-=R[vb][:,2].min(); P[:,2]-=s.dz; s.R,s.P=R,P; s.body=bd
        s.cen=np.array([R[f].mean(0) for f in F]); s.tights=[k for k in range(len(F)) if G[k]=='helper-tights']; s.alt=P[vb][:,2].max()
        s.cabo=zup((M['wrist.R']@np.r_[cabo,1])[None,:3])[0]-[0,0,s.dz]; e=zup((M['wrist.R'][:3,:3]@ex)[None])[0]; s.eixo=e/np.linalg.norm(e)
        ei=lambda n: np.unique(np.concatenate([F[k] for k in range(len(F)) if G[k]==n])); s.olho=[P[ei(n)].mean(0) for n in ('helper-l-eye','helper-r-eye')]; s.co=(s.olho[0]+s.olho[1])/2; s.rolho=[(P[ei(n)].max(0)-P[ei(n)].min(0)).max()/2 for n in ('helper-l-eye','helper-r-eye')]
        s.zp=s.J('neck01')[2]; diz(nome,'altura',round(s.alt,3),'olhos',s.co.round(3),'pescoço',round(s.zp,3))
    def J(s,b,k='h'): return zup((s.M[b]@np.r_[s.B[b][k],1])[None,:3])[0]-np.array([0,0,s.dz])
    def braco(s,c): return (abs(c[0])>.205*s.e and c[2]>.8*s.e) or abs(c[0])>.34*s.e
    def peca(s,nome,f,n=0,g=None):
        L=[k for k in (s.body if g is None else s.tights) if f(s.cen[k])]; o=malha(nome,s.P,[s.F[k] for k in L],s.T,[s.FT[k] for k in L]); return sub(o,n) if n else o
    def q(s,X): X=np.asarray(X); return np.c_[X[:,0]-s.co[0],X[:,2]-s.co[2],-(X[:,1]-s.co[1])] # lado, cima, frente a partir dos olhos
    def alvo(s,n):
        d=np.zeros((len(s.V),3)); target(d,n,1.); return np.linalg.norm(d,axis=1)*.1
# ---------- tinta ----------
MATS={}; LUZ=0.
def luz(k): global LUZ; LUZ=k
def tinta(nome,id,cor=None,rug=.7,met=0,ruido=None,mancha=None,mancha2=None,desg=None,cav=.6,barra=None,img=None,imgmet=0,imgrug=None):
    """cor None: usa o atributo 'cor' do vértice. mancha=(cor,escala,limite,suavidade,força). desg=(cor,limite,força): quinas gastas. barra=(z0,z1,cor): sujeira que sobe. img=(caminho,rep_x,rep_y)"""
    m=bpy.data.materials.new(nome); m.use_nodes=True; t=m.node_tree; N=t.nodes; L=t.links; N.clear(); out=N.new('ShaderNodeOutputMaterial'); geo=N.new('ShaderNodeNewGeometry')
    def no(tp,**k): n=N.new(tp); [setattr(n,a,b) for a,b in k.items()]; return n
    def mix(fac,a,b,tipo='MIX'):
        n=no('ShaderNodeMix',data_type='RGBA',blend_type=tipo,clamp_factor=True); 
        for i,v in ((0,fac),(6,a),(7,b)):
            if hasattr(v,'node'): L.new(v,n.inputs[i])
            elif hasattr(v,'__len__'): n.inputs[i].default_value=(*v[:3],1)
            else: n.inputs[i].default_value=v if i==0 else (v,v,v,1)
        return n.outputs[2]
    def mat_(op,a,b=0,c=0):
        n=no('ShaderNodeMath',operation=op)
        for i,v in enumerate((a,b,c)):
            if hasattr(v,'node'): L.new(v,n.inputs[i])
            else: n.inputs[i].default_value=v
        return n.outputs[0]
    def ns(e,det=4,dis=0): n=no('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=e; n.inputs['Detail'].default_value=det; n.inputs['Distortion'].default_value=dis; L.new(geo.outputs['Position'],n.inputs['Vector']); return n.outputs[0]
    def rampa(v,a,b): n=no('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP'); L.new(v,n.inputs[0]); n.inputs[1].default_value=a; n.inputs[2].default_value=b; return n.outputs[0]
    if cor is None: a=no('ShaderNodeAttribute',attribute_name='cor'); c=a.outputs['Color']; a2=no('ShaderNodeAttribute',attribute_name='rug'); r=a2.outputs['Fac']
    else: c=no('ShaderNodeRGB'); c.outputs[0].default_value=(*cor,1); c=c.outputs[0]; r=mat_('ADD',rug,0)
    me=mat_('ADD',met,0)
    if img:
        i=no('ShaderNodeTexImage'); i.image=bpy.data.images.load(img[0],check_existing=True); uv=no('ShaderNodeUVMap',uv_map='uv'); mp=no('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(img[1],img[2],1); L.new(uv.outputs[0],mp.inputs[0]); L.new(mp.outputs[0],i.inputs[0]); fa=i.outputs[1]; c=mix(fa,c,i.outputs[0])
        if imgmet: me=mat_('MAXIMUM',me,mat_('MULTIPLY',fa,imgmet))
        if imgrug is not None: r=mat_('ADD',mat_('MULTIPLY',r,mat_('SUBTRACT',1,fa)),mat_('MULTIPLY',fa,imgrug))
    if ruido: n=ns(ruido[0]); k=mat_('ADD',mat_('MULTIPLY',mat_('SUBTRACT',n,.5),2*ruido[1]),1); c=mix(1,c,_cinza(no,L,k),'MULTIPLY'); r=mat_('ADD',r,mat_('MULTIPLY',mat_('SUBTRACT',n,.5),ruido[2] if len(ruido)>2 else .2))
    for mc in (mancha,mancha2):
        if mc: f=mat_('MULTIPLY',rampa(ns(mc[1],6,.4),mc[2],mc[2]+mc[3]),mc[4]); c=mix(f,c,mc[0]); 
        if mc and len(mc)>5: r=mat_('ADD',mat_('MULTIPLY',r,mat_('SUBTRACT',1,f)),mat_('MULTIPLY',f,mc[5])); me=mat_('MULTIPLY',me,mat_('SUBTRACT',1,f))
    if desg: f=mat_('MULTIPLY',rampa(mat_('ADD',geo.outputs['Pointiness'],mat_('MULTIPLY',mat_('SUBTRACT',ns(60),.5),.06)),desg[1],desg[1]+.05),desg[2]); c=mix(f,c,desg[0]); r=mat_('SUBTRACT',r,mat_('MULTIPLY',f,.15))
    if barra: xyz=no('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'],xyz.inputs[0]); f=rampa(mat_('ADD',xyz.outputs[2],mat_('MULTIPLY',mat_('SUBTRACT',ns(9,6),.5),.5*(barra[1]-barra[0])*2)),barra[1],barra[0]); f=mat_('MULTIPLY',f,barra[3] if len(barra)>3 else .8); c=mix(f,c,barra[2]); r=mat_('ADD',r,mat_('MULTIPLY',f,.2)); me=mat_('MULTIPLY',me,mat_('SUBTRACT',1,mat_('MULTIPLY',f,.8)))
    if cav: a=no('ShaderNodeAmbientOcclusion',samples=12,only_local=True); a.inputs['Distance'].default_value=.02; k=mat_('ADD',mat_('MULTIPLY',a.outputs['AO'],cav),1-cav); c=mix(1,c,_cinza(no,L,k),'MULTIPLY')
    # luz pintada: quina e vão da escultura (atributo 'forma', feito por esculpe.forma) e luz do alto
    if LUZ and id not in (10,12): fo=no('ShaderNodeAttribute',attribute_name='forma'); sn=no('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'],sn.inputs[0]); sp=no('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'],sp.inputs[0]); k=mat_('MAXIMUM',mat_('ADD',1,mat_('MULTIPLY',fo.outputs['Fac'],LUZ)),.12); k=mat_('MULTIPLY',k,mat_('ADD',.90,mat_('MULTIPLY',sn.outputs[2],.16*LUZ))); k=mat_('MULTIPLY',k,mat_('ADD',.80,mat_('MULTIPLY',rampa(sp.outputs[2],.0,1.2),.26))); c=mix(1,c,_cinza(no,L,k),'MULTIPLY'); r=mat_('SUBTRACT',r,mat_('MULTIPLY',fo.outputs['Fac'],.08*LUZ))
    # aspereza e metal num canal: até 0,5 é aspereza de não metal; acima, metal com a escala invertida
    r=mat_('MINIMUM',mat_('MAXIMUM',r,.04),1); nm=mat_('MULTIPLY',r,.5); mm=mat_('SUBTRACT',1,mat_('MULTIPLY',r,.5)); e=mat_('GREATER_THAN',me,.5); v=mat_('ADD',mat_('MULTIPLY',nm,mat_('SUBTRACT',1,e)),mat_('MULTIPLY',mm,e))
    ec,er=no('ShaderNodeEmission'),no('ShaderNodeEmission'); L.new(c,ec.inputs[0]); L.new(v,er.inputs[0]); alv=no('ShaderNodeTexImage',name='ALVO'); L.new(ec.outputs[0],out.inputs[0]); m['id']=id; MATS[nome]=(m,ec,er,out,alv); return m
def _cinza(no,L,k): n=no('ShaderNodeCombineColor'); [L.new(k,n.inputs[i]) for i in range(3)]; return n.outputs[0]
def pinta(o,cor,rug=.6):
    n=len(o.data.vertices); a=o.data.attributes.get('cor') or o.data.attributes.new('cor','FLOAT_COLOR','POINT'); c=np.ones((n,4),np.float32); c[:,:3]=np.clip(cor,0,1); a.data.foreach_set('color',c.ravel()); b=o.data.attributes.get('rug') or o.data.attributes.new('rug','FLOAT','POINT'); b.data.foreach_set('value',np.broadcast_to(np.asarray(rug,np.float32),(n,)).copy()); return o
PARTES=[]
def parte(o,tris,esc=1.,peso='corpo',ray=(.004,.009),mats=None,det='caixa',alto=(),leve=None,baixo=None):
    """alto: objetos que só entram no assado, por cima de o (subpelo, costura miúda). leve: fração de triângulos que a malha do celular guarda desta peça (olho, boca)"""
    if mats:
        for i,m in enumerate(mats):
            m=MATS[m][0]
            if i<len(o.data.materials): o.data.materials[i]=m
            else: o.data.materials.append(m)
    PARTES.append(dict(o=o,t=tris,e=esc,p=peso,r=ray,det=det,x=list(alto),lv=leve,b=baixo)); return o
def faixas(o,f):
    """índice de material por face: f(centros, uv médio) -> int"""
    me=o.data; n=len(me.polygons); c=np.empty(n*3); me.polygons.foreach_get('center',c); uv=None
    if me.uv_layers: u=np.empty(len(me.loops)*2); me.uv_layers[0].data.foreach_get('uv',u); u=u.reshape(-1,2); st=np.empty(n,int); me.polygons.foreach_get('loop_start',st); tt=np.empty(n,int); me.polygons.foreach_get('loop_total',tt); cs=np.r_[np.zeros((1,2)),np.cumsum(u,0)]; uv=(cs[st+tt]-cs[st])/tt[:,None]
    me.polygons.foreach_set('material_index',np.asarray(f(c.reshape(-1,3),uv)).astype(int)); return o
# ---------- fios, pelos, penas ----------
RAMPAS=[]
def rampa(c0,c1=None,r=.45,met=0): RAMPAS.append((c0,c1 or c0,r,met)); return len(RAMPAS)-1
class Fios:
    def __init__(s): s.v=[];s.n=[];s.u=[];s.d=[];s.i=[];s.id=[];s.ao=[];s.w=[];s.k=0;s.lote=[]
    def fita(s,pts,larg,norm,id,rp,peso,t=(0,1),ao=(.45,1),var=.4,dv=(0,1),du=(0,1),curva=0.):
        """tira ao longo de pts; larg por ponto; norm por ponto; rampa rp de cor; peso: nome"""
        pts=np.asarray(pts,float); n=len(pts); tg=np.gradient(pts,axis=0); tg/=np.linalg.norm(tg,axis=1)[:,None]+1e-9; N=np.asarray(norm,float); N=np.broadcast_to(N,(n,3)); L=np.cross(tg,N); L/=np.linalg.norm(L,axis=1)[:,None]+1e-9; w=np.broadcast_to(np.asarray(larg,float),(n,)); b=s.k; NN=np.cross(L,tg); s.sorte=(s.sorte*1103515245+12345)%2**31 if hasattr(s,'sorte') else 7; vv=1-var*(s.sorte>>8)%1000/1000 if False else 1-var*((s.sorte>>8)%1000)/1000
        for j in range(n):
            q=j/(n-1); cor=(rp+.08+.84*(t[0]+(t[1]-t[0])*q))/32
            for e in (-1,1): s.v.append(pts[j]+L[j]*w[j]*.5*e); s.n.append(NN[j]+L[j]*e*curva); s.u.append((cor,.9925)); s.d.append((du[0] if e<0 else du[1],dv[0]+(dv[1]-dv[0])*q)); s.id.append(id); s.ao.append((ao[0]+(ao[1]-ao[0])*min(1,q*1.6))*vv); s.w.append(peso)
        s.lote.append([(b+2*j+a,b+2*j+c_,b+2*j+d_) for j in range(n-1) for a,c_,d_ in ((0,1,3),(0,3,2))]); s.k+=2*n
FIOS=Fios()
def anda(p,d,L,n,campo,obst=(),folga=.004,cola=0.):
    """fio que segue um campo de direção e desvia do corpo; devolve pontos e normais"""
    p=np.array(p,float); d=np.array(d,float); d/=np.linalg.norm(d); P=[p.copy()]; N=[]; hs=np.linspace(.45,1.55,n)*L/n; nn=np.array([0,-1.,0]); perto=True
    for k in range(n):
        d=np.array(campo(p,d,k/n),float); d/=np.linalg.norm(d)+1e-9
        if cola and k and perto: d=d-nn*max(0,d@nn)*.95; d/=np.linalg.norm(d)+1e-9
        p=p+d*hs[k]; best=None
        for b in obst:
            r=b.find_nearest(Vector(p),.12)
            if r[0] is None: continue
            no=np.array(r[1]); s_=(p-np.array(r[0]))@no
            if s_<folga: p=p+no*(folga-s_)
            elif cola and s_<.05: p=p-no*(s_-folga)*cola
            if best is None or r[3]<best[0]: best=(r[3],no)
        if best: nn=best[1]
        perto=bool(best) and best[0]<.035
        N.append(nn); P.append(p.copy())
    N=[N[0]]+N; N=np.array(N); 
    for _ in range(2): N[1:-1]=(N[:-2]+N[1:-1]*2+N[2:])/4
    return np.array(P),N
def espalha(o,n,sem=0,filtro=None):
    """pontos ao acaso na superfície: posição, normal"""
    me=o.data; me.calc_loop_triangles(); T=np.array([t.vertices for t in me.loop_triangles]); X=co(o); NN=nor(o); a=X[T]; ar=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1); 
    if filtro is not None: ar=ar*filtro(a.mean(1))
    rg=np.random.default_rng(sem); k=rg.choice(len(T),n,p=ar/ar.sum()); r=rg.random((n,2)); f=r.sum(1)>1; r[f]=1-r[f]; w=np.c_[1-r.sum(1),r]; return np.einsum('ij,ijk->ik',w,X[T[k]]),(lambda m:m/np.linalg.norm(m,axis=1)[:,None])(np.einsum('ij,ijk->ik',w,NN[T[k]]))
# ---------- rosto ----------
def rosto(c,pele,idade=.5,labio=(.45,.16,.14),olheira=.5,barba=0,rubor=.5,veias=0,corte=None,niveis=3,extra=None,rug=.46,corbarba=(.5,.55,.66),pintas=.3,pescoco=None,desloc=None):
    """cabeça e pescoço densos: rugas por linhas, cor por zonas"""
    zc=pescoco if pescoco is not None else c.zp-.05; o=c.peca('rosto',lambda q:q[2]>zc and abs(q[0])<.14*c.e,0); X0=co(o); nb=np.unique(np.concatenate([c.F[k] for k in c.body])); from scipy.spatial import cKDTree; kd=cKDTree(c.P[nb]); lab=c.alvo('expression/units/caucasian/mouth-eversion')[nb]; lab/=lab.max()
    sub(o,niveis); X=co(o); N=nor(o); q=c.q(X); w,ix=kd.query(X,3); iv=1/(w+1e-5); iv/=iv.sum(1)[:,None]; L=(lab[ix]*iv).sum(1); boca=c.q(c.P[nb][lab>.55]).mean(0); by=boca[1]; c.by=by; ax=np.abs(q[:,0]); y=q[:,1]; fr=q[:,2]>-.055; I=idade
    k=c.e; ln=lambda pts:linha(ax,y,suave(np.array(pts)*k)); d=np.zeros(len(X)); ny=by+.028*k
    def ruga(pts,l,p): d[:]-=np.where(fr,p*np.exp(-(ln(pts)/l)**2)-p*.45*np.exp(-((ln(pts)-l*2.1)/(l*1.2))**2),0)
    if I>0:
        for i,h in enumerate((.044,.054,.064,.073)): ruga([(0,h+.001),(.012,h-.0015),(.024,h+.0015),(.040,h-.001),(.052,h-.008)],.0011,.0009*I)
        ruga([(.0055,.010),(.0080,.021),(.0052,.031)],.0016,.0010*I); ruga([(.014,by/k+.034),(.024,by/k+.026),(.031,by/k+.010),(.033,by/k-.006)],.0024,.0026*I); ruga([(.026,by/k-.004),(.030,by/k-.014),(.029,by/k-.024)],.0018,.0013*I)
        for a in (-.0055,0,.0055): ruga([(.049,a*.7),(.056,a*1.5+.0005),(.064,a*2.5)],.0009,.0011*I)
        ruga([(.017,-.0125),(.030,-.0175),(.043,-.0145),(.050,-.007)],.0019,.0011*I); ruga([(.019,-.0205),(.031,-.026),(.044,-.020)],.0020,.0006*I); d-=np.where(fr,.0035*I*np.exp(-(((ax/k-.047)/.017)**2+((y/k+.050)/.022)**2)),0)
        for h in (-.105,-.120,-.137): d-=np.where(y<-.09*k,.0011*I*np.exp(-((y/k-h-.004*S(q[:,0]*60))/.0016)**2),0)
        d+=ruido(X,240,3,2)*.00025*I
    if desloc is not None: d+=desloc(q,X)
    setco(o,X+N*d[:,None]); G=lambda x,y0,sx,sy:np.exp(-(((ax/k-x)/sx)**2+((y/k-y0)/sy)**2))*(q[:,2]>-.04)
    cor=np.tile(np.array(pele,float),(len(X),1)); mul=lambda m,a:cor.__imul__(1-np.clip(m,0,1)[:,None]*(1-np.array(a))); naz=np.exp(-((q[:,0]/k/.017)**2+((y/k+.040)/.014)**2))*(q[:,2]>0)
    n1=ruido(X,60,11); n2=ruido(X,190,12); mul(np.clip(n1,0,1)*.35,[1.05,.88,.84]); mul(np.clip(-n1,0,1)*.3,[.9,.92,.95]); mul(G(.036,-.034,.020,.017)*rubor,[1.10,.70,.64]); mul(naz*rubor,[1.10,.72,.66]); mul(G(.09,-.02,.02,.03)*rubor*.8,[1.08,.72,.68])
    mul(G(.031,-.012,.018,.0085)*olheira,[.62,.50,.58]); mul(G(.031,.007,.020,.012)*olheira*.8,[.70,.56,.60]); mul(np.clip(-d/.0016,0,1)*.55,[.68,.56,.54])
    mul(sm(.55,.8,n2)*pintas*.8,[.66,.52,.46]); la=np.clip((L-.30)/.30,0,1)*(ax<.030*k)*(np.abs(y-by)<.017*k); cor[:]=cor*(1-la[:,None]*.85)+np.array(labio)*la[:,None]*.85*(1+.25*n2[:,None]); mul(np.exp(-((y-by)/.0011)**2)*la,[.45,.35,.35])
    pt_=np.where((np.abs(y-by)<.0095*k)&(ax<.036*k)&(q[:,2]>-.02*k))[0]; bv_=bvh(o); dentro_=[n_ for n_ in pt_ if bv_.ray_cast(Vector(X[n_])+Vector((0,-.0006,0)),Vector((0,-1,0)),.03)[0] is not None]; cor[dentro_]=[.030,.010,.010]  # por dentro da boca (tapado pelos lábios) é escuro
    if veias: v=np.abs(ruido(X*np.array([1,1,.7]),55,21,3)); mul(np.exp(-(v/.035)**2)*veias*sm(.02,.055,ax/k+np.abs(y/k)*.35),[.55,.62,.80])
    if barba: b=np.clip(1-ax/k/.078,0,1)**.3*sm(by/k+.030,by/k+.016,y/k)*sm(by/k-.090,by/k-.055,y/k)*(1-la)*(q[:,2]>-.075); b=np.maximum(b,np.exp(-((q[:,0]/k/.026)**4+((y/k-by/k-.013)/.0055)**2))*.9); mul(b*barba,corbarba)
    r=rug-.10*naz-.06*np.exp(-((q[:,0]/.03)**2+((y-.045)/.02)**2))-.14*la+.05*n1
    if extra: cor,r=extra(q,X,cor,r)
    pinta(o,cor,r); c.zcorte=zc; diz('rosto',len(X)); return o
def olhos(c,iris=(.05,.09,.08),branco=(.72,.68,.64),pupila=1.,olhar=(0,-1,.02),sangue=.5,fenda=False,brilho=0,abre=1.,raio=.0132,recuo=0.):
    L=[]
    for p,r in zip(c.olho,c.rolho):
        r=raio*c.e; o=bola((0,0,0),r,seg=96); a=co(o)@np.array(Vector((0,0,1)).rotation_difference(Vector((0,-1,0))).to_matrix()).T; u=a/r; ang=np.arccos(np.clip(-u[:,1],-1,1))/.42; th=np.arctan2(u[:,2],u[:,0]); cor=np.tile(np.array(branco),(len(a),1)); f=S(th*23+3*S(th*5))*.5+.5; ve=sm(.6,.95,S(th*17+4*S(ang*7+th*3)))*sm(1.1,2.2,ang)*sangue; cor=cor*(1-ve[:,None]*np.array([.2,.75,.75])); cor*=(1-.45*sm(1.7,3.0,ang))[:,None]
        ir=np.array(iris)*(.45+1.1*f*sm(1.,.45,ang)+.25)[:,None]; ir*=(1-.8*sm(.82,1.,ang))[:,None]; w=sm(1.06,.96,ang)[:,None]; cor=cor*(1-w)+ir*w; rp=.40*pupila; pu=sm(rp+.05,rp-.03,ang) if not fenda else sm(1.,.8,np.hypot(u[:,0]/.060,u[:,2]/.34)); cor=cor*(1-pu[:,None])+.003*pu[:,None]
        a=a*(1+.045*np.exp(-(ang/.9)**2))[:,None]; R_=np.array(Vector((0,-1,0)).rotation_difference(Vector(olhar)).to_matrix()); setco(o,a@R_.T+p+np.array([0,-.0008-.0004*(1-abre)+recuo+(raio-.0132)*c.e,0])); pinta(o,cor,.06); L.append(o)
    return junte('olhos',L)
def sobrancelha(c,rst,rp,n=46,alt=.0165,arco=.0062,esp=1.,comp=.012,ang0=0,x0=.012,x1=.053,id=8,sem=7):
    b=bvh(rst); rg=np.random.default_rng(sem)
    n=int(n*1.9)
    for s in (-1,1):
        for i in range(n):
            u=(i+.5)/n; x=(x0+(x1-x0)*u)*c.e; ys=(alt+arco*S(min(1,u*1.3)*pi*.62)-.007*max(0,u-.6)/.4+rg.normal()*.0016*esp*(1-u*.6))*c.e; h=b.ray_cast(Vector((c.co[0]+s*x,-1,c.co[2]+ys)),Vector((0,1,0)))
            if not h[0]: continue
            nn=np.array(h[1]); a=np.radians(68*(1-u)**1.7+6-24*u+ang0+rg.normal()*8); d=np.array([s*C(a),0,S(a)]); d-=nn*(d@nn); d/=np.linalg.norm(d); p=np.array(h[0]); L=comp*(1-.3*u)*c.e*rg.uniform(.8,1.2); FIOS.fita([p-nn*.0008,p+d*L*.5+nn*.0014,p+d*L+nn*.0006],[.0050*esp*(1-.40*u)]*3,nn,id,rp,'head',ao=(.8,1))
def cilios(c,rst,rp,comp=.0075,n=13,baixo=.45):
    P=c.P; nb=np.unique(np.concatenate([c.F[k] for k in c.body])); b=bvh(rst)
    for e,(s,lado) in enumerate(((1,'left'),(-1,'right'))):
        m=c.alvo(f'expression/units/caucasian/eye-{lado}-closure')[nb]; m/=m.max(); q=P[nb]-c.olho[e]; k=np.where((m>.62)&(np.abs(q[:,0])<.019*c.e)&(-q[:,1]>0))[0]
        if len(k)<6: continue
        x=q[k,0]; f=np.polyfit(x,q[k,2],3); g=np.polyfit(x,-q[k,1],3)
        for i in range(n):
            xx=x.min()+(x.max()-x.min())*(i+.5)/n; p=c.olho[e]+np.array([xx,-np.polyval(g,xx)-.0004,np.polyval(f,xx)]); fo=xx/.015; d=np.array([fo*.6,-.85,.32]); d/=np.linalg.norm(d); u=np.array([0,-.35,1.]); FIOS.fita([p,p+d*comp*.55*c.e+u*.0004,p+d*comp*c.e+u*comp*.38],[.0052*c.e]*3,u,8,rp,'head',ao=(.9,1))
def couro_cabeludo(c,rst,linha_z,cor,esp=.0035,extra=None):
    """capa escura sob os fios; linha_z(q)->bool diz onde há cabelo"""
    o=copia(rst,'casco'); q=c.q(co(o)); apaga(o,~linha_z(q)); 
    for a in ('cor','rug'): pass
    infla(o,lambda X:np.full(len(X),esp),3); pinta(o,np.tile(np.array(cor),(len(o.data.vertices),1))*(1+.35*ruido(co(o)*np.array([3,1,1]),160,5))[:,None],.55); return o
# ---------- pesos ----------
NOMES=['root','hips','chest','head']+[a+s for s in 'RL' for a in ('ua','fa','ha','ul','ll')]+['cA','cB','cC','xA','xB','xC']; ID={n:i for i,n in enumerate(NOMES)}
def _alvo(n):
    s=n[-1] if n[-2:] in ('.L','.R') else ''
    for pre,l in ((('shoulder','clavicle','breast'),[('chest',1)]),(('upperarm',),[('ua'+s,1)]),(('lowerarm',),[('fa'+s,1)]),(('wrist','finger','metacarpal'),[('ha'+s,1)]),(('upperleg',),[('ul'+s,1)]),(('lowerleg','foot','toe'),[('ll'+s,1)]),(('spine01','spine02'),[('chest',1)]),(('spine03',),[('chest',.65),('hips',.35)]),(('neck01',),[('chest',.55),('head',.45)]),(('spine','root','pelvis'),[('hips',1)])):
        if n.startswith(pre): return l
    return [('head',1)]
class Pesos:
    def __init__(s,c):
        from scipy.spatial import cKDTree
        s.c=c; WB=np.zeros((len(c.V),len(NOMES)))
        for n,l in c.W.items():
            if l: a=np.array(l); [np.add.at(WB,(a[:,0].astype(int),ID[g]),a[:,1]*k) for g,k in _alvo(n)]
        u=np.unique(np.concatenate([c.F[k] for k in range(len(c.F)) if c.G[k] in ('body','helper-tights')])); u=u[WB[u].sum(1)>1e-4]; WB[u]/=WB[u].sum(1)[:,None]; nm=np.zeros((len(c.V),3)); P=c.P
        for k in range(len(c.F)):
            if c.G[k] in ('body','helper-tights'): f=c.F[k]; nm[f]+=np.cross(P[f[1]]-P[f[0]],P[f[2]]-P[f[0]])
        s.nm=nm/(np.linalg.norm(nm,axis=1)[:,None]+1e-12); s.WB,s.u,s.kd=WB,u,cKDTree(P[u]); b=WB[u][:,[ID[a+l] for a in ('ua','fa','ha') for l in 'RL']].sum(1); s.up=u[b<.05]; s.kp=cKDTree(P[s.up])
    def __call__(s,t,X,N):
        o=np.zeros((len(X),len(NOMES))); z=X[:,2]/s.c.e; x=X[:,0]/s.c.e
        if callable(t):
            for n,v in t(X).items(): o[:,ID[n]]=v
            return o/(o.sum(1)[:,None]+1e-9)
        if t in ID: o[:,ID[t]]=1; return o
        if t=='capa': a=sm(1.44,1.14,z); b=sm(1.10,.78,z); d=sm(.76,.38,z); o[:,ID['chest']]=1-a; o[:,ID['cA']]=a*(1-b); o[:,ID['cB']]=b*(1-d); o[:,ID['cC']]=d; return o
        if t=='saia': f=np.clip((1.02-z)/.75,0,1)**.8*.85; l=.5+.5*np.tanh(x/.09); g=sm(.55,.12,z)*.45; o[:,ID['hips']]=1-f; o[:,ID['ulL']]=f*l*(1-g); o[:,ID['ulR']]=f*(1-l)*(1-g); o[:,ID['llL']]=f*l*g; o[:,ID['llR']]=f*(1-l)*g; return o
        if t=='calca':
            h=sm(.80,1.02,z); h=np.maximum(h,np.exp(-(x/.055)**2)*sm(.66,.84,z)*.65); l=sm(-.045,.045,x); g=sm(.57,.41,z)
            for s_,q in (('L',l),('R',1-l)): o[:,ID['ul'+s_]]=(1-h)*q*(1-g); o[:,ID['ll'+s_]]=(1-h)*q*g
            o[:,ID['hips']]=h; return o
        if t=='cabelo': f=sm(s.c.zp+.06,s.c.zp-.10,X[:,2]); o[:,ID['head']]=1-f; o[:,ID['chest']]=f; return o
        if t=='tronco': f=sm(1.18,.99,z); o[:,ID['chest']]=1-f; o[:,ID['hips']]=f; return o
        pn=t=='pernas'; d,i=(s.kp if pn else s.kd).query(X,40); j=(s.up if pn else s.u)[i]; w=np.exp(-((d/(d[:,:1]+.012))**2))*(np.einsum('ijk,ik->ij',s.nm[j],N)>.25); w[w.sum(1)<1e-9,0]=1; w/=w.sum(1)[:,None]; o=np.einsum('ij,ijk->ik',w,s.WB[j])
        if t.startswith('corpo-'): # corpo sem as mãos/braços: gola e colete não seguem o braço
            for a in ('ua','fa','ha'):
                for l in 'RL': o[:,ID['chest']]+=o[:,ID[a+l]]; o[:,ID[a+l]]=0
        return o
# ---------- assar e gravar ----------
def assa(c,det_m=1.):
    low=[]; bpy.ops.wm.save_as_mainfile(filepath=f'/tmp/{c.nome}_alto.blend') if not RAP and hasattr(c,'P') else None
    for P_ in PARTES:
        h=P_['o']; l=copia(P_['b'] or h,h.name+'_l'); 
        if P_['b']: l.data.materials.clear(); [l.data.materials.append(m) for m in h.data.materials]
        for md in list(l.modifiers): l.modifiers.remove(md)
        for md in list(h.modifiers): h.modifiers.remove(md)
        tri=sum(len(p.vertices)-2 for p in l.data.polygons); a=P_['t']
        if tri>a: m=l.modifiers.new('d','DECIMATE'); m.ratio=a/tri; m.use_collapse_triangulate=True; aplica(l)
        me=l.data; tem=len(me.uv_layers)>0; 
        while len(me.uv_layers)>1: me.uv_layers.remove(me.uv_layers[-1])
        if not tem: me.uv_layers.new(name='uv')
        me.uv_layers[0].name='det'; d=me.uv_layers['det'].data
        if P_['det']=='caixa':
            for p in me.polygons:
                q=p.normal; k=max(range(3),key=lambda i:abs(q[i]))
                for li in p.loop_indices: v=me.vertices[me.loops[li].vertex_index].co; d[li].uv=((v.y,v.z),(v.x,v.z),(v.x,v.y))[k]
        me.uv_layers.new(name='atlas'); me.uv_layers.active=me.uv_layers['atlas']; sel([l]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(64),island_margin=0,scale_to_bounds=False,area_weight=.4); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT'); at=me.uv_layers['atlas'].data; ar=sum(p.area for p in me.polygons); u=np.empty(len(at)*2); at.foreach_get('uv',u); u=u.reshape(-1,2); uA=0
        for p in me.polygons: q=u[list(p.loop_indices)]; r=np.roll(q,-1,0); uA+=abs((q[:,0]*r[:,1]-r[:,0]*q[:,1]).sum())/2
        at.foreach_set('uv',(u*math.sqrt(ar/uA)*P_['e']*.3).ravel()); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.uv_layers['atlas'].active_render=True; P_['l']=l; low.append(l); print(f"{h.name}:{tri}>{len(me.polygons)}",end=' ')
    sel(low); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True,scale=True,margin_method='FRACTION',margin=.0015); bpy.ops.object.mode_set(mode='OBJECT')
    for l in low: at=l.data.uv_layers['atlas'].data; u=np.empty(len(at)*2); at.foreach_get('uv',u); u[1::2]*=.982; at.foreach_set('uv',u)
    diz('empacotado'); sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.use_denoising=False; b=sc.render.bake; b.use_clear=False; b.margin=0; b.use_selected_to_active=True; b.normal_space='TANGENT'
    def img(n,cl): i=bpy.data.images.new(n,RES,RES,alpha=False,float_buffer=True); i.colorspace_settings.name='Non-Color' ; i.pixels.foreach_set(np.tile(np.array(cl,np.float32),RES*RES)); i.update(); return i
    I=dict(cor=img('cor',(-1,-1,-1,1)),rug=img('rug',(.35,.35,.35,1)),nor=img('nor',(.5,.5,1,1)))
    # no "l" os materiais precisam ter um nó-alvo; são os mesmos do alto
    for o in O: o.hide_render=True
    for k,am in (('nor',1),('cor',1),('rug',1)):
        sc.cycles.samples=am
        for m,ec,er,out,alv in MATS.values(): alv.image=I[k]; m.node_tree.nodes.active=alv; alv.select=True; m.node_tree.links.new((er if k=='rug' else ec).outputs[0],out.inputs[0])
        for P_ in PARTES: b.cage_extrusion,b.max_ray_distance=P_['r']; [setattr(h,'hide_render',False) for h in (P_['o'],P_['l'],*P_['x'])]; sel([P_['o'],P_['l'],*P_['x']]); bpy.context.view_layer.objects.active=P_['l']; bpy.ops.object.bake(type='NORMAL' if k=='nor' else 'EMIT'); [setattr(h,'hide_render',True) for h in (P_['o'],P_['l'],*P_['x'])]
        diz('assado',k)
    def ler(i): a=np.empty(RES*RES*4,np.float32); i.pixels.foreach_get(a); return a.reshape(RES,RES,4)[...,:3]
    import cv2; a,n,r=ler(I['cor']),ler(I['nor']),ler(I['rug'])[...,0]; nn=n*2-1; ruim=(nn[...,2]<.3)|(np.abs(np.linalg.norm(nn,axis=2)-1)>.15); ok=(~ruim).astype(np.float32); bl=cv2.GaussianBlur(n*ok[...,None],(0,0),4); w=cv2.GaussianBlur(ok,(0,0),4)[...,None]; n=np.where(ruim[...,None],np.where(w>1e-3,bl/np.maximum(w,1e-3),[.5,.5,1]),n)
    cob=(a.min(2)>-.5); diz('cobertura',round(cob.mean(),3)) # preenche em volta de cada ilha, sem invadir a vizinha
    kd=cv2.distanceTransformWithLabels((~cob).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); lb=kd[1]; yy,xx=np.where(cob); mapa_=np.zeros(lb.max()+1,int); mapa_[lb[yy,xx]]=np.arange(len(yy)); k=mapa_[lb]; a=a[yy[k],xx[k]]; n=n[yy[k],xx[k]]; r=r[yy[k],xx[k]]
    srgb=lambda x:np.where(x<.0031308,x*12.92,1.055*np.maximum(x,1e-6)**(1/2.4)-.055); a=srgb(np.clip(a,0,1)); y0=int(RES*.985); W_=RES/32
    for k,(c0,c1,rr,mt) in enumerate(RAMPAS):
        x0,x1=int(k*W_),int((k+1)*W_); t=np.clip((np.arange(x0,x1)+.5-x0)/W_*1.19-.095,0,1)[None,:,None]; a[y0:,x0:x1]=srgb(np.array(c0)*(1-t)+np.array(c1)*t); r[y0:,x0:x1]=(1-rr*.5) if mt else rr*.5; n[y0:,x0:x1]=[.5,.5,1]
    D=SAIDA+'c/'; os.makedirs(D,exist_ok=True); from PIL import Image; u8=lambda x:(np.clip(x[::-1],0,1)*255+.5).astype(np.uint8)
    Image.fromarray(u8(a)).save(D+c.nome+'_c.webp',quality=84,method=5); Image.fromarray(u8(np.dstack([n[...,0],n[...,1],r]))).save(D+c.nome+'_n.webp',quality=86,method=5); grava(c); diz('pronto',c.nome,os.path.getsize(D+c.nome+'_c.webp')//1024,os.path.getsize(D+c.nome+'_n.webp')//1024,'KB')
def _nv(me,n='nv'):
    a=me.attributes.get(n); r=np.zeros(len(me.vertices)*3,np.float32)
    if a: a.data.foreach_get('vector',r)
    return r.reshape(-1,3)
def grava(c):
    pe=Pesos(c); X=[];N=[];U=[];Dt=[];Id=[];W=[];tri=[]; base=0; guarda=[]
    for P_ in PARTES:
        l=P_['l']; me=l.data; nv_=_nv(me); ox_=_nv(me,'ox'); vi=[]; me.calc_loop_triangles(); ua=me.uv_layers['atlas'].data; ud=me.uv_layers['det'].data; ln=me.corner_normals; mp={}; x=[];n_=[];u_=[];d_=[];i_=[]
        for t in me.loop_triangles:
            mid=me.materials[min(t.material_index,len(me.materials)-1)]['id']; T=[]
            for li in t.loops:
                v=me.loops[li].vertex_index; n=ln[li].vector; a=ua[li].uv; d=ud[li].uv; k=(v,mid,round(n.x,1),round(n.y,1),round(n.z,1),round(a[0],5),round(a[1],5)); i=mp.get(k)
                if i is None: i=mp[k]=len(x); x.append(tuple(me.vertices[v].co)); vi.append(v); n_.append(tuple(n)); u_.append(tuple(a)); d_.append(tuple(d)); i_.append(mid)
                T.append(i+base)
            tri.append(T)
        guarda+=[P_['lv'] or 0]*len(me.loop_triangles); base+=len(x); x=np.array(x);n_=np.array(n_); nn=nv_[vi]; ok=np.linalg.norm(nn,axis=1)>.3; xo=ox_[vi]; W.append(pe(P_['p'],np.where((np.linalg.norm(xo,axis=1)>.4)[:,None],xo,x),np.where(ok[:,None],nn/(np.linalg.norm(nn,axis=1)[:,None]+1e-9),n_))); X.append(x);N.append(n_);U.append(u_);Dt.append(d_);Id.append(i_)
    X=np.concatenate(X);N=np.concatenate(N);U=np.concatenate(U);Dt=np.concatenate(Dt);Id=np.concatenate(Id);W=np.concatenate(W);tri=np.array(tri)
    ALFA={7,8,14,15}; ta=np.isin(Id[tri[:,0]],list(ALFA)); fixo=tri[ta]; tri=tri[~ta]; guarda=np.array(guarda)[~ta]; ordg=np.argsort(guarda,kind='stable'); tri=tri[ordg]; guarda=guarda[ordg]; gu=[[float(v),int((guarda==v).sum())*3] for v in np.unique(guarda)]
    # oclusão por vértice contra o próprio corpo
    bt=BVHTree.FromPolygons([tuple(v) for v in X],[tuple(t) for t in tri]); rg=np.random.default_rng(1); rd=rg.normal(size=(20,3)); rd/=np.linalg.norm(rd,axis=1)[:,None]; ch={}; ao=np.ones(len(X))
    for i in range(len(X)):
        k=tuple(np.round(X[i],3)); a=ch.get(k)
        if a is None:
            d=rd+N[i]*1.05; d/=np.linalg.norm(d,axis=1)[:,None]; o=Vector(X[i]+N[i]*.003); h=0
            for r in d: 
                z=bt.ray_cast(o,Vector(r),.22)[3]
                if z is not None: h+=1-(z/.22)**.6
            a=ch[k]=1-h/20
        ao[i]=a
    F_=FIOS; rgk=np.random.default_rng(4); ordem=rgk.permutation(len(F_.lote)); nt=len(tri)
    if F_.k:
        fv=np.array(F_.v);fn=np.array(F_.n);fn/=np.linalg.norm(fn,axis=1)[:,None]+1e-9; fw=np.zeros((F_.k,len(NOMES))); ks=np.array([id(p) for p in F_.w]); vis={id(p):p for p in F_.w}
        for k,p in vis.items(): m=ks==k; fw[m]=pe(p,fv[m],fn[m])
        ft=np.concatenate([np.array(F_.lote[i]) for i in ordem])+len(X); ft=np.r_[fixo,ft]; lens=len(fixo)+np.cumsum([len(F_.lote[i]) for i in ordem]); X=np.r_[X,fv];N=np.r_[N,fn];U=np.r_[U,np.array(F_.u)];Dt=np.r_[Dt,np.array(F_.d)];Id=np.r_[Id,np.array(F_.id)];W=np.r_[W,fw];ao=np.r_[ao,np.array(F_.ao)]
        meio=int(lens[int(len(lens)*.5)]); pouco=int(lens[int(len(lens)*.22)]) if len(lens)>4 else meio
    else: ft=fixo; meio=pouco=len(fixo)
    # vértices repetidos por material de lado: índice de 32 bits só se precisar
    Y=np.c_[X[:,0],X[:,2],-X[:,1]]; M=np.c_[N[:,0],N[:,2],-N[:,1]]; lo,hi=Y.min(0),Y.max(0); dl,dh=Dt.min(0),Dt.max(0)+1e-6; od=np.argsort(-W,1)[:,:4]; w4=np.take_along_axis(W,od,1); w4/=w4.sum(1)[:,None]; q=np.round(w4*255).astype(int); q[:,0]+=255-q.sum(1); nv=len(Y); uv=np.array(U); uv[:,1]=1-uv[:,1]
    J=lambda b,k='h':(lambda w:[w[0],w[2],-w[1]])(c.J(b,k)) if hasattr(c,'J') else [0,0,0]; e=c.e; B_={'root':[0,0,0],'hips':[0,.95*e,0],'chest':[0,1.15*e,0],'head':J('neck02')}
    for s in 'RL': B_['ua'+s]=J('upperarm01.'+s);B_['fa'+s]=J('lowerarm01.'+s);B_['ha'+s]=J('wrist.'+s);B_['ul'+s]=J('upperleg01.'+s);B_['ll'+s]=J('lowerleg01.'+s)
    for n,v in dict(cA=[0,1.40,-.14],cB=[0,.98,-.24],cC=[0,.56,-.30],xA=[0,.95,-.12],xB=[0,.8,-.4],xC=[0,.7,-.7]).items(): B_[n]=[a*e for a in v]
    if hasattr(c,'ossos'): B_=c.ossos
    z=lambda p:[round(float(p[0]),4),round(float(p[2]),4),round(float(-p[1]),4)]; D=SAIDA; os.makedirs(D,exist_ok=True)
    np.savez(D+c.nome+'.npz',p=Y,n=M,ao=np.clip(ao,0,1),id=Id,uv=uv,det=Dt,tri=tri,fio=ft,si=od,sw=q); json.dump(dict(ossos=[[n,*[round(float(a),4) for a in B_[n]]] for n in NOMES],cabo=z(c.cabo),eixo=z(c.eixo),alt=round(float(c.alt),3),meio=meio*3,pouco=pouco*3,guarda=gu,**getattr(c,'extra',{})),open(D+c.nome+'.json','w')); diz('malha',nv,'v',len(tri),'+',len(ft),'tri')
    raw=open(D+c.nome+'.raw','wb'); [raw.write(a) for a in (np.array([nv,len(tri)*3,len(ft)*3],'<u4').tobytes(),Y.astype('<f4').tobytes(),M.astype('<f4').tobytes(),np.clip(ao,0,1).astype('<f4').tobytes(),Id.astype('<f4').tobytes(),uv.astype('<f4').tobytes(),Dt.astype('<f4').tobytes(),tri.astype('<u4').tobytes(),ft.astype('<u4').tobytes(),od.astype('u1').tobytes(),q.astype('u1').tobytes())]; raw.close(); os.system(f'SAIDA={SAIDA} node {os.path.dirname(os.path.abspath(__file__))}/compacta.mjs {c.nome}')

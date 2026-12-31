"""Fantasma refinado -> jogo: malha leve, cor e relevo gravados em textura, ossos religados."""
import bpy,sys,numpy as np,math,json,struct,time
sys.path.insert(0,'/home/claude/ultima-chamada/3d/fontes3d/bonecos')
import oficina as O; from scipy.spatial import cKDTree; from PIL import Image
LADO=int(sys.argv[1]) if len(sys.argv)>1 else 2048
bpy.ops.wm.read_factory_settings(use_empty=True)
g={'__name__':'x','ARQUIVO':'/home/claude/blend/fantasma_jogo.glb','ETAPAS':(1,2,3),'RENDER':(),'QUADROS':60}; exec(open('/home/claude/blend/refino_personagem.py').read(),g)
sc=bpy.context.scene; d=np.array(sc['deslocamento']); Z=np.load('/home/claude/blend/pesos.npz')
ALVO={'roupa_seda_tr_74222f':1300,'roupa_seda_tr_d8d6d4':900,'roupa_seda_tr_3a3648':900,'acessorio_porcelana':3600,'cabelo':3400,'corpo_casaco':3400,'corpo_luvaR':1500,'corpo_luvaL':1500,'corpo_botaR':950,'corpo_botaL':950,'corpo_calca':1300,'solta_capa':2900,'solta_casaca':1900,'roupa_gola':900,'roupa_seda_ch_d8d6d4':3600,'acessorio_metal':2200,'acessorio_metal_mascara':800,'corpo_pele':600,'corpo_sombra':150,'acessorio_gema':240,'acessorio_brasa':160,'roupa_seda_ch_a01d30':500}
ESC={'acessorio_porcelana':1.9,'corpo_luvaR':1.35,'corpo_luvaL':1.35,'cabelo':1.15,'acessorio_metal':1.2,'acessorio_metal_mascara':1.3,'solta_capa':.72,'solta_casaca':.8,'corpo_pele':.5,'corpo_sombra':.2,'corpo_calca':.7,'roupa_seda_ch_d8d6d4':1.2}
dg=bpy.context.evaluated_depsgraph_get(); pares=[]
for o in g['malhas']():
    alto=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); alto.name='alto_'+o.name; A=bpy.data.objects.new('alto_'+o.name,alto); sc.collection.objects.link(A)
    baixo=alto.copy(); B=bpy.data.objects.new('baixo_'+o.name,baixo); sc.collection.objects.link(B); g['limpa'](B); n=sum(len(p.vertices)-2 for p in baixo.polygons); q=ALVO.get(o.name,300)*(1 if 'porcelana' in o.name else .74); m=B.modifiers.new('d','DECIMATE'); m.ratio=min(1,q/n); m.use_collapse_triangulate=True; g['aplica'](B,m)
    baixo=B.data
    for p in baixo.polygons: p.use_smooth=True
    for a in [x for x in baixo.attributes if x.name=='sharp_edge' or x.name=='sharp_face']: baixo.attributes.remove(a)
    if baixo.has_custom_normals: g['ativa'](B); bpy.ops.mesh.customdata_custom_splitnormals_clear()
    pares.append((o.name,A,B)); o.hide_render=True
print('leve',sum(len(B.data.polygons) for _,_,B in pares),flush=True)
# UV: todas as pecas num atlas so, com mais espaco para mascara e maos
def sel(L): 
    bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in L]; bpy.context.view_layer.objects.active=L[0]
L=[B for _,_,B in pares]
for B in L:
    while B.data.uv_layers: B.data.uv_layers.remove(B.data.uv_layers[0])
    B.data.uv_layers.new(name='U')
sel(L); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(62),island_margin=0.0,scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
for n,_,B in pares: u=np.zeros(len(B.data.loops)*2); B.data.uv_layers[0].data.foreach_get('uv',u); B.data.uv_layers[0].data.foreach_set('uv',u*ESC.get(n,1.))
sel(L); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin=.0022,rotate=True); bpy.ops.object.mode_set(mode='OBJECT')
# assar peca por peca, para uma camada de roupa nao marcar a outra
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.use_denoising=False; b=sc.render.bake; b.use_selected_to_active=True; b.cage_extrusion=.006; b.max_ray_distance=.014; b.margin=6; b.use_clear=False
I={k:bpy.data.images.new(k,LADO,LADO,alpha=False,float_buffer=False) for k in 'cn'}; I['n'].colorspace_settings.name='Non-Color'; I['n'].generated_color=(.5,.5,1,1)
mt=bpy.data.materials.new('assa'); mt.use_nodes=True; no=mt.node_tree.nodes.new('ShaderNodeTexImage')
for B in L: B.data.materials.clear(); B.data.materials.append(mt)
for x in sc.objects: x.hide_render=True
def emite(on):
    for m in bpy.data.materials:
        if m is mt or not m.node_tree or 'Principled BSDF' not in m.node_tree.nodes and not any(n.type=='BSDF_PRINCIPLED' for n in m.node_tree.nodes): continue
        t=m.node_tree; p=[n for n in t.nodes if n.type=='BSDF_PRINCIPLED'][0]; s=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0]; c=p.inputs['Base Color']; e=t.nodes.new('ShaderNodeEmission')
        if c.links: t.links.new(c.links[0].from_socket,e.inputs[0])
        t.links.new(e.outputs[0],s.inputs[0])
for k,tp,am in (('n','NORMAL',4),('c','EMIT',12)):
    if k=='c': emite(1)
    no.image=I[k]; mt.node_tree.nodes.active=no; sc.cycles.samples=am; t0=time.time()
    for n,A,B in pares:
        A.hide_render=B.hide_render=False; bpy.ops.object.select_all(action='DESELECT'); A.select_set(True); B.select_set(True); bpy.context.view_layer.objects.active=B
        fino='ch_d8d6d4' in n or 'pescoco' in n; b.cage_extrusion=.0012 if fino else .006; b.max_ray_distance=.0035 if fino else .014
        try: bpy.ops.object.bake(type=tp)
        except Exception as e: print('bake',n,e)
        A.hide_render=B.hide_render=True
    print(k,round(time.time()-t0),'s',flush=True); I[k].filepath_raw='/home/claude/blend/j_%s.png'%k; I[k].file_format='PNG'; I[k].save()
# malha para o formato do jogo
V,F,N,U,W,M=[],[],[],[],[],[]; k0=0; b_=O.Boneco('fantasma',.47); nm=[str(x) for x in Z['nomes']]; assert nm==b_.nomes
for n,_,B in pares:
    me=B.data; nv=len(me.vertices); co=np.zeros(nv*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)-d; vn=np.zeros(nv*3); me.vertices.foreach_get('normal',vn); vn=vn.reshape(-1,3); li=np.zeros(len(me.loops),int); me.loops.foreach_get('vertex_index',li); uv=np.zeros(len(me.loops)*2); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2)
    P=np.c_[co[:,0],co[:,2],-co[:,1]]; Q=np.c_[vn[:,0],vn[:,2],-vn[:,1]]; t,inv=np.unique(np.c_[li,np.round(uv*32768).astype(int)],axis=0,return_inverse=True); i=t[:,0]; me.calc_loop_triangles(); tr=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('loops',tr)
    if n.startswith('solta'): w=b_.peso('capa' if 'capa' in n else 'saia',P); m=np.full(nv,O.FEL)
    else: _,j=cKDTree(Z[n+'|V']).query(P,k=4); w=Z[n+'|W'][j].mean(1); m=Z[n+'|M'][j[:,0]]
    if n=='solta_capa':   # avesso de seda: normal voltada para o corpo
        c=np.c_[P[:,0],P[:,2]-.02]; m=np.where((Q[:,[0,2]]*c).sum(1)<0,O.SED,m)
    V.append(P[i]);N.append(Q[i]);U.append(np.c_[t[:,1]/32768,1-t[:,2]/32768]);W.append(w[i]);M.append(m[i]);F.append(inv.ravel()[tr].reshape(-1,3)+k0); k0+=len(i)
V,N,U,W,M,F=[np.concatenate(x) for x in (V,N,U,W,M,F)]
from trimesh.ray.ray_pyembree import RayMeshIntersector as R; import trimesh; r=R(trimesh.Trimesh(V,F,process=False)); rg=np.random.default_rng(1); ac=np.zeros(len(V))
for _ in range(48): x=rg.normal(size=V.shape); x/=np.linalg.norm(x,axis=1)[:,None]; x+=N; x/=np.linalg.norm(x,axis=1)[:,None]+1e-9; ac+=r.intersects_any(V+N*.004,x)
corpo=dict(V=V,F=F,N=N,K=np.ones((len(V),3)),UV=U,M=M,W=W,AO=1-ac/48)
import fast_simplification as fs
_,ia,iv=np.unique(np.round(V/2e-5).astype(int),axis=0,return_index=True,return_inverse=True); v2,f2=fs.simplify(V[ia].astype('f4'),iv.ravel()[F].astype('i4'),target_count=5000); j=cKDTree(V).query(v2)[1]; somb=dict(V=v2.astype(float),F=f2.astype(int),N=N[j],K=np.ones((len(j),3)),UV=U[j],M=M[j],W=W[j],AO=np.ones(len(j)))
import os
for sub,l in (('b',2048),('m/b',1024)):
    p=os.path.join(O.R3,sub,'fantasma.bin'); a=open(p,'rb').read(); n=struct.unpack('<I',a[:4])[0]; J=json.loads(a[4:4+n]); z=4+n; dados=b''; H={}
    for q in ('corpo','somb'): i,x=O.empacota(corpo if q=='corpo' else somb); i['o']=len(dados); H[q]=i; dados+=x
    ordem=sorted(J['malhas'],key=lambda q:J['malhas'][q]['o'])
    for q in ('maoR','maoL'): e=ordem.index(q); fim=J['malhas'][ordem[e+1]]['o'] if e+1<len(ordem) else len(a)-z; x=a[z+J['malhas'][q]['o']:z+fim]; i=dict(J['malhas'][q]); i['o']=len(dados); H[q]=i; dados+=x
    J['malhas']=H; J['tex']=1; J['cabo']=Z['cabo'].tolist(); J['eixo']=Z['eixo'].tolist(); t=json.dumps(J,separators=(',',':')).encode(); t+=b' '*(-len(t)%4); open(os.path.join(O.R3,sub,'fantasma_r.bin'),'wb').write(struct.pack('<I',len(t))+t+dados)
    for k,q in (('c',84),('n',88)): im=Image.open('/home/claude/blend/j_%s.png'%k).convert('RGB'); im=im.resize((l,l),Image.LANCZOS) if im.width!=l else im; im.save(os.path.join(O.R3,sub,'fantasma_r_%s.webp'%k),quality=q,method=6)
    print(sub,len(F),'tri',{x:os.path.getsize(os.path.join(O.R3,sub,x))//1000 for x in ('fantasma.bin','fantasma_r.bin','fantasma_r_c.webp','fantasma_r_n.webp')})

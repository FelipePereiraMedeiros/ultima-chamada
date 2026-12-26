import bpy, numpy as np, time, sys, math
from mathutils import Vector
t0=time.time(); bpy.ops.wm.open_mainfile(filepath='/tmp/r2.blend'); O=bpy.data.objects; sc=bpy.context.scene; RES=int(sys.argv[1]) if len(sys.argv)>1 else 2048
alvo=dict(calca=3200,colete=1700,casaco=7600,aba=2600,lapela=1500,camisa=4200,ouro=6500,rubi=500,luva=5200,bota=2600,mascara=6500,cabelo=5200,rosa=900,capa=5200,golacapa=1500,pele=5200)
esc=dict(mascara=2.6,cabelo=1.3,capa=.62,calca=.7,aba=.75,casaco=.95,golacapa=1.1,ouro=1.2,camisa=1.3,luva=1.2,bota=.9,lapela=1.1,pele=1.5,rosa=1.5,rubi=1.2,colete=1.0)
ray=dict(capa=(.0011,.0022),golacapa=(.0011,.0022),aba=(.0012,.0024),camisa=(.0012,.003),lapela=(.0015,.003),mascara=(.0012,.0026),rosa=(.0006,.0012))
def sel(L):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active=L[-1]
import bmesh
# a pele some onde a máscara, o cabelo e a gola cobrem
from mathutils.bvhtree import BVHTree
bv=lambda o: BVHTree.FromPolygons([v.co for v in o.data.vertices],[p.vertices for p in o.data.polygons])
cob=[bv(O[n]) for n in ('mascara','cabelo','camisa','casaco')]; pele=O['pele']; bm=bmesh.new(); bm.from_mesh(pele.data); bm.normal_update()
_ol=np.array([v.co for v in O['olhos'].data.vertices]); olh=[Vector(_ol[_ol[:,0]>_ol[:,0].mean()].mean(0)),Vector(_ol[_ol[:,0]<_ol[:,0].mean()].mean(0))]
kill=[f for f in bm.faces if sum(any(t.ray_cast(v.co+v.normal*.0002,v.normal,.03)[0] for t in cob) for v in f.verts)==len(f.verts) and min((f.calc_center_median()-c).length for c in olh)>.024]; bmesh.ops.delete(bm,geom=kill,context='FACES'); bm.to_mesh(pele.data); bm.free()
low=[]
for n,a in alvo.items():
    h=O[n]; l=h.copy(); l.data=h.data.copy(); l.name=n+'_l'; sc.collection.objects.link(l); tri=sum(len(p.vertices)-2 for p in h.data.polygons)
    if tri>a: m=l.modifiers.new('d','DECIMATE'); m.ratio=a/tri; m.use_collapse_triangulate=True; me=bpy.data.meshes.new_from_object(l.evaluated_get(bpy.context.evaluated_depsgraph_get())); l.modifiers.clear(); l.data=me
    me=l.data
    while len(me.uv_layers)>1: me.uv_layers.remove(me.uv_layers[-1])
    if not me.uv_layers: me.uv_layers.new(name='uv')
    d=me.uv_layers[0]; d.name='det'
    if n!='cabelo': # projeção em metros pelo eixo dominante
        for p in me.polygons:
            q=p.normal; k=max(range(3),key=lambda i:abs(q[i]))
            for li in p.loop_indices: c=me.vertices[me.loops[li].vertex_index].co; d.data[li].uv=((c.y,c.z),(c.x,c.z),(c.x,c.y))[k]
    at=me.uv_layers.new(name='atlas'); me.uv_layers.active=at; sel([l]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(62),island_margin=0,scale_to_bounds=False,area_weight=.4); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    at=me.uv_layers['atlas'].data; ar=sum(p.area for p in me.polygons); uvA=0
    for p in me.polygons:
        u=[at[i].uv for i in p.loop_indices]; uvA+=abs(sum(u[i].x*u[(i+1)%len(u)].y-u[(i+1)%len(u)].x*u[i].y for i in range(len(u))))/2
    s=math.sqrt(ar/uvA)*esc[n]*.3
    for x in at: x.uv=x.uv*s
    for p in me.polygons: p.use_smooth=True
    me.uv_layers['atlas'].active_render=True; low.append(l); print(n,tri,'->',len(me.polygons),flush=True)
sel(low); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True,scale=True,margin_method='FRACTION',margin=.0016); bpy.ops.object.mode_set(mode='OBJECT'); print('empacotado',round(time.time()-t0),flush=True)
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.use_denoising=False
def img(n,c): i=bpy.data.images.new(n,RES,RES,alpha=False,float_buffer=False); i.colorspace_settings.name='Non-Color'; i.generated_color=c; return i
inor,iao=img('nor',(.5,.5,1,1)),img('ao',(1,1,1,1)); ms={m for l in low for m in l.data.materials}
nos={}
for m in ms: n=m.node_tree.nodes.new('ShaderNodeTexImage'); nos[m]=n
def alvoimg(i):
    for m,n in nos.items(): n.image=i; m.node_tree.nodes.active=n; n.select=True
alvoimg(inor); sc.cycles.samples=1; b=sc.render.bake; b.use_clear=False; b.margin=6; b.use_selected_to_active=True; b.normal_space='TANGENT'
for l in low:
    n=l.name[:-2]; e,r=ray.get(n,(.004,.009)); b.cage_extrusion=e; b.max_ray_distance=r; sel([O[n],l]); bpy.ops.object.bake(type='NORMAL')
print('normais',round(time.time()-t0),flush=True)
for n in alvo: O[n].hide_render=True
alvoimg(iao); sc.cycles.samples=40; b.use_selected_to_active=False; b.use_clear=False
sc.world=sc.world or bpy.data.worlds.new('w'); sc.world.light_settings.distance=.35
for l in low: sel([l]); bpy.ops.object.bake(type='AO')
print('oclusao',round(time.time()-t0),flush=True)
for i,n in ((inor,'nor'),(iao,'ao')): i.filepath_raw=f'/tmp/f_{n}.png'; i.file_format='PNG'; i.save()
bpy.ops.wm.save_as_mainfile(filepath='/tmp/r3.blend')
# gravação binária própria: um bloco por material
import json
def grava(nome,objs,extra={}):
    P=[];N=[];U=[];D=[];X=[]; grp={}; mp={}; base=0
    for o in objs:
        me=o.data; me.calc_loop_triangles(); ua=me.uv_layers['atlas'].data if 'atlas' in me.uv_layers else None; ud=me.uv_layers['det'].data if 'det' in me.uv_layers else me.uv_layers[0].data; ln=me.corner_normals
        for t in me.loop_triangles:
            mn=me.materials[t.material_index].name if me.materials else 'x'; g=grp.setdefault('ouromasc' if mn=='ouro' and o.name.startswith('mascara') else mn,[])
            for li in t.loops:
                v=me.loops[li].vertex_index; n=ln[li].vector; a=ua[li].uv if ua else (0,0); d=ud[li].uv; k=(o.name,v,round(n.x,2),round(n.y,2),round(n.z,2),round(a[0],5),round(a[1],5),round(d[0],4),round(d[1],4)); i=mp.get(k)
                if i is None: i=mp[k]=len(P); c=me.vertices[v].co; P.append((c.x,c.z,-c.y)); N.append((n.x,n.z,-n.y)); U.append(tuple(a)); D.append(tuple(d))
                g.append(i)
    arr=[np.array(P,np.float32),np.array(N,np.float32),np.array(U,np.float32),np.array(D,np.float32)]; idx=np.concatenate([np.array(g,np.uint32) for g in grp.values()]); s=0; gs=[]
    for m,g in grp.items(): gs.append([m,s,len(g)]); s+=len(g)
    # posição em 16 bits, normal em 8, uv em 16
    lo,hi=arr[0].min(0),arr[0].max(0); p=np.round((arr[0]-lo)/(hi-lo)*65535).astype('<u2'); n=np.round(arr[1]*127).astype('i1'); u=np.round(np.clip(arr[2],0,1)*65535).astype('<u2'); d=arr[3].astype('<f4'); nv=len(p); bi=[np.c_[p,np.zeros(nv,'<u2')].tobytes(),np.c_[n,np.zeros(nv,'i1')].tobytes(),u.tobytes(),d.tobytes(),idx.astype('<u4').tobytes()]
    open(f'/home/claude/realista/jogo/{nome}.bin','wb').write(b''.join(bi)); json.dump(dict(nv=nv,ni=len(idx),lo=lo.tolist(),hi=hi.tolist(),grupos=gs,**extra),open(f'/home/claude/realista/jogo/{nome}.json','w')); print(nome,'vertices',nv,'triangulos',len(idx)//3,'KB',sum(map(len,bi))//1024)
import os; os.makedirs('/home/claude/realista/jogo',exist_ok=True)
if __name__=='__main__': grava('fantasma',low+[O['olhos']])

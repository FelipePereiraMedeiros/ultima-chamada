import bpy, math
from mathutils import Vector
def cena(res=(620,900),amostras=24,alvo=(0,0,1.0),dist=3.4,ang=0.35,alt=1.35,lente=60):
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=amostras; s.cycles.use_denoising=True; s.cycles.device='CPU'; s.cycles.max_bounces=4; s.render.resolution_x,s.render.resolution_y=res; s.view_settings.view_transform='AgX'
    for o in list(bpy.data.objects):
        if o.name.startswith('_'): bpy.data.objects.remove(o)
    c=bpy.data.cameras.new('_c'); c.lens=lente; o=bpy.data.objects.new('_c',c); s.collection.objects.link(o); o.location=(alvo[0]+math.sin(ang)*dist,alvo[1]-math.cos(ang)*dist,alt); o.rotation_euler=(Vector(alvo)-o.location).to_track_quat('-Z','Y').to_euler(); s.camera=o
    for i,(p,e,t,cor) in enumerate([((-1.8,-2.2,2.6),120,1.0,(1,.86,.7)),((2.2,1.4,2.4),110,.8,(.6,.75,1)),((1.8,-2.4,1.0),30,1.5,(1,.9,.85))]):
        l=bpy.data.lights.new('_l','AREA'); l.energy=e; l.size=t; l.color=cor; a=bpy.data.objects.new('_l%d'%i,l); s.collection.objects.link(a); a.location=p; a.rotation_euler=(Vector((0,0,1.1))-a.location).to_track_quat('-Z','Y').to_euler()
    if not s.world: s.world=bpy.data.worlds.new('w')
    s.world.use_nodes=True; s.world.node_tree.nodes['Background'].inputs[0].default_value=(.05,.05,.06,1)
def foto(p,**k): cena(**k); bpy.context.scene.render.filepath=p; bpy.ops.render.render(write_still=True)
def mat(nome,cor,rug=.6,met=0,**k):
    m=bpy.data.materials.new(nome); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*cor,1); b.inputs['Roughness'].default_value=rug; b.inputs['Metallic'].default_value=met
    for n,v in k.items(): b.inputs[n].default_value=v
    return m

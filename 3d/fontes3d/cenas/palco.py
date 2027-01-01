"""Estudio das cenas finais, para o Blender 5: bonecos de elenco.py, materiais de maquete, esqueleto, pose por alvo, luz e camera.
Coordenadas dos atores como no jogo (x direita de quem olha, y altura, z frente); J(x,y,z) passa para o Blender."""
import bpy, math, os, random, numpy as np
from mathutils import Vector as V, Matrix as M, Quaternion as Q, Euler
AQUI=os.path.dirname(os.path.abspath(__file__)); FPS=24
J=lambda x,y=None,z=None: V((x[0],-x[2],x[1])) if y is None else V((x,-z,y))
def limpa():
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.fps=FPS; return s
# ---------------------------------------------------------------- materiais
class No:
    """escreve arvore de nos em linha: n('ShaderNodeX', entrada=valor ou soquete)"""
    def __init__(s,nt): s.t=nt; s.n=nt.nodes; s.l=nt.links; s.x=0
    def __call__(s,tipo,saida=0,_p={},**q):
        o=s.n.new(tipo); s.x+=1; o.location=(s.x*40,-(s.x%7)*120)
        for k,v in _p.items(): setattr(o,k,v)
        for k,v in q.items():
            e=o.inputs[int(k[1:])] if k[0]=='i' and k[1:].isdigit() else o.inputs[k.replace('_',' ')]
            s.liga(v,e)
        return o.outputs[saida] if saida is not None else o
    def liga(s,v,e):
        if isinstance(v,bpy.types.NodeSocket): s.l.new(v,e)
        else: e.default_value=v
    def conta(s,op,a,b=0.,c=0.,clamp=False): return s('ShaderNodeMath',_p=dict(operation=op,use_clamp=clamp),i0=a,i1=b,i2=c)
    def ruido(s,v,esc,det=2.,asp=.5,st=(1,1,1)):
        if st!=(1,1,1): v=s('ShaderNodeVectorMath',_p=dict(operation='MULTIPLY'),i0=v,i1=st)
        return s('ShaderNodeTexNoise',Vector=v,Scale=esc,Detail=det,Roughness=asp)
    def faixa(s,x,a,b,c=0.,d=1.): return s('ShaderNodeMapRange',_p=dict(interpolation_type='SMOOTHSTEP'),i0=x,i1=a,i2=b,i3=c,i4=d)
    def mist(s,f,a,b,modo='MIX'):
        o=s.n.new('ShaderNodeMix'); o.data_type='RGBA'; o.blend_type=modo; o.location=(s.x*40,200); s.x+=1; s.liga(f,o.inputs[0]); s.liga(a,o.inputs[6]); s.liga(b,o.inputs[7]); return o.outputs[2]
    def vezes(s,k,f):
        r=s('ShaderNodeVectorMath',_p=dict(operation='SCALE'),i0=k); s.liga(f,r.node.inputs['Scale']); return r
def material(nome):
    m=bpy.data.materials.new(nome); m.use_nodes=True; m.node_tree.nodes.clear(); return m,No(m.node_tree)
def fecha(n,bsdf,desl=None): o=n.n.new('ShaderNodeOutputMaterial'); n.l.new(bsdf,o.inputs[0]); desl and n.l.new(desl,o.inputs[2])
NOMES='massa feltro gaze couro madeira metal cabelo gema conta pelo porcelana escama seda brasa pena listra'.split()
def boneco_mat(ator,i):
    """cor pintada no vertice + grao de maquete. 'vida' 0..1: cinza de morta ate a cor inteira; 'calor': luz por dentro"""
    m,n=material(f'{ator}_{NOMES[i]}'); at=lambda a:n('ShaderNodeAttribute',_p=dict(attribute_name=a),saida=None)
    K=at('K').outputs['Color']; P=at('rep').outputs['Vector']; ob=n('ShaderNodeAttribute',_p=dict(attribute_name='vida',attribute_type='OBJECT'),saida=None).outputs['Fac']; ca=n('ShaderNodeAttribute',_p=dict(attribute_name='calor',attribute_type='OBJECT'),saida=None).outputs['Fac']
    vy=n('ShaderNodeAttribute',_p=dict(attribute_name='peito',attribute_type='OBJECT'),saida=None).outputs['Fac']; dist=n('ShaderNodeVectorMath',_p=dict(operation='LENGTH'),saida='Value',i0=n('ShaderNodeVectorMath',_p=dict(operation='SUBTRACT'),i0=P,i1=n('ShaderNodeCombineXYZ',X=0.,Y=vy,Z=.05))); frente=n.conta('SUBTRACT',n.conta('MULTIPLY_ADD',n.ruido(P,9.),.22,n.conta('MULTIPLY',ob,2.1)),dist); ob=n.conta('MULTIPLY',n.faixa(frente,.10,.24),n.conta('GREATER_THAN',ob,.001)); onda=n.conta('MULTIPLY',n.faixa(frente,-.02,.10),n.faixa(frente,.34,.12))
    g=n.ruido(P,38.); f=n.ruido(P,170.); mm=n.ruido(P,11.); K=n.vezes(K,n.conta('MULTIPLY_ADD',mm,.5,.78)); ru=.8; met=0.; sss=0.; she=0.; cob=0.; alt=None; kf=lambda e,o:n.conta('MULTIPLY_ADD',e,o[0],o[1])
    fina=n.ruido(P,900.,3.,.7)
    if i==0: dig=n('ShaderNodeTexWave',_p=dict(wave_type='RINGS'),Vector=P,Scale=210.,Distortion=9.,Detail=1.,Detail_Scale=.18); onde=n.faixa(n.ruido(P,17.),.50,.68); K=n.vezes(K,kf(f,(.16,.92))); alt=n.conta('ADD',n.conta('MULTIPLY',g,.0022),n.conta('ADD',n.conta('MULTIPLY',f,.0005),n.conta('MULTIPLY',n.conta('MULTIPLY',dig,onde),.00016))); ru=.62; sss=.22; cob=.06
    elif i in (1,9,15): h=n.ruido(P,430.,3.,.8); q=n.ruido(P,230.,2.,.6,(1,.3,1)); alt=n.conta('ADD',n.conta('MULTIPLY',h,.0011),n.conta('MULTIPLY',q if i==9 else f,.0018 if i==9 else .0010)); K=n.vezes(K,n.conta('MULTIPLY_ADD',h,.9,.55)); ru=.98; she=.55
    elif i==2: 
        u=n('ShaderNodeTexWave',_p=dict(bands_direction='Y',wave_profile='SIN'),Vector=P,Scale=75.,Distortion=.8); w=n('ShaderNodeTexWave',_p=dict(bands_direction='X',wave_profile='SIN'),Vector=P,Scale=75.,Distortion=.8); t=n.conta('MULTIPLY',u,w); alt=n.conta('ADD',n.conta('MULTIPLY',t,.0007),n.conta('MULTIPLY',g,.0014)); K=n.vezes(K,kf(t,(.25,.85))); ru=.95; she=.25; sss=.06
    elif i==3: a=n('ShaderNodeTexVoronoi',_p=dict(feature='DISTANCE_TO_EDGE'),Vector=P,Scale=120.); alt=n.conta('ADD',n.conta('MULTIPLY',n.faixa(a,0.,.12),.0007),n.conta('MULTIPLY',g,.0016)); K=n.vezes(K,kf(g,(.7,.65))); ru=.52
    elif i==4: v=n.ruido(P,60.,4.,.6,(3,.25,3)); alt=n.conta('MULTIPLY',v,.0016); K=n.vezes(K,kf(v,(.9,.5))); ru=.66
    elif i==5: o=n.faixa(n.conta('MULTIPLY_ADD',mm,.45,n.conta('MULTIPLY',g,.55)),.44,.66); met=n.conta('MULTIPLY_ADD',o,-.5,1.); alt=n.conta('ADD',n.conta('MULTIPLY',g,.0012),n.conta('MULTIPLY',f,.0003)); K=n.mist(o,n.vezes(K,1.25),n.mist(.8,K,(.06,.045,.03,1))); ru=n.conta('MULTIPLY_ADD',o,.35,.30)
    elif i==6: v=n.ruido(P,330.,2.,.6,(1,.10,1)); w=n.ruido(P,120.,2.,.6,(1,.12,1)); alt=n.conta('ADD',n.conta('MULTIPLY',v,.0016),n.conta('MULTIPLY',w,.0016)); K=n.vezes(K,n.conta('ADD',n.conta('MULTIPLY',v,.8),n.conta('MULTIPLY_ADD',w,.7,.30))); ru=.55; she=.25
    elif i==7: ru=.06; cob=1.; sss=.5
    elif i==8: ru=.10; cob=1.; sss=.10
    elif i==10: cr=n('ShaderNodeTexVoronoi',_p=dict(feature='DISTANCE_TO_EDGE'),Vector=P,Scale=26.); t=n.conta('MULTIPLY',n.faixa(cr,.018,.0),n.faixa(mm,.50,.62)); K=n.mist(n.conta('MULTIPLY',t,.7),K,(.10,.07,.05,1)); alt=n.conta('ADD',n.conta('MULTIPLY',t,-.0006),n.conta('MULTIPLY',g,.0006)); ru=.34; cob=.5; sss=.12
    elif i==11: ru=.45; alt=n.conta('MULTIPLY',g,.0010); cob=.3
    elif i==12: v=n.ruido(P,420.,2.,.5,(1,.06,1)); alt=n.conta('ADD',n.conta('MULTIPLY',v,.0005),n.conta('MULTIPLY',g,.0010)); ru=.42; she=.35
    elif i==14: v=n.ruido(P,200.,2.,.5,(1,.3,1)); alt=n.conta('MULTIPLY',v,.0008); ru=.6; she=.2
    cinza=n('ShaderNodeHueSaturation',Saturation=.10,Value=.62,Color=K); cinza=n.mist(.45,cinza,(.22,.30,.40,1)); K=n.mist(n.conta('SUBTRACT',1.,ob,clamp=True),K,cinza)
    b=n('ShaderNodeBsdfPrincipled',saida=None); E=b.inputs; n.liga(K,E['Base Color']); n.liga(ru,E['Roughness']); n.liga(met,E['Metallic']); E['Specular IOR Level'].default_value=.35 if i not in (7,8,10) else .5
    if sss: E['Subsurface Weight'].default_value=sss; E['Subsurface Radius'].default_value=(1.,.42,.25); E['Subsurface Scale'].default_value=.018
    if she: E['Sheen Weight'].default_value=she; E['Sheen Roughness'].default_value=.45; n.liga(n.mist(.5,K,(1,1,1,1)),E['Sheen Tint'])
    if cob: E['Coat Weight'].default_value=cob; E['Coat Roughness'].default_value=.08 if i!=0 else .45
    if alt: n.liga(n('ShaderNodeBump',Strength=.9,Distance=1.,Height=alt),E['Normal'])
    if i==13: n.liga(K,E['Emission Color']); E['Emission Strength'].default_value=6.
    else: n.liga(n.mist(.5,K,(1.,.30,.04,1)),E['Emission Color']); n.liga(n.conta('ADD',n.conta('MULTIPLY',ca,.06),n.conta('MULTIPLY',n.conta('MULTIPLY',onda,ca),.75)),E['Emission Strength'])
    fecha(n,b.outputs[0]); return m
# ---------------------------------------------------------------- atores
class Ator:
    def __init__(s,quem,nome=None,pasta=None,so=None):
        D=np.load(os.path.join(pasta or AQUI,'elenco',quem+'.npz')); s.nome=nome or quem; s.nomes=[str(x) for x in D['nomes']]; s.pai=dict(zip(s.nomes,map(str,D['pais']))); s.J0={n:J(p) for n,p in zip(s.nomes,D['juntas'])}; s.cab=D['cabeca']; s.part={}; col=bpy.context.scene.collection
        ad=bpy.data.armatures.new(s.nome); s.arm=bpy.data.objects.new(s.nome,ad); col.objects.link(s.arm); bpy.context.view_layer.objects.active=s.arm; bpy.ops.object.mode_set(mode='EDIT')
        for n in s.nomes: e=ad.edit_bones.new(n); e.head=s.J0[n]; e.tail=s.J0[n]+V((0,0,.05)); e.roll=0
        for n in s.nomes:
            if s.pai[n]: ad.edit_bones[n].parent=ad.edit_bones[s.pai[n]]
        bpy.ops.object.mode_set(mode='OBJECT'); s.arm.hide_render=True; s.R0={n:ad.bones[n].matrix_local.to_3x3() for n in s.nomes}; mats={}
        for t in [t for t in map(str,D['tags']) if so is None or t in so]:
            X,F,K,I,W,Mi=(D[t+'|'+k] for k in 'VFKIWM'); me=bpy.data.meshes.new(f'{s.nome}|{t}'); me.from_pydata(np.stack([X[:,0],-X[:,2],X[:,1]],1).tolist(),[],F.tolist()); me.shade_smooth(); o=bpy.data.objects.new(me.name,me); col.objects.link(o)
            a=me.color_attributes.new('K','FLOAT_COLOR','POINT'); k=np.clip(K,0,1); k=np.where(k<=.04045,k/12.92,((k+.055)/1.055)**2.4); a.data.foreach_set('color',np.c_[k,np.ones(len(k))].astype(np.float32).ravel()); r=me.attributes.new('rep','FLOAT_VECTOR','POINT'); r.data.foreach_set('vector',X.ravel())
            fm=Mi[F[:,0]]; us=np.unique(fm); [mats.setdefault(int(i),None) or mats.__setitem__(int(i),boneco_mat(s.nome,int(i))) for i in us if mats.get(int(i)) is None]; [me.materials.append(mats[int(i)]) for i in us]; me.polygons.foreach_set('material_index',np.searchsorted(us,fm).astype(np.int32))
            for j,n in enumerate(s.nomes):
                vg=None
                for c in range(4):
                    q=np.where((I[:,c]==j)&(W[:,c]>.004))[0]
                    if len(q):
                        vg=vg or o.vertex_groups.new(name=n); ws=np.round(W[q,c],2)
                        for w in np.unique(ws): w>0 and vg.add(q[ws==w].tolist(),float(w),'REPLACE')
            md=o.modifiers.new('esq','ARMATURE'); md.object=s.arm; md.use_deform_preserve_volume=True; o.parent=s.arm; o['vida']=1.; o['calor']=0.; o['peito']=float(D['juntas'][s.nomes.index('chest')][1]); s.part[t]=o
        s.mats=mats; s.estado={}
        for b in s.arm.pose.bones: b.rotation_mode='QUATERNION'
        s.arm.rotation_mode='XYZ'; s.rosto('neutra',None); s.palp('aberta',None); [s.mao(l,'solta',None) for l in 'RL']
    # troca de peca
    def troca(s,pre,q,f):
        for t,o in s.part.items():
            if t.startswith(pre):
                h=t!=pre+q; o.hide_render=h; o.hide_viewport=h
                if f is not None: o.keyframe_insert('hide_render',frame=f); [setattr(k,'interpolation','CONSTANT') for c in curvas(o) if 'hide' in c.data_path for k in c.keyframe_points]
    def rosto(s,q,f=1): s.troca('rosto:',q,f)
    def palp(s,q,f=1):
        s.troca('palp:',q,f); a={'aberta':0,'meia':.45,'fechada':.95}.get(q,0)
        for j in (0,1): s.gira(f'cl{j}',(a,0,0),f,const=True)
    def mao(s,l,q,f=1): s.troca(f'mao:{l}:',q,f)
    def pisca(s,f): s.palp('aberta',f-1); s.palp('meia',f); s.palp('fechada',f+2); s.palp('meia',f+5); s.palp('aberta',f+7)
    def valor(s,k,v,f):
        for o in s.part.values(): o[k]=float(v); o.keyframe_insert(f'["{k}"]',frame=f)
    # corpo
    def poe(s,x=0,z=0,giro=0,y=0,f=None,deita=0,lado=0):
        s.arm.location=J(x,y,z); s.arm.rotation_euler=(deita,lado,giro)                 # giro em volta da altura; deita>0 tomba para a frente
        if f is not None: s.arm.keyframe_insert('location',frame=f); s.arm.keyframe_insert('rotation_euler',frame=f)
    def deitada(s,pes,y,z=0):
        """de costas: pes no ponto x, cabeca para -x, rosto para cima"""
        s.arm.rotation_mode='QUATERNION'; G=M((J(0,0,-1),J(-1,0,0),J(0,1,0))).transposed(); B=M((J(1,0,0),J(0,1,0),J(0,0,1))).transposed(); s.arm.rotation_quaternion=(G@B.transposed()).to_quaternion(); s.arm.location=J(pes,y,z)
    def achata(s,k=.38,tras=-.05):
        """saia e capa de quem esta deitada: o pano assenta"""
        for t,o in s.part.items():
            if t!='corpo': continue
            c=s.J0['hips'].z+.04; X=np.zeros(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',X); X=X.reshape(-1,3); q=np.clip((c-X[:,2])/.25,0,1); q=q*q*(3-2*q); z=-X[:,1]; z2=z*(1-q*(1-k)); z2=np.where(z2<tras,tras+(z2-tras)*(1-.85*q),z2); X[:,1]=-z2; X[:,0]*=1+.18*q; o.data.vertices.foreach_set('co',X.ravel()); o.data.update()
    def gira(s,o,e,f=None,const=False):
        """angulos no eixo do jogo (x positivo curva para a frente, y vira a esquerda dele, z tomba)"""
        b=s.arm.pose.bones[o]; q=e if isinstance(e,Q) else (Euler((e[0],0,0)).to_quaternion()) if 0 else (Q((1,0,0),e[0])@Q((0,1,0),e[1])@Q((0,0,1),e[2])); b.rotation_quaternion=q.make_compatible(b.rotation_quaternion) or q if 0 else q
        if f is not None: b.keyframe_insert('rotation_quaternion',frame=f)
    def sobe(s,d,f=None):
        b=s.arm.pose.bones['hips']; b.location=V((d[0],d[1],d[2]))
        if f is not None: b.keyframe_insert('location',frame=f)
    def onde(s,o): bpy.context.view_layer.update(); return s.arm.matrix_world@s.arm.pose.bones[o].head
    def alcanca(s,l,alvo,cotovelo=(0,-1,0),palma=None,dedos=None,f=None,coords='mundo',membro='braco'):
        """leva o pulso ao ponto (mundo do Blender). cotovelo: para onde ele aponta; palma e dedos: direcoes no mundo"""
        A_,B_,C_=('ua'+l,'fa'+l,'ha'+l) if membro=='braco' else ('ul'+l,'ll'+l,None); bpy.context.view_layer.update(); mw=s.arm.matrix_world.to_3x3().normalized(); par=s.pai[A_]; Rp=mw@(s.arm.pose.bones[par].matrix.to_3x3()@s.R0[par].inverted()); o=s.onde(A_)
        a,b=s.J0[A_],s.J0[B_]; c=s.J0[C_] if C_ else V((b.x*1.1,b.y*.2,.095*s.J0['head'].z/1.6)); L1,L2=(b-a).length,(c-b).length; d=V(alvo)-o; D=min(d.length,(L1+L2)*.999); D=max(D,abs(L1-L2)*1.02); u=d.normalized(); pl=V(cotovelo); pl=(pl-u*pl.dot(u)).normalized(); ca=(L1*L1+D*D-L2*L2)/(2*L1*D); e=o+u*L1*ca+pl*L1*math.sqrt(max(0,1-ca*ca)); w=o+u*D
        def quadro(d1,n): d1=d1.normalized(); n=(n-d1*n.dot(d1)).normalized(); return M((d1,n,d1.cross(n))).transposed()
        nr=V((0,1,0)) if membro=='braco' else V((0,-1,0))                                    # no repouso o cotovelo aponta para tras, o joelho para a frente
        RA=quadro(e-o,(e-o).normalized()*0+pl)@quadro(b-a,nr).transposed(); RB=quadro(w-e,pl)@quadro(c-b,nr).transposed()
        loc=lambda R,P_,n:s.R0[n].inverted()@(P_.inverted()@R)@s.R0[n]
        s.gira(A_,loc(RA,Rp,A_).to_quaternion(),f); s.gira(B_,loc(RB,RA,B_).to_quaternion(),f)
        if C_ and palma is not None:
            dd=V(dedos) if dedos is not None else (w-e); D0=(c-b); P0=V((1 if l=='R' else -1,0,0)); RC=quadro(dd,V(palma))@quadro(D0,P0).transposed(); s.gira(C_,loc(RC,RB,C_).to_quaternion(),f)
        elif C_: s.gira(C_,(0,0,0),f)
    def cenho(s,a,f=None):
        """sobrancelhas: a>0 amolece (ponta de dentro sobe), a<0 franze"""
        s.gira('sb0',(0,0,-a),f); s.gira('sb1',(0,0,a),f)
    def olha(s,p,f=None,cab=.6,olho=1.,tomba=0.,desvio=None):
        """cabeca e olhos para um ponto do mundo; cab: quanto a cabeca faz do giro"""
        for o,k in (('nk',cab*.4),('head',cab*.6/(1-cab*.4))): s.mira(o,p,k,f,tomba*.5)
        for j in (0,1): s.mira(f'oj{j}',V(p)+(desvio or V((0,0,0))),olho,f,lim=.45)
    def mira(s,o,p,k,f,tomba=0.,lim=1.2):
        bpy.context.view_layer.update(); mw=s.arm.matrix_world.to_3x3().normalized(); par=s.pai[o]; Rp=mw@(s.arm.pose.bones[par].matrix.to_3x3()@s.R0[par].inverted()); c=s.arm.matrix_world@s.arm.pose.bones[o].head if o[:2]=='oj' else s.arm.matrix_world@(s.arm.pose.bones[o].head)+Rp@J(0,s.cab[1]-s.J0[o].z,0); d=(Rp.inverted()@(V(p)-c)).normalized(); y=math.atan2(d.x,-d.y); x=-math.asin(max(-1,min(1,d.z))); y=max(-lim,min(lim,y))*k; x=max(-lim*.7,min(lim*(.7 if lim>1 else .5),x))*k; s.gira(o,Q((0,1,0),y)@Q((1,0,0),x)@Q((0,0,1),tomba),f)
def clona(a,nome):
    """outro ator com a mesma malha e esqueleto proprio"""
    b=Ator.__new__(Ator); b.__dict__.update(a.__dict__); b.nome=nome; b.arm=a.arm.copy(); b.arm.animation_data_clear(); bpy.context.scene.collection.objects.link(b.arm); b.part={}
    for t,o in a.part.items(): q=o.copy(); bpy.context.scene.collection.objects.link(q); q.parent=b.arm; q.modifiers['esq'].object=b.arm; b.part[t]=q
    return b
def peca(quem,mats,pasta=None):
    """peca avulsa de elenco.py (centro na origem)"""
    D=np.load(os.path.join(pasta or AQUI,'elenco',quem+'.npz')); X,F,K,Mi=(D[k] for k in 'VFKM'); me=bpy.data.meshes.new(quem); me.from_pydata(np.stack([X[:,0],-X[:,2],X[:,1]],1).tolist(),[],F.tolist()); me.shade_smooth(); o=bpy.data.objects.new(quem,me); bpy.context.scene.collection.objects.link(o); a=me.color_attributes.new('K','FLOAT_COLOR','POINT'); k=np.clip(K,0,1); k=np.where(k<=.04045,k/12.92,((k+.055)/1.055)**2.4); a.data.foreach_set('color',np.c_[k,np.ones(len(k))].astype(np.float32).ravel()); r=me.attributes.new('rep','FLOAT_VECTOR','POINT'); r.data.foreach_set('vector',(X+D['C']).astype(np.float32).ravel()); fm=Mi[F[:,0]]; us=np.unique(fm); [me.materials.append(mats.get(int(i)) or boneco_mat('peca',int(i))) for i in us]; me.polygons.foreach_set('material_index',np.searchsorted(us,fm).astype(np.int32)); o['vida']=1.; o['calor']=0.; o['peito']=1.; o.rotation_mode='QUATERNION'; return o
def curvas(o):
    ad=o.animation_data
    if not ad or not ad.action: return []
    r=[]
    for la in ad.action.layers:
        for st in la.strips:
            for cb in st.channelbags: r+=list(cb.fcurves)
    return r
def some(obs,de,ate):
    """so aparece entre os quadros de e ate"""
    for o in obs:
        for f,h in ((0,True),(de,False),(ate+1,True)): o.hide_render=h; o.keyframe_insert('hide_render',frame=f)
        [setattr(k,'interpolation','CONSTANT') for c in curvas(o) if 'hide' in c.data_path for k in c.keyframe_points]
def em_dois(*obs,passo=2):
    """movimento de boneco: cada pose vale dois quadros"""
    for o in obs:
        for c in curvas(o):
            m=c.modifiers.new('STEPPED'); m.frame_step=passo; m.frame_offset=1
# ---------------------------------------------------------------- objetos, luz e camera
def obj(nome,vs,fs,mat=None,liso=False,quina=0.):
    me=bpy.data.meshes.new(nome); me.from_pydata([tuple(v) for v in vs],[],fs); me.update(); o=bpy.data.objects.new(nome,me); bpy.context.scene.collection.objects.link(o); mat and me.materials.append(mat); liso and me.shade_smooth()
    if quina: b=o.modifiers.new('q','BEVEL'); b.width=quina; b.segments=3; b.limit_method='ANGLE'
    return o
def caixa(nome,c,t,mat=None,quina=.01,giro=0.,ama=0.,sub=0):
    """bloco com c centro e t tamanho (jogo); ama amassa as quinas como peca aparada a mao"""
    r=random.Random(hash((nome,round(c[0],3),round(c[1],3),round(c[2],3)))&0xffff) if 0 else random.Random(int(abs(c[0]*977+c[1]*3571+c[2]*7919)*100)); vs=[]
    for x in (-1,1):
        for y in (-1,1):
            for z in (-1,1): vs.append(J(x*t[0]/2+r.uniform(-ama,ama),y*t[1]/2+r.uniform(-ama,ama),z*t[2]/2+r.uniform(-ama,ama)))
    o=obj(nome,vs,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],mat,quina=quina); o.data.validate(); bm_norm(o); o.location=J(c); o.rotation_euler.z=giro
    for p in o.data.polygons: p.use_smooth=True
    w=o.modifiers.new('n','WEIGHTED_NORMAL'); return o
def bm_norm(o):
    import bmesh; b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(o.data); b.free()
def torno(nome,perfil,mat=None,n=32,c=(0,0,0),liso=True,pot=None):
    """peca torneada: perfil [(raio, altura)]"""
    vs=[];m=len(perfil)
    for i in range(n):
        a=2*math.pi*i/n
        for r,y in perfil: vs.append(J(r*math.sin(a),y,r*math.cos(a)))
    fs=[(i*m+j,((i+1)%n)*m+j,((i+1)%n)*m+j+1,i*m+j+1) for i in range(n) for j in range(m-1)]; o=obj(nome,vs,fs,mat,liso); bm_norm(o); o.location=J(c); return o
def copia(o,c,giro=0.,esc=1.):
    q=o.copy(); bpy.context.scene.collection.objects.link(q); q.location=J(c); q.rotation_euler.z=giro; q.scale=(esc,)*3; return q
def area(nome,de,para,w,cor,tam=1.,tam2=None,angulo=None):
    l=bpy.data.lights.new(nome,'AREA'); l.energy=w; l.color=cor; l.size=tam
    if tam2: l.shape='RECTANGLE'; l.size_y=tam2
    if angulo: l.spread=angulo
    o=bpy.data.objects.new(nome,l); bpy.context.scene.collection.objects.link(o); o.location=J(de); o.rotation_euler=(J(para)-J(de)).to_track_quat('-Z','Y').to_euler(); return o
def foco(nome,de,para,w,cor,ang=.7,raio=.05,mescla=.5):
    l=bpy.data.lights.new(nome,'SPOT'); l.energy=w; l.color=cor; l.spot_size=ang; l.spot_blend=mescla; l.shadow_soft_size=raio; o=bpy.data.objects.new(nome,l); bpy.context.scene.collection.objects.link(o); o.location=J(de); o.rotation_euler=(J(para)-J(de)).to_track_quat('-Z','Y').to_euler(); return o
def ponto(nome,c,w,cor,raio=.04):
    l=bpy.data.lights.new(nome,'POINT'); l.energy=w; l.color=cor; l.shadow_soft_size=raio; o=bpy.data.objects.new(nome,l); bpy.context.scene.collection.objects.link(o); o.location=J(c); o.visible_glossy=False; return o
def tremula(o,de,ate,base,amp=.16,sem=0,passo=2):
    r=random.Random(sem)
    for f in range(de,ate+1,passo): o.data.energy=base*(1+amp*(r.random()*2-1)); o.data.keyframe_insert('energy',frame=f)
    for c in curvas(o.data): [setattr(k,'interpolation','CONSTANT') for k in c.keyframe_points]
class Camera:
    def __init__(s,nome='cam',lente=50,f=2.8):
        c=bpy.data.cameras.new(nome); s.o=bpy.data.objects.new(nome,c); bpy.context.scene.collection.objects.link(s.o); c.lens=lente; c.sensor_width=36; c.dof.use_dof=True; c.dof.aperture_fstop=f; c.clip_start=.02; s.c=c
    def em(s,f,de,para,foca=None,lente=None,tomba=0.,ab=None):
        s.o.location=J(de); q=(J(para)-J(de)).to_track_quat('-Z','Y')@Q((0,0,1),tomba); s.o.rotation_mode='QUATERNION'
        if s.o.rotation_quaternion.dot(q)<0: q=-q
        s.o.rotation_quaternion=q; s.c.dof.focus_distance=(J(foca or para)-J(de)).length; s.o.keyframe_insert('location',frame=f); s.o.keyframe_insert('rotation_quaternion',frame=f); s.c.dof.keyframe_insert('focus_distance',frame=f)
        if lente: s.c.lens=lente; s.c.keyframe_insert('lens',frame=f)
        if ab: s.c.dof.aperture_fstop=ab; s.c.dof.keyframe_insert('aperture_fstop',frame=f)
def corta(lista):
    """lista [(quadro, camera)]: troca de plano por marcador"""
    s=bpy.context.scene
    for f,c in lista: m=s.timeline_markers.new(f'p{f}',frame=f); m.camera=c.o
    s.camera=lista[0][1].o
def rende(saida,quadros,larg=1280,alt=960,am=64,pct=100,gpu=True,expo=0.):
    # sem amostra adaptativa: com muita luz pequena ela deixa pintas escuras
    s=bpy.context.scene; r=s.render; r.engine='CYCLES'; c=s.cycles
    if gpu:
        p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices(); [setattr(d,'use',d.type=='OPTIX') for d in p.devices]; c.device='GPU'
    c.samples=am; c.use_adaptive_sampling=False; c.use_denoising=True; c.denoiser='OPTIX' if gpu else 'OPENIMAGEDENOISE'; c.max_bounces=6; c.diffuse_bounces=3; c.glossy_bounces=3; c.transmission_bounces=4; c.volume_bounces=0; c.caustics_reflective=c.caustics_refractive=False; c.sample_clamp_indirect=4.; c.sample_clamp_direct=0.
    r.resolution_x,r.resolution_y=larg,alt; r.resolution_percentage=pct; r.use_persistent_data=True; r.image_settings.file_format='PNG'; r.use_motion_blur=False; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=expo; os.makedirs(saida,exist_ok=True)
    import time
    for f in quadros:
        n=os.path.join(saida,f'{f:04d}.png')
        if os.path.exists(n): continue
        t=time.time(); s.frame_set(f); r.filepath=n; bpy.ops.render.render(write_still=True); print('quadro',f,round(time.time()-t,1),'s',flush=True)

# ---------------------------------------------------------------- pecas de cenario
def pedra(nome='pedra',cor=(.17,.17,.18),claro=1.5,ru=.85,musgo=0.,esc=1.):
    m,n=material(nome); co=n('ShaderNodeTexCoord',saida=None).outputs['Object']; oi=n('ShaderNodeObjectInfo',saida=None).outputs['Random']; co=n('ShaderNodeVectorMath',_p=dict(operation='ADD'),i0=co,i1=n('ShaderNodeCombineXYZ',X=n.conta('MULTIPLY',oi,37.),Y=n.conta('MULTIPLY',oi,11.),Z=0.)); a=n.ruido(co,3.5*esc,6.,.6); b=n.ruido(co,22.*esc,4.,.65); c=n.ruido(co,140.*esc,2.,.6); v=n('ShaderNodeTexVoronoi',_p=dict(feature='DISTANCE_TO_EDGE'),Vector=n('ShaderNodeVectorMath',_p=dict(operation='ADD'),i0=co,i1=n.vezes(n('ShaderNodeTexNoise',1,Vector=co,Scale=4.*esc),.25)),Scale=2.1*esc)
    k=n.mist(n.faixa(a,.35,.70),(cor[0]*.55,cor[1]*.55,cor[2]*.58,1),(cor[0]*claro,cor[1]*claro,cor[2]*claro*.97,1)); k=n.mist(n.conta('MULTIPLY',n.faixa(b,.5,.75),.45),k,(cor[0]*.35,cor[1]*.33,cor[2]*.32,1)); k=n.vezes(k,n.conta('MULTIPLY_ADD',oi,.45,.78))
    if musgo: k=n.mist(n.conta('MULTIPLY',n.faixa(n.ruido(co,6.,5.,.7),.52,.66),musgo),k,(.05,.075,.03,1))
    tr=n.conta('MULTIPLY',n.faixa(v,.016,.0),n.faixa(a,.45,.55)); k=n.mist(n.conta('MULTIPLY',tr,.8),k,(.015,.014,.014,1)); al=n.conta('ADD',n.conta('ADD',n.conta('MULTIPLY',a,.030),n.conta('MULTIPLY',b,.012)),n.conta('ADD',n.conta('MULTIPLY',c,.0022),n.conta('MULTIPLY',tr,-.010)))
    s=n('ShaderNodeBsdfPrincipled',saida=None); n.liga(k,s.inputs['Base Color']); n.liga(n.conta('MULTIPLY_ADD',b,-.25,ru),s.inputs['Roughness']); n.liga(n('ShaderNodeBump',Strength=.8,Distance=1.,Height=al),s.inputs['Normal']); fecha(n,s.outputs[0]); return m
def madeira(nome='madeira',cor=(.14,.065,.03),ru=.55,eixo=(1,14,14)):
    m,n=material(nome); co=n('ShaderNodeTexCoord',saida=None).outputs['Object']; v=n.ruido(co,2.4,6.,.62,eixo); w=n.ruido(co,30.,3.,.6,tuple(max(.3,e/9) for e in eixo)); k=n.mist(n.faixa(v,.3,.7),(cor[0]*.35,cor[1]*.33,cor[2]*.33,1),(cor[0]*1.7,cor[1]*1.6,cor[2]*1.5,1)); s=n('ShaderNodeBsdfPrincipled',saida=None); n.liga(n.vezes(k,n.conta('MULTIPLY_ADD',w,.6,.65)),s.inputs['Base Color']); s.inputs['Roughness'].default_value=ru; n.liga(n('ShaderNodeBump',Strength=.7,Distance=1.,Height=n.conta('ADD',n.conta('MULTIPLY',v,.007),n.conta('MULTIPLY',w,.0025))),s.inputs['Normal']); fecha(n,s.outputs[0]); return m
def metal(nome,cor,ru=.32,velho=.6):
    m,n=material(nome); co=n('ShaderNodeTexCoord',saida=None).outputs['Object']; a=n.ruido(co,14.,4.,.6); o=n.conta('MULTIPLY',n.faixa(a,.48,.66),velho); s=n('ShaderNodeBsdfPrincipled',saida=None); n.liga(n.mist(o,(*cor,1),(cor[0]*.10,cor[1]*.08,cor[2]*.07,1)),s.inputs['Base Color']); n.liga(n.conta('MULTIPLY_ADD',o,-.6,1.),s.inputs['Metallic']); n.liga(n.conta('MULTIPLY_ADD',o,.45,ru),s.inputs['Roughness']); n.liga(n('ShaderNodeBump',Strength=.5,Distance=1.,Height=n.conta('MULTIPLY',a,.006)),s.inputs['Normal']); fecha(n,s.outputs[0]); return m
def pano(nome,cor,cor2=None,ru=.9,esc=1.):
    m,n=material(nome); co=n('ShaderNodeTexCoord',saida=None).outputs['Object']; a=n.ruido(co,5.*esc,4.,.6); h=n.ruido(co,260.*esc,2.,.7); c2=cor2 or tuple(x*.45 for x in cor); s=n('ShaderNodeBsdfPrincipled',saida=None); n.liga(n.vezes(n.mist(n.faixa(a,.35,.65),(*c2,1),(*cor,1)),n.conta('MULTIPLY_ADD',h,.5,.75)),s.inputs['Base Color']); s.inputs['Roughness'].default_value=ru; s.inputs['Sheen Weight'].default_value=.5; n.liga(n('ShaderNodeBump',Strength=.6,Distance=1.,Height=n.conta('ADD',n.conta('MULTIPLY',a,.006),n.conta('MULTIPLY',h,.0012))),s.inputs['Normal']); fecha(n,s.outputs[0]); return m
def liso(nome,cor,ru=.5,sss=0.,emi=0.,**k):
    m,n=material(nome); s=n('ShaderNodeBsdfPrincipled',saida=None); E=s.inputs; E['Base Color'].default_value=(*cor,1); E['Roughness'].default_value=ru
    if sss: E['Subsurface Weight'].default_value=sss; E['Subsurface Radius'].default_value=(1,.5,.25); E['Subsurface Scale'].default_value=.03
    if emi: E['Emission Color'].default_value=(*cor,1); E['Emission Strength'].default_value=emi
    for a,b in k.items(): E[a.replace('_',' ')].default_value=b
    fecha(n,s.outputs[0]); return m
def fogo(nome,cor,f):
    """gota de fogo: miolo claro, borda laranja que some, pe transparente"""
    m,n=material(nome); w=n('ShaderNodeLayerWeight',1,Blend=.5); h=n('ShaderNodeSeparateXYZ',2,Vector=n('ShaderNodeTexCoord',saida=None).outputs['Generated']); q=n.conta('ADD',n.faixa(w,.05,.62),n.faixa(h,.40,1.,0.,.55),clamp=True); e=n('ShaderNodeEmission',Color=n.mist(q,(1.,.50,.09,1),(*cor,1)),Strength=n.conta('MULTIPLY_ADD',q,-.78*f,f)); t=n('ShaderNodeBsdfTransparent'); o=n.n.new('ShaderNodeMixShader'); n.liga(n.conta('MAXIMUM',n.faixa(w,.30,.96,.30,1.),n.faixa(h,.26,.0,0.,.85)),o.inputs[0]); n.l.new(e,o.inputs[1]); n.l.new(t,o.inputs[2]); fecha(n,o.outputs[0]); m.cycles.emission_sampling='NONE'; return m      # quem ilumina e a luz de ponto: a malha acesa so faria ruido
def brilho(nome,cor,f=5.,borda=True,visivel=True):
    """so luz, some na borda: fogo e raio"""
    m,n=material(nome); e=n('ShaderNodeEmission',Color=(*cor,1),Strength=f); t=n('ShaderNodeBsdfTransparent'); w=n('ShaderNodeLayerWeight',1,Blend=.35) if borda else 0.; o=n.n.new('ShaderNodeMixShader'); n.liga(n.faixa(w,.25,.95) if borda else .0,o.inputs[0]); n.l.new(e,o.inputs[1]); n.l.new(t,o.inputs[2]); fecha(n,o.outputs[0]); m.cycles.emission_sampling='NONE'; return m
class Chama:
    """labareda de maquete: tres gotas encaixadas que mudam de forma a cada dois quadros, e a luz delas"""
    def __init__(s,nome='chama',esc=1.,w=14.,ate=700,sem=0,luz=True,cores=((1.,.20,.0),(1.,.36,.02),(1.,.62,.18)),forcas=(2.2,3.4,6.)):
        s.e=bpy.data.objects.new(nome,None); bpy.context.scene.collection.objects.link(s.e); s.w=w; rg=np.random.default_rng(sem); s.ms=[]
        for i,(R,H) in enumerate(((.070,.30),(.050,.215),(.028,.125))):
            n,mv=28,22; v=np.linspace(0,1,mv); r=R*np.sin(np.pi*np.clip(v,0,1)**.62)**.9*(1-.25*v); th=np.linspace(0,2*np.pi,n,endpoint=False); vs=[(r[j]*math.cos(a),r[j]*math.sin(a),H*v[j]-.25*R) for a in th for j in range(mv)]; fs=[(p*mv+j,((p+1)%n)*mv+j,((p+1)%n)*mv+j+1,p*mv+j+1) for p in range(n) for j in range(mv-1)]
            o=obj(f'{nome}{i}',vs,fs,fogo(f'{nome}{i}',cores[i],forcas[i]),True); o.parent=s.e; o.visible_shadow=False; o.visible_diffuse=False; B=np.array(vs); o.shape_key_add(name='base'); K=[]
            for k in range(5):
                h=np.clip(B[:,2]/H,0,1); f=rg.uniform(0,6.28,4); D=np.stack([np.sin(h*5+f[0])*.55+np.sin(h*9+f[1])*.3,np.sin(h*6+f[2])*.55+np.sin(h*8+f[3])*.3,(rg.uniform(-.10,.22))*h*H/R],1)*(R*.85)*(h**1.2)[:,None]; sk=o.shape_key_add(name=f'k{k}'); sk.data.foreach_set('co',(B+D).ravel())
            rr=random.Random(sem*7+i); ant=-1
            for q in range(1,ate,2):
                a=rr.choice([x for x in range(5) if x!=ant]); ant=a
                for k in range(5): kb=o.data.shape_keys.key_blocks[f'k{k}']; kb.value=.9 if k==a else .15*rr.random(); kb.keyframe_insert('value',frame=q)
            [setattr(z,'interpolation','CONSTANT') for c in curvas(o.data.shape_keys) for z in c.keyframe_points]
        s.luz=None
        if luz: s.luz=ponto(nome+'L',(0,0,0),w,(1.,.42,.12),.10*esc); s.luz.parent=s.e; s.luz.location=(0,0,.13); s.ate=ate; s.sem=sem
        s.e.scale=(esc,)*3
    def em(s,c,f=None,esc=None,w=None):
        s.e.location=J(c) if not isinstance(c,V) else c
        if esc is not None: s.e.scale=(esc,)*3
        if f is not None: s.e.keyframe_insert('location',frame=f); s.e.keyframe_insert('scale',frame=f)
        if w is not None and s.luz: s.luz.data.energy=w; s.luz.data.keyframe_insert('energy',frame=f)
def vela(c,h=.16,r=.022,acesa=None,w=1.1,sem=0,cera=None,ate=700):
    """vela de cera escorrida; acesa: quadro em que pega fogo (None: apagada)"""
    rr=random.Random(sem); cera=cera or bpy.data.materials.get('cera') or liso('cera',(.80,.68,.48),.42,.55); pf=[(0,0),(r*1.25,0),(r*1.05,.012),(r,.03),(r*(.96+.08*rr.random()),h*.5),(r*1.03,h-.008),(r*.86,h),(r*.25,h-.006),(0,h-.006)]; o=torno('vela',pf,cera,18,c); pv=bpy.data.materials.get('pavio') or liso('pavio',(.01,.01,.01),.9); torno('pavio',[(0,0),(.0022,0),(.0016,.018),(0,.018)],pv,6,(c[0],c[1]+h-.006,c[2]))
    for k in range(rr.randint(2,4)): a=rr.uniform(0,6.28); g=torno('gota',[(0,0),(r*.22,.004),(r*.16,h*rr.uniform(.2,.6)),(0,h*.62)],cera,8,(c[0]+r*.95*math.cos(a),c[1]+h*.36,c[2]+r*.95*math.sin(a)))
    if acesa is None: return None
    f=Chama('fv%d'%sem,.20,0,ate,sem,False); f.em((c[0],c[1]+h+.006,c[2])); L=ponto('lv',(c[0],c[1]+h+.05,c[2]),w,(1.,.50,.18),.018)
    if acesa>1:
        some([m_ for m_ in bpy.data.objects if m_.parent==f.e],acesa,ate+9)
        for q,e,x in ((1,.05,0.),(acesa-1,.05,0.),(acesa+3,.26,w*1.6),(acesa+10,.20,w)): f.em((c[0],c[1]+h+.006,c[2]),q,e); L.data.energy=x; L.data.keyframe_insert('energy',frame=q)
    return f
def rosa(nome,c,normal=(0,1,0),r=.045,sem=0,viva=True,talo=.25,cor='7c1420'):
    """rosa de petalas dobradas; vida e escala animaveis como as do boneco"""
    rg=random.Random(sem); vs=[];fs=[];cs=[]; h=[((int(cor[i:i+2],16)/255)**2.2) for i in (0,2,4)]
    for k,(ab,nn,al) in enumerate(((.10,3,1.05),(.42,4,1.0),(.80,5,.86),(1.18,6,.66))):
        for i in range(nn):
            a0=(i+.5*(k%2)+rg.uniform(-.12,.12))/nn*6.283; lw=6.283/nn*.78; b=len(vs); g=rg.uniform(.75,1.25)*(1-.10*k)
            for v in range(7):
                for u in range(7):
                    x=(u/6-.5)*2; t=v/6; w=lw*math.sin(min(1.,t*1.5+.18)*1.571)*(1-.25*t**3); a=a0+x*w; rad=r*(.10+.16*k+math.sin(ab)*t*.95+.10*t**4*(1+k*.6)); y=r*al*(math.cos(ab)*t*1.25+.05-.16*x*x*t-.20*(t**5)*(k>0)); vs.append(J(rad*math.cos(a),y,rad*math.sin(a))); cs.append((h[0]*g*(.55+.6*t),h[1]*g*(.55+.6*t),h[2]*g*(.55+.6*t),1))
            fs+=[(b+v*7+u,b+v*7+u+1,b+v*7+u+8,b+v*7+u+7) for v in range(6) for u in range(6)]
    o=obj(nome,vs,fs,None,True); a=o.data.color_attributes.new('K','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.array(cs,np.float32).ravel()); rp=o.data.attributes.new('rep','FLOAT_VECTOR','POINT'); rp.data.foreach_set('vector',np.array([(v.x,v.z,-v.y) for v in vs],np.float32).ravel()+.003*sem); o.data.materials.append(bpy.data.materials.get('rosa_feltro') or boneco_mat('rosa',1)); q=o.modifiers.new('e','SOLIDIFY'); q.thickness=.0022
    o['vida']=1. if viva else 0.; o['calor']=0.; o['peito']=0.; o.location=J(c); o.rotation_mode='QUATERNION'; d=J(normal).normalized(); o.rotation_quaternion=V((0,0,1)).rotation_difference(d)
    if talo:
        vd=bpy.data.materials.get('talo') or liso('talo',(.035,.055,.022),.7); torno('talo',[(0,0),(.0045,0),(.0038,talo),(0,talo)],vd,7).parent=o; t=bpy.context.scene.collection.objects[-1]; t.location=(0,0,-talo)
    return o
def nevoa(c,t,dens=.035,cor=(.75,.85,1.),ani=.45):
    m,n=material('ar'); v=n('ShaderNodeVolumePrincipled',saida=None); v.inputs['Color'].default_value=(*cor,1); v.inputs['Anisotropy'].default_value=ani; co=n('ShaderNodeTexCoord',saida=None).outputs['Object']; n.liga(n.conta('MULTIPLY',n.faixa(n.ruido(co,1.1,3.),.3,.75,.45,1.5),dens),v.inputs['Density']); o=n.n.new('ShaderNodeOutputMaterial'); n.l.new(v.outputs[0],o.inputs[1]); b=caixa('ar',c,t,m,quina=0); b.modifiers.clear(); return b
def faiscas(c,de,ate,n=36,sem=3,sobe=.9,abre=.35,cor=(1.,.45,.10)):
    rr=random.Random(sem); m=brilho('faisca',cor,26.,False)
    me=torno('faisca',[(0,-1),(.7,-.7),(1,0),(.7,.7),(0,1)],m,8); me.location=(0,0,-50); me.visible_shadow=False
    for i in range(n):
        o=copia(me,(0,-50,0),0,.001); o.visible_shadow=False; o.visible_diffuse=False; f0=rr.randint(de,max(de+1,ate-20)); d=rr.randint(26,60); a=rr.uniform(0,6.28); e=rr.uniform(.0016,.0042); p=V(J(c))+V((math.cos(a)*.10*rr.random(),math.sin(a)*.10*rr.random(),0))
        for k in range(0,d+1,4):
            t=k/d; o.location=p+V((math.cos(a+t*3)*abre*t,math.sin(a+t*4)*abre*t*.7,sobe*t**.8)); o.scale=(max(e*min(1,t*8)*(1-t)**.6,e*.3),)*3; o.keyframe_insert('location',frame=f0+k); o.keyframe_insert('scale',frame=f0+k)
        some([o],f0,f0+d)
        for c_ in curvas(o): [setattr(z,'interpolation','CONSTANT' if 'hide' in c_.data_path else 'LINEAR') for z in c_.keyframe_points]

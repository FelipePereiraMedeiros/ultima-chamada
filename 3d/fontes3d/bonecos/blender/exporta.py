"""Fantasma em pecas nomeadas e densas, para o Blender. Malha da oficina, antes da simplificacao do jogo."""
import sys; sys.path.insert(0,'/home/claude/ultima-chamada/3d/fontes3d/bonecos')
import oficina as O, quem as Q, numpy as np, bpy
from oficina import *
# mais resolucao na massa; pano solto sai como folha unica (o Solidify do Blender da a espessura depois da simulacao)
sdf0=Boneco.sdf; Boneco.sdf=lambda s,k,w,f,lo,hi,h,**q: sdf0(s,k,w,f,lo,hi,h*.62,**q)
folha0=Boneco.folha
def folha(s,k,w,X,esp,k2=None,avesso=True,**q):
    if w in('capa','saia'):
        N=np.cross(np.gradient(X,axis=1),np.gradient(X,axis=0)); s.grade(k,w,X,N=N.reshape(-1,3)); s.p[-1].update(solta=w,esp=esp,forro=(k2 or k)[0]); return
    return folha0(s,k,w,X,esp,k2,avesso,**q)
def folha2(s,k,w,X,esp,k2=None,avesso=True,**q):
    if w=='chest' and k[1]==SED and X.shape==(9,26,3): return           # babado antigo, refeito abaixo
    return folha(s,k,w,X,esp,k2,avesso,**q)
Boneco.folha=folha2
saia0=Boneco.saia
def saia1(s,k,y0,y1,r1,*x,**q): q.update(fundo=.018); return saia0(s,k,y0,y1,.216,*x,**q)     # casaca cabe dentro da capa
Boneco.saia=saia1
capa0=Boneco.capa
def capa1(s,k,k2,yb,larg,*x,**q): q.update(x=(.09,1.02,1.24,1.36,1.55),z=(.080,.135,.195,.255,.335)); return capa0(s,k,k2,yb,larg,*x,**q)
Boneco.capa=capa1
casca0=Boneco.casca; Boneco.casca=lambda s,k,y0,y1,th0=0.,of=.004,**q: casca0(s,k,y0,y1,0. if not callable(th0) and th0==.001 else th0,of,**q)   # camisa sem emenda na frente
f=Q.fantasma; b=Boneco('fantasma',f.cab); f(b); JOGO=len(sys.argv)>1; [f.braco(b,l,JOGO and l=='R') for l in 'RL']
# ombro: volume que liga gola, junta e braco; o voxel funde
PT=('2f2b3b',FEL)
for e,l in ((-1,'R'),(1,'L')):
    a=b.J['ua'+l]; d=n1(b.J['fa'+l]-a); p0=A([e*.085,b.ys-.012,-.004])
    b.sdf(PT,'braco:'+l,lambda G:su(cap(G,p0,a+[-e*.012,-.004,0],.026,.043),cap(G,a+[-e*.012,-.010,0],a+d*.20,.047,.030),.05),np.minimum(p0,a)-.12-A([0,.20,0]),np.maximum(p0,a)+.16,.008)
# babado: tres panos franzidos em leque, dobra funda embaixo e quase lisa no no
for i in range(3):
    L=(.115,.100,.080)[i]; W=(.074,.062,.048)[i]; y0=b.ys-.006-(2-i)*.034; n=(7,6,5)[i]
    v=np.linspace(0,1,30)[:,None]; u=np.linspace(-1,1,120)[None]; q=v**.8; X=np.stack([u*(.012+(W-.012)*q)+.004*S(u*n*pi+1.6)*q,y0-L*v*(1-.22*u**2)-.004*C(u*n*2*pi)*q,b.corpo(b.ys-.03,0.,.03)[2]+.010+.009*(i)+.012*S(v*pi*.6)+.0085*S(u*n*2*pi/1.25+i*1.1+.5*S(v*3))*q**1.1-.012*u**2],-1)
    folha0(b,('d8d6d4',SED),'chest',b.fora(X,(0,y0,0)),.0028)
NM={ARG:'pele',FEL:'feltro',GAZ:'linho',COU:'couro',SED:'seda',CAB:'cabelo',MET:'metal',GEM:'gema',POR:'porcelana',BRA:'brasa',MAD:'madeira',CON:'vidro'}
G={}
for i,p in enumerate(b.p):
    m=NM[p['m']]; c=tuple(np.round(np.median(p['K'],0),2)); y=p['V'][:,1]; w=p['w'] if isinstance(p['w'],str) else 'x'
    if p.get('solta'): n='solta_'+{'capa':'capa','saia':'casaca'}[w]
    elif m=='cabelo': n='cabelo'
    elif m=='pele': n='corpo_pele'
    elif m in('metal','gema','porcelana','brasa'): n='acessorio_'+m+('_mascara' if m=='metal' and w=='head' else '')
    elif w=='quadril' or (w.startswith('perna') and m=='feltro'): n='corpo_calca'
    elif m=='couro': n='corpo_bota'+w[-1] if w.startswith(('perna','ll')) else 'corpo_luva'+w[-1]
    elif w.startswith('braco') or (w.startswith('fa') and m=='feltro') or (m=='feltro' and w=='tronco'): n='corpo_casaco'
    elif m=='feltro' and w=='head': n='corpo_sombra'
    elif w=='chest' and m=='feltro': n='roupa_gola'
    elif w=='head': n='roupa_pescoco'
    else: n='roupa_'+m+'_'+w[:2]+'_'+''.join('%02x'%int(x*255) for x in O.hexa(p['K'][0]))
    G.setdefault(n,[]).append(p)
if JOGO:
    np.savez('/home/claude/blend/pesos.npz',nomes=b.nomes,cabo=b.meta['cabo'],eixo=b.meta['eixo'],**{n+'|'+q:v for n,L in G.items() for q,v in (('V',np.concatenate([p['V'] for p in L]).astype('f4')),('W',np.concatenate([b.peso(p['w'],p['V']) for p in L]).astype('f4')),('M',np.concatenate([np.full(len(p['V']),p['m']) for p in L])))})
bpy.ops.wm.read_factory_settings(use_empty=True)
for n,L in G.items():
    k=np.cumsum([0]+[len(p['V']) for p in L]); V=np.concatenate([p['V'] for p in L]); F=np.concatenate([p['F']+k[i] for i,p in enumerate(L)]); K=np.concatenate([p['K'] for p in L])
    me=bpy.data.meshes.new(n); me.from_pydata(np.c_[V[:,0],-V[:,2],V[:,1]].tolist(),[],F.tolist()); ca=me.color_attributes.new('Cor','FLOAT_COLOR','POINT'); lin=np.where(K<=.04045,K/12.92,((K+.055)/1.055)**2.4); ca.data.foreach_set('color',np.c_[lin,np.ones(len(K))].ravel()); o=bpy.data.objects.new(n,me); bpy.context.collection.objects.link(o); mt=bpy.data.materials.new(NM[L[0]['m']]); mt.use_nodes=True; at=mt.node_tree.nodes.new('ShaderNodeVertexColor'); at.layer_name='Cor'; mt.node_tree.links.new(at.outputs[0],mt.node_tree.nodes['Principled BSDF'].inputs[0]); me.materials.append(mt)
    o['tipo']=n.split('_')[0]; o['material']=NM[L[0]['m']]
    if L[0].get('solta'): o['espessura']=float(L[0]['esp']); o['forro']=[float(x) for x in O.hexa(L[0]['forro'])]
    print(n,len(F))
bpy.ops.export_scene.gltf(filepath='/home/claude/blend/fantasma%s.glb'%('_jogo' if JOGO else ''),export_extras=True,export_yup=True,export_vertex_color='MATERIAL',export_normals=False)

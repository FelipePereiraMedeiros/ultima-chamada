"""liga o Fantasma ao esqueleto do jogo e grava a malha com ossos e pesos"""
from roupa import *
from scipy.spatial import cKDTree
import json
off=pe(zup(posar(V,B,W,pose)[0]))
jt=lambda b,k='h': (lambda w:np.array([w[0],w[2]-off,-w[1]]))(zup((M[b]@np.r_[B[b][k],1])[None,:3])[0]) # y para cima, frente +z
def dirb(b,v): return (lambda w:np.array([w[0],w[2],-w[1]]))((zup((M[b][:3,:3]@v)[None])[0])*10)
cabo=(lambda w:np.array([w[0],w[2]-off,-w[1]]))(zup((M['wrist.R']@np.r_[CABO,1])[None,:3])[0]); eixo=dirb('wrist.R',EIXO); eixo/=np.linalg.norm(eixo)
os_={'root':[0,0,0],'hips':[0,.95,0],'chest':[0,1.15,0],'head':jt('neck02')}
for s in 'RL': os_['ua'+s]=jt('upperarm01.'+s); os_['fa'+s]=jt('lowerarm01.'+s); os_['ha'+s]=jt('wrist.'+s); os_['ul'+s]=jt('upperleg01.'+s); os_['ll'+s]=jt('lowerleg01.'+s)
os_.update(cA=[0,1.40,-.14],cB=[0,.98,-.24],cC=[0,.56,-.30],xA=[0,.95,-.12],xB=[0,.8,-.4],xC=[0,.7,-.7]); nomes=list(os_); ID={n:i for i,n in enumerate(nomes)}
def alvo_(n):
    s=n[-1] if n[-2:] in ('.L','.R') else ''
    if n.startswith(('shoulder','clavicle','breast')): return [('chest',1)]
    if n.startswith('upperarm'): return [('ua'+s,1)]
    if n.startswith('lowerarm'): return [('fa'+s,1)]
    if n.startswith(('wrist','finger','metacarpal')): return [('ha'+s,1)]
    if n.startswith('upperleg'): return [('ul'+s,1)]
    if n.startswith(('lowerleg','foot','toe')): return [('ll'+s,1)]
    if n.startswith(('spine01','spine02')): return [('chest',1)]
    if n.startswith('spine03'): return [('chest',.65),('hips',.35)]
    if n.startswith('neck01'): return [('chest',.55),('head',.45)]
    if n.startswith(('spine','root','pelvis')): return [('hips',1)]
    return [('head',1)]
WB=np.zeros((len(V),len(nomes)))
for n,l in W.items():
    if not l: continue
    a=np.array(l); i=a[:,0].astype(int)
    for g,k in alvo_(n): np.add.at(WB,(i,ID[g]),a[:,1]*k)
uso=np.unique(np.concatenate([F[k] for k in range(len(F)) if G[k] in ('body','helper-tights')])); uso=uso[WB[uso].sum(1)>1e-4]; WB[uso]/=WB[uso].sum(1)[:,None]
nm=np.zeros((len(V),3))
for k in range(len(F)):
    if G[k] in ('body','helper-tights'): f=F[k]; n=np.cross(P[f[1]]-P[f[0]],P[f[2]]-P[f[0]]); nm[f]+=n
nm/=np.linalg.norm(nm,axis=1)[:,None]+1e-12; kd=cKDTree(P[uso])
sm=lambda a,b,x: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def pesos(obj,X,N): # X em z para cima
    o=np.zeros((len(X),len(nomes))); x,z=X[:,0],X[:,2]
    def so(n): o[:,ID[n]]=1
    if obj in ('mascara','cabelo','olhos'): so('head'); return o
    if obj in ('golacapa','lapela','rosa','rubi'): so('chest'); return o
    if obj=='capa':
        t=[(1.42,1.12,'chest','cA'),(1.12,.80,'cA','cB'),(.78,.42,'cB','cC')]
        a=sm(1.44,1.14,z); b=sm(1.10,.78,z); c=sm(.76,.38,z); o[:,ID['chest']]=1-a; o[:,ID['cA']]=a*(1-b); o[:,ID['cB']]=b*(1-c); o[:,ID['cC']]=c; return o
    if obj=='aba':
        f=np.clip((1.02-z)/.55,0,1)*.80; l=.5+.5*np.tanh(x/.07); o[:,ID['hips']]=1-f; o[:,ID['ulL']]=f*l; o[:,ID['ulR']]=f*(1-l); return o
    d,i=kd.query(X,40); j=uso[i]; w=np.exp(-((d/ (d[:,:1]+.012))**2))*(np.einsum('ijk,ik->ij',nm[j],N)>.25); w[w.sum(1)<1e-9,0]=1; w/=w.sum(1)[:,None]; o=np.einsum('ij,ijk->ik',w,WB[j])
    if obj in ('camisa','ouro','colete'):
        al=(z>1.0)&(np.abs(x)<.30)&(z<1.60); o[al]=0; o[al,ID['chest']]=1
        if obj=='colete': f=sm(1.18,.99,z); o[:]=0; o[:,ID['chest']]=1-f; o[:,ID['hips']]=f
    if obj=='camisa':
        for s,q in (('R',-1),('L',1)): k=(z<1.0)&(q*x>0); o[k]=0; o[k,ID['fa'+s]]=1
    if obj=='bota':
        for s,q in (('R',-1),('L',1)): k=q*x>0; o[k]=0; o[k,ID['ll'+s]]=1
    return o
bpy.ops.wm.open_mainfile(filepath='/tmp/r3.blend'); O=bpy.data.objects; alvo='calca colete casaco aba lapela camisa ouro rubi luva bota mascara cabelo rosa capa golacapa pele'.split(); objs=[O[n+'_l'] for n in alvo]+[O['olhos']]
Pp=[];N=[];U=[];D=[];grp={};mp={};Oj=[]
for o in objs:
    me=o.data; me.calc_loop_triangles(); ua=me.uv_layers['atlas'].data if 'atlas' in me.uv_layers else None; ud=me.uv_layers['det'].data if 'det' in me.uv_layers else me.uv_layers[0].data; ln=me.corner_normals; nome=o.name.replace('_l','')
    for t in me.loop_triangles:
        mn=me.materials[t.material_index].name; g=grp.setdefault('ouromasc' if mn=='ouro' and nome=='mascara' else mn,[])
        for li in t.loops:
            v=me.loops[li].vertex_index; n=ln[li].vector; a=ua[li].uv if ua else (0,0); d=ud[li].uv; k=(nome,v,round(n.x,2),round(n.y,2),round(n.z,2),round(a[0],5),round(a[1],5),round(d[0],4),round(d[1],4)); i=mp.get(k)
            if i is None: i=mp[k]=len(Pp); Pp.append(tuple(me.vertices[v].co)); N.append(tuple(n)); U.append(tuple(a)); D.append(tuple(d)); Oj.append(nome)
            g.append(i)
X=np.array(Pp);N=np.array(N);Oj=np.array(Oj); WW=np.zeros((len(X),len(nomes)))
for n in set(Oj): k=Oj==n; WW[k]=pesos(n,X[k],N[k])
ord_=np.argsort(-WW,1)[:,:4]; w4=np.take_along_axis(WW,ord_,1); w4/=w4.sum(1)[:,None]; q=np.round(w4*255).astype(int); q[:,0]+=255-q.sum(1)
Y=np.c_[X[:,0],X[:,2],-X[:,1]]; Ny=np.c_[N[:,0],N[:,2],-N[:,1]]; lo,hi=Y.min(0),Y.max(0); nv=len(Y); idx=np.concatenate([np.array(g,np.uint32) for g in grp.values()]); gs=[];c=0
for m,g in grp.items(): gs.append([m,c,len(g)]); c+=len(g)
OUT='/home/claude/realista/jogo/fantasma'
open(OUT+'.bin','wb').write(b''.join([np.c_[np.round((Y-lo)/(hi-lo)*65535),np.zeros(nv)].astype('<u2').tobytes(),np.c_[np.round(Ny*127),np.zeros(nv)].astype('i1').tobytes(),np.round(np.clip(np.array(U),0,1)*65535).astype('<u2').tobytes(),np.array(D).astype('<f4').tobytes(),idx.astype('<u4').tobytes(),ord_.astype('u1').tobytes(),q.astype('u1').tobytes()]))
json.dump(dict(nv=nv,ni=len(idx),lo=lo.tolist(),hi=hi.tolist(),grupos=gs,ossos=[[n,*np.round(os_[n],4).tolist()] for n in nomes],cabo=np.round(cabo,4).tolist(),eixo=np.round(eixo,4).tolist()),open(OUT+'.json','w')); print('fantasma',nv,len(idx)//3,'cabo',cabo.round(3),'eixo',eixo.round(3),{k:np.round(v,2).tolist() for k,v in os_.items()})

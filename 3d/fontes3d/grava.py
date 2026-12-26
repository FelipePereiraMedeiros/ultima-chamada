import bpy,numpy as np
bpy.ops.wm.open_mainfile(filepath='/tmp/r3.blend'); O=bpy.data.objects
alvo='calca colete casaco aba lapela camisa ouro rubi luva bota mascara cabelo rosa capa golacapa pele'.split(); low=[O[n+'_l'] for n in alvo]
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
    open(f'/home/claude/realista/jogo/{nome}.bin','wb').write(b''.join(bi)); json.dump(dict(nv=nv,ni=len(idx),lo=lo.tolist(),hi=hi.tolist(),grupos=gs,**extra),open(f'/home/claude/realista/cena/{nome}.json','w')); print(nome,'vertices',nv,'triangulos',len(idx)//3,'KB',sum(map(len,bi))//1024)
import os; os.makedirs('/home/claude/realista/jogo',exist_ok=True)
if __name__=='__main__': grava('fantasma',low+[O['olhos']])

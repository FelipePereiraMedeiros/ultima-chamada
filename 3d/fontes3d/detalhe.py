from roupa import *
bpy.ops.wm.open_mainfile(filepath='/tmp/r1.blend')
O=bpy.data.objects; sc=bpy.context.scene; S=np.sin; Cc=np.cos; pi=np.pi
dz=(zup(V)[:,2]-R[:,2]).mean(); dzp=None
def junta(b,k='h'): q=M[b]@np.r_[B[b][k],1]; w=zup(q[None,:3])[0]; return w
_raw=zup(posar(V,B,W,pose)[0]); dzp=(_raw-P)[:,2].mean(); J=lambda b,k='h': junta(b,k)-np.array([0,0,dzp])
# movimento rígido da cabeça
hi=np.array([i for i in np.unique(np.concatenate([F[k] for k in body])) if R[i][2]>1.60]); a,b=R[hi],P[hi]; ca,cb=a.mean(0),b.mean(0); u_,_,vt=np.linalg.svd((a-ca).T@(b-cb)); Q=(u_@vt).T
if np.linalg.det(Q)<0: vt[2]*=-1; Q=(u_@vt).T
cab=lambda X:(np.asarray(X)-ca)@Q.T+cb
def tubo(nome,pts,r,n=8,fechado=False):
    c=bpy.data.curves.new(nome,'CURVE'); c.dimensions='3D'; c.bevel_depth=1; c.bevel_resolution=max(1,n//4-1); s=c.splines.new('POLY'); s.points.add(len(pts)-1); s.use_cyclic_u=fechado
    for i,p in enumerate(pts): s.points[i].co=(*map(float,p),1); s.points[i].radius=float(r[i] if hasattr(r,'__len__') else r)
    c.use_fill_caps=True; o=O.new(nome,c); sc.collection.objects.link(o); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); O.remove(o); o=O.new(nome,me); sc.collection.objects.link(o)
    for p in me.polygons: p.use_smooth=True
    return o
def bola(nome,p,r,esc=(1,1,1),seg=20,dir=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2,radius=1,location=(0,0,0)); o=bpy.context.object; o.name=nome; a=co(o)*np.array(esc)*r
    if dir is not None: q=np.array(Vector(dir).to_track_quat('Z','Y').to_matrix()); a=a@q.T
    setco(o,a+np.array(p)); [setattr(f,'use_smooth',True) for f in o.data.polygons]; return o
def junte(nome,L): sel(L); bpy.ops.object.join(); o=bpy.context.object; o.name=nome; return o
def apaga(o,m):
    bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.where(m)[0]],context='VERTS'); bm.to_mesh(o.data); bm.free(); return o
def solid(o,t,off=0,mo=0): mod(o,'SOLIDIFY',thickness=t,offset=off,material_offset=mo,material_offset_rim=mo); return aplica(o)
fr=[i for i in np.unique(np.concatenate([F[k] for k in tights])) if abs(R[i][0])<.012 and R[i][1]<-.02 and R[i][2]>.9]; q=np.array(sorted((P[i][2],P[i][0]) for i in fr)); xm=lambda z: np.interp(z,q[:,0],q[:,1]); print('centro',xm(1.1),xm(1.3),xm(1.45))
cas,col,aba,cal,capa=[O[n] for n in ('casaco','colete','aba','calca','capa')]; mod(cas,'SUBSURF',levels=1); aplica(cas); bc=bvh(cas); bv=bvh(col)
def ray(bt,x,z,pad=None): h=bt.ray_cast(Vector((x,-1,z)),Vector((0,1,0)))[0]; return h.y if h else pad
ab=lambda z: np.interp(z,[1.125,1.18,1.36,1.47],[0,.022,.070,.060]); c=co(cas); apaga(cas,(c[:,1]<-.03)&(np.abs(c[:,0]-xm(c[:,2]))<ab(c[:,2]))&(c[:,2]>1.125)&(c[:,2]<1.52)&(np.abs(c[:,0])<.12))
# lapelas de cetim
W_=lambda z: np.interp(z,[1.12,1.20,1.32,1.374,1.378,1.392,1.43,1.478],[.004,.05,.088,.102,.066,.062,.076,.062]); lap=[]
for s in (1,-1):
    def fl(u,v):
        z=1.12+.358*v; x=xm(z)+s*(ab(z)-.006+W_(z)*u); y=ray(bc,x,z); y=ray(bc,x*.97,z-.01,-.1) if y is None else y; sob=max(0,(z-1.44)/.04); return (x,y-.004-.013*S(pi*min(1,u*1.02))**.6*min(1,(1-v)*6+.4)-.002,z+.012*u*(1 if z>1.378 else .3)+sob*.012*u)
    lap.append(solid(grade('lap',fl,22,90),.003,1))
lap=junte('lapela',lap); mod(lap,'SMOOTH',factor=.4,iterations=2); aplica(lap)
# colete com decote, camisa e colarinho
c=co(col); av=lambda z: np.interp(z,[1.235,1.30,1.42],[0,.022,.052]); 
camisa=O.new('camisa',col.data.copy()); sc.collection.objects.link(camisa); setco(camisa,co(camisa)-nor(camisa)*.007); apaga(camisa,(co(camisa)[:,2]<1.2)|(co(camisa)[:,1]>-.02)); apaga(col,(c[:,1]<-.02)&(np.abs(c[:,0]-xm(c[:,2]))<av(c[:,2]))&(c[:,2]>1.235))
nk=P[np.unique(np.concatenate([F[k] for k in body if 1.485<C(k)[2]<1.515 and abs(C(k)[0])<.075]))]; nc=nk.mean(0); na=np.arctan2(nk[:,0]-nc[0],-(nk[:,1]-nc[1])); nr=np.hypot(nk[:,0]-nc[0],nk[:,1]-nc[1])
def pr(t): w=np.exp(-((np.angle(np.exp(1j*(na-t))))/.25)**2); return (w*nr).sum()/w.sum()
gola=solid(grade('gola',lambda u,v:(lambda t,r:(nc[0]+S(t)*r,nc[1]-Cc(t)*r,1.424+.078*v+.006*abs(t)-(.0 if abs(t)>.2 else .0)))((u-.5)*2*(pi-.02)+pi,pr((u-.5)*2*(pi-.02)+pi)+.007+.010*(1-v)**2-.003*v),70,12),.0025,1)
yf=lambda x,z: min([a for a in (ray(bv,x,z),) if a is not None]+[-.105])
bab=[]
for i,(z0,w,l) in enumerate([(1.355,.074,.115),(1.39,.072,.08),(1.425,.06,.075),(1.452,.046,.06)]):
    def fj(u,v,i=i,z0=z0,w=w,l=l): x=xm(z0)+(u-.5)*w*(1+.55*v); return (x+.004*S(v*4+i),yf(xm(z0),min(z0,1.40))-.012-.004*i-.016*v**.7-(.004+.011*v)*S(u*7*pi+i*1.7+.5*S(v*5))-.012*v*Cc((u-.5)*pi),z0-l*v+.004*S(u*7*pi+1)*v)
    bab.append(solid(grade('bab',fj,84,16),.0011))
no=bola('no',(xm(1.462),yf(xm(1.45),1.40)-.022,1.462),.026,(1.15,.62,.78),28); mod(no,'SUBSURF',levels=0); n_=co(no); n0=n_.mean(0); n_+= (n_-n0)*(.06*S((n_[:,0]-n0[0])*900+(n_[:,2]-n0[2])*240))[:,None]; setco(no,n_); camisa=junte('camisa',[camisa,gola,*bab,no])
# botões, corrente, broche, fechos
ouro=[]
for s in (-1,1):
    for z in (1.085,1.125,1.165,1.205): x=xm(z)+s*(.030+(z-1.085)*.06); y=ray(bv,x,z,-.12); ouro+= [bola('b',(x,y-.0025,z),.0082,(1,1,.55),16,(0,-1,0)),]
y=ray(bc,xm(1.112)+.0,1.112,-.13); ouro.append(bola('b',(xm(1.112),y-.004,1.112),.0125,(1,1,.5),20,(0,-1,0)))
p0,p1=np.array([xm(1.125)+.032,ray(bv,xm(1.125)+.032,1.125,-.12)-.006,1.122]),np.array([xm(1.12)+.085,ray(bv,xm(1.12)+.085,1.10,-.1)-.008,1.112]); el=[]
for i in range(26): t=i/25; p=p0*(1-t)+p1*t; p[2]-=.028*S(pi*t); p[1]-=.004*S(pi*t); el.append(p)
ouro.append(tubo('cor',el,.0016,8))
bp=np.array([xm(1.462),yf(xm(1.45),1.40)-.040,1.462]); ouro.append(tubo('aro',[bp+np.array([Cc(a)*.0115,0,S(a)*.0135]) for a in np.linspace(0,2*pi,28)[:-1]],.0022,8,True)); rubi=[bola('rubi',bp+np.array([0,.002,0]),.0108,(1,1.15,.55),16,(0,-1,0))]
cb_=co(capa); nu=171; fechos=[]
for s,i in ((-1,3),(1,167)):
    p=cb_[i]+np.array([0,-.012,.002]); fechos.append(p); ouro+=[bola('f',p,.021,(1,1,.4),24,(s*.25,-1,.35)),tubo('f2',[p+np.array([Cc(a)*.021,-.004,S(a)*.021]) for a in np.linspace(0,2*pi,26)[:-1]],.0032,8,True)]; rubi.append(bola('r',p+np.array([0,-.0075,.002]),.0085,(1,1,.6),14,(s*.25,-1,.35)))
blp,bcm=bvh(lap),bvh(camisa)
for q_,d in ((0,.045),(1,.070)):
    L=[]
    for i in range(41): t=i/40; p=fechos[0]*(1-t)+fechos[1]*t; p[2]-=d*S(pi*t); yy=min([ray(b_,p[0]+a_,p[2]+c_,9) for b_ in (bc,bv,blp,bcm) for a_ in (-.008,0,.008) for c_ in (-.008,0,.008)]); p[1]=min(p[1],yy-.0045); L.append(p)
    L=np.array(L); L[:,1]=np.convolve(np.pad(L[:,1],4,'edge'),np.ones(9)/9,'valid'); ouro.append(tubo('cc',L,.0021,8))
# rosa na lapela
rs=np.array([xm(1.335)+.105,ray(bc,xm(1.335)+.105,1.335,-.1)-.022,1.335]); rosa=[]
for i in range(15):
    a=i*2.4; r=.004+.0011*i
    def fp(u,v,a=a,r=r,i=i): t=a+(u-.5)*(2.2-.05*i); q=r*(.55+.6*v+.25*v*v*(i/15)); return (rs[0]+Cc(t)*q,rs[1]-.013+.011*(1-v)-.0035*v*(1-i/15)+.004*(i/15)*v*v+.0012*S(u*9+i),rs[2]+S(t)*q)
    rosa.append(solid(grade('p',fp,10,7),.0006))
rosa=junte('rosa',rosa)
# gola alta da capa, forro vermelho por dentro
b0=co(capa)[:171]; gc=b0[60:111].mean(0)+np.array([0,-.085,0])
def fg(u,v): t=(u-.5)*2*2.2; e=abs(t)/2.2; r=.092+.012*e+(.050+.045*e**3)*v**1.25; return (gc[0]+S(t)*r*1.02,gc[1]+Cc(t)*r*(1-.06*e),1.462+.012*Cc(t)+v*(.150-.035*e**2)+.004*S(t*9)*v)
gola2=grade('golacapa',fg,90,20)
fr1,vm,la,of=mat('veludo',(.012,.01,.013),.85),mat('forro',(.30,.008,.016),.42),mat('la',(.018,.017,.021),.8),mat('ouro',(.95,.62,.22),.28,1)
for o,bord in ((capa,.988),(gola2,.93)):
    o.data.materials.clear(); [o.data.materials.append(m) for m in (fr1,vm,of)]; me=o.data; uv=me.uv_layers['uv'].data; ny=np.mean([p.normal.y for p in me.polygons]); 
    if ny<0: me.flip_normals()
    solid(o,.0028,0,1); me=o.data; uv=me.uv_layers['uv'].data
    for p in me.polygons:
        a=np.array([uv[l].uv for l in p.loop_indices]).mean(0)
        if (1-a[1])>bord or min(a[0],1-a[0])<(.0125 if o is capa else .012): p.material_index=2
# punhos, luvas
wg={n for n in W if n.startswith(('wrist','finger','metacarpal'))}; sm=np.zeros(len(V)); 
for n in wg:
    if W[n]: a=np.array(W[n]); sm[a[:,0].astype(int)]+=a[:,1]
luva=peca('luva',[k for k in body if min(sm[F[k]])>.35]); mod(luva,'SUBSURF',levels=1); aplica(luva); infla(luva,.0022,1); pun=[]
for s in 'LR':
    a,b=J('lowerarm02.'+s),J('wrist.'+s); d=(b-a)/np.linalg.norm(b-a); e1=np.cross(d,[0,0,1.]); e1/=np.linalg.norm(e1); e2=np.cross(d,e1)
    for r,l0,l1,nm in ((.0345,-.03,.005,'p'),):
        pun.append(solid(grade('pun',lambda u,v:tuple(b+d*(l0+(l1-l0)*v)+(Cc(2*pi*u)*e1*.92+S(2*pi*u)*e2)*(r+.002*v+.0012*S(u*31+v*4))),44,6),.002,1))
    ouro.append(bola('ab',b-d*.012+e2*.0405,.0062,(1,1,.6),12,e2))
camisa=junte('camisa',[camisa,*pun])
# botas: pé sem dedos, sola e salto
bot=[]
for s in (1,-1):
    o=peca('bota',[k for k in body if s*C(k)[0]>0 and C(k)[2]<.40]); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0); bm.to_mesh(o.data); bm.free(); infla(o,lambda c:.006+.004*(c[:,2]<.07)); mod(o,'REMESH',mode='VOXEL',voxel_size=.0042); aplica(o); mod(o,'SMOOTH',factor=.6,iterations=26); aplica(o); infla(o,.0045); c=co(o); c[:,2]=np.maximum(c[:,2],.004); c0=c[c[:,2]<.05]; setco(o,c); c=co(o); zt=c[:,2].max(); apaga(o,c[:,2]>zt-.012)
    k=co(o); k[:,:2]+=nor(o)[:,:2]*(.0026*S(k[:,2]*150+3*S(k[:,1]*40))*np.exp(-((k[:,2]-.115)/.045)**2))[:,None]; setco(o,k)
    from scipy.spatial import ConvexHull
    p=c0[:,:2]; h=p[ConvexHull(p).vertices]; m=h.mean(0); h=m+(h-m)*1.03; n=len(h); 
    def slab(h,z0,z1): 
        n=len(h); me=bpy.data.meshes.new('s'); me.from_pydata([(*q,z0) for q in h]+[(*q,z1) for q in h],[],[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]); q=O.new('s',me); sc.collection.objects.link(q); mod(q,'BEVEL',width=.002,segments=2,limit_method='ANGLE'); return aplica(q)
    yb=h[:,1].max(); corte=yb-.072; hh=[]
    for i in range(n):
        p_,q_=h[i],h[(i+1)%n]
        if p_[1]>=corte: hh.append(p_)
        if (p_[1]-corte)*(q_[1]-corte)<0: t=(corte-p_[1])/(q_[1]-p_[1]); hh.append(p_+(q_-p_)*t)
    u=[hh[0]]
    for a in hh[1:]:
        if np.linalg.norm(a-u[-1])>.001: u.append(a)
    bot+=[o,slab(h,-.007,.007),slab(np.array(u),-.026,-.007)]
bota=junte('bota',bot)
# máscara: relevo do rosto alisado, com arabescos dourados em alto-relevo
cabeca=malha('cab',R,[F[k] for k in body if C(k)[2]>1.44]); bh=bvh(cabeca); O.remove(cabeca)
from scipy.ndimage import gaussian_filter, gaussian_filter1d
NX,NZ=260,340; xs=np.linspace(-.080,.080,NX); zs=np.linspace(1.498,1.712,NZ); Y=np.full((NZ,NX),np.nan)
for j,z in enumerate(zs):
    for i,x in enumerate(xs):
        h=bh.ray_cast(Vector((x,-1,z)),Vector((0,1,0)))[0]
        if h and h.y<-.02: Y[j,i]=h.y
for j in range(NZ):
    ok=~np.isnan(Y[j]); Y[j]=np.interp(xs,xs[ok],Y[j][ok]) if ok.any() else np.nan
ok=~np.isnan(Y[:,0]); 
for i in range(NX): Y[:,i]=np.interp(zs,zs[ok],Y[ok,i])
XX,ZZ=np.meshgrid(xs,zs); ax=np.abs(XX); ex,ez=.0315,1.627
olho=np.exp(-(((ax-ex)/.020)**2+((ZZ-ez)/.015)**2)); base=gaussian_filter(Y,3.2); lis=gaussian_filter(Y,9); w=np.clip(np.exp(-(((ax-ex)/.024)**2+((ZZ-ez-.004)/.018)**2))*1.3,0,1); Y=base*(1-w)+lis*w; Y=Y-.0045
Y-=.0035*np.exp(-((ZZ-(1.651+.010*S(ax*42)))/.0045)**2)*np.exp(-((ax-.036)/.022)**4)  # sobrancelha
Y-=.0018*np.exp(-(((ax-.043)/.014)**2+((ZZ-1.592)/.012)**2))
def linha(pts,l): # distância a uma polilinha no plano da frente
    d=np.full(XX.shape,9.); 
    for a,b in zip(pts[:-1],pts[1:]): a=np.array(a);b=np.array(b); v=b-a; t=np.clip(((ax-a[0])*v[0]+(ZZ-a[1])*v[1])/(v@v+1e-12),0,1); d=np.minimum(d,np.hypot(ax-a[0]-t*v[0],ZZ-a[1]-t*v[1]))
    return np.clip(1-(d/l)**2,0,1)
esp=lambda cx,cz,r,a0,n,sg=1:[(cx+Cc(a0+sg*t*n*2*pi)*r*(1-t*.86),cz+S(a0+sg*t*n*2*pi)*r*(1-t*.86)) for t in np.linspace(0,1,54)]
eli=[(ex+Cc(a)*.0232+.001,ez+S(a)*.0132*(1+.12*Cc(a))) for a in np.linspace(0,2*pi,60)]
or_=np.zeros_like(XX)
for p,l in ((eli,.0013),(esp(.050,1.664,.0125,2.6,1.6),.0013),(esp(.0245,1.6735,.0105,-.6,1.5,-1),.0012),(esp(.056,1.5985,.0105,1.9,1.6,-1),.0012),(esp(.0445,1.5755,.0075,1.2,1.4),.001),([(.0,1.700),(.0055,1.684),(.0,1.662),],.0013),([(.0,1.655),(.004,1.648),(.0,1.632)],.001),([(.010,1.668),(.022,1.659),(.040,1.655),(.058,1.647)],.0012),([(.054,1.620),(.0585,1.607)],.0011),([(ex,1.6125),(ex-.001,1.600),(ex,1.585)],.0011)): or_=np.maximum(or_,linha(p,l))
for (px,pz) in ((ex,1.581),(ex+.0005,1.574),(.0,1.690),(.013,1.690),(.034,1.688),(.062,1.640)): or_=np.maximum(or_,np.clip(1.25-((np.hypot(ax-px,ZZ-pz))/.0021)**2,0,1))
# contorno: oval que afina no queixo
ZC=1.6045; bz=np.where(ZZ>ZC,.0935,.093); ex_=np.where(ZZ>ZC,2.25,2.05); wid=.0705*(1-np.clip((ZC-ZZ)/.093,0,1)**2*.20); D=(ax/wid)**ex_+(np.abs(ZZ-ZC)/bz)**ex_
borda=np.clip(1-((D-.945)/.05)**2,0,1); or_=np.maximum(or_,borda); Y-=.0011*or_
bur=((ax-ex)/(.0188))**2+((ZZ-ez-.0010+(-.0022)*(ax-ex)/.0188*-1)/.0088)**2<1
nar=(((ax-.0065)/.0026)**2+((ZZ-1.5775)/.0018)**2)<1
v=np.c_[XX.ravel(),Y.ravel(),ZZ.ravel()]; f=[]; fo=(D<1)&~bur&~nar
for j in range(NZ-1):
    for i in range(NX-1):
        if fo[j,i] and fo[j,i+1] and fo[j+1,i] and fo[j+1,i+1]: a=j*NX+i; f.append((a,a+1,a+NX+1,a+NX))
usa=sorted({i for q_ in f for i in q_}); mp={a:i for i,a in enumerate(usa)}; me=bpy.data.meshes.new('mascara'); me.from_pydata(cab(v[usa]).tolist(),[],[[mp[i] for i in q_] for q_ in f]); at=me.attributes.new('ouro','FLOAT','POINT'); at.data.foreach_set('value',or_.ravel()[usa].astype(np.float32)); masc=O.new('mascara',me); sc.collection.objects.link(masc); [setattr(p,'use_smooth',True) for p in me.polygons]
bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.smooth_vert(bm,verts=[x for x in bm.verts if x.is_boundary],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True); [bmesh.ops.smooth_vert(bm,verts=[x for x in bm.verts if x.is_boundary],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True) for _ in range(5)]; bm.to_mesh(me); bm.free()
fora=(Q@np.array([0,-1,0])); s=np.sign(np.mean([np.dot(p.normal,fora) for p in me.polygons])); 
if s<0: me.flip_normals()
solid(masc,.0026,-1)
# cabelo penteado para trás
tz=[0,.5,.9,1.12,1.32,1.75,2.05,2.5,pi]; zz_=[1.690,1.694,1.672,1.612,1.655,1.655,1.588,1.546,1.538]; hc=np.array([0,-.052,1.640])
rg=np.random.default_rng(3); n1=gaussian_filter1d(rg.normal(size=170),.8,mode='wrap'); n2=gaussian_filter1d(rg.normal(size=170),3,mode='wrap'); n1/=n1.std(); n2/=n2.std(); amo=lambda a,x: np.interp(x%1,np.linspace(0,1,170),a)
def fh(u,v):
    t=(u-.5)*2*pi; zm=np.interp(abs(t),tz,zz_); lim=np.arctan2(zm-hc[2],.085); fi=pi/2-(pi/2-lim)*v; d=np.array([S(t)*Cc(fi),-Cc(t)*Cc(fi),S(fi)]); h=bh.ray_cast(Vector(hc+d*.4),Vector(-d))[0]; p=np.array(h) if h else hc+d*.1; lado=abs(d[0])**2; g=p[0]*(1-lado)*3.1+lado*(p[2]+.45*p[1])*3.1+.02*S(p[1]*22); e=.0012+.0115*np.clip((1-v)/.16,0,1)**.55*(1+.35*Cc(t)*(fi<1.1)); uvc.append((g*3,p[1]*3+p[2]*.6)); return p+d*(e+(.0011*amo(n1,g+.3)+.0016*amo(n2,g+.1))*np.clip((1-v)/.1,0.2,1))
uvc=[]; cabelo=grade('cabelo',fh,420,130); uvd=cabelo.data.uv_layers['uv'].data
for l in cabelo.data.loops: uvd[l.index].uv=uvc[l.vertex_index]
setco(cabelo,cab(co(cabelo)))
_c=co(cabelo).mean(0); print('cabelo para fora',round(np.mean([np.dot(np.array(p.normal),np.array(p.center)-_c)>0 for p in cabelo.data.polygons]),2))
if np.mean([np.dot(np.array(p.normal),np.array(p.center)-_c)>0 for p in cabelo.data.polygons])<.5: cabelo.data.flip_normals()
# pele que aparece e olhos
pele=O['pele'] if 'pele' in O else None
ei=lambda n: np.unique(np.concatenate([F[k] for k in range(len(F)) if G[k]==n])); olhos=[]
for n in ('helper-l-eye','helper-r-eye'):
    p=P[ei(n)].mean(0); o=bola('olho',(0,0,0),.0132,(1,1,1),48); a=co(o)@np.array(Vector((0,0,1)).rotation_difference(Vector((0,-1,0))).to_matrix()).T; olh=np.array([-.02,-.99,.03]); q=np.array(Vector((0,-1,0)).rotation_difference(Vector(olh)).to_matrix()); setco(o,a@q.T+p+Q@np.array([0,-.0008,0])); olhos.append(o)
olhos=junte('olhos',olhos)
pele=peca('pele',[k for k in body if C(k)[2]>1.44 and abs(C(k)[0])<.13]); mod(pele,'SUBSURF',levels=1); aplica(pele)
ouro=junte('ouro',ouro); rubi=junte('rubi',rubi); O.remove(O['corpo'])
MT=dict(calca=mat('calca',(.016,.016,.02),.8),colete=mat('brocado',(.20,.008,.016),.5),casaco=la,aba=la,lapela=mat('cetim',(.022,.02,.026),.3),camisa=mat('linho',(.80,.76,.68),.7),ouro=of,rubi=mat('rubi',(.4,.0,.02),.08),luva=mat('couro',(.03,.018,.016),.42),bota=mat('bota',(.02,.016,.015),.3),mascara=mat('porcelana',(.78,.70,.58),.22),cabelo=mat('cabelo',(.022,.014,.01),.35),rosa=mat('rosa',(.45,.01,.02),.5),olhos=mat('olhos',(.8,.78,.74),.05),pele=mat('pele',(.50,.32,.24),.5))
for n,m in MT.items(): O[n].data.materials.clear(); O[n].data.materials.append(m)
me=O['mascara'].data; me.materials.append(of); at=np.empty(len(me.vertices),np.float32); me.attributes['ouro'].data.foreach_get('value',at)
for p in me.polygons:
    if at[list(p.vertices)].mean()>.35: p.material_index=1
solid(O['aba'],.003,0); 
bpy.ops.wm.save_as_mainfile(filepath='/tmp/r2.blend')
for o in O: 
    if o.type=='MESH': print(o.name,len(o.data.polygons),end='; ')
print('fim')

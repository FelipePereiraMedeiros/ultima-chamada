import sys; sys.argv=['x']; 
import bpy, bmesh, numpy as np, math, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
OUT='/home/claude/realista/jogo'
S,C,pi=math.sin,math.cos,math.pi
bpy.ops.wm.open_mainfile(filepath='/tmp/r3.blend'); masc=bpy.data.objects['mascara_l']; masc_v=np.array([v.co for v in masc.data.vertices]); masc.data.calc_loop_triangles(); masc_t=[(list(t.vertices),masc.data.materials[t.material_index].name) for t in masc.data.loop_triangles]
class Peca:
    def __init__(s,nome): s.n=nome; s.V=[]; s.F=[]; s.M=[]; s.U=[]; s.S=[]
    def add(s,v,f,m,uv=None,liso=False):
        b=len(s.V); s.V+= [tuple(map(float,a)) for a in v]; 
        for q in f: s.F.append([a+b for a in q]); s.M.append(m); s.U.append([uv[a] for a in q] if uv is not None else None); s.S.append(liso)
    def grade(s,f,nu,nv,m,liso=True,uv=False,vira=False):
        v=[f(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)]; F=[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]
        if vira: F=[q[::-1] for q in F]
        s.add(v,F,m,[uv(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)] if uv else None,liso)
    def caixa(s,a,b,m,ch=0):
        x0,y0,z0=a;x1,y1,z1=b
        if ch==0: s.add([(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m); return
        bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); 
        for v in bm.verts: v.co=Vector(((x0+x1)/2+v.co.x*(x1-x0),(y0+y1)/2+v.co.y*(y1-y0),(z0+z1)/2+v.co.z*(z1-z0)))
        bmesh.ops.bevel(bm,geom=bm.edges[:],offset=ch,segments=2,affect='EDGES'); bm.verts.index_update(); s.add([v.co for v in bm.verts],[[v.index for v in f.verts] for f in bm.faces],m); bm.free()
    def perfil(s,pts,x0,x1,m,liso=False): # pts (y,z) de baixo para cima, visto de -y
        n=len(pts); v=[(x0,*p) for p in pts]+[(x1,*p) for p in pts]; s.add(v,[(i,i+n,i+n+1,i+1) for i in range(n-1)],m,None,liso)
    def moldura(s,r,ps,m,mf=None): # anéis (recuo, y)
        x0,z0,x1,z1=r; v=[]; f=[]
        for d,y in ps: v+=[(x0+d,y,z0+d),(x1-d,y,z0+d),(x1-d,y,z1-d),(x0+d,y,z1-d)]
        for k in range(len(ps)-1):
            for i in range(4): a=k*4+i;b=k*4+(i+1)%4; f.append((a,b,b+4,a+4))
        s.add(v,f,m); 
        if mf: s.add(v[-4:],[(0,1,2,3)],mf)
    def torno(s,pts,cx,cy,m,n=28,f=None): # pts (r,z)
        k=len(pts); s.grade(lambda u,v:(lambda r,z:(cx+C(u*2*pi)*r*(f(u) if f else 1),cy+S(u*2*pi)*r*(f(u) if f else 1),z))(np.interp(v*(k-1),range(k),[p[0] for p in pts]),np.interp(v*(k-1),range(k),[p[1] for p in pts])),n,k-1,m)
    def tubo(s,P,r,m,n=8):
        P=[Vector(p) for p in P]; k=len(P); v=[]; ref=Vector((0,0,1))
        for i,p in enumerate(P):
            t=(P[min(i+1,k-1)]-P[max(i-1,0)]).normalized(); a=t.cross(ref); a=a if a.length>.05 else t.cross(Vector((1,0,0))); a.normalize(); b=t.cross(a); q=r[i] if hasattr(r,'__len__') else r; v+=[p+a*C(j/n*2*pi)*q+b*S(j/n*2*pi)*q for j in range(n)]
        s.add(v,[(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for i in range(k-1) for j in range(n)]+[tuple(range(n)),tuple((k-1)*n+j for j in range(n))[::-1]],m,None,True)
    def fim(s,ocl=(),raios=40,alc=.7):
        V=np.array(s.V); tri=[]; 
        for q,m,u,l in zip(s.F,s.M,s.U,s.S):
            for i in range(1,len(q)-1):
                a=V[q[0]];b=V[q[i]];c=V[q[i+1]]; n=np.cross(b-a,c-a); L=np.linalg.norm(n)
                if L<1e-12: continue
                tri.append((q[0],q[i],q[i+1],m,n/L,(u[0],u[i],u[i+1]) if u else None,l,L))
        acc={}; 
        for t in tri:
            if t[6]:
                for i in t[:3]: k=tuple(np.round(V[i],4)); acc[k]=acc.get(k,0)+t[4]*t[7]
        bt=BVHTree.FromPolygons([tuple(v) for v in V],[t[:3] for t in tri]); P=[];N=[];D=[];mp={};grp={}
        for t in tri:
            k=int(np.argmax(np.abs(t[4])))
            for j,i in enumerate(t[:3]):
                p=V[i]; n=acc[tuple(np.round(p,4))] if t[6] else t[4]; n=n/(np.linalg.norm(n)+1e-12); uv=t[5][j] if t[5] else ((p[1],p[2]),(p[0],p[2]),(p[0],p[1]))[k]; key=(i,*np.round(n,2),*np.round(uv,4)); q=mp.get(key)
                if q is None: q=mp[key]=len(P); P.append(p); N.append(n); D.append(uv)
                grp.setdefault(t[3],[]).append(q)
        rg=np.random.default_rng(1); d=rg.normal(size=(raios,3)); d/=np.linalg.norm(d,axis=1)[:,None]; A=[]
        for p,n in zip(P,N):
            q=d+n*1.02; q/=np.linalg.norm(q,axis=1)[:,None]; o=Vector(p+n*.004); h=0
            for r in q:
                x=bt.ray_cast(o,Vector(r),alc)
                if x[0] and np.dot(x[1],r)<0: h+=1-(x[3]/alc)**.7
            A.append(1-h/raios)
        P=np.array(P);N=np.array(N);D=np.array(D,np.float32); X=np.c_[P[:,0],P[:,2],-P[:,1]]; Y=np.c_[N[:,0],N[:,2],-N[:,1]]; idx=np.concatenate([np.array(g,np.uint32) for g in grp.values()]); gs=[];c=0
        for m,g in grp.items(): gs.append([m,c,len(g)]); c+=len(g)
        lo,hi=X.min(0),X.max(0); nv=len(X); q=np.round((X-lo)/np.maximum(hi-lo,1e-6)*65535).astype('<u2'); a=np.round(np.clip(A,0,1)*np.array(65535)).astype('<u2'); n=np.round(Y*127).astype('i1')
        open(f'{OUT}/{s.n}.bin','wb').write(b''.join([np.c_[q,a].tobytes(),np.c_[n,np.zeros(nv,'i1')].tobytes(),np.zeros((nv,2),'<u2').tobytes(),D.astype('<f4').tobytes(),idx.astype('<u4').tobytes()]))
        json.dump(dict(nv=nv,ni=len(idx),lo=lo.tolist(),hi=hi.tolist(),grupos=gs,ao=1),open(f'{OUT}/{s.n}.json','w')); print(s.n,'tri',len(idx)//3,'v',nv,flush=True)
MAD,ORO,DAM='nogueira','folha','damasco'
def comum(p,L=4.0):
    p.perfil([(-.075,0),(-.075,.15),(-.06,.165),(-.06,.185),(-.045,.2),(-.03,.205)],0,L,MAD)
    n=2; w=L/n; p.add([(0,-.03,.2),(L,-.03,.2),(L,-.03,1.06),(0,-.03,1.06)],[],MAD)
    for i in range(n):
        r=(i*w+.13,.30,(i+1)*w-.13,.965); x0,z0,x1,z1=i*w,.2,(i+1)*w,1.06
        a=[(x0,-.03,z0),(x1,-.03,z0),(x1,-.03,z1),(x0,-.03,z1),(r[0],-.03,r[1]),(r[2],-.03,r[1]),(r[2],-.03,r[3]),(r[0],-.03,r[3])]; p.add(a,[(j,(j+1)%4,(j+1)%4+4,j+4) for j in range(4)],MAD)
        p.moldura(r,[(0,-.03),(.004,-.046),(.014,-.05),(.024,-.044),(.030,-.026),(.040,-.012),(.052,-.012),(.056,-.018),(.105,-.034),(.112,-.030),(.118,-.034)],MAD,MAD)
        p.moldura((r[0]+.026,r[1]+.026,r[2]-.026,r[3]-.026),[(0,-.022),(.003,-.034),(.010,-.036),(.015,-.028),(.016,-.010)],ORO)
    p.perfil([(-.03,1.06),(-.05,1.07),(-.056,1.085),(-.05,1.10),(-.066,1.108),(-.082,1.125),(-.086,1.142),(-.078,1.158),(-.06,1.168),(-.02,1.172),(0,1.172)],0,L,ORO,True)
    p.perfil([(0,3.10),(-.03,3.105),(-.036,3.125),(-.026,3.14),(-.026,3.27),(-.04,3.28),(-.045,3.30),(-.06,3.305),(-.06,3.365),(-.10,3.375),(-.13,3.40),(-.155,3.44),(-.17,3.485),(-.20,3.49),(-.20,3.53),(-.225,3.545),(-.235,3.575),(-.235,3.62),(0,3.62)],0,L,ORO)
    m=int(L/.1)
    for i in range(m): p.caixa((i*L/m+.02,-.098,3.312),(i*L/m+.078,-.058,3.366),ORO)
    for i in range(int(L/.4)): # friso: palmetas
        cx=.2+i*.4
        for a in range(-3,4):
            t=a*.42; l=.092-.008*abs(a); p.grade(lambda u,v:(cx+S(t)*l*v+C(t)*(u-.5)*.026*S(pi*min(1,v*.9+.12)),-.027-.013*S(pi*u)*(1-v*.4),3.152+C(t)*l*v-S(t)*(u-.5)*.026),4,6,ORO,vira=False)
        p.tubo([(cx-.2,-.032,3.152),(cx-.1,-.034,3.166),(cx,-.034,3.150),(cx+.1,-.034,3.166),(cx+.2,-.032,3.152)],.006,ORO,6)
def parede():
    p=Peca('parede'); comum(p); p.add([(0,0,1.172),(4,0,1.172),(4,0,3.1),(0,0,3.1)],[(0,1,2,3)],DAM); q=[(0,0),(.004,-.018),(.014,-.024),(.022,-.018),(.026,-.030),(.036,-.032),(.044,-.02),(.048,0)]
    for a,b in ((.2,1.12),(1.27,2.73),(2.88,3.8)): p.moldura((a,1.33,b,2.95),q,ORO)
    # cantos rebuscados no painel do meio
    for sx in (-1,1):
        for sz in (-1,1):
            cx,cz=2+sx*.66,2.14+sz*.74; e=[(cx+sx*(.0-.085*(1-t*.8)*C(t*8)),-.03,cz+sz*(-.02-.085*(1-t*.8)*S(t*8))) for t in np.linspace(0,1,26)]; p.tubo(e,[.012-.006*t for t in np.linspace(0,1,26)],ORO,7); p.torno([(0.001,0),(.02,.004),(.0,.018)],0,0,ORO,8) if 0 else None
    p.fim()
def janela():
    p=Peca('janela'); comum(p); x0,x1,z0,z1=1.4,2.6,1.38,2.98
    for a,b,c,d in ((0,1.172,x0,3.1),(x1,1.172,4,3.1),(x0,1.172,x1,z0),(x0,z1,x1,3.1)): p.add([(a,0,b),(c,0,b),(c,0,d),(a,0,d)],[(0,1,2,3)],DAM)
    p.moldura((x0-.13,z0-.13,x1+.13,z1+.10),[(0,0),(.006,-.03),(.02,-.045),(.035,-.04),(.045,-.028),(.075,-.028),(.085,-.05),(.10,-.056),(.115,-.05),(.13,-.02),(.13,.22)],ORO); p.moldura((x0,z0,x1,z1),[(0,.17),(.05,.17),(.055,.19),(.06,.21)],MAD)
    p.add([(x0,.215,z0),(x1,.215,z0),(x1,.215,z1),(x0,.215,z1)],[(0,1,2,3)],'vidro',[(0,0),(1,0),(1,1),(0,1)]); p.caixa((1.982,.175,z0),(2.018,.21,z1),MAD,.004)
    for i in (1,2,3): z=z0+(z1-z0)*i/4; p.caixa((x0,.18,z-.012),(x1,.205,z+.012),MAD,.003)
    p.caixa((x0-.17,-.11,z0-.17),(x1+.17,.0,z0-.125),MAD,.008)
    # cortinas presas, sanefa e franja
    for s in (-1,1):
        def f(u,v):
            z=3.02-1.82*v; ap=math.exp(-((z-1.72)/.34)**2); larg=.52-.28*ap+.02*S(v*9); fora=2+s*1.02; x=fora-s*u*larg+ s*.0; pg=S(u*2*pi*6.5+1.2*S(v*3)); return (x,-.085-.045*pg*(1-.35*ap)-.03*S(u*pi)-.012*S(u*2*pi*15+v*4)*v-.02*ap,z)
        p.grade(f,110,46,'veludo',vira=(s>0),uv=lambda u,v:(u*.9,v*1.8)); p.tubo([(2+s*1.03,-.03,1.74),(2+s*.98,-.17,1.72),(2+s*.86,-.185,1.70),(2+s*.77,-.13,1.73),(2+s*.75,-.04,1.76)],.017,ORO,8); p.torno([(.001,1.44),(.022,1.445),(.03,1.52),(.018,1.60),(.026,1.63),(.012,1.66)],2+s*.97,-.18,ORO,12)
    p.tubo([(.86,-.10,3.045),(3.14,-.10,3.045)],.022,ORO,12)
    def g(u,v): k=(u*3)%1; x=.88+2.24*u; h=.10+.22*S(k*pi)**.8; return (x,-.15-.035*S(k*pi)*S(v*pi*3.2)-.012*S(u*2*pi*24)*(1-v),3.075-h*v)
    p.grade(g,96,14,'veludo',vira=False,uv=lambda u,v:(u*2.3,v*.4))
    for i in range(96): u=(i+.5)/96; a=g(u,1.0); p.add([(a[0]-.0095,a[1],a[2]),(a[0]+.0095,a[1],a[2]),(a[0]+.007,a[1]-.004,a[2]-.055),(a[0]-.007,a[1]-.004,a[2]-.055)],[(0,1,2,3),(3,2,1,0)],ORO)
    p.fim()
def coluna():
    p=Peca('coluna'); p.caixa((-.40,-.40,0),(.40,.40,.62),MAD,.012); p.caixa((-.45,-.45,0),(.45,.45,.12),MAD,.015); p.caixa((-.44,-.44,.60),(.44,.44,.68),ORO,.014)
    for r in range(4):
        a=r*pi/2; q=Peca('x'); q.moldura((-.28,.2,.28,.53),[(0,-.401),(.006,-.415),(.018,-.417),(.026,-.404),(.034,-.396),(.06,-.396),(.09,-.408)],ORO,MAD); p.add([(v[0]*C(a)-v[1]*S(a),v[0]*S(a)+v[1]*C(a),v[2]) for v in q.V],q.F[:-1],ORO); p.add([(v[0]*C(a)-v[1]*S(a),v[0]*S(a)+v[1]*C(a),v[2]) for v in q.V],q.F[-1:],MAD)
    p.torno([(.36,.68),(.375,.70),(.375,.73),(.355,.75),(.325,.755),(.315,.775),(.325,.795),(.345,.805),(.34,.835),(.31,.845),(.295,.86)],0,0,ORO,40)
    nf=20; p.grade(lambda u,v:(lambda r:(C(u*2*pi)*r,S(u*2*pi)*r,.86+1.72*v))((.285-.035*v**1.5)*(1-.055*abs(S(u*nf*pi))**.7*(1 if .03<v<.97 else 0))),nf*8,8,'coluna',uv=lambda u,v:(u*1.8,v*1.72))
    p.torno([(.255,2.575),(.285,2.58),(.292,2.60),(.275,2.62),(.25,2.625),(.245,2.66),(.25,2.74),(.275,2.84),(.33,2.93)],0,0,ORO,32)
    for fil,(n,h,z,r,a0) in enumerate(((8,.155,2.63,.252,0),(8,.235,2.65,.258,pi/8))):
        for i in range(n):
            a=a0+i/n*2*pi
            def lf(u,v): w=.088*(S(min(1,v*.86+.2)*pi)**.7)*(1+.22*abs(S(v*pi*5)))*(1-.25*v); s=(u-.5)*2; o=.012+.05*v**2+.055*max(0,v-.72)/.28; zz=z+h*(v if v<.8 else .8+.2*S((v-.8)/.2*pi/2)-.45*((v-.8)/.2)**2*.35); R=r+o+.012*(1-abs(s))**2+.012*abs(s)**2; t=a+s*w/R; return (C(t)*R,S(t)*R,zz)
            p.grade(lf,8,14,ORO)
    for i in range(4):
        a=i*pi/2+pi/4
        for sg in (-1,1): e=[]; [e.append((C(a+sg*.10*(1-t*.6))*(.36+.05*C(t*11)*(1-t*.85)),S(a+sg*.10*(1-t*.6))*(.36+.05*C(t*11)*(1-t*.85)),2.885+.05*S(t*11)*(1-t*.85))) for t in np.linspace(0,1,24)]; p.tubo(e,[.014-.006*t for t in np.linspace(0,1,24)],ORO,7)
    p.caixa((-.37,-.37,2.935),(.37,.37,3.0),ORO,.014); p.fim()
def viga():
    p=Peca('viga') # entablamento entre colunas, ao longo de x, com faces dos dois lados
    pr=[(0,3.0),(-.27,3.0),(-.27,3.12),(-.285,3.125),(-.285,3.25),(-.30,3.26),(-.305,3.28),(-.29,3.295),(-.29,3.40),(-.33,3.42),(-.36,3.46),(-.375,3.50),(-.41,3.505),(-.41,3.56),(-.43,3.62),(0,3.62)]
    p.perfil(pr[:9],0,4,ORO); p.perfil(pr[8:],0,4,ORO); q=[(-a,b) for a,b in pr][::-1]; p.perfil(q,0,4,ORO)
    for i in range(40):
        for s in (-1,1): a,b=sorted((s*.29,s*.33)); p.caixa((i*.1+.02,a,3.345),(i*.1+.078,b,3.40),ORO)
    p.fim(alc=.4)
def teto():
    p=Peca('teto'); L=4; z=3.62
    for x in (0,2): p.moldura((x,-2,x+2,2),[(0,z)],MAD) if 0 else None
    n=(2,2)
    for i in range(2):
        for j in range(2):
            x0,y0=i*2.0,-2+j*2.0; r=(x0,y0,x0+2,y0+2)
            ps=[(0,3.50),(.13,3.50),(.14,3.52),(.155,3.53),(.165,3.56),(.20,3.58),(.215,3.60),(.215,3.70),(.25,3.72),(.27,3.75)]; v=[];f=[]
            for d,h in ps: v+=[(r[0]+d,r[1]+d,h),(r[2]-d,r[1]+d,h),(r[2]-d,r[3]-d,h),(r[0]+d,r[3]-d,h)]
            for k in range(len(ps)-1):
                for q in range(4): a=k*4+q;b=k*4+(q+1)%4; f.append(((a+4,b+4,b,a),MAD if k<1 or k>5 else ORO))
            for m in (MAD,ORO): p.add(v,[q for q,mm in f if mm==m],m)
            p.add(v[-4:],[(3,2,1,0)],MAD); cx,cy=x0+1,y0+1
            for k in range(12):
                for (l,w,h) in ((.36,.10,.0),(.22,.075,-.03)):
                    a=k/12*2*pi+(.26 if h else 0); p.grade(lambda u,v:(cx+C(a)*l*v-S(a)*(u-.5)*w*S(pi*min(1,v*.88+.1)),cy+S(a)*l*v+C(a)*(u-.5)*w*S(pi*min(1,v*.88+.1)),3.74+h-.05*S(v*pi*.9)-.02*S(u*pi)),5,8,ORO,vira=True)
            p.torno([(.001,3.655),(.045,3.665),(.06,3.70),(.05,3.74)],cx,cy,ORO,16)
    p.fim(alc=.5)
def arandela():
    p=Peca('arandela'); p.grade(lambda u,v:(C(u*2*pi)*.075*S(pi*.5*(1-v))*(1+.08*C(u*10*pi)),-.012-.03*S(v*pi*.5),S(u*2*pi)*.15*S(pi*.5*(1-v))*(1+.08*C(u*10*pi))),40,8,ORO,vira=True); p.torno([(.001,-.24),(.012,-.225),(.02,-.19),(.03,-.17),(.018,-.13),(.026,-.10)],0,-.05,ORO,14)
    for k,(dx,dy,h) in enumerate(((-.19,-.13,.10),(0,-.20,.15),(.19,-.13,.10))):
        P=[(0,-.04,-.06),(dx*.35,-.04+dy*.55,-.135),(dx*.85,dy*.98,-.10),(dx*1.02,dy*1.02,-.02),(dx,dy,h-.055)]; t=np.linspace(0,1,22); q=[tuple(np.interp(t_*4,range(5),[a[i] for a in P]) for i in range(3)) for t_ in t]; q=np.array(q); 
        for _ in range(3): q[1:-1]=(q[:-2]+q[2:]+2*q[1:-1])/4
        p.tubo([tuple(a) for a in q],[.011-.003*a for a in t],ORO,9); p.tubo([(dx*.5+S(a)*.028*(1-a/9),dy*.62,-.05+C(a)*.028*(1-a/9)) for a in np.linspace(0,8,22)],.005,ORO,6)
        p.torno([(.001,h-.06),(.014,h-.055),(.02,h-.035),(.048,h-.02),(.054,h-.012),(.05,h-.006),(.022,h-.008),(.018,h+.02),(.0165,h+.022)],dx,dy,ORO,18)
        alt=.115-.02*k%2*.0-.018*(k==0); p.torno([(.0155,h),(.0155,h+alt),(.0175,h+alt+.004),(.0145,h+alt+.007),(.009,h+alt+.002),(.001,h+alt+.001)],dx,dy,'cera',14)
        for a,l in ((.6,.05),(2.4,.075),(4.2,.035)): p.tubo([(dx+C(a)*.0155,dy+S(a)*.0155,h+alt+.003),(dx+C(a)*.0172,dy+S(a)*.0172,h+alt-l*.6),(dx+C(a)*.0168,dy+S(a)*.0168,h+alt-l)],[.0035,.003,.0045],'cera',6)
        p.tubo([(dx,dy,h+alt),(dx+.002,dy,h+alt+.012)],.0014,'pavio',5)
    p.fim(alc=.25)
def quadro():
    p=Peca('quadro'); a=np.linspace(0,2*pi,49); ps=[(.30,.41,0),(.31,.42,-.03),(.30,.41,-.05),(.275,.385,-.045),(.265,.375,-.03),(.25,.36,-.03),(.24,.35,-.045),(.225,.335,-.045),(.215,.325,-.025),(.21,.32,-.012)]
    k=len(ps); p.grade(lambda u,v:(lambda q:(C(u*2*pi)*q[0],q[2],S(u*2*pi)*q[1]))([np.interp(v*(k-1),range(k),[b[i] for b in ps]) for i in range(3)]),56,k-1,ORO,vira=True); p.add([(0,-.013,0)]+[(C(t)*.212,-.013,S(t)*.322) for t in a[:-1]],[(0,i+1,(i+1)%48+1) for i in range(48)],'veludo')
    for i in range(28): t=i/28*2*pi; p.torno([(.001,0)],0,0,ORO,3) if 0 else p.grade(lambda u,v:(C(t)*.2875+C(u*2*pi)*S(v*pi/2)*.012,-.047-.010*C(v*pi/2),S(t)*.3975+S(u*2*pi)*S(v*pi/2)*.012),8,3,ORO)
    # leva a máscara do Fantasma para a frente do quadro
    c=masc_v.mean(0); q=masc_v-c; u_,_,vt=np.linalg.svd(q[::9],full_matrices=False); f=np.array([-.02,-.99,.05]); ang=.0
    Rz=np.array(Vector((.0,0,1)).rotation_difference(Vector((0,0,1))).to_matrix()); q=q*1.75; v=[(a[0],a[1]-.13,a[2]) for a in q]
    for nm,d in (('porcelana2',[t for t,m in masc_t if m=='porcelana']),(ORO,[t for t,m in masc_t if m!='porcelana'])): p.add(v,d,nm,None,True)
    p.fim(alc=.2)
def tapete():
    p=Peca('tapete'); f=lambda u,v:(4*u,(v-.5)*1.7,.012+.006*S(u*2*pi)*S(v*pi*2)+.004*S(u*4*pi+v*5)-.008*(1 if v in (0,1) else 0)); p.grade(f,40,20,'tapete',uv=lambda u,v:(v,u*4/1.7)); p.fim(alc=.05,raios=4)
if __name__=='__main__':
    for f in (parede,janela,coluna,viga,teto,arandela,quadro,tapete): f()

"""A capela do castelo: parede de blocos com janela ogival, piso, colunas, cortinas, castical. Serve de camara da esposa e, anos depois, de sala de jantar."""
from palco import *
def castelo(janela=(0,1.05,2.25,.92),fundo=-2.5,meia=3.1,alt=4.2,lua=1.,quente=False):
    """janela: centro x, peitoril, altura da imposta, meia largura"""
    P=pedra('parede',(.20,.205,.215),1.35); T=pedra('claro',(.30,.29,.275),1.25,.8); C=pedra('chao',(.13,.13,.14),1.5,.62)
    x0,yp,yi,w=janela; R=2*w; yt=yi+math.sqrt(R*R-w*w)                                       # ogiva: dois arcos de raio 2w
    def dentro(x,y,f=0.):
        x=abs(x-x0); 
        if y<yp-f: return False
        if y<yi: return x<w+f
        return math.hypot(x+w,y-yi)<R+f
    rr=random.Random(4); y=0; l=0
    while y<alt:
        h=rr.uniform(.24,.33); x=-meia-rr.uniform(0,.3)
        while x<meia:
            b=rr.uniform(.36,.68)
            if not (dentro(x+.04,y+h*.5,.02) and dentro(x+b-.04,y+h*.5,.02) and dentro(x+b/2,y+.03,.02) and dentro(x+b/2,y+h-.03,.02)):
                a,c=x,x+b
                if dentro(x+.04,y+h*.5,.02): 
                    while dentro(a,y+h*.5,.02) and a<c: a+=.02
                if dentro(c-.04,y+h*.5,.02):
                    while dentro(c,y+h*.5,.02) and c>a: c-=.02
                if c-a>.06 and not dentro((a+c)/2,y+h*.5,-.05): caixa('bloco',((a+c)/2,y+h/2,fundo-.25+rr.uniform(-.018,.018)),(c-a-.014,h-.014,.5),P,.022,ama=.008)
            x+=b
        y+=h
    caixa('junta',(0,alt/2,fundo-.42),(.01,.01,.01),P)
    # moldura e tracado
    pts=[(x0-w,yp+(yi-yp)*t) for t in np.linspace(0,1,6)[:-1]]+[(x0+w-R*math.cos(a),yi+R*math.sin(a)) for a in np.linspace(0,math.acos(w/R),8)]; pts+=[(2*x0-p[0],p[1]) for p in pts[::-1]][1:]
    def vara(L,r,z,m,fecha_=False,n=8):
        cu=bpy.data.curves.new('vara','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=3; sp=cu.splines.new('POLY'); sp.points.add(len(L)-1); [setattr(sp.points[i],'co',(*J(q[0],q[1],z),1)) for i,q in enumerate(L)]; sp.use_cyclic_u=fecha_; o=bpy.data.objects.new('vara',cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(m); return o
    for i in range(len(pts)-1):
        a,b=pts[i],pts[i+1]; m=((a[0]+b[0])/2,(a[1]+b[1])/2); L=math.hypot(b[0]-a[0],b[1]-a[1]); g=math.atan2(b[1]-a[1],b[0]-a[0]); o=caixa('moldura',(0,0,0),(L+.01,.17,.62),T,.02,ama=.006); o.rotation_euler=(0,-g,0); nx,ny=-math.sin(g),math.cos(g); o.location=J(m[0]+nx*.07,m[1]+ny*.07,fundo-.22)
    caixa('peitoril',(x0,yp-.06,fundo-.12),(2*w+.45,.13,.74),T,.025)
    ch=metal('chumbo',(.09,.09,.10),.5,.3); zj=fundo-.36
    for s in (-1,0,1): vara([(x0+s*w*.5,yp),(x0+s*w*.5,yi+(.95 if s==0 else .62)*w)],.022 if s==0 else .014,zj,T if s==0 else ch)
    for s in (-1,1): vara([(x0+s*w*.5+w*.5*math.cos(a)*.98,yi-.02+w*.62*math.sin(a)) for a in np.linspace(0,math.pi,18)],.022,zj,T)
    vara([(x0+.36*w*math.cos(a),yi+.98*w+.36*w*math.sin(a)) for a in np.linspace(0,2*math.pi,28)],.024,zj,T,True)
    for i in range(6): a=i/6*6.283; vara([(x0,yi+.98*w),(x0+.36*w*math.cos(a),yi+.98*w+.36*w*math.sin(a))],.010,zj,ch)
    for k in range(1,6): vara([(x0-w,yp+(yi-yp)*k/5),(x0+w,yp+(yi-yp)*k/5)],.007,zj,ch)
    # ceu e lua
    cm,n=material('ceu'); g=n('ShaderNodeTexCoord',saida=None).outputs['Object']; nv=n.ruido(g,.55,6.,.6,(1,1,2.2)); e=n('ShaderNodeEmission',Color=n.mist(n.faixa(nv,.35,.72),(.012,.022,.055,1),(.09,.13,.22,1)),Strength=1.1*lua); fecha(n,e); obj('ceu',[J(-9,-1,-9),J(9,-1,-9),J(9,10,-9),J(-9,10,-9)],[(0,1,2,3)],cm)
    lm,n=material('lua'); g=n('ShaderNodeTexCoord',saida=None).outputs['Object']; e=n('ShaderNodeEmission',Color=n.mist(n.faixa(n.ruido(g,1.7,5.,.6),.40,.65),(.80,.86,.95,1),(.45,.52,.66,1)),Strength=3.2*lua); fecha(n,e); o=torno('lua',[(0,-.75)]+[(.75*math.sin(a),-.75*math.cos(a)) for a in np.linspace(.1,3.04,14)]+[(0,.75)],lm,32,(-.55,4.0,-8.6))
    # piso
    for i in range(-7,8):
        for k in range(-5,9): caixa('laje',(i*.46+(.23 if k%2 else 0),-.05+rr.uniform(-.006,.006),k*.46),(.446,.1,.446),C,.014,rr.uniform(-.008,.008),ama=.004)
    # laterais: colunas em feixe
    for s in (-1,1):
        for z in (fundo+.35,fundo+2.75):
            X=s*(meia-.42); torno('base',[(0,0),(.34,0),(.34,.12),(.29,.17),(.29,.24),(.24,.30),(0,.30)],T,8,(X,0,z),False)
            for a in range(6): t=a/6*6.283; torno('fuste',[(.075,.28),(.072,alt*.72)],P,14,(X+.15*math.cos(t),0,z+.15*math.sin(t)))
            torno('capitel',[(0,0),(.21,0),(.23,.05),(.20,.08),(.30,.24),(.34,.28),(.34,.36),(0,.36)],T,12,(X,alt*.70,z))
            vara([(X,alt*.76),(X*.72,alt*.93),(X*.35,alt*1.05),(0,alt*1.09)],.075,z,P)
    for s in (-1,1):                                                                     # paredes dos lados
        y=0
        while y<alt+.3:
            h=rr.uniform(.30,.42); z=fundo-.3-rr.uniform(0,.3)
            while z<3.4: b=rr.uniform(.45,.80); caixa('bloco',(s*(meia+.22+rr.uniform(-.015,.015)),y+h/2,z+b/2),(.45,h-.014,b-.014),P,.022,ama=.008); z+=b
            y+=h
    return dict(vara=vara,pedra=P,claro=T)
def cortina(x,z,larg=.75,alto=3.3,cor=(.22,.02,.035),s=1,y0=.06,nome='cortina',cinta=.55):
    n,m=70,34; vs=[]
    for j in range(m):
        v=j/(m-1)
        for i in range(n):
            u=i/(n-1); ap=1-cinta*math.exp(-((v-.62)/.16)**2); vs.append(J(x+s*(u*larg*ap),alto-(alto-y0)*v,z+.055*math.sin(u*30+v*2.2)*(.4+.8*v)+.03*math.sin(u*11+v*5)))
    o=obj(nome,vs,[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(m-1) for i in range(n-1)],bpy.data.materials.get('veludo') or pano('veludo',cor),True); q=o.modifiers.new('e','SOLIDIFY'); q.thickness=.014; return o
def candelabro(x,z,h=1.25,acesa=None,sem=0,w=1.1,y=0.,ate=700):
    fe=bpy.data.materials.get('ferro') or metal('ferro',(.10,.095,.09),.45,.5); torno('pe',[(0,0),(.16,0),(.15,.025),(.06,.05),(.022,.10),(.018,h*.4),(.034,h*.43),(.018,h*.46),(.016,h*.9),(.04,h*.93),(.05,h*.97),(.05,h),(0,h)],fe,16,(x,y,z)); r=[]
    for i in range(5):
        a=i/5*6.283+sem; R=0 if i==4 else .17; a=i/4*6.283+sem*.7 if i<4 else 0; cx,cz=x+R*math.cos(a),z+R*math.sin(a); yy=y+h-(.10 if i<4 else 0)
        if i<4:
            cu=bpy.data.curves.new('br','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.009; sp=cu.splines.new('POLY'); L=[(x+R*t*math.cos(a),yy-.02-.09*math.sin(t*3.14),z+R*t*math.sin(a)) for t in np.linspace(0,1,10)]; sp.points.add(9); [setattr(sp.points[k],'co',(*J(q),1)) for k,q in enumerate(L)]; o=bpy.data.objects.new('br',cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(fe)
        torno('prato',[(0,-.02),(.022,-.02),(.040,.0),(.036,.004),(0,.0)],fe,14,(cx,yy,cz)); hv=random.Random(sem*9+i).uniform(.09,.17); r.append(vela((cx,yy,cz),hv,.017,None if acesa is None else (acesa+i*3 if acesa>1 else 1),w,sem*10+i+1,ate=ate))
    return r

"""peças do labirinto da Ópera: quinas, saída com cortina, recipientes, poltronas e o lustre caído"""
from opera import *
rn=np.random.default_rng(11); FER='ferro'
def gira(p,q,a,t=(0,0,0),e=1.,fl=None):
    """cola a peça q em p girada em z"""
    V=[(t[0]+e*(v[0]*C(a)-v[1]*S(a)),t[1]+e*(v[0]*S(a)+v[1]*C(a)),t[2]+e*v[2]) for v in q.V]; b=len(p.V); p.V+=V
    for f,m,u,l in zip(q.F,q.M,q.U,q.S): p.F.append([i+b for i in f]); p.M.append(m); p.U.append(u); p.S.append(l)
def pilar():
    p=Peca('pilar'); r=.27
    for h0,h1,d,m,c in ((0,.13,.06,MAD,.014),(.13,.20,.035,MAD,.012),(.20,1.06,.0,MAD,.01),(1.06,1.10,.02,ORO,.008),(1.10,1.17,.055,ORO,.014),(1.17,2.92,-.02,MAD,.012),(2.92,2.96,.015,ORO,.008),(2.96,3.10,.03,ORO,.014),(3.10,3.30,.02,ORO,.01),(3.30,3.42,.075,ORO,.02),(3.42,3.62,.13,ORO,.03)): p.caixa((-r-d,-r-d,h0),(r+d,r+d,h1),m,c)
    for k in range(4):
        q=Peca('x'); q.moldura((-.19,.30,.19,.97),[(0,-.271),(.006,-.286),(.018,-.288),(.028,-.272),(.05,-.262)],ORO); q.moldura((-.17,1.30,.17,2.80),[(0,-.251),(.006,-.268),(.018,-.270),(.028,-.254),(.045,-.244)],ORO,'damasco'); 
        for z in (3.20,): q.grade(lambda u,v:(C(u*2*pi)*.07*S(v*pi/2),-.292-.025*C(v*pi/2)*(1+.3*C(u*12*pi)),z+S(u*2*pi)*.07*S(v*pi/2)),24,5,ORO)
        gira(p,q,k*pi/2)
    p.fim(alc=.5)
def portal():
    p=Peca('portal')
    for s in (-1,1):
        c=2+s*1.72; p.caixa((c-.28,-.22,0),(c+.28,.22,.16),MAD,.014); p.caixa((c-.24,-.18,.16),(c+.24,.18,2.95),MAD,.012); p.caixa((c-.27,-.21,2.95),(c+.27,.21,3.10),ORO,.02)
        for y,a in ((-1,0),(1,pi)):
            q=Peca('x'); q.moldura((-.17,.30,.17,1.02),[(0,-.181),(.006,-.196),(.018,-.198),(.03,-.18),(.05,-.172)],ORO); q.moldura((-.17,1.16,.17,2.82),[(0,-.181),(.006,-.196),(.018,-.198),(.03,-.18),(.05,-.172)],ORO,'damasco'); gira(p,q,a,(c,0,0))
        # cortina aberta, presa por alamar
        def f(u,v):
            z=3.0-2.96*v; ap=math.exp(-((z-1.35)/.42)**2); larg=.74-.36*ap+.03*S(v*7); fora=2+s*1.50; pg=S(u*2*pi*7+1.2*S(v*3)); return (fora-s*u*larg,.0-.055*pg*(1-.35*ap)-.012*S(u*2*pi*17+v*4)*v,z)
        p.grade(f,120,60,'veludo',uv=lambda u,v:(u*1.2,v*2.9)); p.tubo([(2+s*1.52,-.09,1.40),(2+s*1.38,-.12,1.36),(2+s*1.2,-.10,1.34),(2+s*1.11,.0,1.36),(2+s*1.2,.10,1.34),(2+s*1.38,.12,1.36),(2+s*1.52,.09,1.40)],.020,ORO,8)
        p.torno([(.001,1.02),(.026,1.03),(.036,1.12),(.02,1.22),(.03,1.25),(.012,1.30)],2+s*1.36,-.13,ORO,12)
    p.caixa((0,-.20,3.10),(4,.20,3.36),MAD,.01); p.caixa((0,-.27,3.36),(4,.27,3.62),ORO,.03); p.tubo([(.5,0,3.03),(3.5,0,3.03)],.028,ORO,12)
    for y in (-1,1):
        for i in range(38): p.caixa((i*.105+.02,min(y*.20,y*.235),3.31),(i*.105+.075,max(y*.20,y*.235),3.36),ORO)
        def g(u,v,y=y): k=(u*4)%1; h=.14+.26*S(k*pi)**.8; return (.5+3*u,y*(.10+.05*S(k*pi)*S(v*pi*3.2)+.012*S(u*2*pi*30)*(1-v)),3.09-h*v)
        p.grade(g,120,14,'veludo',vira=y>0,uv=lambda u,v:(u*3,v*.4))
        for i in range(120): u=(i+.5)/120; a=g(u,1.0); p.add([(a[0]-.0105,a[1],a[2]),(a[0]+.0105,a[1],a[2]),(a[0]+.008,a[1],a[2]-.06),(a[0]-.008,a[1],a[2]-.06)],[(0,1,2,3),(3,2,1,0)],ORO)
        # escudo com máscara
        p.grade(lambda u,v:(2+C(u*2*pi)*.24*S(v*pi/2)*(1+.07*C(u*16*pi)),y*(.27+.05*C(v*pi/2)),3.40+S(u*2*pi)*.20*S(v*pi/2)*(1+.07*C(u*16*pi))),64,8,ORO,vira=y>0)
        for sg in (-1,1): p.tubo([(2+sg*(.22+.62*t),y*(.285),3.42+.10*S(t*9)*(1-t)) for t in np.linspace(0,1,40)],[.024*(1-.75*t) for t in np.linspace(0,1,40)],ORO,8)
    p.fim(alc=.5)
def aduela(p,x0,x1,y0,y1,z0,z1,m,ch=.006): p.caixa((x0,y0,z0),(x1,y1,z1),m,ch)
def bau(ab):
    p=Peca(f'bau{ab}'); w,d,h=.56,.33,.42
    for i in range(3):
        z=.05+i*.125
        for y in (-d,d-.03): aduela(p,-w,w,y,y+.03,z,z+.121,MAD)
        for x in (-w,w-.03): aduela(p,x,x+.03,-d+.03,d-.03,z,z+.121,MAD)
    p.caixa((-w+.03,-d+.03,.05),(w-.03,d-.03,.075),MAD); 
    for x in (-w,-.20,.20,w):
        for y in (-1,1): p.caixa((x-.03+(.03 if x==-w else -.03 if x==w else 0),min(y*d,y*(d+.012)),.04),(x+.03+(.03 if x==-w else -.03 if x==w else 0),max(y*d,y*(d+.012)),.43),FER,.003)
    for x in (-1,1): p.caixa((min(x*w,x*(w+.012)),-d-.01,.04),(max(x*w,x*(w+.012)),-d+.06,.43),FER,.003); p.caixa((min(x*w,x*(w+.012)),d-.06,.04),(max(x*w,x*(w+.012)),d+.01,.43),FER,.003); p.tubo([(x*(w+.012),-.09,.30),(x*(w+.05),-.09,.285),(x*(w+.06),0,.25),(x*(w+.05),.09,.285),(x*(w+.012),.09,.30)],.011,ORO,8)
    for x in (-w+.05,w-.05):
        for y in (-d+.05,d-.05): p.torno([(.001,0),(.035,.004),(.045,.025),(.03,.045)],x,y,ORO,14)
    q=Peca('x'); r=d+.012 # tampa abaulada, com dobradiça atrás
    for i in range(9): 
        a0,a1=pi*i/9+.012,pi*(i+1)/9-.012; pt=lambda a,R:(-C(a)*R,S(a)*R*.72)
        A,B_,C_,D=pt(a0,r),pt(a1,r),pt(a1,r-.03),pt(a0,r-.03); v=[(x,y,z) for x in (-w,w) for y,z in (A,B_,C_,D)]; q.add(v,[(0,4,5,1),(3,2,6,7),(1,5,6,2),(0,3,7,4),(0,1,2,3),(7,6,5,4)],MAD)
    for x in (-w,-.20,.20,w): q.grade(lambda u,v:(x+(-.0 if x>-w else .03)-(.03 if x==w else 0)+(v-.5)*.06,-C(u*pi)*(r+.012),S(u*pi)*(r+.012)*.725),26,1,FER,vira=True)
    for x in (-w+.004,w-.004):
        ar=[(x,-C(t)*(r-.015),S(t)*(r-.015)*.72) for t in np.linspace(0,pi,20)]; q.add([(x,0,0)]+ar,[(0,i+1,i+2) if x<0 else (0,i+2,i+1) for i in range(19)],MAD)
    q.caixa((-.075,-r-.03,-.10),(.075,-r+.0,.05),ORO,.008); q.grade(lambda u,v:(C(u*2*pi)*.02*S(v*pi/2),-r-.03-.008*C(v*pi/2),-.03+S(u*2*pi)*.02*S(v*pi/2)),14,4,FER)
    a=-1.38 if ab else 0; V=[]
    for x,y,z in q.V: y2=y-r; V.append((x,r+y2*C(a)-z*S(a),.435+y2*S(a)+z*C(a)))
    q.V=V; gira(p,q,0)
    if ab: p.grade(lambda u,v:(-w+.03+u*(2*w-.06),-d+.03+v*(2*d-.06),.16+.02*S(u*9)*S(v*7)),16,10,'veludo',uv=lambda u,v:(u,v*.6))
    p.fim(alc=.35)
def caixote(ab):
    p=Peca(f'caixote{ab}'); w=.36; h=.66
    for i in range(4):
        z=.02+i*.158
        for y in (-w,w-.02): aduela(p,-w,w,y,y+.02,z,z+.150,MAD,.004)
        for x in (-w,w-.02): aduela(p,x,x+.02,-w+.02,w-.02,z,z+.150,MAD,.004)
    for sx in (-1,1):
        for sy in (-1,1): p.caixa((min(sx*w,sx*(w+.022))-(.05 if sx>0 else 0),min(sy*w,sy*(w+.022))-(0 if sy<0 else .0),0),(max(sx*w,sx*(w+.022))+(.05 if sx<0 else 0),max(sy*w,sy*(w+.022)),h),MAD,.005); p.caixa((min(sx*w,sx*(w+.022)),min(sy*w,sy*(w+.022))-(.05 if sy>0 else 0),0),(max(sx*w,sx*(w+.022)),max(sy*w,sy*(w+.022))+(.05 if sy<0 else 0),h),MAD,.005)
    for y in (-w-.018,w): 
        L=[(-w+.06,.05),(w-.06,h-.08)]; dx,dz=L[1][0]-L[0][0],L[1][1]-L[0][1]; n=math.hypot(dx,dz); nx,nz=-dz/n*.045,dx/n*.045; v=[(x,yy,z) for yy in (y,y+.018) for x,z in ((L[0][0]+nx,L[0][1]+nz),(L[0][0]-nx,L[0][1]-nz),(L[1][0]-nx,L[1][1]-nz),(L[1][0]+nx,L[1][1]+nz))]; p.add(v,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],MAD)
    p.caixa((-w+.02,-w+.02,.02),(w-.02,w-.02,.04),MAD)
    if ab:
        q=Peca('x'); [q.caixa((-w-.02+i*.153,-w-.02,0),(-w-.02+i*.153+.145,w+.02,.022),MAD,.004) for i in range(5)]; a=1.25; p.V+= []; V=[(x,-w-.05-(z)*S(a)-.0+(-.02),(y+w+.02)*S(a)*.98+.0) if 0 else (x,-w-.06-(1-(y+w)/(2*w))*.0-(w-y)*C(a)-z*S(a),.02+(y+w+.02)*S(a)) for x,y,z in q.V]; q.V=V; gira(p,q,0)
        for i in range(170): a=rn.uniform(0,6.28); x,y=rn.uniform(-.3,.3,2); L=.16; c=rn.uniform(-.05,.05); p.tubo([(x,y,.40+rn.uniform(0,.06)),(x+C(a)*L*.5,y+S(a)*L*.5,.47+c),(x+C(a)*L,y+S(a)*L,.41+c)],.0035,'estopa',4)
    else: [p.caixa((-w-.02+i*.153,-w-.02,h),(-w-.02+i*.153+.145,w+.02,h+.024),MAD,.004) for i in range(5)]
    for sx in (-1,1):
        for z in (.09,.57): p.torno([(.001,0)],0,0,FER,3) if 0 else p.grade(lambda u,v:(sx*(w-.0)+C(u*2*pi)*.008*S(v*pi/2)*1,-w-.024-.004*C(v*pi/2),z+S(u*2*pi)*.008*S(v*pi/2)),8,3,FER)
    p.fim(alc=.3)
def urna(ab):
    p=Peca(f'urna{ab}'); p.caixa((-.27,-.27,0),(.27,.27,.10),'coluna',.012); p.torno([(.24,.10),(.25,.115),(.24,.14),(.17,.16),(.10,.20),(.085,.25),(.10,.29),(.12,.30)],0,0,'coluna',40)
    p.torno([(.12,.30),(.20,.33),(.29,.42),(.325,.54),(.325,.64),(.29,.74),(.22,.81),(.185,.84),(.18,.88),(.215,.91),(.225,.925),(.215,.94),(.185,.945),(.17,.94),(.16,.86)],0,0,'coluna',56,lambda u:1+.0*C(u*40*pi)); p.torno([(.327,.60),(.336,.61),(.340,.64),(.336,.67),(.322,.68)],0,0,ORO,48); p.torno([(.226,.905),(.236,.915),(.236,.93),(.224,.945)],0,0,ORO,40)
    for i in range(16): a=i/16*2*pi; p.grade(lambda u,v:(lambda r:(C(a+(u-.5)*.30*S(min(1,v*.9+.1)*pi)**.6)*r,S(a+(u-.5)*.30*S(min(1,v*.9+.1)*pi)**.6)*r,.31+.18*v))(np.interp(v,[0,.12,.4,1],[.13,.205,.275,.318])+.010+.008*S(u*pi)),6,8,ORO)
    for s in (-1,1): e=[(s*(.29+.10*S(t*pi)+.0),0,.56+.33*t-.05*S(t*2*pi)) for t in np.linspace(0,1,20)]; e[-1]=(s*.20,0,.90); p.tubo(e,.017,ORO,9); p.grade(lambda u,v:(s*(.325+.03*C(v*pi/2)),C(u*2*pi)*.035*S(v*pi/2),.56+S(u*2*pi)*.045*S(v*pi/2)),14,4,ORO,vira=s>0)
    q=Peca('x'); q.torno([(.205,0),(.215,.012),(.20,.03),(.15,.055),(.09,.085),(.05,.10),(.035,.12),(.05,.135),(.055,.155),(.035,.18),(.001,.195)],0,0,'coluna',40); q.torno([(.052,.128),(.062,.145),(.062,.158),(.05,.172)],0,0,ORO,20)
    if ab: a=1.25; q.V=[(x*C(.4)-y*S(.4)+.30,(x*S(.4)+y*C(.4))*C(a)-z*S(a)-.30,(x*S(.4)+y*C(.4))*S(a)+z*C(a)+.205) for x,y,z in q.V]; gira(p,q,0)
    else: gira(p,q,0,(0,0,.94))
    p.fim(alc=.35)
def espolio():
    p=Peca('espolio0') # trouxa de viagem com cinta e o que sobrou de alguém
    def f(u,v): a=u*2*pi; r=np.interp(v,[0,.08,.4,.72,.86,.93,1],[.001,.24,.30,.20,.07,.06,.12]); d=1+.07*S(a*5+v*7)+.05*S(a*9-v*5)*v; return (C(a)*r*d*1.12,S(a)*r*d*.85,np.interp(v,[0,.08,.4,.72,.86,.93,1],[.0,.01,.17,.33,.39,.42,.50])+.012*S(a*4)*v)
    p.grade(f,60,40,'linhoescuro'); p.tubo([(C(t)*.075,S(t)*.06,.405) for t in np.linspace(0,2*pi,24)],.014,'couroesp',7); p.tubo([(.07,0,.405),(.13,-.06,.36),(.20,-.11,.22),(.26,-.13,.08)],[.010,.009,.009,.007],'couroesp',6)
    for x,y,a in ((-.30,-.18,.5),(.34,-.02,1.9),(-.10,-.32,2.6)): p.V; q=Peca('x'); q.torno([(.001,0),(.028,.001),(.031,.004),(.028,.007),(.001,.008)],0,0,ORO,18); gira(p,q,a,(x,y,.0))
    q=Peca('x'); q.tubo([(-.10,0,.022),(.10,0,.022)],[.022,.022],'cera',12); gira(p,q,.8,(-.32,.10,0)); p.fim(alc=.25)
def poltronas():
    p=Peca('poltronas')
    for i in (-1,0,1):
        c=i*.62; p.grade(lambda u,v:(c-.26+.52*u,-.26+.46*v,.44+.045*(S(u*pi)*S(v*pi))**.4-.02*(v<.02)),18,14,'veludo',uv=lambda u,v:(u*.5,v*.5)); p.caixa((c-.26,-.27,.34),(c+.26,.20,.445),'veludo',.03)
        def e(u,v): x=(u-.5)*2; tp=1.05+.09*(1-x*x)**.5; z=.46+(tp-.46)*v; b=.02*S(u*pi*5)*S(v*pi*4)*(.1<v<.9); return (c+.27*x*(1-.10*v**3),.17+.10*v-.055*(S(u*pi)*S(min(1,v*1.02)*pi))**.35+b*.4,z)
        p.grade(e,26,24,'veludo',uv=lambda u,v:(u*.6,v*.7)); p.grade(lambda u,v:(lambda q:(q[0],q[1]+.085+.055*(S(u*pi)*S(min(1,v)*pi))**.35,q[2]))(e(u,v)),20,14,MAD,vira=True)
        ar=[(c+.285*x*(1-.10),.275+.0,1.05+.10*(1-x*x)**.5) for x in np.linspace(-1,1,17)]; p.tubo([(c-.275,.20,.46)]+[(a[0],a[1]-.0,a[2]) for a in ar]+[(c+.275,.20,.46)],.022,ORO,8)
        for bx in range(-1,2):
            for bz in (.66,.84): p.grade(lambda u,v:(c+bx*.13+C(u*2*pi)*.013*S(v*pi/2),.165+.10*(bz-.46)/.6-.052-.008*C(v*pi/2),bz+S(u*2*pi)*.013*S(v*pi/2)),10,3,ORO)
    for i in range(4):
        c=-.93+i*.62; p.caixa((c-.035,-.24,.0),(c+.035,.22,.05),FER,.008); p.caixa((c-.025,-.08,.05),(c+.025,.16,.62),FER,.008); p.grade(lambda u,v:(c+C(u*2*pi)*.038,-.25+.48*v,.64+S(u*2*pi)*.03+.02*S(v*pi)),12,10,MAD,vira=True); p.tubo([(c,-.25+.045*S(t),.60+.045*C(t)) for t in np.linspace(0,5,18)],[.014-.0015*t for t in np.linspace(0,5,18)],ORO,7)
    p.fim(alc=.35)
def lustre():
    p=Peca('lustre') # caído, inclinado sobre o piso, com cristais e velas; eixo central levantado
    q=Peca('x'); q.torno([(.001,-.55),(.05,-.54),(.075,-.48),(.04,-.42),(.10,-.36),(.17,-.24),(.12,-.12),(.05,-.05),(.07,.0),(.16,.08),(.20,.20),(.12,.34),(.05,.42),(.045,.9),(.08,.95),(.10,1.02),(.05,1.10),(.03,1.18),(.001,1.2)],0,0,ORO,40)
    for (R,z,n,h) in ((1.05,-.05,12,.0),(.62,.42,8,.3)):
        q.tubo([(C(t)*R*.98,S(t)*R*.98,z-.12) for t in np.linspace(0,2*pi,73)],.020,ORO,8)
        for i in range(n):
            a=(i+.5*(n==8))/n*2*pi; t=np.linspace(0,1,22); P=[(.10,z+.05),(R*.35,z-.20),(R*.72,z-.26),(R*1.0,z-.12),(R,z+.02)]; e=np.array([[np.interp(k*4,range(5),[b[j] for b in P]) for j in (0,1)] for k in t]); 
            for _ in range(3): e[1:-1]=(e[:-2]+e[2:]+2*e[1:-1])/4
            q.tubo([(C(a)*r,S(a)*r,zz) for r,zz in e],[.020-.007*k for k in t],ORO,8); cx,cy=C(a)*R,S(a)*R; q.torno([(.001,z+.0),(.03,z+.01),(.062,z+.03),(.066,z+.04),(.03,z+.045),(.024,z+.07)],cx,cy,ORO,16); al=.10+.06*rn.random(); q.torno([(.020,z+.06),(.020,z+.06+al),(.012,z+.065+al),(.001,z+.062+al)],cx,cy,'cera',10)
            for k in range(5): b=a+(k/5)*2*pi/n; q.torno([(.001,z-.30-.02*(k%2)),(.012,z-.275-.02*(k%2)),(.017,z-.22),(.006,z-.175),(.001,z-.165)],C(b)*R*.98,S(b)*R*.98,'cristal',6)
            for k in range(1,9): f_=k/9; rr=R*(1-f_)+.12*f_; q.torno([(.001,-.016),(.015,0),(.001,.016)],C(a)*rr,S(a)*rr,'cristal',6) if 0 else q.grade(lambda u,v:(C(a)*rr+C(u*2*pi)*.014*S(v*pi),S(a)*rr+S(u*2*pi)*.014*S(v*pi),z-.02+.42*f_-.16*S(f_*pi)-.014*C(v*pi)),6,4,'cristal',liso=False)
    a=.30; b=.5; q.V=[(lambda x,y,z:(x*C(b)-y*S(b),x*S(b)+y*C(b),z+.72))(x,y*C(a)-z*S(a),y*S(a)+z*C(a)) for x,y,z in q.V]; gira(p,q,0)
    for i in range(46): a=rn.uniform(0,6.28); r=rn.uniform(.5,1.6); s=rn.uniform(.012,.034); w=rn.normal(size=(5,3))*s; w[:,2]=abs(w[:,2])*.6; w+=np.array([C(a)*r,S(a)*r,.004]); p.add([tuple(k) for k in w],[(0,1,2),(0,2,3),(0,3,1),(1,3,4),(1,4,2),(2,4,3)],'cristal')
    p.tubo([(.35,-.2,1.75),(.6,-.5,1.35),(.9,-.85,.5),(1.15,-1.0,.03),(1.45,-.75,.02),(1.5,-.3,.02)],.016,FER,7)
    p.fim(alc=.4)
def franja():
    p=Peca('franja') # ponta do tapete, em x=0, para -x
    for i in range(68): y=-.84+i*.025; p.add([(0,y-.009,.014),(0,y+.009,.014),(-.09,y+.006+rn.normal()*.006,.006),(-.09,y-.006,.006)],[(0,1,2,3),(3,2,1,0)],ORO)
    p.fim(alc=.05,raios=4)
if __name__=='__main__':
    for f in (pilar,portal,lambda:bau(0),lambda:bau(1),lambda:caixote(0),lambda:caixote(1),lambda:urna(0),lambda:urna(1),espolio,poltronas,lustre,franja): f()

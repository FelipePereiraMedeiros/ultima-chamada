"""As nove criaturas, no mesmo guia dos campeoes: cabeca grande, membro de arame com junta marcada, fosco, cor fria e um ponto quente so."""
import sys; from oficina import *
FERAS={}
def fera(cab):
    def d(f): f.cab=cab; FERAS[f.__name__]=f; return f
    return d
FE=('56565c',MET); OSSO='b9b09a'; COU_=('2f2826',COU); MADE=('4a3a30',MAD); CORDA=('8a7f68',GAZ); BR=('f09a34',BRA,1); AMB=('d8922e',CON,1)
def elo(b,segs,folga=.22):
    """peso ao longo de uma corrente de ossos. segs: (osso, inicio, fim)"""
    def W(V):
        D=[];T=[]
        for _,p,q in segs: p,q=A(p,float),A(q,float); d=q-p; t=np.clip((V-p)@d/(d@d),0,1); T.append(t); D.append(np.linalg.norm(V-p-t[:,None]*d,axis=1))
        i=np.argmin(A(D),0); t=i+A(T)[i,np.arange(len(V))]; w=np.zeros((len(V),len(b.nomes))); n=len(segs)
        for j,(o,_,_) in enumerate(segs): a=1. if j==0 else sm(j-folga,j+folga,t); c=0. if j==n-1 else sm(j+1-folga,j+1+folga,t); w[:,b.nomes.index(o)]+=np.maximum(a-c,0)
        return w/(w.sum(1)[:,None]+1e-9)
    return W
def mistura(b,o1,o2,f): return lambda V:(lambda w,t:(w.__setitem__((slice(None),b.nomes.index(o1)),1-t),w.__setitem__((slice(None),b.nomes.index(o2)),t),w)[2])(np.zeros((len(V),len(b.nomes))),f(V))
def osso(b,k,w,p,q,r,curva=0.):
    p,q=A(p,float),A(q,float); d=n1(q-p); L=np.linalg.norm(q-p); lado=n1(np.cross(d,(0,0,1.))); c=n1(np.cross(d,lado))*curva*L
    b.tubo(k,w,[p,p+d*L*.12,(p+q)/2+c,q-d*L*.12,q],[r*1.5,r*1.02,r*.78,r*1.0,r*1.5],n=16,nu=9,redondo=1)
    for x,s in ((p,-1),(q,1)): [b.bola(k,w,x+d*s*r*.5+lado*e*r*.85,r*1.05,5) for e in (1,-1)]
def cuia(b,k,w,c,R,ate,esp=.012,giro=(0,0),nv=12,nu=30,aba=0.,amassa=0.):
    """tigela virada: capacete, capuz. ate: angulo onde para; giro: (para frente, para o lado)"""
    v=np.linspace(.02,1,nv)[:,None]; u=np.linspace(0,2*pi,nu)[None]; a=v*ate; g=1+aba*sm(.8,1,v)+amassa*S(u*3+1)*S(v*5); X=np.stack([S(u)*S(a)*R[0]*g,C(a)*R[1]+0*u,C(u)*S(a)*R[2]*g],-1); gx,gz=giro; M=A([[C(gz),-S(gz),0],[S(gz),C(gz),0],[0,0,1]])@A([[1,0,0],[0,C(gx),-S(gx)],[0,S(gx),C(gx)]]); X=X@M.T+A(c); X=b.fora(X,c); b.folha(k,w,X,esp); return X
def asa(b,w,o,pontas,k,kr,r=.014,cava=.22,fun=.05,vara=True):
    """pano esticado entre varetas que saem de o"""
    o=A(o,float); n=len(pontas); P=A(pontas,float); X=[]
    for i in range(n-1):
        for t in np.linspace(0,1,7)[:-1 if i<n-2 else None]: p=P[i]*(1-t)+P[i+1]*t; X.append(p+(o-p)*cava*S(t*pi))
    X=A(X); v=np.linspace(.04,1,9)[:,None,None]; N=n1(np.cross(P[0]-o,P[-1]-o)); G=o+(X[None]-o)*v+N*(fun*S(v*pi)*S(np.linspace(0,1,len(X))*pi*(n-1))[None,:,None]); b.folha(k,w,G,.006)
    if vara: [b.tubo(kr,w,[o,(o+p)/2+N*fun*.3,p],[r,r*.8,r*.25],n=9,nu=6) for p in P]
def bloco(b,k,w,p,q,rx,rz,r=.03,frente=(0,0,1),h=.016,cor=None,cone=0.):
    p,q=A(p,float),A(q,float); d=n1(q-p); f=n1(A(frente)-d*(A(frente)@d)); x=np.cross(d,f); c=(p+q)/2; L=np.linalg.norm(q-p)/2
    def F(G): Q=G-c; X=np.stack([Q@x,Q@d,Q@f],-1); g=1+cone*X[...,1]/L; e=np.stack([np.abs(X[...,0])/g-rx+r,np.abs(X[...,1])-L+r,np.abs(X[...,2])/g-rz+r],-1); return np.linalg.norm(np.maximum(e,0),axis=-1)+np.minimum(e.max(-1),0)-r+.006*S(X[...,0]*37+X[...,1]*23)*S(X[...,2]*31+X[...,1]*17)
    R=np.sqrt(rx**2+rz**2+L**2)*1.12; b.sdf(k,w,F,c-R,c+R,h,cor=cor)
def dente(b,w,p,d,L,r,k=(OSSO,MAD),cv=(0,0,0)): p=A(p,float); d=n1(d); b.tubo(k,w,[p,p+d*L*.55+A(cv)*L*.3,p+d*L+A(cv)*L],[r,r*.8,r*.08],n=6,nu=6)
def pega(b): return A(b.meta['cabo']),n1(b.meta['eixo'])
def boca(b,by,larg,canto,z=.030,k=.010): return lambda P,Q,d: sx(d,-cap(Q,[0,by,b.zb_ if hasattr(b,'zb_') else .36],[larg,by+canto,.22],k,k*.6),.012)
musgo=lambda h,f=9.,q=.55:(lambda V,K:(lambda t:K*(1-t)+hexa(h)*t)((sm(.25,.75,S(V[:,0]*f+1)*S(V[:,1]*f*1.3)*S(V[:,2]*f+2)+.35*V[:,1]*0+.3)*q)[:,None]))

@fera(.47)
def esqueleto(b):
    OS=(OSSO,ARG); PN=('3f3d4c',GAZ); J=b.J; U=b.U; b.tronco(.165,.075,.105,peito=.15,prof=.62)
    for i,y in enumerate(np.linspace(b.yq+.02,b.yn+.10,13)): b.bola(OS,'tronco',(.006*S(i*2.),y,-.022+.018*C(i*.5)),(.027,.017,.030),5); b.tubo(OS,'tronco',[(0,y,-.03),(0,y-.012,-.070)],[.011,.004],n=4,nu=5)
    b.tubo(OS,'tronco',[(0,b.yq+.02,-.03),(0,b.yc,-.026),(0,b.yp,-.034),(0,b.yn+.16,b.zc-.02)],.0165,n=24,nu=8)
    for i,(a,c) in enumerate(((.098,.075),(.125,.092),(.138,.100),(.136,.098),(.118,.090),(.092,.078))):
        y=b.ys-.040-i*.043
        for s in (1,-1): t=np.linspace(pi*.96,.34+.10*(i>3)+.35*(i==5),12); b.tubo(OS,'tronco',[(s*S(q)*a,y-.050*sm(pi,.8,q)+.020*sm(.9,.3,q),C(q)*c-.012) for q in t],[.0095,.0125,.0105,.008],n=22,nu=6)
    b.tubo(OS,'chest',[(0,b.ys-.02,.066),(0,b.ys-.12,.092),(0,b.ys-.225,.080)],[.020,.017,.009],n=9,nu=7)
    for l,s in (('L',1),('R',-1)):
        a,f,h=J['ua'+l],J['fa'+l],J['ha'+l]; b.tubo(OS,'chest',[(s*.01,b.ys-.02,.055),(s*.08,b.ys+.012,.045),a+[0,.012,0]],[.013,.010,.014],n=10,nu=6); osso(b,OS,'ua'+l,a,f,.019,.03); d=n1(h-f); [osso(b,OS,'fa'+l,f+A([0,0,e]),h-d*.01+A([0,0,e*.7]),.0125,.03*np.sign(e)) for e in (.013,-.013)]
        u,k,t=J['ul'+l],J['ll'+l],b.tornozelo(l); osso(b,OS,'ul'+l,u-[0,.01,0],k,.024,.04); osso(b,OS,'ll'+l,k-[0,.02,0],t,.020,-.04); b.pe(OS,l,1.05,bota=False,dedos=True); b.mao(OS,l,'pega' if l=='R' else 'solta',1.30,1.25,gr=.72,osso=.34,curva=(.2,.3,.45,.6))
    b.sdf(OS,'hips',lambda G:(lambda Q:sx(su(eli(Q,(.075,b.yq+.045,-.01),(.062,.062,.034)),cap(Q,(0,b.yq+.01,-.03),(.07,b.yq-.035,.02),.024),.03),-eli(Q,(.05,b.yq-.0,.02),(.026,.026,.06)),.012))(np.stack([np.abs(G[...,0]),G[...,1],G[...,2]],-1)),(-.17,b.yq-.09,-.09),(.17,b.yq+.13,.09),.010)
    b.capa(PN,('2c2a38',GAZ),.42,.165,preg=6.,rasgo=.22,fundo=.04); b.saia(PN,b.yq+.045,.50,.185,of=.030,preg=9,fundo=.02,rasgo=.26,forma=.9); b.tubo(COU_,'hips',b.corpo(b.yq+.045+.008*S(np.linspace(0,6.28,30)),np.linspace(0,2*pi,30),.040),.013,n=30,nu=7,ref=(0,1,0)); b.bola(FE,'hips',b.corpo(b.yq+.045,.15,.052),(.034,.034,.012),7)
    X=cuia(b,FE,'uaL',J['uaL']+[.012,-.045,0],(.072,.095,.082),1.75,.010,(0,-.45),amassa=.04); [b.bola(FE,'uaL',X[-2,i],.0095,4) for i in range(2,28,5)]
    b.tubo(('5a4636',FEL),'chest',[b.corpo(b.ys+.018,t,.010) for t in np.linspace(0,2*pi,18)],.026,n=26,nu=8)
    hole=lambda P,Q,d:sx(sx(sx(d,-eli(Q,[.150,-.005,.40],[.100,.092,.17]),.03),-su(cap(P,[.020,-.085,.44],[.034,-.150,.42],.012,.024),cap(P,[-.022,-.09,.44],[-.034,-.150,.42],.012,.024),.012),.015),-cap(Q,[0,-.262,.48],[.185,-.225,.20],.016,.010),.012)
    b.cabeca(OS,larg=1.06,testa=1.14,quei=.80,gume=.25,comp=-.03,olho=(.142,.0),nariz=.01,nl=-.4,boca=0,by=-.26,cova=2.0,orb=1.6,maca=1.7,arcada=1.2,orelha=0,cor='0c0a10',extra=hole,pintas=(((0,-.12,.36),(.05,.055,.10),'0c0a10',.9),((0,-.262,.36),(.21,.022,.18),'0c0a10',.95),((.12,.26,.26,1),(.10,.012,.2),'3a3228',.8)))
    for i in range(-5,6):
        if i in (3,): continue
        x=i*.031
        for sg,yy in ((1,-.238),(-1,-.286)):
            z=b.supf(x,yy+.03*sg)
            if .12<z<.6: b.bola((OSSO,ARG),'head',b.c(x+.002*sg,yy+.10*x*x*4*.35+.004*S(i*3.),z-.010),A([.0145,.026,.015])*U,4)
    for s in (1,-1): b.bola(BR,'head',b.c(s*.150,-.005,.215),(.030 if s>0 else .022)*U,6)
    X=cuia(b,FE,'head',b.c(.01,.135,-.055),A([.455,.385,.520])*U,1.58,.012,(-.10,.13),aba=.10,amassa=.03); b.tubo(FE,'head',X[-1][::2],.012,n=40,nu=6,ref=(0,1,0)); [b.bola(FE,'head',X[-3,i],.012,4) for i in range(1,29,4)]; b.tubo(FE,'head',X[1:-1,0],.012,n=12,nu=6)
    c,e=pega(b); f=n1(np.cross(e,(1,0,0))); b.tubo(COU_,'haR',[c-e*.09,c+e*.075],.0155,n=8,nu=7); b.bola(FE,'haR',c-e*.105,.024,6); b.tubo(FE,'haR',[c+e*.085-f*.10,c+e*.080,c+e*.085+f*.10],[.009,.015,.009],n=9,nu=6)
    t=np.linspace(0,1,12)[:,None]; w=.034*(1-.25*t)*(1-sm(.88,1,t)*.95)*(1-.18*(np.abs(S(t*19))>.86)); u=A([-1,0,1,0,-1])[None]; g=A([0,1,0,-1,0])[None]; Y=c+e*(.09+.72*t)[...,None]+f*(u*w)[...,None]+A([1.,0,0])*(g*.007*(1-t*.7))[...,None]; b.grade(('6a5a50',MET),'haR',b.fora(Y,c+e*.4))

@fera(.45)
def goblin(b):
    PE=('8a8f74',ARG); CA=('33333c',FEL); CO=('4a463e',GAZ); CP=('3a4038',FEL); J=b.J; U=b.U; b.tronco(.185,.135,.140,peito=.165,prof=.78,barr=.035,pesc=.05,ztras=.03)
    b.casca(PE,b.yp,b.yn+.02,0,.0); b.casca(CO,b.yq-.04,b.ys,0,.006); V=lambda y:.16+.35*sm(b.yc,b.ys,y)+.2*sm(b.yc,b.yq,y); b.casca(CA,b.yq-.03,b.ys+.012,V,.020,nu=56); b.saia(CA,b.yq,.36,.235,th0=lambda v:.28+.4*v,of=.022,preg=8,rasgo=.10,fundo=.026)
    for i in range(3): b.bola(('b0a68c',MAD),'tronco',b.corpo(b.yc-.01+.060*i,-.16-.03*i,.030),(.026,.026,.010),7)
    b.quadril(('2b2a30',LIS),.062)
    for l in 'RL': b.perna(('54504a',LIS),l,[.062,.060,.046,.040]); b.pe(('2a2422',COU),l,1.42,bico=.35); b.manga(CA,l,[.034,.058,.044,.040,.046]); q,d=b.no_braco(l,.97); b.tubo(CO,'fa'+l,[q-d*.02,q+d*.012],[.034,.046],n=5); b.mao(PE,l,'pega' if l=='R' else 'solta',1.38,1.30,gr=.86,osso=.22,garra=('3a3430',MAD) if l=='L' else None,curva=(.45,.6,.75,.9))
    b.cabeca(PE,larg=1.12,testa=.92,quei=.86,gume=.45,comp=.02,olho=(.142,.020),inc=.20,nariz=1.25,nl=1.75,adunco=1.9,boca=1.95,labio=.7,canto=.055,by=-.262,lab='4c4238',cova=1.5,maca=1.7,arcada=1.2,orelha=1.7,ponta=3.4,cor='2c2a26',pintas=(((.10,.10,.35,1),(.03,.03,.05),'5a5a44',.8),((-.20,-.12,.24,1),(.035,.03,.06),'5a5a44',.8)))
    b.olhos('a8a070','cfc8ac','121010',R=.078,z=.262,palp=PE,abre=.30,baixo=.16,ri=.46,rp=.17,lado=(1,0)); b.olhos('a8a070','cfc8ac','121010',R=.056,z=.268,palp=PE,abre=.40,baixo=.18,ri=.50,rp=.22,lado=(0,1))
    for x,L in ((-.10,.05),(-.03,.035),(.055,.060),(.12,.034)): dente(b,'head',b.c(x,-.262+.055*(abs(x)/.14),b.supf(x,-.24)-.004),(0,-1,.1),L*U,.013*U)
    for s in (1,-1): b.mecha(('4a4a44',CAB),'head',[b.c(s*x,y,b.supf(s*x,y)+.012) for x,y in ((.03,.105),(.12,.150),(.23,.135),(.29,.17))],.030*U,.020*U,n=9,m=7)
    # gorro comprido que cai em caracol
    X=cuia(b,CP,'head',b.c(0,.115,-.06),A([.425,.365,.480])*U,1.60,.014,(-.20,-.06),aba=.08); b.tubo(('2a2e2a',FEL),'head',X[-1][::2],.017,n=36,nu=7,ref=(0,1,0)); b.tubo(CP,'head',[b.c(*q) for q in ((0,.33,-.08),(.03,.50,-.16),(.12,.62,-.30),(.26,.62,-.42),(.33,.50,-.46),(.29,.42,-.44),(.25,.47,-.42))],A([.24,.17,.12,.085,.06,.042,.02])*U,n=34,nu=12)
    # caixao nas costas
    c=A([.02,b.yp+.04,-.27]); gz=.20; M=A([[C(gz),-S(gz),0],[S(gz),C(gz),0],[0,0,1]]); hx=lambda y,g:I(y,[-.42,.16,.40],[.095+g,.185+g,.105+g]); cx=lambda g,z0,z1,h:(lambda G:(lambda Q:np.maximum(np.maximum(np.abs(Q[...,0])-hx(Q[...,1],g),np.abs(Q[...,1])-h),np.abs(Q[...,2]-(z0+z1)/2)-(z1-z0)/2))((G-c)@M))
    b.sdf(('3c312c',MAD),'chest',cx(0,-.06,.075,.40),c-.52,c+.52,.017); b.sdf(('4c4038',MAD),'chest',cx(.014,-.085,-.055,.415),c-.55,c+.55,.013)
    p=lambda x,y,z:c+M@A([x,y,z]); b.tubo(FE,'chest',[p(0,.22,-.092),p(0,-.12,-.092)],.016,n=6,nu=6); b.tubo(FE,'chest',[p(-.075,.12,-.092),p(.075,.12,-.092)],.016,n=6,nu=6)
    for s in (1,-1): b.tubo(CORDA,'tronco',[c+[s*.13,.16,.05],A([s*.115,b.ys+.03,-.02]),b.corpo(b.ys-.03,s*.62,.034),b.corpo(b.yp,s*.80,.034),b.corpo(b.yc,s*1.5,.034),c+[s*.12,-.16,.05]],.0125,n=26,nu=7)
    # lamparina: o unico quente
    o=b.corpo(b.yq+.02,1.15,.075)-[0,.07,0]; b.bola(BR,'hips',o,(.024,.034,.024),7); [b.tubo(FE,'hips',[o+[C(a)*.038,-.045,S(a)*.038],o+[C(a)*.038,.040,S(a)*.038],o+[0,.070,0]],.0055,n=8,nu=5) for a in (0,1.57,3.14,4.71)]; b.bola(FE,'hips',o-[0,.048,0],(.044,.010,.044),6,frente=(0,1,0)); b.anel(FE,'hips',o+[0,.085,0],(0,0,1),.016,.004,10,5)
    k,e=pega(b); f=n1(np.cross(e,(1,0,0))); b.tubo(MADE,'haR',[k-e*.42,k-e*.1+f*.006,k+e*.45],.0155,n=14,nu=7); v=np.linspace(0,1,9)[:,None]; u=np.linspace(-1,1,7)[None]; X=k+e*(.43+.27*v)[...,None]+f*(u*.085*(1-.55*sm(.55,1,v))*sm(-.3,.12,v))[...,None]+A([1.,0,0])*(.030*(u**2)-.02*v)[...,None]; b.folha(FE,'haR',X,.007)

@fera(.46)
def ogro(b):
    PE=('66707c',POR); ES=('4a525e',ARG); PN=('6a6456',GAZ); CH=('8a8474',MAD); J=b.J; U=b.U; m=musgo('55624a'); b.tronco(.390,.200,.165,peito=.365,prof=.78,pesc=.150,ztras=.07,barr=.05); b.casca(PE,b.yq-.05,b.yn+.02,0,.0,nv=34,nu=48,cor=m)
    b.sdf(PE,'tronco',lambda G:(lambda Q:su(su(eli(Q,(.085,b.yp+.065,.085),(.120,.062,.050)),cap(Q,(.0,b.yp+.02,.085),(.0,b.yc-.02,.055),.030),.06),cap(Q,(.05,b.ys+.035,-.12),(.25,b.ys-.03,-.05),.135,.10),.10))(np.stack([np.abs(G[...,0]),G[...,1],G[...,2]],-1)),(-.42,b.yc-.16,-.32),(.42,b.ys+.24,.24),.014,cor=m)
    b.quadril(PE,.125)
    for l,s in (('L',1),('R',-1)):
        b.manga(PE,l,[.105,.135,.088,.084,.100,.074],des=0,cor=m); f,h=J['fa'+l],J['ha'+l]; dente(b,'fa'+l,f+[s*.02,0,-.045],(s*.3,.2,-1),.10,.022,('4a525e',MAD)); b.mao(ES,l,'solta',2.05,1.10,gr=1.0,osso=.24,garra=('2f3238',MAD),curva=(.35,.5,.65,.8)); b.perna(PE,l,[.145,.128,.086,.084],des=0,cor=m); k=J['ll'+l]; dente(b,'ll'+l,k+[0,.02,.045],(0,.3,1),.075,.024,('4a525e',MAD)); b.pe(ES,l,1.75,bota=False,dedos=True,garra=('2f3238',MAD))
        # asas curtas e tortas
        g=.86 if s>0 else 1.; o=(s*.11,b.ys-.03,-.17); asa(b,'chest',o,[(s*.30,b.ys+.60*g,-.34),(s*.66,b.ys+.52*g,-.46),(s*.78,b.ys+.14*g,-.48),(s*.66,b.ys-.22,-.42),(s*.34,b.ys-.38,-.32)],('454a58',COU),ES,.026,.30,.05)
        b.tubo(CH,'head',[(0,0,0)]*0+[A([s*x,b.yn+y*U,b.zc+z*U]) for x,y,z in ((.17*U,.80,.02),(.27*U,.95,-.02),(.42*U,1.00,-.10),(.52*U,.88,-.12),(.50*U,.74,-.02),(.41*U,.72,.05),(.38*U,.80,.07))],A([.075,.070,.060,.050,.038,.026,.010])*U,n=30,nu=10,desl=lambda t,th:.07*S(t*95))
    b.cabeca(PE,larg=1.16,testa=.90,quei=1.30,comp=.0,olho=(.150,.010),inc=.55,nariz=1.25,nl=.10,boca=2.05,labio=1.1,canto=-.050,by=-.250,lab='3c444e',cova=1.7,maca=1.9,arcada=2.0,orelha=1.3,ponta=2.2,cor='1e222a',pintas=(((-.16,.24,.24,1),(.10,.07,.12),'55624a',.7),((.05,.30,.28,1),(.012,.14,.1),'23262e',.8),((.12,.17,.30,1),(.07,.012,.1),'23262e',.8)))
    for s in (1,-1): b.bola(AMB,'head',b.c(s*.174,.0,.250),.056*U,9); b.sdf(PE,'head',lambda G,s=s:(lambda P:cap(P,[s*.05,.075,.335],[s*.245,.115,.235],.052,.040))((G-b.cx)/U)*U,b.cx-U*.6,b.cx+U*.6,.016*U); dente(b,'head',b.c(s*.150,-.300,b.supf(s*.15,-.29)-.02),(s*.12,1,.25),.135*U,.030*U); dente(b,'head',b.c(s*.075,-.285,b.supf(s*.075,-.28)-.015),(0,1,.2),.055*U,.018*U)
    W=elo(b,[('xA',J['xA'],J['xB']),('xB',J['xB'],J['xC']),('xC',J['xC'],J['xC']+[0,-.2,-.1])]); y=b.yq; T=[(0,y+.02,-.10),(0,y-.18,-.30),(.05,y-.48,-.42),(.12,y-.75,-.36),(.10,y-.86,-.52),(.02,y-.72,-.66)]; b.tubo(PE,W,T,[.085,.062,.046,.036,.028,.018],n=34,nu=10); dente(b,W,T[-1],(-.3,.9,-.5),.16,.055,('4a525e',MAD))
    b.saia(PN,b.yq+.05,b.yq-.40,.215,th0=lambda v:.0+0*v,of=.018,preg=7,rasgo=.18,fundo=.02); b.tubo(CORDA,'hips',b.corpo(b.yq+.055+0*np.linspace(0,1,30),np.linspace(0,2*pi,30),.030),.018,n=30,nu=7,ref=(0,1,0)); b.anel(FE,'chest',(0,b.ys+.035,.0),(0,1,.12),.115,.016,26,7); [b.anel(FE,'chest',(.05-.014*i,b.ys-.01-.050*i,.135+.012*i),(1,0,.3) if i%2 else (0,.2,1),.021,.0065,12,5,(1,1.45)) for i in range(4)]

@fera(.42)
def golem(b):
    PD=('8b8674',POR); AZ=('2f4a5c',ARG); OU=('c8963c',MET,1); FX=('9a937e',GAZ); J=b.J; U=b.U; yq=b.J['ulR'][1]; b.tronco(.40,.25,.25,peito=.38,prof=.62,pesc=.10,ys=1.52)
    def pint(V,K): y=V[:,1]; f=(S(y*62+.8*S(V[:,0]*4))>.25)&(y<1.36)&(y>.98); K=np.where(f[:,None],hexa('2f4a5c'),K); g=(np.abs(V[:,0])<.035)&(y<1.3)&(V[:,2]>0); K=np.where(g[:,None],hexa('8b8674')*1.1,K); return K*(.85+.25*S(V[:,0]*19+y*13)*S(V[:,2]*17))[:,None]
    # o corpo e um sarcofago de pe: ombro largo, pe estreito
    pr=lambda y:I(y,[.72,.84,1.10,1.34,1.46,1.53],[.175,.205,.275,.345,.330,.200]); 
    b.sdf(PD,mistura(b,'hips','chest',lambda V:sm(1.02,1.20,V[:,1])),lambda G:(lambda r,q:(((np.abs(G[...,0])/r)**4+(np.abs(G[...,2])/(r*.62+.03))**4)**.25-1)*r*.62)(pr(G[...,1]),0) if 0 else np.maximum((((np.abs(G[...,0])/pr(G[...,1]))**4+(np.abs(G[...,2])/(pr(G[...,1])*.55+.05))**4)**.25-1)*.20,np.abs(G[...,1]-1.125)-.405),(-.42,.70,-.30),(.42,1.55,.30),.014,cor=pint)
    zf=lambda x,y:(1-min(.99,abs(x)/pr(y))**4)**.25*(pr(y)*.55+.05); W=mistura(b,'hips','chest',lambda V:sm(1.02,1.20,V[:,1]))
    for y in (.86,.965,1.375): b.tubo(OU,W,[(S(t)*0+np.sign(S(t))*abs(S(t))**.5*pr(y)*1.015,y,np.sign(C(t))*abs(C(t))**.5*(pr(y)*.55+.05)*1.03) for t in np.linspace(0,2*pi,49)],.013,n=60,nu=6,ref=(0,1,0))
    # rachadura no peito: atadura e brasa la dentro
    L=[(.05,1.36),(.09,1.30),(.045,1.245),(.10,1.185),(.055,1.12),(.085,1.05)]; b.tubo(BR,W,[(x,y,zf(x,y)+.002) for x,y in L],[.010,.022,.016,.024,.014,.003],n=30,nu=7); [b.tubo(('2a2620',ARG),W,[(x+s*.030+.01*S(i*2.),y,zf(x,y)+.006) for i,(x,y) in enumerate(L)],[.006,.013,.010,.014,.009,.004],n=26,nu=6) for s in (1,-1)]
    for i in range(3): y=1.29-.09*i; b.tira(FX,W,[(x,y+.10*x+.012*S(i),zf(x,y)+.016) for x in np.linspace(-.06,.20,7)],(0,0,1),.038)
    for l,s in (('L',1),('R',-1)):
        a,f,h=J['ua'+l],J['fa'+l],J['ha'+l]; e=n1(f-a); g=n1(h-f); bloco(b,AZ,'ua'+l,a+[s*.005,.085,0],a+[s*.02,-.065,0],.110,.115,.035); [b.tubo(OU,'ua'+l,[a+[s*.02+x*.118,.0,.122*z] for x,z in ((-1,1),(0,1.02),(1,1))],.009,n=8,nu=5)]; osso(b,PD,'ua'+l,a+e*.05,f,.036); bloco(b,PD,'fa'+l,f+g*.02,h-g*.02,.082,.082,.024,cone=.16,cor=pint); [b.tubo(OU,'fa'+l,[f+g*q+A([C(t),0,S(t)])*.092 for t in np.linspace(0,6.28,14)],.008,n=20,nu=5,ref=(0,1,0)) for q in (.22,)]
        D,P_,T=b.eixos(l,g,(-s,0,0)); c=h+D*.085; bloco(b,PD,'ha'+l,h+D*.0,h+D*.16,.075,.090,.026,frente=T)
        for i in range(4): q=c+T*(.066-.044*i)+D*.075; bloco(b,PD,'ha'+l,q+P_*.0,q+D*.085+P_*.035,.019,.030,.010,frente=P_,h=.010)
        q=h+D*.05+T*.10; bloco(b,PD,'ha'+l,q,q+D*.10+P_*.03,.024,.026,.011,frente=P_,h=.010)
        u,k,t=J['ul'+l],J['ll'+l],b.tornozelo(l); osso(b,PD,'ul'+l,u-[0,.02,0],k,.046); bloco(b,PD,'ll'+l,k+[0,.02,0],[t[0],.10,0],.092,.100,.026,cone=-.14,cor=lambda V,K:np.where((S(V[:,1]*70)>.4)[:,None]&(V[:,1]>.2)[:,None]&(V[:,1]<.36)[:,None],hexa('2f4a5c'),K)); bloco(b,PD,'ll'+l,[t[0],.055,-.10],[t[0],.050,.20],.115,.052,.022,frente=(0,1,0))
    b.casca(PD,b.ys-.02,b.yn+.02,0,.0)
    b.cabeca(('a39b84',POR),larg=1.02,testa=.96,quei=.86,comp=.01,olho=(.140,.015),inc=.12,nariz=.85,nl=.35,boca=1.15,canto=.012,by=-.250,lab='4a4238',cova=.7,maca=1.,arcada=.8,orelha=1.,cor='1f3444',pintas=(((.20,.012,.24),(.10,.016,.10),'14222c',1.),((.13,.115,.30),(.10,.018,.10),'14222c',1.),((.10,-.22,.3,1),(.012,.20,.2),'2a2620',.8),((.17,-.06,.3,1),(.10,.012,.2),'2a2620',.8)))
    b.olhos('2a2a2a','cfc8b0','0e0c0c',R=.066,z=.262,palp=('2f4a5c',ARG),abre=.36,baixo=.08,ri=.34,rp=.30)
    b.tubo(('2f4a5c',LIS),'head',[b.c(0,-.40,.24),b.c(0,-.55,.30),b.c(0,-.72,.33),b.c(0,-.80,.40)],A([.050,.058,.066,.030])*U,n=18,nu=10)
    # nemes: pano listrado de pedra
    v=np.linspace(0,1,26)[:,None]; u=np.linspace(-1,1,60)[None]; th=u*2.30; q=np.abs(u); R=I(v,[0,.16,.36,.62,1],[.05,.33,.43,.54,.50])*U; Y=I(v,[0,.16,.36,.62,1],[.60,.50,.22,-.12,-.66])*U*(1-.0*q); X=np.stack([-S(th)*R*1.02,b.cx[1]+Y-.10*U*sm(.5,1,v)*(1-q),-C(th)*R*.88+b.cx[2]-.03+.05*sm(.8,1,q)],-1); X=b.fora(X,b.cx); b.folha(('46606e',LIS),'head',X,.016,AZ); b.tubo(OU,'head',[b.raio((S(t),.62,C(t)))*1.07*U+b.cx for t in np.linspace(-1.35,1.35,24)],.026*U,n=30,nu=7); b.tubo(OU,'head',[b.c(0,.27,.34),b.c(0,.36,.42),b.c(0,.46,.40),b.c(0,.50,.46)],A([.030,.034,.044,.012])*U,n=14,nu=8)

@fera(.46)
def espectro(b):
    PE=('9fb4c0',ARG); VE=('2c3f52',GAZ); V2=('1f2c3c',GAZ); CB=('1c2430',CAB); J=b.J; U=b.U; b.tronco(.140,.062,.085,peito=.118,prof=.62,pesc=.036); b.casca(PE,b.yp,b.yn+.02,0,.0); b.casca(VE,b.yq-.02,b.yp+.055,0,.008,des=lambda th,y:.004*np.abs(S(th*9+y*20)))
    y=[J[k][1] for k in ('xA','xB','xC')]; W=elo(b,[('hips',(0,1.3,0),J['xA']),('xA',J['xA'],J['xB']),('xB',J['xB'],J['xC']),('xC',J['xC'],(0,.05,-.16))],.40)
    b.saia(VE,b.yq+.05,.20,.215,of=.010,preg=13,fundo=.026,rasgo=.34,nv=40,nu=130,cau=.22,vento=.05,w=W,forma=1.1); b.saia(V2,b.yq+.06,.42,.200,of=.022,preg=9,fundo=.022,rasgo=.42,nv=34,nu=110,cau=.26,vento=-.06,w=W,forma=1.1)
    for l,s in (('L',1),('R',-1)): b.manga(PE,l,[.022,.031,.024,.026,.021],des=0); a,f,h=(J[k+l] for k in ('ua','fa','ha')); [b.mecha(V2,'fa'+l,[f+(h-f)*q,f+(h-f)*q+[s*.012,-.11,-.03],f+(h-f)*q+[s*.02,-.24,-.05]],.032,.008,n=10,m=6,cen=f+[0,.3,0]) for q in (.05,.3,.55,.8)]; b.manga(VE,l,[.030,.044,.040,.044,.052],ate=.60,des=.06); b.mao(PE,l,'pega' if l=='R' else 'solta',1.36,1.55,gr=.62,osso=.24,garra=('4a5a68',MAD) if l=='L' else None,curva=(.15,.28,.40,.52))
    grito=lambda P,Q,d:sx(sx(d,-eli(Q,[.150,.0,.40],[.095,.100,.17]),.03),-eli(P,[.006,-.300,.36],[.056,.105,.17]),.02)
    b.cabeca(PE,larg=.94,testa=1.14,quei=.76,gume=.30,comp=.075,olho=(.142,.0),inc=-.45,nariz=.42,nl=.35,boca=0,by=-.29,cova=1.5,orb=1.5,maca=1.1,arcada=.6,orelha=0,cor='101824',extra=grito,pintas=(((.150,-.17,.28),(.020,.17,.10),'2c3f52',.95),((.175,-.12,.26),(.010,.12,.10),'2c3f52',.7),((.0,-.300,.30),(.060,.110,.14),'0a0e16',1.),((.142,.0,.27),(.10,.10,.12),'0c121c',.9)))
    for s in (1,-1): b.bola(('dfeaf2',CON),'head',b.c(s*.134,-.004,.235),(.046 if s>0 else .038)*U,7); b.bola(('0c1016',CON),'head',b.c(s*.128,-.014,.235+(.042 if s>0 else .034)),.013*U,4); b.mecha(CB,'head',[b.c(s*x,y_,b.supf(s*x,y_)+.008) for x,y_ in ((.055,.215),(.12,.185),(.20,.12))],.016*U,.010*U,n=7,m=6)
    b.longo(lambda i,u:(('1c2430','26313f','161c26')[i%3],CAB),22,.72,larg=.080,alt=.040,abre=2.30,flare=.20,onda=.085,topo=1.42,frente=.12,pts=26,desl=.05)
    # veu de carpideira
    v=np.linspace(0,1,30)[:,None]; u=np.linspace(-1,1,70)[None]; th=pi+u*1.75; R=I(v,[0,.12,.35,1],[.06*U,.44*U,.56*U,.78*U]); X=np.stack([S(th)*(R+.022*S(th*8)*v),b.cx[1]+.50*U-I(v,[0,.12,.35,1],[-.02,.08,.40,1.30])*U-.12*np.abs(S(th*5.3))*sm(.75,1,v),C(th)*(R*.92)+b.cx[2]-.02-.12*v**2],-1); X=b.fora(X,b.cx); b.folha(('3a4c60',GAZ),lambda V:(lambda t:b.peso('head',V)*(1-t)+b.peso('capa',V)*t)(sm(b.yn+.05,b.yn-.25,V[:,1])[:,None]),X,.004)
    c,e=pega(b); D=n1(J['haR']-J['faR']); b.tubo(MADE,'haR',[c-e*.055,c+e*.055],.0145,n=6,nu=7); o=c+e*.060; q=np.linspace(0,1,9); b.tubo(('c8963c',MET,1),'haR',[o+e*t*.105 for t in q],[.014,.030,.036,.040,.044,.050,.062,.070],n=16,nu=14); b.bola(BR,'haR',o+e*.112,.020,6)

@fera(.44)
def troll(b):
    LO=('4c4a3a',ARG); MU=('4a5a3c',PEL); RA=('3a2f28',MAD); PD=('6c6e70',ARG); J=b.J; U=b.U; rg=np.random.default_rng(9); m=musgo('46563a',7.,.8); b.tronco(.36,.26,.26,prof=.75,pesc=.12,ys=1.42)
    aR,aL=J['uaR'],J['uaL']; Wt=mistura(b,'hips','chest',lambda V:sm(.95,1.15,V[:,1]))
    def corpo(G): d=su(eli(G,(.02,1.18,-.02),(.36,.34,.27)),eli(G,(.0,.92,.02),(.27,.24,.25)),.16); d=su(d,cap(G,(.10,1.36,-.08),aL+A([.0,.03,-.01]),.21,.17),.14); d=su(d,cap(G,(-.10,1.33,-.02),aR,.13,.095),.10); d=su(d,cap(G,(0,1.35,0),J['head']+A([0,.12,-.05]),.15,.13),.08); return d+.016*S(G[...,0]*17+1)*S(G[...,1]*13)*S(G[...,2]*15+2)
    b.sdf(LO,Wt,corpo,(-.62,.62,-.42),(.92,1.80,.42),.018,cor=m)
    def pe_(a,y): d=n1((S(a),0,C(a))); t=np.linspace(.75,.02,120)[:,None]; Q=A([0,y,0])+d*t; k=corpo(Q)<0; return (Q[np.argmax(k)] if k.any() else None),d
    for k_ in range(4):                                                          # babados de lodo escorrido
        y0=1.36-.15*k_; n=15; 
        for i in range(n):
            a=(i+.5*(k_%2))/n*2*pi+rg.normal()*.08; p,d=pe_(a,y0+.03*S(i*1.9)); L=rg.uniform(.11,.23); q,_=pe_(a,y0-L*.55); e,_=pe_(a,y0-L)
            if p is None or q is None or e is None: continue
            b.mecha(LO if (i+k_)%3 else ('3c4430',ARG),Wt,[p-d*.02,q+d*.022,e+d*.030],.052*rg.uniform(.8,1.3),.030,sul=2,n=9,m=7,cen=A([0,p[1],0]),perfil=([0,.3,.75,1],[.9,1,.62,.38]))
    for i in range(9): a=rg.uniform(-1.6,1.6); p,d=pe_(a,rg.uniform(.85,1.40)); p is not None and b.sdf(PD,Wt,lambda G,p=p,r=rg.uniform(.7,1.3,3)*.034:eli(G,p,r)+.004*S(G[...,0]*90)*S(G[...,1]*80),p-.07,p+.07,.010)
    for a0,y0,y1 in ((-1.5,1.42,.90),(-.9,1.46,.86)): P=[q+d*.040 for q,d in (pe_(a0+t*2.3,y0+(y1-y0)*t) for t in np.linspace(0,1,14)) if q is not None and np.hypot(q[0],q[2])<.46]; b.tubo(RA,Wt,P,[.012,.019,.017,.008],n=30,nu=7)
    for l,s in (('L',1),('R',-1)):
        g=1.55 if l=='L' else .72; a,f,h=J['ua'+l],J['fa'+l],J['ha'+l]; b.tubo(LO,'braco:'+l,[a,(a+f)/2,f,(f+h)/2,h],A([.115,.090,.070,.085,.075])*g,n=26,nu=14,desl=lambda t,th:.10*S(th*3+t*14)*S(t*23),cor=m); 
        for k in range(3): P=[a*(1-t)+f*t if t<1 else f*(2-t)+h*(t-1) for t in np.linspace(.15,1.95,12)]; r=.080*g; P=[q+A([C(i*.9+k*2.1)*r,0,S(i*.9+k*2.1)*r]) for i,q in enumerate(P)]; b.tubo(RA,'braco:'+l,P,[.018,.015,.012,.006],n=34,nu=6)
        b.mao(LO,l,'solta',2.9 if l=='L' else 1.85,1.05 if l=='L' else 1.45,gr=1.15 if l=='L' else .8,osso=.22,garra=('3a2f28',MAD),curva=(.3,.45,.6,.75)); u,k,t=J['ul'+l],J['ll'+l],b.tornozelo(l); b.tubo(LO,'perna:'+l,[u+[0,.02,0],(u+k)/2,k,(k+t)/2,t],[.150,.125,.095,.105,.120],n=22,nu=14,desl=lambda q,th:.08*S(th*3+q*17),cor=m); b.pe(LO,l,1.95,bota=False,dedos=True)
        for j in range(5): a_=j*1.25+s; b.tubo(RA,'ll'+l,[k+[C(a_)*.09,.02,S(a_)*.09],k+[C(a_)*.115,-.18,S(a_)*.115],[t[0]+C(a_+.4)*.15,.02,t[2]+S(a_+.4)*.15],[t[0]+C(a_+.4)*.23,.012,t[2]+S(a_+.4)*.23]],[.013,.013,.011,.004],n=14,nu=6)
    b.cabeca(LO,larg=1.22,testa=.86,quei=1.35,comp=-.04,olho=(.150,.030),inc=-.1,nariz=1.7,nl=-.05,boca=2.5,labio=1.0,canto=-.075,by=-.215,lab='2e2c22',cova=1.6,maca=1.5,arcada=1.7,orelha=.8,cor='1c1c16',pintas=(((-.2,.25,.2,1),(.14,.10,.16),'46563a',.8),((.18,.10,.25,1),(.05,.05,.08),'46563a',.7),((.05,-.36,.28,1),(.10,.05,.1),'46563a',.7)))
    b.olhos('e09a34','e09a34','120c08',R=.092,z=.236,palp=LO,abre=.26,baixo=.14,ri=1.2,rp=.16,lado=(1,0)); b.olhos('8a8a78','b4b29c','120c08',R=.044,z=.262,palp=LO,abre=.40,baixo=.14,ri=.5,rp=.26,lado=(0,1))
    for i,x in enumerate((-.19,-.12,-.045,.03,.10,.17)): dente(b,'head',b.c(x,-.225-.28*x*x*8*.35,b.supf(x,-.24)-.012),(.1*S(i*4.),(1 if i%2 else -1),.1),(.050+.02*S(i*7.))*U,.021*U,('9a937c',ARG))
    for i in range(15): a=(i/14-.5)*4.6; p=b.raio((S(a),.9-.12*abs(a),C(a)*.8)); q=p*U+b.cx; b.tubo(RA if i%3 else MU,'head',[q*.98+b.cx*.02,q+A([S(a)*.05,.05,C(a)*.02]),q+A([S(a)*.12,-.02,C(a)*.05]),q+A([S(a)*.13,-.16-.05*S(i*3.),C(a)*.06])],[.016,.014,.011,.004],n=14,nu=6)
    # lapide torta e cruz enterradas no lombo
    bloco(b,PD,Wt,(.24,1.42,-.24),(.36,1.92,-.36),.115,.040,.030,frente=(-.2,.2,1)); c=A([-.13,1.36,-.26]); u_=n1((-.34,1,-.25)); b.tubo(MADE,Wt,[c,c+u_*.46],.024,n=6,nu=6); b.tubo(MADE,Wt,[c+u_*.30-A([.11,.035,0]),c+u_*.30+A([.11,.035,0])],.021,n=6,nu=6)
    for p,r in (((.42,1.60,.02),.050),((.50,1.555,.07),.034),((.36,1.625,.10),.028),((-.24,1.44,.08),.034)):
        yy=np.linspace(1.95,1.0,300); q=np.stack([0*yy+p[0],yy,0*yy+p[2]],-1); k=corpo(q)<0; p=q[np.argmax(k)]
        if not k.any(): continue
        b.tubo(('9a9684',ARG),'chest',[p-[0,.05,0],p+[.006,r,0]],r*.30,n=6,nu=6); cuia(b,('5c5468',ARG),'chest',p+[.006,r*.75,0],(r,r*.75,r),1.6,.006,(0,.2),6,14)

@fera(.42)
def lobo(b):
    PE=('2e2c34',PEL); OS=(OSSO,ARG); J=b.J; rg=np.random.default_rng(2); Wt=mistura(b,'hips','chest',lambda V:sm(-.22,.08,V[:,2]))
    def corpo(G): d=su(eli(G,(0,.70,.18),(.165,.215,.25)),cap(G,(0,.70,.02),(0,.72,-.30),.092,.085),.12); d=su(d,eli(G,(0,.68,-.40),(.120,.125,.145)),.08); d=su(d,cap(G,(0,.80,.30),(0,.98,.44),.105,.085),.08); q=np.abs(G[...,0]); s=np.exp(-((G[...,2]-.12)/.16)**2)*np.exp(-((G[...,1]-.70)/.14)**2)*(q>.05); return d+.013*np.maximum(0,S((G[...,2]+.25*(G[...,1]-.7))*78))*s
    # o cranio gira na nuca, nao na testa; o pescoco divide o giro
    n0,n1_o=J['nk'],A([0,.945,.425]); d_=n1_o-n0
    def Wp(V): w=Wt(V); t=(V-n0)@d_/(d_@d_)*(V[:,1]>.74); a=sm(-.15,.45,t)[:,None]; c=sm(.45,1.0,t)[:,None]; w=w*(1-a); w[:,b.nomes.index('nk')]+=(a*(1-c))[:,0]; w[:,b.nomes.index('head')]+=(a*c)[:,0]; return w
    b.sdf(PE,Wp,corpo,(-.24,.42,-.60),(.24,1.10,.58),.012)
    for s in (1,-1):
        for i in range(4): z=.045+i*.0805; P=[]; 
        for i in range(4):
            z=-.018+i*.0805; P=[]
            for y in np.linspace(.60,.80,6):
                zz=z-.25*(y-.7); x=np.linspace(.26,.02,80); D=corpo(np.stack([x,0*x+y,0*x+zz],-1)); P.append((s*(x[np.argmax(D<0)]+.001),y,zz))
            b.tubo(BR,Wt,P,[.002,.0085,.010,.007,.002],n=14,nu=6)
    for n,x in (('R',-1),('L',1)):
        for a,k,pz in ((J['f'+n],J['f'+n+'2'],.40),(J['b'+n],J['b'+n+'2'],-.40)):
            o='f'+n if pz>0 else 'b'+n; f=A([a[0]*1.04,.045,pz]); W=elo(b,[(o,a,k),(o+'2',k,f)],.18); t=(k+f)/2+[0,.0,-.035 if pz<0 else .0]; b.tubo(PE,W,[a*[.55,1,1]+[0,.05,0],a,(a+k)/2,k,t,f],[.075,.066,.034,.026,.017,.022],n=26,nu=10); b.bola(PE,o+'2',k,.031,6); b.sdf(PE,o+'2',lambda G,f=f:su(eli(G,f+A([0,-.012,.028]),(.046,.034,.062)),np.minimum(cap(G,f+A([.022,-.018,.07]),f+A([.026,-.022,.095]),.019),np.minimum(cap(G,f+A([-.022,-.018,.07]),f+A([-.026,-.022,.095]),.019),cap(G,f+A([0,-.016,.08]),f+A([0,-.022,.108]),.019))),.012),f-.14,f+.15,.009); [dente(b,o+'2',f+A([q,-.024,.108-.10*abs(q)]),(q*2,-.35,1),.036,.008,('8a8474',MAD)) for q in (-.026,0,.026)]
    # cabeca: caveira grande de cao
    U=.50; h=J['head']; cx=A([0,h[1]+.10,h[2]+.02]); b.U=U; b.cx=cx; c=lambda x,y,z:A([x,y,z])*U+cx; J['head']=n1_o; b.ossos=[[k,*np.round(v,4).tolist()] for k,v in J.items()]
    cr=lambda P:su(eli(P,[0,.03,-.04],[.30,.27,.32]),eli(P,[0,-.06,.05],[.24,.20,.26]),.1)
    def cab(G): P=(G-cx)/U; Q=np.stack([np.abs(P[...,0]),P[...,1],P[...,2]],-1); d=cr(P); d=su(d,cap(Q,[0,-.05,.24],[0,-.13,.72],.125,.072),.12); d=su(d,cap(Q,[.05,.135,.22],[.20,.165,.12],.05,.04),.05); d=su(d,cap(Q,[.16,-.08,.20],[.25,-.03,-.02],.05,.045),.06); d=sx(d,-eli(Q,[.150,.045,.27],[.085,.075,.11]),.03); d=sx(d,-cap(Q,[.028,-.105,.80],[.030,-.075,.68],.030,.012),.015); d=np.maximum(d,-(P[...,1]+.185+.02*S(P[...,2]*30))); return sx(d,-cap(Q,[.0,.33,.1],[0,.20,.32],.012,.006),.01)*U
    def cc(V,K): P=(V-cx)/U; o=np.exp(-(((np.abs(P[:,0])-.150)/.085)**2+((P[:,1]-.045)/.08)**2+((P[:,2]-.27)/.12)**2))[:,None]; n=np.exp(-(((np.abs(P[:,0])-.028)/.03)**2+((P[:,1]+.09)/.04)**2+((P[:,2]-.76)/.06)**2))[:,None]; t=sm(.06,-.10,P[:,2])[:,None]; K=K*(1-t)+hexa('2e2c34')*t; return K*(1-np.maximum(o,n)*.93)
    b.sdf(OS,'head',cab,cx-U*A([.5,.4,.5]),cx+U*A([.5,.5,.95]),.0085*U,cor=cc,tri=5200); b.rosto(cab,'z',cx+U*A([0,-.03,0]))
    def queixo(G): P=(G-cx)/U; Q=np.stack([np.abs(P[...,0]),P[...,1],P[...,2]],-1); d=su(cap(Q,[.17,-.17,.06],[.030,-.285,.62],.050,.038),cap(Q,[0,-.285,.62],[0,-.28,.50],.050,.02),.04); return d*U
    b.sdf(OS,'jaw',queixo,cx-U*A([.4,.5,.2]),cx+U*A([.4,.1,.85]),.012*U,cor=lambda V,K:K*.85)
    for s in (1,-1):
        for i in range(5): z=.62-.085*i; x=.050+.028*i; dente(b,'head',c(s*x,-.165,z),(s*.05,-1,.08),(.105 if i==0 else .050+.01*(i%2))*U,.017*U); dente(b,'jaw',c(s*(x*.92-.006),-.262+.018*i,z-.045),(s*.05,1,.05),(.080 if i==0 else .040)*U,.015*U)
        b.bola(BR,'head',c(s*.150,.045,.205),(.034 if s>0 else .027)*U,6); b.mecha(PE,'head',[c(s*.17,.20,-.05),c(s*.26,.40,-.10),c(s*(.34 if s>0 else .22),.56,-.16)],.085*U,.035*U,n=9,m=8,sul=2,cen=cx,perfil=([0,.3,.7,1],[.8,1,.6,.04]))
    for i in range(26):
        t=i/25; z=.50-.98*t; y=I(z,[-.48,-.30,0,.2,.35,.50],[.80,.80,.80,.92,1.05,1.12]); x=rg.uniform(-.06,.06); L=.17-.08*t; o='chest' if z>-.05 else 'hips'; p=A([x,y-.03,z]); b.mecha(PE,o,[p,p+[x*.8,L*.7,-L*.45],p+[x*1.5,L*.85,-L*1.25]],.034,.020,n=8,m=6,sul=2,cen=p-[0,.3,0],perfil=([0,.3,.7,1],[.8,1,.6,.04]))
    for i in range(14): a=rg.uniform(-2.4,2.4); p=A([S(a)*.10,.92+.10*C(a)*.5,.36-.05*C(a)]); b.mecha(PE,Wp,[p,p+[S(a)*.07,.0,-.05],p+[S(a)*.09,-.09,-.10]],.036,.022,n=8,m=6,sul=2,cen=A([0,.9,.4]),perfil=([0,.3,.7,1],[.8,1,.6,.04]))
    xa,xb=J['xA'],J['xB']; b.tubo(PE,elo(b,[('xA',xa,xb),('xB',xb,xb+[0,.22,-.18])]),[xa+[0,0,.10],xa,(xa+xb)/2-[0,.03,0],xb,xb+[0,.12,-.10],xb+[.03,.25,-.09],xb+[.02,.27,.0],xb+[0,.20,.01]],[.040,.030,.022,.020,.018,.014,.010,.003],n=34,nu=8)
    o=A([0,.90,.375]); nr=n1((0,.82,.55)); b.anel(COU_,'chest',o,nr,.128,.017,28,7); [dente(b,'chest',o+(n1(np.cross(nr,(1,0,0)))*C(a)+A([1,0,0])*S(a))*.140,(n1(np.cross(nr,(1,0,0)))*C(a)+A([1,0,0])*S(a)),.045,.011,('56565c',MET)) for a in np.linspace(.6,5.7,8)]
    for i in range(8): b.anel(FE,'chest',(.055+.006*i,.79-.050*i,.455-.006*i),(1,0,.3) if i%2 else (.2,.1,1),.020,.0065,12,5,(1,1.5))

@fera(.42)
def aranha(b):
    PE=('38323e',PEL); PT=('4a4250',ARG); SE=('a8a494',GAZ); J=b.J; rg=np.random.default_rng(5); H='hips'
    ab=lambda G:su(eli(G,(0,.86,-.46),(.34,.34,.38)),eli(G,(.02,.74,-.86),(.10,.10,.16)),.18)+.012*S(G[...,0]*15)*S(G[...,1]*14)*S(G[...,2]*13)
    def cp(V,K): p=V-A([0,.86,-.46]); q=np.abs(p[:,0]); cav=np.maximum(np.exp(-((q/.11)**2+((p[:,2]+.02)/.13)**2)*1.5),np.exp(-((q/.07)**2+((p[:,2]+.17)/.08)**2)*1.5))*(p[:,1]>.1); fu=np.exp(-(((q-.055)/.034)**2+((p[:,2]-.0)/.040)**2))*(p[:,1]>.1); K=K*(1-cav[:,None])+hexa('a8a494')*cav[:,None]; return K*(1-fu[:,None]*.95)
    b.sdf(PT,H,ab,(-.45,.42,-1.10),(.45,1.30,.0),.018,cor=cp)
    P=[]; 
    for t in np.linspace(-1.05,1.75,22): d=n1((.30,C(t),-S(t)*1.0+.0)); r=np.linspace(.2,.55,90)[:,None]; Q=A([0,.86,-.46])+d*r; P.append(Q[np.argmax(ab(Q)>0)]+d*.002)
    b.ponto(('c4bda8',GAZ),H,P,A(P)-A([0,.86,-.46]),r=.0062,passo=.045); b.sdf(PE,H,lambda G:su(eli(G,(0,.59,.04),(.165,.125,.20)),cap(G,(0,.62,-.10),(0,.70,-.22),.06,.07),.06),(-.25,.4,-.32),(.25,.80,.30),.013)
    hd=A([0,.66,.36]); cab=lambda G:su(su(eli(G,hd,(.185,.165,.165)),eli(G,hd+A([0,-.09,.07]),(.12,.085,.11)),.07),cap(G,(0,.60,.12),hd,.09),.05); b.sdf(PE,'head',cab,hd-.30,hd+.30,.010,tri=2600)
    for s in (1,-1): b.bola(AMB,'head',hd+[s*.072,.035,.118],.062 if s>0 else .054,10,cor=lambda v,K:np.where((v<.30)[:,None],hexa('100a08'),K*(.55+.6*sm(1.,.3,v))[:,None])); [b.bola(('100c12',CON),'head',hd+A(p)*[s,1,1],r,6) for p,r in (((.150,.075,.075),.030),((.055,.125,.085),.024),((.125,.130,.030),.018))]; q=hd+[s*.045,-.115,.135]; b.bola(PE,'head',q,.040,6); b.tubo(('1c181e',MAD),'head',[q+[0,-.01,.02],q+[s*.028,-.075,.060],q+[s*.006,-.155,.035]],[.030,.022,.002],n=10,nu=8); q=hd+[s*.115,-.09,.10]; b.tubo(('4a4250',LIS),'head',[q,q+[s*.07,-.02,.10],q+[s*.05,-.12,.16],q+[s*.0,-.17,.14]],[.020,.016,.013,.017],n=14,nu=7)
    for n,s in (('R',-1),('L',1)):
        for i in range(4):
            l,m=J['l%s%d'%(n,i)],J['m%s%d'%(n,i)]; d=n1((m-l)*[1,0,1]); f=m+d*.33; f[1]=.012; W=elo(b,[('l%s%d'%(n,i),l,m),('m%s%d'%(n,i),m,f)],.10); k=m*[1,.5,1]+f*[0,0,0]+[0,.06,0]+d*.17; b.tubo(('453d4c',LIS),W,[l*[.6,1,.8],l+d*.02,(l+m)/2+[0,.05,0],m,k,(k+f)/2+d*.03,f],[.045,.036,.021,.026,.017,.013,.004],n=40,nu=8); [b.bola(PE,W,p,r,6) for p,r in ((m,.034),(k,.024),(l+d*.03,.044))]
            for j in range(5): t=.25+.15*j; p=l*(1-t)+m*t+[0,.05*S(t*pi),0]; b.mecha(PE,W,[p,p+d*.02+[0,.05,0],p+d*.045+[0,.085,0]],.009,.006,n=5,m=5,sul=2,cen=p-[0,.2,0])
    for p,r in (((.17,.60,-.62),.090),((-.19,.63,-.52),.070),((.03,.52,-.74),.060)): p=A(p); b.sdf(SE,H,lambda G,p=p,r=r:eli(G,p,(r*.8,r*1.35,r*.8))+.004*S((G[...,1]+G[...,0]*.4)*150),p-r*1.6,p+r*1.6,.011); b.tubo(SE,H,[p+[0,r,0],A([p[0]*.7,.86,p[2]*.9])],.005,n=6,nu=5)

@fera(.42)
def wyrm(b):
    PE=('2c4c58',ESC); PC=('2c4c58',ARG); BA='7c7a72'; CH=('8a8272',MAD); ME=('4a3a54',GAZ); J=b.J; H,s1,s2,s3,h,t1,t2,t3=(J[k] for k in ('hips','s1','s2','s3','head','t1','t2','t3')); fim=t3+[ .55,.18,.10]
    seg=[('t3',fim,t3),('t2',t3,t2),('t1',t2,t1),('hips',t1,H),('hips',H,s1),('s1',s1,s2),('s2',s2,s3),('s3',s3,h)]; W=elo(b,seg,.25)
    P=[fim,t3,t2,t1,H,(H+s1)/2+[0,-.05,0],s1,s2,s3,h+[0,-.02,-.05]]; R=[.020,.060,.105,.185,.285,.300,.245,.155,.115,.125]
    n=150; b.tubo(PE,W,P,R,n=n,nu=30,ref=(1,0,0),rep=(22,64),cor=lambda V,K:(lambda f:K*(1-f)+hexa(BA)*f)((lambda X:sm(.25,.75,-X[:,1]))(np.c_[V[:,0],frente_(V,P,n),V[:,0]])[:,None]))
    Q=cat(P,40); T=np.gradient(Q,axis=0); Rr=cat(R,40)[:,0]
    for i in range(3,38,1): t=n1(T[i]); u=n1(np.cross(t,(1,0,0))); u=u if (u[1]-u[2])>0 else -u; p=Q[i]+u*Rr[i]*.90; L=.05+Rr[i]*.52; b.mecha(CH,W,[p,p+u*L*.7-t*L*.25,p+u*L-t*L*.8],.030+Rr[i]*.10,.016,n=6,m=6,sul=2,cen=Q[i])
    # quatro patas de arame
    for s in (1,-1):
        for o,x,z0,k,f in (('s1',.20,.0,(.42,.62,.22),(.40,.05,.34)),('hips',.22,-.95,(.48,.60,-.72),(.46,.05,-.95))): a=A([s*x,.82 if o=='s1' else .72,z0]); k_=A(k)*[s,1,1]; f_=A(f)*[s,1,1]; W_='hips'; b.tubo(PC,W_,[a*[.3,1,1],a,(a+k_)/2,k_,(k_+f_)/2,f_],[.15,.13,.066,.050,.034,.042],n=24,nu=10); b.bola(PC,W_,k_,.060,6); [(b.tubo(PC,W_,[f_,f_+A([q*.09,-.012,.10]),f_+A([q*.13,-.028,.17])],[.036,.028,.022],n=8,nu=7),dente(b,W_,f_+A([q*.13,-.024,.175]),(q,-.25,1),.075,.017,CH)) for q in (-1,0,1)]
        w1,w2=J['wL' if s>0 else 'wR'],J['wL2' if s>0 else 'wR2']; l='L' if s>0 else 'R'; pt=[w2+[s*.75,.10,-.25],w2+[s*.55,-.75,-.45],w2+[s*.0,-1.20,-.55],w2+[-s*.60,-1.25,-.55]]; o=A([s*.18,1.10,-.05]); Wa=elo(b,[('s1',o,w1),('w'+l,w1,w2),('w'+l+'2',w2,w2+[s*.75,-.3,-.3])],.20)
        b.tubo(PC,Wa,[o,w1,(w1+w2)/2+[0,.10,0],w2],[.085,.060,.040,.050],n=22,nu=9); b.bola(PC,'w'+l+'2',w2,.062,7); dente(b,'w'+l+'2',w2+[0,.03,.02],(-s*.2,1,.4),.20,.030,CH)
        asa(b,Wa,w2,pt,ME,PC,.034,.26,.07); raiz=[(w1*(1-t)+w2*t) for t in np.linspace(0,1,9)]; ba=[A([s*.22,.95,-.42])*(1-t)+pt[-1]*t+A([0,.18*S(t*pi),0]) for t in np.linspace(0,1,9)]; v=np.linspace(0,1,8)[:,None,None]; X=A(raiz)[None]*(1-v)+A(ba)[None]*v+A([0,0,-.05])*S(v*pi); b.folha(ME,Wa,X,.007)
        for q0,q1 in ((w2*.6+pt[1]*.4,pt[1]*.55+pt[2]*.45),(A(raiz[4]),A(ba[6]))): b.ponto(('8a8474',GAZ),Wa,[q0*(1-t)+q1*t+[0,0,.012] for t in np.linspace(.1,.9,14)],(0,0,1),r=.007,passo=.075)
    # cabeca comprida e desproporcional
    U=1.0; b.U=U; d=A([0,-.10,1.]); d=n1(d); c0=h+[0,.10,.06]; b.cx=c0; loc=lambda G:(G-c0)/U; c=lambda x,y,z:A([x,y,z])*U+c0
    def cab(G): P=loc(G); Q=np.stack([np.abs(P[...,0]),P[...,1],P[...,2]],-1); g=su(eli(P,[0,.02,-.02],[.21,.20,.27]),cap(Q,[.02,-.03,.20],[.0,-.13,.78],.125,.070),.12); g=su(g,cap(Q,[.045,-.105,.78],[.035,-.10,.70],.050,.04),.05); g=su(g,cap(Q,[.05,.120,.20],[.19,.170,.02],.05,.035),.04); g=su(g,cap(Q,[.12,-.09,.16],[.20,-.05,-.05],.05,.05),.06); g=sx(g,-eli(Q,[.140,.045,.155],[.062,.060,.070]),.03); g=sx(g,-cap(Q,[.050,-.085,.88],[.045,-.060,.76],.020,.010),.012); return np.maximum(g,-(P[...,1]+.165+.02*S(P[...,2]*22)))*U
    def cc(V,K): P=loc(V); o=np.exp(-(((np.abs(P[:,0])-.14)/.07)**2+((P[:,1]-.045)/.06)**2+((P[:,2]-.17)/.08)**2))[:,None]; f=(sm(.35,.85,P[:,2])*.35)[:,None]; K=K*(1-f)+hexa('8fa0a0')*f; return K*(1-.8*o)
    b.sdf(PC,'head',cab,c0-U*A([.4,.35,.4]),c0+U*A([.4,.4,1.]),.0085*U,cor=cc,tri=5200); b.rosto(cab,'z',c0+U*A([0,-.03,0]))
    b.sdf(PC,'jaw',lambda G:(lambda Q:su(cap(Q,[.13,-.17,.05],[.030,-.265,.66],.055,.042),cap(Q,[0,-.27,.68],[0,-.23,.30],.052,.05),.05))((lambda P:np.stack([np.abs(P[...,0]),P[...,1],P[...,2]],-1))(loc(G)))*U,c0-U*A([.3,.45,.15]),c0+U*A([.3,.0,.85]),.013*U,cor=lambda V,K:K*.9)
    b.tubo(BR,'jaw',[c(0,-.185,.06),c(.01,-.205,.28),c(0,-.225,.46)],A([.075,.060,.018])*U,n=14,nu=9)
    for s in (1,-1):
        b.bola(AMB,'head',c(s*.135,.045,.120),(.060 if s>0 else .054)*U,10,frente=(s*.75,.05,.7),cor=lambda v,K:K*(.5+.7*sm(1.,.2,v))[:,None]); f=n1((s*.75,.05,.7)); b.bola(('0e0a0a',CON),'head',c(s*.135,.045,.120)+f*.056*U,A([.010,.040,.010])*U,5,frente=f)
        for i in range(6): z=.74-.10*i; x=.052+.018*i; dente(b,'head',c(s*x,-.150,z),(s*.05,-1,.05),(.105 if i in(0,2) else .055)*U,.016*U); dente(b,'jaw',c(s*(x*.85-.004),-.240+.014*i,z-.09),(s*.05,1,.05),(.080 if i==0 else .045)*U,.014*U)
        b.tubo(CH,'head',[c(*q) for q in ((s*.12,.14,-.05),(s*.20,.28,-.22),(s*.28,.32,-.44),(s*.38,.20,-.58),(s*.42,.04,-.52),(s*.38,-.02,-.40),(s*.35,.04,-.36))],A([.060,.054,.046,.038,.028,.018,.006])*U,n=34,nu=9,desl=lambda t,th:.07*S(t*110)); [b.mecha(('38303f',CAB),'head',[c(s*(.17+.02*i),-.06-.03*i,-.02),c(s*(.24+.02*i),-.10-.04*i,-.16),c(s*(.27+.02*i),-.16-.06*i,-.32)],.040*U,.018*U,n=9,m=6,sul=2,cen=c0) for i in range(3)]
    b.mecha(('38303f',CAB),'jaw',[c(0,-.30,.64),c(.01,-.40,.66),c(-.02,-.52,.58)],.040*U,.030*U,n=9,m=7,cen=c0)
def frente_(V,P,n):
    """de que lado do eixo da serpente o ponto esta: +1 lombo, -1 barriga"""
    Q=cat(P,n); T=np.gradient(Q,axis=0); u=np.cross(T,(1,0,0)); u/=np.linalg.norm(u,axis=1)[:,None]+1e-9; u*=np.where((u[:,1]-u[:,2])>0,1,-1)[:,None]; i=cKDTree(Q).query(V)[1]; q=V-Q[i]; return (q*u[i]).sum(1)/(np.linalg.norm(q,axis=1)+1e-9)

if __name__=='__main__':
    for k in sys.argv[1:] or FERAS: grava_fera(k,FERAS[k])

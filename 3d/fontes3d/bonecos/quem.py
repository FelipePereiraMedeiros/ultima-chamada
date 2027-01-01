"""Os dez bonecos. Cada um e uma forma simples que se le de longe, com um material que manda:
criatura pano remendado · mumia carretel de gaze · dracula cone de veludo · lobisomem feltro la · sereia cera e alga
helsing couro em A · fantasma porcelana e capa · medusa serpentes de massa · morgana galhada e penas · noiva linha fina sobre sino de papel"""
from oficina import *
QUEM={}
def boneco(cab,K,esc):
    def d(f): f.cab,f.K,f.esc=cab,K,esc; QUEM[f.__name__]=f; return f
    return d
def braco(de):
    def d(f): QUEM[de].braco=f; return f
    return d
ex=lambda b:getattr(b,'eix',None)
OURO=('c49647',MET); PRATA=('a9aab0',MET); FERRO=('5a5450',MET)

# ---------------------------------------------------------------- FANTASMA
@boneco(.47,1.36,.875)
def fantasma(b):
    PT=('2f2b3b',FEL); CP=('262334',FEL); FO=('a01d30',SED); LI=('d8d6d4',SED); CO=('74222f',SED)
    b.tronco(.165,.098,.118,prof=.60)
    b.casca(LI,b.yc,b.ys+.02,0,.003); b.casca(CO,b.yq-.05,b.ys-.02,lambda y:.02+.60*sm(b.yp-.1,b.ys,y)+.42*sm(b.yq+.02,b.yq-.05,y),.010)
    V=lambda y:.22+.62*sm(b.yc,b.ys,y)**.8+.10*sm(b.yc,b.yq,y); b.casca(PT,b.yq-.02,b.ys+.012,V,.020,nu=60)
    b.saia(PT,b.yq+.005,b.yq-.50,.235,th0=lambda v:.30+.55*v**.8,of=.022,preg=9,fundo=.022,rasgo=.04)
    for s in (1,-1):
        t=np.linspace(0,1,34)[:,None]; y=b.yc+.01+(b.ys+.006-b.yc)*t; w=I(t,[0,.55,.74,.77,.86,1],[.05,.40,.62,.30,.42,.30]); u=np.linspace(0,1,8)[None]; th=(V(y)-.02+w*u)*s; X=b.corpo(y*np.ones_like(th)+u*.028*sm(.55,.75,t)*(t<.75),th,.032+.008*S(u*pi)); b.folha(('3a3648',SED),'tronco',b.fora(X,(0,b.yp,0)),.006)
        for i in range(3): b.bola(OURO,'tronco',b.corpo(b.yc-.012+i*.056,.17*s,.022),(.0205,.0205,.009),7)
        b.quadril(('2b2833',FEL),.062) if s>0 else 0; b.perna(('3a3644',LIS),'L' if s>0 else 'R',[.060,.056,.042,.038]); b.perna(('30282a',COU),'L' if s>0 else 'R',[.048,.047,.040,.040],de=.66,des=.03); b.pe(('30282a',COU),'L' if s>0 else 'R',1.22)
    b.capa(CP,FO,.05,.185,preg=6.,x=(.09,.92,1.10,1.22,1.42),fundo=.040,rasgo=.05); b.gola(CP,FO,.18,.135,fio=OURO,ass=.20,esp=.012)
    b.tubo(LI,'head',[(0,b.ys-.03,-.01),(0,b.yn+.05,b.zc-.01)],.038,n=8); 
    for i in range(3):                                                             # babado: tres panos franzidos em leque
        L=(.115,.100,.080)[i]; W=(.074,.062,.048)[i]; y0=b.ys-.006-(2-i)*.034; n=(6,5,4)[i]; v=np.linspace(0,1,12)[:,None]; u=np.linspace(-1,1,n*9)[None]; k=v**.8; X=np.stack([u*(.012+(W-.012)*k),y0-L*v*(1-.22*u**2),b.corpo(b.ys-.03,0.,.03)[2]+.010+.009*i+.012*S(v*pi*.6)+.0095*S(u*n*pi+i*1.1)*k-.012*u**2],-1); b.folha(LI,'chest',b.fora(X,(0,y0,0)),.003,dec=1.6)
    bz=[A([s*.088,b.ys-.034,.098]) for s in (1,-1)]; pc=A([0,b.ys-.012,b.corpo(b.ys-.02,0.,.03)[2]+.040])
    for p in (*bz,pc): b.bola(OURO,'chest',p,(.026,.026,.012),8); b.bola(('c91f33',GEM),'chest',p+[0,0,.008],(.015,.015,.010),6)
    for q in (.045,.075): b.tubo(OURO,'chest',[bz[0],bz[0]*.7+bz[1]*.3+[0,-q*.8,.030],(bz[0]+bz[1])/2+[0,-q,.040],bz[0]*.3+bz[1]*.7+[0,-q*.8,.030],bz[1]],.0042,n=22,nu=6)
    # cabeca: pele por baixo, mascara inteira por cima
    b.cabeca(('b8846a',ARG),larg=.97,quei=.94,gume=.46,boca=0,cova=.2,nl=.2,nariz=.6,tri=1500,h=.02,couro='3a2723',pintas=(((.13,.02,.28),(.17,.12,.20),'0a0608',1.),)); b.p[-1].pop('rosto'); base=b.cran; U=b.U; inc=.20; oy=.02; zm=[None]
    def rosto(P):
        Q=np.stack([np.abs(P[...,0]),P[...,1],P[...,2]],-1); d=base(P)-.030; d=su(d,cap(Q,[0,.105,.335],[.20,.165,.255],.040,.030),.06); d=su(d,cap(Q,[0,.08,.350],[0,-.115,.452],.026,.034),.055); d=su(d,cap(Q,[0,.03,.335],[0,-.085,.375],.036,.054),.05); d=su(d,eli(Q,[.030,-.120,.390],[.036,.030,.045]),.03); d=su(d,cap(Q,[.17,-.065,.250],[.24,-.01,.135],.045,.04),.08); d=sx(d,-eli(Q,[.175,-.215,.385],[.058,.095,.070]),.07); d=su(d,cap(Q,[.0,-.418,.262],[.058,-.404,.236],.034,.030),.035); d=su(d,cap(Q,[.080,-.375,.215],[.250,-.150,.075],.026,.030),.045); d=su(d,cap(Q,[.215,-.075,.235],[.110,-.150,.330],.022,.014),.05); d=sx(d,-np.minimum(cap(P,[.20,.33,.16],[.155,.235,.27],.006,.007),np.minimum(cap(P,[.155,.235,.27],[.185,.185,.27],.007,.005),cap(P,[.155,.235,.27],[.105,.215,.31],.006,.002))),.008); d=sx(d,-np.minimum(cap(P,[-.215,-.18,.19],[-.165,-.255,.225],.006,.007),cap(P,[-.165,-.255,.225],[-.175,-.315,.20],.007,.003)),.008); z=zm[0]; return d if z is None else sx(su(su(d,cap(Q,[0,-.222,z],[.072,-.262,z-.030],.019,.008),.014),cap(Q,[0,-.272,z-.002],[.050,-.284,z-.018],.022,.010),.014),-cap(Q,[0,-.246,z+.022],[.080,-.274,z-.018],.008,.004),.006)
    zm[0]=b.supf(0,-.25,lambda G:rosto(b.loc(G))*U)
    def olho(P): X_=np.abs(P[...,0])-.130; Y_=P[...,1]-.022; xr=X_*C(inc)+Y_*S(inc); yr=-X_*S(inc)+Y_*C(inc); return np.maximum(np.sqrt((xr/.118)**2+(yr/.068)**2)*.068-.068,.10-P[...,2])
    def masc(G): P=b.loc(G); d=np.maximum(rosto(P),-(base(P)-.004)); d=sx(d,np.maximum(-(P[...,2]-(-.02+.10*sm(.25,.45,P[...,1]))),P[...,1]-(.345-.66*P[...,0]**2)),.012); return sx(d,-olho(P),.010)*U
    b.sdf(('efe6d6',POR),'head',masc,b.cx-U*.6,b.cx+U*.62,.0075*U,tri=6500,cor=lambda V,K:(lambda P:K*(1-(np.exp(-(((P[:,1]+.246+.35*np.abs(P[:,0])**1.2)/.010)**2))*(np.abs(P[:,0])<.085)*(P[:,2]>.2)*.85)[:,None]))(b.loc(V))); b.rosto(masc); b.p[-1]['dec']*=1.25; b.p[-1]['nariz']=(b.c(0,-.06,.42),.17*U); b.sdf(('1a1014',FEL),'head',lambda G:(lambda P:sx(base(P)-.012,np.maximum(np.abs(P[...,1]-.02)-.17,-(P[...,2]-.0)),.01)*U)(b.loc(G)),b.cx-U*.6,b.cx+U*.6,.02*U,tri=500)
    for s in (1,-1): b.bola(('ffd27a',BRA),'head',b.c(s*.128,.016,.310),A([.024,.026,.014])*U,8)
    zf=lambda x,y:b.supf(x,y,lambda G:rosto(b.loc(G))*U); fio=lambda L,r,n=20:b.tubo(OURO,'head',[b.c(x,y,zf(x,y)+.004) for x,y in cat(L,12)],r*U,n=n,nu=6)
    BC=('d9cfbd',POR)
    for s in (1,-1):
        aro_=[]                                                                    # aro de louca em volta do olho, sobrancelha e voluta em relevo
        for t in np.linspace(0,2*pi,25): xr,yr=.126*C(t),.077*S(t); aro_.append((s*(.130+xr*C(inc)-yr*S(inc)),.022+xr*S(inc)+yr*C(inc)))
        b.tubo(BC,'head',[b.c(x,y,zf(x,y)+.001) for x,y in aro_],.0125*U,n=44,nu=7)
        esp=1. if s>0 else .84
        b.tubo(OURO,'head',[b.c(x,y,zf(x,y)+.010) for x,y in cat([(s*(.135+x),.024+x*S(inc)+w) for x,w in ((-.12,.03),(-.06,.092),(.02,.106),(.10,.082),(.165,.040),(.205,.055))],14)],A([.007,.015,.018,.015,.010,.003])*U,n=26,nu=7)
        b.tubo(OURO,'head',[b.c(x,y,zf(x,y)+.007) for x,y in cat([(s*.020,.150),(s*.045,.225),(s*.105*esp,.262*esp),(s*.165*esp,.235*esp),(s*.155*esp,.188*esp),(s*.118*esp,.192*esp),(s*.122*esp,.222*esp)],16)],A([.006,.012,.014,.013,.011,.009,.012])*U,n=34,nu=7)
        for i in range(4): x,y=s*(.112+.004*S(i*2.)),-.078-.042*i; b.bola(OURO,'head',b.c(x,y,zf(x,y)+.002),A([.0125-.0015*i,.020-.002*i,.010])*U,5)
        for i,(x,y) in enumerate(((.215,.115),(.235,.060),(.232,.0))): b.bola(OURO,'head',b.c(s*x,y,zf(s*x,y)+.002),(.0105-.0015*i)*U,4)
    b.tubo(OURO,'head',[b.c(.0+.004*S(y*40),y,zf(0,y)+.007) for y in np.linspace(.130,.315,9)],A([.004,.012,.016,.012,.004])*U,n=18,nu=7); b.bola(('c91f33',GEM),'head',b.c(0,.222,zf(0,.222)+.014),A([.019,.030,.014])*U,6); b.anel(OURO,'head',b.c(0,.222,zf(0,.222)+.008),(0,.25,1),.026*U,.0065*U,16,6,(1,1.35))
    b.penteado(('3a2723',CAB),((.0,9,1.),(.35,10,1.),(.75,9,.95),(1.2,7,.9)),vol=.060,fim=.07,alt=.070,larg=.074,sul=3); b.nuca(('3a2723',CAB),13,-.72,alt=.055)
@braco('fantasma')
def _(b,l,pega):
    LV=('4a3034',COU); b.manga(('2f2b3b',FEL),l,[.030,.052,.040,.036,.034,.038]); b.aro(('2f2b3b',FEL),l,.90,.036,.0125); p,d=b.no_braco(l,1.0); b.tubo(('dccfb8',GAZ),'fa'+l,[p-d*.03,p-d*.008,p+d*.006],[.030,.036,.036],n=8); b.bola(OURO,'fa'+l,p-d*.006+A([(1 if l=='L' else -1)*.036,0,0]),.008,5,frente=((1 if l=='L' else -1),0,0)); b.mao(LV,l,'pega' if pega else 'solta',1.36,1.08,eix=ex(b))

# ---------------------------------------------------------------- DRACULA
@boneco(.45,1.30,.885)
def dracula(b):
    CP=('1c1a22',SED); FO=('6d6a76',SED); VE=('5a1220',FEL); PL=('b9b2b4',ARG); LI=('30161e',SED)
    b.tronco(.160,.092,.112,prof=.60); b.casca(LI,b.yc,b.ys+.02,.001,.003); V=lambda y:.02+.60*sm(b.yc+.10,b.ys,y)
    b.casca(VE,b.yq-.02,b.ys+.012,V,.014,nu=60); b.saia(VE,b.yq+.02,.03,.285,th0=lambda v:.03+.16*v,of=.016,preg=11,fundo=.020,nv=34,rasgo=.0)
    for s in (1,-1): v=np.linspace(0,1,24); b.tubo(OURO,'saia',[A([S(s*(.05+.16*t))*(.112+.016+.157*t**.85),b.yq+.02-(b.yq-.01)*t,C(.05+.16*t)*(.09+.016+.150*t**.85)+.006]) for t in v[::3]],.0055,n=26,nu=6)
    for i in range(5):
        y=b.yc-.02+i*.036; p=b.corpo(y,0.,.020)
        for s in (1,-1): b.tubo(OURO,'tronco',[p,b.corpo(y+.010,.28*s,.022),b.corpo(y,.52*s,.022),b.corpo(y-.008,.30*s,.022),p],.0040,n=16,nu=6)
        b.bola(OURO,'tronco',p+[0,0,.006],.0095,5)
    X=b.corpo(b.yq+.045+0*np.linspace(0,1,40),np.linspace(0,2*pi,40),.024); b.tubo(('33201c',COU),'hips',X,.014,.008,n=40,nu=8,ref=(0,1,0)); p=b.corpo(b.yq+.045,0.,.040); b.anel(OURO,'hips',p,(0,0,1),.034,.0085); b.bola(OURO,'hips',p,(.018,.018,.010),6)
    b.capa(CP,FO,.02,.180,preg=8.,x=(.09,.96,1.10,1.20,1.55),tm=(2.55,2.05,1.75,1.70,1.85),fundo=.034,rasgo=.03); b.gola(CP,FO,.235,.115,pico=.75,tm=2.35,ass=.27,esp=.013)
    b.tubo(PL,'head',[(0,b.ys-.03,-.01),(0,b.yn+.06,b.zc-.01)],.034,n=8); b.gola(LI,None,.050,.012,r=.052,tm=2.7,pico=.4)
    pc=A([0,b.yp+.012,b.corpo(b.yp,0.,.03)[2]+.010]); b.bola(OURO,'chest',pc,(.030,.036,.011),8); b.bola(('d01a2c',GEM),'chest',pc+[0,0,.007],(.018,.022,.012),7)
    for s in (1,-1): b.tubo(OURO,'chest',[A([s*.060,b.ys-.005,.030]),A([s*.052,b.yp+.075,.085]),pc+[0,.030,0]],.0042,n=14,nu=6); b.pe(('241a1c',COU),'L' if s>0 else 'R',1.15,bico=.35)
    PZ=('b9b2b4',ARG); b.cabeca(PZ,couro='1d1a20',canto=-.030,larg=.86,quei=.70,comp=.09,olho=(.128,.02),inc=.55,nariz=.85,nl=1.15,adunco=.8,boca=1.15,by=-.265,lab='6a2430',cova=1.35,maca=1.15,arcada=1.2,orelha=1.05,ponta=1.,pintas=(((.17,-.17,.27),(.08,.12,.12),'6f6672',.55),))
    b.olhos('ff2a1c','d8c4bc','ffdc9a',R=.050,z=.262,palp=PZ,abre=.44,baixo=.12,ri=.72,rp=.26,brilho=False)
    for s in (1,-1): b.mecha(('17141a',CAB),'head',[b.c(s*x,y,b.supf(s*x,y)+.012) for x,y in ((.035,.085),(.10,.118),(.17,.170),(.235,.215))],.026*b.U,.016*b.U,n=10,m=8); b.tubo(('e8dfcf',MAD),'head',[b.c(s*.040,-.262,b.zb+.004),b.c(s*.042,-.300,b.zb+.022),b.c(s*.040,-.340,b.zb+.016)],[.011*b.U,.009*b.U,.001],n=6,nu=6)
    grisa=lambda V,K:None
    b.penteado(('1d1a20',CAB),((-.12,8,1.25),(.28,9,1.10),(.72,8,1.),(1.2,7,.95)),larg=.066,alt=.062,vol=.026,abre=1.9,lat0=.80,var=.14,sul=2,fim=.04); b.nuca(('1d1a20',CAB),11,-.80,larg=.082,alt=.062,fim=.10,var=.14)
    b.mecha(('1d1a20',CAB),'head',[b.c(.0,.250,b.supf(0,.25)+.006),b.c(.006,.315,b.supf(0,.31)+.030),b.c(.0,.40,.20),b.c(-.02,.46,.02)],.070*b.U,.050*b.U,sul=2,n=14,m=9,perfil=([0,.25,.6,1],[.04,.8,1,.5]))      # bico de viuva
    for s in (1,-1):
        for i in range(3): b.mecha(('8d8a92',CAB),'head',[b.c(s*(.300-.01*i),.13-.05*i,.12),b.c(s*.335,.12-.055*i,-.02),b.c(s*.315,.05-.06*i,-.20),b.c(s*.24,-.04-.05*i,-.33)],.040*b.U,.020*b.U,n=10,m=8)
@braco('dracula')
def _(b,l,pega):
    VE=('5a1220',FEL); b.manga(VE,l,[.028,.054,.038,.036,.038,.050],des=.05); b.aro(OURO,l,.985,.050,.0065); p,d=b.no_braco(l,1.0); b.tubo(('cfc6b4',GAZ),'fa'+l,[p-d*.03,p-d*.004,p+d*.016],[.026,.034,.042],n=8,desl=lambda t,th:.10*S(th*9)*t)
    if l=='L': b.mao(('8f9298',MET),l,'pega' if pega else 'solta',1.30,1.18,gr=.95,osso=.32,eix=ex(b))
    else: b.mao(('b9b2b4',ARG),l,'pega' if pega else 'solta',1.30,1.18,gr=.82,osso=.14,garra=('8a7a72',MAD) if not pega else None,eix=ex(b))

# ---------------------------------------------------------------- LOBISOMEM
@boneco(.50,1.55,.90)
def lobisomem(b):
    PE=('5a4a40',PEL); PC=('a8977f',PEL); ESC_=('3a302c',PEL); rg=np.random.default_rng(3)
    b.tronco(.335,.112,.112,peito=.315,prof=.80,barr=.0,pesc=.105,ys=b.J['uaR'][1]+.075,ztras=.03)
    def pelo(V,K): f=sm(.02,.13,V[:,2])*sm(.16,.05,np.abs(V[:,0])); return K*(1-f[:,None])+hexa('a8977f')*f[:,None]
    b.casca(PE,b.yq-.03,b.ys+.03,0,.0,nv=40,nu=60,cor=pelo)
    # tufos de feltro: ombro, dorso, peito e crina
    def tufos(n,y0,y1,La,la,t0,t1,cor,w='tronco',of=.0):
        for _ in range(n): th=rg.uniform(t0,t1)*(1 if rg.random()<.5 else -1); y=rg.uniform(y0,y1); p=b.corpo(y,th,of-.006); q=b.corpo(y-La*.6,th+rg.normal()*.10,of+.022); r=b.corpo(y-La,th+rg.normal()*.16,of+.016); b.mecha(cor,w,[p,q,r],la*rg.uniform(.8,1.3),la*.62,sul=3,n=8,m=8,cen=A([0,y-.05,0]),perfil=([0,.2,.6,1],[.7,1,.75,.05]),cor=lambda V,K,k=1+rg.normal()*.13:K*k)
    def telha(y0,y1,nl,La,la,t0,t1,cor,n=9):
        for j in range(nl):
            y=y0+(y1-y0)*j/(nl-1); 
            for i in range(n):
                th=t0+(t1-t0)*(i+.5*(j%2)+.25+rg.uniform(-.18,.18))/n; q=[b.corpo(y,th,-.006),b.corpo(y-La*.55,th+rg.normal()*.05,.016),b.corpo(y-La,th+rg.normal()*.09,.012)]; b.mecha(cor,'tronco',q,la*rg.uniform(.85,1.2),la*.42,sul=3,n=8,m=6,cen=A([0,y-.05,0]),perfil=([0,.25,.6,1],[.7,1,.6,.03]),cor=lambda V,K,k=1+rg.normal()*.10:K*k)
    telha(b.yc-.02,b.ys-.02,7,.17,.034,.80,2*pi-.80,PE,17); telha(b.yc+.03,b.ys-.005,7,.15,.028,-.62,.62,('7a6b57',PEL),8)
    b.tubo(PE,'cabelo',[(0,b.ys-.10,-.03),(0,b.ys+.02,-.01),(0,b.yn+.06,.035),(0,b.yn+.14,.05)],[.185,.165,.140,.115],[.165,.150,.135,.12],n=16,nu=24)
    b.sdf(PE,'tronco',lambda G:(lambda Q:su(su(eli(Q,(.105,b.yp+.045,.095),(.125,.095,.080)),eli(Q,(.150,b.ys-.012,-.045),(.130,.075,.105)),.07),eli(Q,(.105,b.yp-.02,-.105),(.105,.150,.060)),.06))(np.stack([np.abs(G[...,0]-.006),G[...,1]+.02*G[...,0],G[...,2]],-1)),(-.34,b.yp-.20,-.22),(.34,b.ys+.12,.24),.015,cor=pelo)
    CA=('3b332f',FEL); b.quadril(CA,.080); b.tubo(('5e4a30',GAZ),'hips',b.corpo(b.yq+.045+0*np.linspace(0,1,36),np.linspace(0,2*pi,36),.018),.012,n=36,nu=7,ref=(0,1,0))
    for l,s in (('L',1),('R',-1)):
        u,kj,t=b.J['ul'+l],b.J['ll'+l]+A([0,.015,.035]),b.tornozelo(l); jr=A([t[0]*1.02,.215,t[2]-.115]); pt=A([t[0],.060,t[2]+.020])      # coxa, joelho a frente, jarrete atras, pata: o Z
        mus=lambda t_,th:.26*np.exp(-((t_-.26)/.13)**2)*np.maximum(S(th),0)+.22*np.exp(-((t_-.30)/.12)**2)*np.maximum(-S(th),0)
        b.tubo(CA,'perna:'+l,[u,(u+kj)/2+A([0,.01,.030]),kj,kj*.55+jr*.45],[.100,.098,.070,.058],n=30,nu=18,redondo=1,desl=lambda t_,th:mus(t_,th)+.10*S(t_*30+2*S(th))*np.exp(-((t_-.66)/.10)**2)); k=kj*.55+jr*.45
        for i in range(9): a=i*2*pi/9; d=A([S(a),0,C(a)]); L_=.05+.035*(i%3)/2; b.mecha(CA,'ll'+l,[k+d*.050+[0,.03,0],k+d*.064-[0,.02,0],k+d*.060-[0,.02+L_,0]],.026,.012,n=6,m=6,cen=k)
        b.tubo(PE,'ll'+l,[kj,kj*.55+jr*.45,jr+A([0,.022,.004]),jr+A([0,-.018,.0]),(jr+pt)/2,pt],[.060,.058,.036,.043,.030,.040],n=30,nu=14,desl=lambda t_,th:.30*np.exp(-((t_-.22)/.11)**2)*np.maximum(-S(th),0)); b.mecha(PE,'ll'+l,[jr+[0,.03,-.02],jr+[0,.015,-.075],jr+[0,-.03,-.115]],.026,.022,n=8,m=7,cen=jr)
        for i in range(15): t_=rg.uniform(.05,.95); p=kj*(1-t_)+jr*t_; a=rg.uniform(0,2*pi); d=A([S(a),0,C(a)]); b.mecha(PE,'ll'+l,[p+d*.030,p+d*.056-[0,.035,0],p+d*.050-[0,.085,0]],.024,.016,n=6,m=6,cen=p)
        b.pe(ESC_,l,1.42,bota=False,dedos=True,garra=('d8cbb0',MAD))
    # cabeca: cranio baixo, focinho comprido, mandibula pesada
    U=b.U; b.cx=A([0,b.yn+U*.40,b.zc+.055]); cx=b.cx; b.c=lambda x,y,z:A([x,y,z])*U+cx; b.loc=lambda G:(G-cx)/U; c=b.c
    b.cran=lambda P:su(eli(P,[0,.05,-.06],[.335,.30,.36]),eli(P,[0,-.12,.0],[.30,.24,.30]),.12)
    def cab(G):
        P=b.loc(G); Q=np.stack([np.abs(P[...,0]),P[...,1],P[...,2]],-1); d=b.cran(P); d=su(d,cap(Q,[.03,.10,.24],[.21,.215,.16],.060,.040),.06); d=su(d,cap(Q,[0,.0,.16],[0,-.075,.63],.185,.098),.20); d=su(d,cap(Q,[0,.115,.20],[0,-.005,.52],.060,.040),.10); d=su(d,cap(Q,[.215,-.02,.05],[.235,-.16,-.06],.10,.09),.12); d=su(d,cap(Q,[.075,-.10,.50],[.085,-.075,.30],.055,.050),.05); d=su(d,cap(Q,[0,-.235,.16],[0,-.215,.52],.105,.062),.05); d=su(d,cap(Q,[.20,-.09,.16],[.26,-.02,.02],.080,.060),.08); d=sx(d,-cap(Q,[0,-.168,.70],[.155,-.150,.22],.017,.010),.014); return sx(d,-eli(Q,[.145,.075,.335],[.070,.052,.070]),.04)*U
    def cc(V,K): P=b.loc(V); f=sm(.18,.42,P[:,2])*sm(-.02,-.14,P[:,1]); g=sm(.34,.60,P[:,2])*sm(-.12,-.02,P[:,1])*.6; o=np.exp(-(((np.abs(P[:,0])-.145)/.08)**2+((P[:,1]-.07)/.065)**2+((P[:,2]-.29)/.12)**2)); e=np.exp(-((P[:,1]+.160)/.014)**2)*sm(.16,.24,P[:,2])*(np.abs(P[:,0])<.2); K=K*(1-f[:,None]*.8)+hexa('b3a288')*f[:,None]*.8; K=K*(1-g[:,None])+hexa('3a302c')*g[:,None]; K=K*(1-.75*o[:,None]); return K*(1-e[:,None])+hexa('2a0e10')*e[:,None]
    b.sdf(PE,'head',cab,cx-U*A([.5,.48,.5]),cx+U*A([.5,.45,.85]),.0115*U,cor=cc,tri=5200); b.rosto(cab,'z',cx+U*A([0,-.06,0])); b.sdf(('1c1718',COU),'head',lambda G:(lambda Q:su(eli(Q,[0,-.030,.715],[.075,.052,.050]),eli(Q,[.040,-.050,.715],[.038,.034,.040]),.02)*U)((lambda P:np.stack([np.abs(P[...,0]),P[...,1],P[...,2]],-1))(b.loc(G))),c(-.14,-.12,.62),c(.14,.06,.80),.009*U,tri=500)
    DE=('e4d8bd',MAD)
    for s in (1,-1):
        for x,z,h,dn in ((.050,.655,.040,1),(.098,.600,.105,1),(.118,.500,.045,1),(.132,.420,.040,1),(.070,.610,.085,-1),(.112,.450,.036,-1)): b.tubo(DE,'head',[c(s*x,-.150+.012*dn,z),c(s*x*1.02,-.150-dn*h*.55,z+.006),c(s*x,-.150-dn*h,z-.004)],[.016*U*(1.25 if h>.08 else 1),.011*U,.001],n=6,nu=6)
        o=c(s*.145,.070,.290); f=n1((s*.32,0,1.)); b.bola(('e2b13c',CON),'head',o,.056*U,10,frente=f,cor=lambda v,K:np.where((v<.24)[:,None],hexa('0c0808'),K*(.5+.6*sm(1.1,.25,v))[:,None]))
        a=np.linspace(-pi/2,pi/2,11); t=np.linspace(0,1,5)[:,None]; th=pi/2-1.02*t; X=o+np.stack([S(a)[None]*np.ones_like(th),C(a)[None]*S(th),C(a)[None]*C(th)],-1)*.064*U; b.folha(ESC_,'head',b.fora(X,o),.012*U)
        # orelha: concha com miolo claro
        v=np.linspace(0,1,9)[:,None]; u=np.linspace(-1,1,11)[None]; w=.115*(1-v)**.75*(1+.6*v); X=np.stack([s*(.215+.060*v+u*w),.215+.300*v+0*u,-.02-.05*v+.055*(u**2-1)*(1-v)*-1-.04],-1)*U+cx; b.folha(ESC_,'head',X if s>0 else X[:,::-1],.016*U,('8a6a5c',PEL))
        for i in range(5): b.mecha(ESC_,'head',[c(s*(.07+.035*i),.150+.012*i,.27-.02*i),c(s*(.10+.04*i),.205+.012*i,.27-.03*i),c(s*(.14+.045*i),.250,.20-.03*i)],.030*U,.022*U,n=7,m=7)
        for j in range(3):
            for i in range(6): t=i/5+.08*(j%2); p=b.raio((s*.95,.30-.95*t,.30-.42*j)); b.mecha(((PE,ESC_,PE),(PE,('74624f',PEL),PE))[j%2][i%3],'head',[c(*(p*.95)),c(*(p*1.10+[0,-.07,-.05])),c(*(p*1.20+[s*.03,-.19,-.11]))],.078*U,.040*U,sul=3,n=8,m=8)
    for fl in range(5):                                                              # juba: telhas da testa ate os ombros, sem buraco atras
        e=1.10-.42*fl; m_=9+2*min(fl,3)
        for i in range(m_):
            th=((i+.5*(fl%2))/(m_-1)-.5)*2*(1.75+.06*fl)+rg.normal()*.05; p=b.raio((S(th)*C(e),S(e),-C(th)*C(e))); o=n1(p*[1,.2,1]); L=rg.uniform(.15,.22)+.012*fl; b.mecha((ESC_,PE,('74624f',PEL))[(i+fl)%3],'cabelo',[c(*(p*.95)),c(*(p*1.08+o*.03+[0,-L*.25,0])),c(*(p*1.06+o*.08+[0,-L*.75,0])),c(*(p*1.0+o*.12+[S(i*2.)*.03,-L*1.15,0]))],.088*U*rg.uniform(.85,1.2),.055*U,sul=3,n=11,m=8)
    for i in range(24): a=(i+.5)/24*2*pi; o=A([S(a),0,C(a)]); L=.09+.035*S(i*2.4); p=A([S(a)*.150,b.ys+.055,C(a)*.140+.012]); b.mecha((ESC_,PE,('74624f',PEL))[i%3],'chest',[p,p+o*.055+[0,-L*.35,0],p+o*.085+[0,-L,0]],.044,.030,sul=3,n=8,m=8,cen=A([0,b.ys,0]))
    # gargantilha com corrente partida
    n=40; a=np.linspace(0,2*pi,n); G=[A([S(t)*.200,b.ys+.075-.060*C(t),C(t)*.185+.020]) for t in a]; b.tubo(FERRO,'chest',G,.0185,n=n,nu=8,ref=(0,1,0)); p=A([0,b.ys-.005,.212])
    for i in range(4): b.anel(FERRO,'chest',p-[0,.026*i,-.002*i],(1,0,.1) if i%2 else (.1,0,1),.0125,.0042,12,6)
@braco('lobisomem')
def _(b,l,pega):
    PE=('5a4a40',PEL); PC=PE; rg=np.random.default_rng(7); b.manga(PE,l,[.075,.100,.060,.054,.060,.046],des=.0,nu=16)
    q=[]
    for i in range(30 if not b.fp else 26):
        t=rg.uniform(.02,.92); a,c_=(b.J['fa'+l],b.J['ha'+l]) if (b.fp or i%2) else (b.J['ua'+l],b.J['fa'+l]); w=('fa' if (b.fp or i%2) else 'ua')+l; d=n1(c_-a); x=n1(np.cross(d,(0,0,1) if abs(d[2])<.9 else (1,0,0))); y=np.cross(d,x); g=rg.uniform(0,2*pi); n=x*C(g)+y*S(g); p=a+(c_-a)*t; R=.052 if w[0]=='f' else .074; b.mecha((PE,PE,('4a3d35',PEL))[i%3],w,[p+n*R*.75,p+n*R*1.12+d*.035,p+n*R*1.02+d*.085],.026,.020,sul=3,n=7,m=7,cen=p)
    b.aro(FERRO,l,.86,.056,.0135); p,d=b.no_braco(l,.86); 
    if not b.fp:
        for i in range(4): b.anel(FERRO,'fa'+l,p+A([(1 if l=='L' else -1)*.066,-.020-.024*i,0]),(1,0,.1) if i%2 else (.1,0,1),.0115,.004,12,6)
    b.mao(('3f342f',PEL),l,'pega' if pega else 'solta',1.55,1.10,gr=1.12,garra=('d8cbb0',MAD),osso=.16,eix=ex(b),curva=(.38,.48,.58,.70))

# ---------------------------------------------------------------- MUMIA
GZ=('b8a585',GAZ); GE=('8f7a5a',GAZ); LAP=('1f3f86',MAD)
@boneco(.44,1.24,.90)
def mumia(b):
    U=b.U; b.tfix=1; b.tronco(.150,.090,.104,prof=.60,pesc=.050); b.casca(GE,b.yq-.05,b.ys+.02,0,.0)
    rg=np.random.default_rng(17)
    def cruza(n,y0,y1,inc,larg,of,k=GZ,sem=0.,ab=1.):
        """volta diagonal no tronco: sobe de um lado e desce do outro"""
        for i in range(n):
            y=y0+(y1-y0)*(i+.5)/n+rg.normal()*.010; t=np.linspace(pi,3*pi*ab+pi*(1-ab),26); P=A([b.corpo(np.clip(y+inc*S(a+sem+i*.5),b.yq-.05,b.ys+.005),a,of+.0022*(i%3)+.003*S(a*2+i)) for a in t]); N=n1_(P*[1,0,1]); b.tira(k,'tronco',P,N,larg*rg.uniform(.8,1.25),.006,avesso=False,arco=.005)
    n1_=lambda V:V/(np.linalg.norm(V,axis=1)[:,None]+1e-9)
    cruza(6,b.yq-.03,b.ys-.02,.055,.066,.006); cruza(5,b.yq+.0,b.ys-.03,.075,.058,.013,sem=pi)
    for s,w_ in ((1,.060),(-1,.052)):                                                # X no peito, do ombro ao quadril
        P=A([b.corpo(y,a*s,.022+.003*(s>0)) for y,a in cat([(b.ys+.004,-2.2),(b.ys-.004,-1.0),(b.yp+.03,-.35),(b.yc+.04,.45),(b.yq+.03,1.25),(b.yq+.0,2.3)],22)]); b.tira(GZ,'tronco',P,n1_(P*[1,0,1]),w_,.007,arco=.006)
    b.saia(GE,b.yq+.02,.10,.150,preg=5,fundo=.008,of=.006,forma=1.3)
    ab_=[I(b.yq+.02,b.cv[:,0],b.cv[:,c_]) for c_ in (1,2)]
    def R_(a,y,of): g=np.clip((b.yq+.02-y)/(b.yq-.08),0,1.05)**1.3; return np.stack([S(a)*(ab_[0]+(.150-ab_[0])*g+of),y,C(a)*(ab_[1]+(.129-ab_[1])*g+of)],-1)
    for j in range(8): t=np.linspace(pi,3*pi,30); y=b.yq-.015-.100*j+(.060 if j%2 else -.058)*(1+.3*S(j*3.))*S(t+j*1.1); P=R_(t,y,.014+.007*(j%2)); b.tira(GZ,'saia',P,np.stack([S(t),0*t,C(t)],-1),.074*(1+.22*S(j*2.7)),.007,avesso=False,arco=.006)
    for f0,s in ((.3,1),(2.6,-1)): t=np.linspace(0,1,32); P=R_(f0+s*t*5.2,b.yq-.02-(b.yq-.13)*t,.026); b.tira(GZ,'saia',P,n1_(P*[1,0,1]),.054,.007,arco=.006)      # espiral comprida por cima, uma para cada lado
    # avental de ouro e lapis
    t=np.linspace(0,1,12); g=t**1.3; P=np.stack([0*t,b.yq+.02-t*.50,I(b.yq+.02,b.cv[:,0],b.cv[:,2])+.034+t*.055],-1); b.tira(('b8893c',MET),'saia',P,(0,.1,1),.105-.02*t,.006); b.tira(LAP,'saia',P+[0,0,.007],(0,.1,1),.060-.012*t,.005); [b.tubo(OURO,'saia',[p_+[-.030,0,.013],p_+[0,.002,.019],p_+[.030,0,.013]],.0052,n=7,nu=6) for p_ in cat(P,13)[1:-1]]; [b.tubo(OURO,'saia',P+[s*(.050),0,.006],.006,n=16,nu=6) for s in (1,-1)]
    b.tubo(OURO,'hips',b.corpo(b.yq+.028+0*np.linspace(0,1,40),np.linspace(0,2*pi,40),.022),.013,.009,n=40,nu=8,ref=(0,1,0)); p=A([0,b.yq+.025,I(b.yq+.02,b.cv[:,0],b.cv[:,2])+.040]); b.bola(OURO,'hips',p,(.036,.030,.014),8); b.bola(('1fae9c',GEM),'hips',p+[0,0,.009],(.022,.018,.011),7)
    # gola larga em aneis
    v=np.linspace(0,1,14)[:,None]; th=np.linspace(0,2*pi,61)[None]; R=.062+.125*v; X=np.stack([S(th)*R*1.18,b.ys+.028-.075*v**1.4-.040*v*np.maximum(C(th),0),C(th)*R*.86+.004],-1); X=b.fora(X,(0,b.ys-.3,0)); b.folha(('26406e',MAD),'chest',X,.009); [b.tubo(OURO if j_%2 else ('c9b487',MAD),'chest',X[j_,:-1]+[0,.004,0],.0062 if j_%2 else .0085,n=56,nu=6,ref=(0,1,0)) for j_ in (1,3,5,7,9,11,13)]
    for i in range(23): a=i/23*2*pi; b.bola(OURO,'chest',(S(a)*.190*1.18,b.ys-.050-.040*max(C(a),0),C(a)*.190*.86+.004),(.0085,.016,.0085),4)
    for l in 'RL': b.faixas(GZ,'ll'+l,[b.tornozelo(l)+[0,.12,0],b.tornozelo(l)-[0,.03,0]],.050,.050,2,.05); b.pe(GE,l,1.15,bota=False,dedos=False,bico=.7)
    b.tubo(GE,'head',[(0,b.ys-.03,-.01),(0,b.yn+.08,b.zc-.01)],.044,n=8); b.faixas(GZ,'head',[(0,b.ys-.0,-.01),(0,b.yn+.07,b.zc-.01)],.044,None,2.5,.04)
    b.cabeca(('6e5842',ARG),larg=.90,quei=.80,comp=.02,cova=1.9,nariz=.72,nl=.42,maca=1.35,arcada=1.1,boca=1.1,orelha=0,cor='1c120e',canto=.012)
    b.bola(('ff9a20',BRA),'head',b.c(b.ex,b.oy-.004,.268),A([.050,.050,.040])*U,9,cor=lambda v,K:np.where((v<.55)[:,None],hexa('ffc050'),K)); b.bola(('120c0a',CON),'head',b.c(-b.ex,b.oy-.004,.262),A([.046,.046,.040])*U,8)
    # ataduras na cabeca: aneis inclinados, uma cobre o olho direito
    def anel_(alt,inc,gira,larg,k=GZ,a0=pi,a1=3*pi,of=.022):
        inc*=1.9
        t=np.linspace(a0,a1,30); P=[]; 
        for a in t: d=A([S(a),0,C(a)]); d[1]=0; y=alt+inc*S(a+gira); p=b.raio((d[0],0,d[2]),o=(0,y,-.02)); P.append(p*A([1,1,1])+n1(d)*of)
        P=A(P); N=P-A([0,1,0])*P[:,1:2]; N=N+[0,0,.02]; N/=np.linalg.norm(N,axis=1)[:,None]; b.tira(k,'head',P*U+b.cx+n1_(N)*rg.uniform(0,.006),N,larg*U,.008,m=3,arco=.004,avesso=False)
    for q in ((.27,.05,.4,.11),(.17,-.045,1.1,.10),(.215,.03,2.6,.09,GE)): anel_(*q)
    anel_(.055,.115,pi*1.5,.115); anel_(-.20,-.09,.7,.085,GE); anel_(-.30,.05,2.,.10); anel_(-.355,-.03,.2,.09)
    # nemes: coroa de pano listrado que cai dos lados
    V,Hh=[],[]
    nu_=45; nv_=40; u=np.linspace(-1,1,nu_); X=np.zeros((nv_,nu_,3)); a=pi+u*2.02
    for j in range(nu_):
        q=abs(u[j]); fr=sm(.80,.98,q); lt=np.linspace(1.35,.05,14); P=[b.raio((S(a[j])*C(t),S(t)*(1 if 1 else 0),C(a[j])*C(t)))*1.095 for t in lt]; e=P[-1]; o=n1([S(a[j]),0,C(a[j])]); dn=(.62+.40*fr)
        for t in np.linspace(.06,1,nv_-14): P.append(e*(1+.0*t)+A([o[0]*(.17*S(min(t*2.2,1)*pi*.5)-.10*fr*t),-dn*t,o[2]*.10*t*(1-fr)+fr*.10*S(t*2.4)-.03*t*(1-fr)]))
        X[:,j]=A(P)*U+b.cx
    X=X+(X-b.cx)*A([1,0,1])*(.030*S(np.linspace(0,1,nv_)*13*2*pi)*sm(0,.15,np.linspace(0,1,nv_)))[:,None,None]+A([1,0,0])*(.012*S(np.linspace(0,1,nv_)*7+1))[:,None,None]; X=b.fora(X,b.cx); cl=lambda V_,K:K if len(V_)!=nv_*nu_ else np.where(((np.linspace(0,1,nv_)[:,None]+0*u[None]).reshape(-1)*13%1<.47)[:,None],hexa('1c3672'),K); b.folha(('c09040',FEL),'cabelo',X,.012,cor=cl,fixo=2)
    a=np.linspace(-1.95,1.95,40); P=A([b.raio((S(t),.62-.30*abs(t/1.95)**2,C(t)))*1.10 for t in a])*U+b.cx; b.tira(OURO,'head',P,A([n1(p-b.cx) for p in P]),.075*U,.010)
    z=b.c(0,.33,.36); b.tubo(OURO,'head',[z+A([0,-.05,-.0])*U,z+A([0,.03,.05])*U,z+A([0,.10,.02])*U,z+A([0,.16,.055])*U,z+A([0,.17,.10])*U],[.020*U,.026*U,.044*U,.030*U,.014*U],[.016*U,.018*U,.018*U,.020*U,.012*U],n=16,nu=10)
    for s in (1,-1): b.bola(('d01a2c',GEM),'head',z+A([s*.020,.170,.080])*U,.009*U,4)
    # pontas soltas, com peso e ponta virada
    for (y,a,L,w,la) in ((b.yp+.02,-1.3,.20,'tronco',.044),(b.yc+.03,1.9,.26,'tronco',.040),(b.yq-.10,1.1,.24,'saia',.046),(b.yq-.34,-1.7,.22,'saia',.042),(b.yq-.55,.5,.16,'saia',.038),(b.yq-.22,2.8,.30,'saia',.048)):
        p=b.corpo(max(y,b.yq),a,.020) if w=='tronco' else R_(A(a),y,.030); o=A([S(a),0,C(a)]); T_=A([C(a),0,-S(a)]); b.tira(GZ,w,cat([p+[0,.03,0]-o*.012,p,p+o*.030+T_*.012-[0,L*.35,0],p+o*.026-T_*.014-[0,L*.75,0],p+o*.060+T_*.010-[0,L,0],p+o*.082-[0,L*.93,0]],12),o,la*np.linspace(1.05,.62,12),.008,arco=.006)
    for (x,y,L,w) in ((-.13,b.yc+.02,.30,'tronco'),(.10,b.yq-.30,.26,'saia')): p=A([x,y,.03]); b.tira(GZ,w,cat([p,p+[x*.25,-L*.4,.03],p+[x*.30,-L*.75,.0],p+[x*.55,-L,.03]],14),n1([np.sign(x),0,.4]),.040*np.linspace(1,.55,14),.004)
@braco('mumia')
def _(b,l,pega):
    b.manga(GE,l,[.030,.044,.034,.032,.030,.028],des=0,nu=12); a,f,h=(b.J[x+l] for x in ('ua','fa','ha')); b.faixas(GZ,'braco:'+l,[a-[0,.02,0],(a+f)/2,f,(f+h)/2,h],[.043,.042,.034,.032,.029],None,7,.056,.004,fase=1.,torto=.026,esp=.007); b.faixas(GZ,'braco:'+l,[a-[0,.03,0],(a+f)/2,f,(f+h)/2,h],[.050,.048,.040,.038,.034],None,-3.5,.046,.004,fase=2.,n=52,torto=.018,esp=.007)
    if l=='L' or b.fp: b.aro(OURO,l,.80,.040,.008); b.aro(LAP,l,.72,.040,.006); b.aro(OURO,l,.64,.041,.008)
    b.mao(('7d684c',GAZ),l,'pega' if pega else 'solta',1.24,1.12,gr=.84,osso=.13,eix=ex(b)); D=n1(h-f); q=[h-D*.02,h+D*.030]; b.faixas(GZ,'ha'+l,q,[.034,.044],[.030,.036],1.6,.034,.003)
    if not b.fp: p,d=b.no_braco(l,.55); e=1 if l=='L' else -1; b.tira(GZ,'fa'+l,cat([p+[e*.03,0,0],p+[e*.05,-.07,.01],p+[e*.045,-.15,.0],p+[e*.07,-.21,.02]],12),(e,0,.2),.032*np.linspace(1,.5,12),.004)

# ---------------------------------------------------------------- CRIATURA
@boneco(.44,1.62,.905)
def criatura(b):
    PA,PB=hexa('9aa06c'),hexa('b59a78'); CL=('3f2f22',COU); CM=('8a8068',GAZ); CA=('3a3a40',FEL); LN=('1a1412',CAB); U=b.U
    b.tronco(.262,.165,.150,peito=.235,prof=.66,pesc=.085,ys=b.J['uaR'][1]+.075); b.casca(CM,b.yq+.03,b.ys+.03,lambda y:.10*sm(b.yp,b.ys+.02,y)+.02,.002,nu=54)
    V=lambda y:.30+.55*sm(b.yc+.05,b.ys,y); b.casca(CL,b.yq-.045,b.ys+.026,V,.024,esp=.012,nu=60)
    for (y,th,w,h,c) in ((b.yp-.05,.95,.11,.13,'6b5a30'),(b.yc-.03,-1.0,.12,.10,'4d2520'),(b.yp-.02,2.6,.17,.15,'56483a'),(b.yc-.02,-2.5,.13,.13,'3b4a44')):
        v=np.linspace(0,1,8)[:,None]; u=np.linspace(-1,1,10)[None]; X=b.corpo(y+h*(.5-v)+.012*u,th+u*w*2.3*.5/.22*.5,.034); X=b.fora(X,(0,y,0)); b.folha((c,FEL),'tronco',X,.006); R=np.concatenate([X[0],X[:,-1],X[-1,::-1],X[::-1,0]]); b.ponto(('c9b487',GAZ),'tronco',R,(R-[0,y,0])*[1,0,1],r=.0060,passo=.036)
    b.sdf(CL,'chest',lambda G:su(eli(G,(.175,b.ys+.004,-.035),(.125,.070,.110)),eli(G,(.03,b.ys-.03,-.105),(.17,.090,.070)),.08),(-.20,b.ys-.16,-.22),(.36,b.ys+.12,.12),.013)      # corcunda: um ombro remendado maior que o outro
    q_=[b.corpo(b.ys-.02-.10*t_,1.0+.75*S(t_*3),.050) for t_ in np.linspace(0,1,12)]; b.ponto(('c9b487',GAZ),'chest',A(q_)+A([.01,.03,-.02]),(.6,.6,-.3),r=.0060,passo=.040)
    for s in (1,-1):                                                                # costura grossa que fecha o colete
        for i in range(4): y=b.yc-.03+i*.062; p,q=b.corpo(y,s*(V(y)+.05),.036),b.corpo(y+.03,-s*(V(y)+.05),.036); b.tubo(('b59a68',GAZ),'tronco',[p-[0,0,.012],p+[0,0,.004],(p+q)/2+[0,0,.004],q+[0,0,.004],q-[0,0,.012]],.0058,n=14,nu=6)
    b.quadril(CA,.098); t=np.linspace(0,2*pi,44)
    for o in (0,.022): b.tubo(('a88c58',GAZ),'hips',b.corpo(b.yq+.040+o+0*t,t,.034),.013,n=44,nu=8,ref=(0,1,0),desl=lambda u,th:.10*S(u*260+th*2))
    p=b.corpo(b.yq+.045,.30,.052)
    for dx,L in ((0,.20),(.030,.15)): b.tubo(('a88c58',GAZ),'saia',[p,p+[dx+.01,-L*.5,.02],p+[dx,-L,.015]],.0105,n=10,nu=7); b.bola(('a88c58',GAZ),'saia',p+[dx,-L,.015],.017,5)
    for l,s in (('L',1),('R',-1)): b.perna(CA,l,[.095,.096,.078,.082],ate=.80,des=.05,nu=20); b.perna(CL,l,[.074,.078,.066],de=.72,des=.05); b.pe(('2a2019',COU),l,1.75,bico=.85); [b.anel(('6a5238',COU),'ll'+l,b.tornozelo(l)+[0,h,0],(0,1,.12),.072,.0085) for h in (.03,.10)]
    R=[(0,b.J['ulL'][1],0)]; k=b.J['llR']; b.folha(('6b5a30',FEL),'llR',(lambda X:b.fora(X,k))(np.stack([k[0]+S(np.linspace(-.7,.7,8))[None]*.092+0*np.linspace(0,1,7)[:,None],k[1]+.06-.13*np.linspace(0,1,7)[:,None]+0*np.linspace(0,1,8)[None],k[2]+C(np.linspace(-.7,.7,8))[None]*.092+0*np.linspace(0,1,7)[:,None]],-1)),.006)
    # cabeca: duas metades que nao combinam
    sea=lambda y:-.045+.05*S(y*5+.6); 
    def pele(P,Q,d): x=P[...,0]-sea(P[...,1]); d=su(d,cap(Q,[0,.115,.33],[.24,.135,.22],.052,.040),.05); return d+.010*np.exp(-(x/.012)**2)*(P[...,2]>-.05)
    b.cabeca(('ffffff',ARG),larg=1.02,quei=1.34,olho=(.140,.022),nariz=1.25,nl=.85,boca=1.35,by=-.255,cova=1.5,maca=1.1,arcada=1.5,orelha=1.25,cor='2c2018',lab='5e4a44',canto=-.022,extra=pele,couro='1a1412'); m=b.p[-1]; P=b.loc(m['V']); e=sm(-.010,.010,P[:,0]-sea(P[:,1]))[:,None]; m['K']=m['K']*(PB*(1-e)+PA*e)
    ys_=np.linspace(.40,-.40,26); C_=[b.c(sea(y),y,b.supf(sea(y),y)+.004) for y in ys_ if not -.30<y<-.20]; b.tubo(('5a3a34',ARG),'head',C_[:20],.0055,n=40,nu=6); b.ponto(('241a16',GAZ),'head',A(C_[:20])+[0,0,.004],(0,.1,1),r=.0068,passo=.044,cruz=True)
    q=[b.c(x,y,b.supf(x,y)+.004) for x,y in cat([(.17,-.08),(.22,-.15),(.25,-.23)],10)]; b.tubo(('5a3a34',ARG),'head',q,.005,n=16,nu=6); b.ponto(('241a16',GAZ),'head',A(q)+[.002,0,.004],(.5,0,1),r=.0062,passo=.036)
    for x,y,a in ((-.17,.27,.5),(-.13,.215,.35)): p=b.c(x,y,b.supf(x,y)); d=A([C(a),S(a),0])*.030; b.tubo(FERRO,'head',[p-d-[0,0,.010],p-d+[0,0,.010],p+d+[0,0,.010],p+d-[0,0,.010]],.0062,n=16,nu=7)      # grampos na testa
    PZ=('8b9162',ARG); PY=('a58b6c',ARG); b.olhos('8fa7a0','d9d4bc',R=.078,z=.262,palp=PZ,abre=.20,baixo=.10,ri=.50,rp=.20,lado=(1,0),vira=(0,.0)); b.olhos('b8841e','cfc090',R=.054,z=.272,palp=PY,abre=.42,baixo=.12,ri=.72,rp=.30,lado=(0,1))
    for s in (1,-1): p=A([s*.092,b.yn+.028,b.zc+.015]); b.ponto(FERRO,'head',[p+[0,0,-.05],p+[s*.006,0,0],p+[0,0,.05]],(s,0,0),r=.0085,passo=.040); b.tubo(FERRO,'head',[p+[-s*.02,.03,-.02],p+[s*.040,.03,-.02]],[.016,.013],n=6,nu=8); b.bola(FERRO,'head',p+[s*.050,.03,-.02],(.012,.024,.024),6,frente=(s,0,0))
    b.tubo(('a8a87c',ARG),'head',[(0,b.ys-.055,-.020),(0,b.ys-.012,-.016),(0,b.ys+.028,-.010),(0,(b.ys+b.yn)/2+.02,b.zc*.5-.010),(0,b.yn+.08,b.zc-.01)],[.128,.122,.102,.090,.088],n=20,nu=26)     # base larga: o pescoco nasce do ombro, nao e pino enfiado
    b.longo(LN,19,b.ys+.02,larg=.10,alt=.038,abre=2.05,flare=.16,topo=1.40,onda=.02,frente=.25); b.penteado(LN,((-.05,7,.42),),larg=.085,alt=.030,vol=.01,abre=1.0,lat0=.98,fim=-.02)
@braco('criatura')
def _(b,l,pega):
    c=('9aa06c' if l=='L' else 'b59a78',ARG); CM=('8a8068',GAZ); b.manga(c,l,[.060,.080,.064,.066,.052],des=0); b.fp or b.bola(CM,'ua'+l,b.J['ua'+l],.088 if l=='L' else .080,9); b.manga(CM,l,[.070,.106,.094,.090] if l=='R' else [.080,.112,.088,.090],ate=.66,des=.07,ini=0) if not b.fp else b.tubo(CM,'faR',[b.no_braco(l,-.05)[0],b.no_braco(l,.35)[0]],[.078,.088],n=10,desl=lambda t,th:.08*S(th*5)*t)
    k,d=b.no_braco(l,.33); x=n1(np.cross(d,(0,0,1) if abs(d[2])<.9 else (1,0,0))); y=np.cross(d,x)
    for i in range(9): a=i*2*pi/9; n=x*C(a)+y*S(a); b.mecha(CM,'fa'+l,[k+n*.070-d*.02,k+n*.080+d*.02,k+n*.082+d*(.05+.025*(i%2))],.032,.007,n=6,m=6,cen=k)
    p,d=b.no_braco(l,.90); t=np.linspace(0,2*pi,26); R=A([p+(x*C(a)+y*S(a))*.057 for a in t]); b.ponto(('241a16',GAZ),'fa'+l,R,R-p,r=.0075,passo=.042)
    c2=('b59a78' if l=='L' else '9aa06c',ARG); b.mao(c2,l,'pega' if pega else 'solta',1.62,1.0,gr=1.22,osso=.08,eix=ex(b),curva=(.34,.42,.50,.60)); b.aro(('a88c58',GAZ),l,.70,.066,.0095); b.aro(('a88c58',GAZ),l,.63,.067,.0095)

# ---------------------------------------------------------------- SEREIA
@boneco(.46,1.26,.885)
def sereia(b):
    PE=('6fa79c',ARG); ES=('1f7f78',ESC); NA=('3fb39c',SED); CO=('d0604e',MAD); AL=('1f4a34',CAB); PER=('e8e0d2',CON); U=b.U
    b.tronco(.142,.084,.128,peito=.128,prof=.64,pesc=.040,barr=0); b.casca(PE,b.yq,b.yn+.02,0,.0,cor=lambda V,K:K*(1-.35*sm(.03,-.06,V[:,2]))[:,None])
    b.casca(ES,b.yp-.10,b.yp+.035,0,.012,esp=.006,rep=(26,5),des=lambda th,y:.020*np.exp(-((np.abs(np.where(th>pi,th-2*pi,th))-.48)/.34)**2)*np.exp(-((y-b.yp+.005)/.05)**2))
    t=np.linspace(0,2*pi,56); b.tubo(CO,'tronco',b.corpo(b.yp+.040+.010*np.abs(S(t*4)),t,.017),.0065,n=56,nu=6,ref=(0,1,0)); b.tubo(CO,'tronco',b.corpo(b.yp-.105+.008*S(t*6),t,.016),.0055,n=56,nu=6,ref=(0,1,0))
    yq=b.yq; PC_=[(0,yq+.10,.004),(0,yq,.0),(.030,yq-.13,.040),(.062,yq-.30,.080),(.030,.455,.070),(-.045,.320,.0),(-.085,.200,-.085),(-.050,.105,-.170),(.020,.070,-.250),(.060,.085,-.315)]; RC_=[.100,.140,.156,.142,.112,.090,.070,.054,.042,.030]
    def esc_(t,th): y_=t*21; u_=(th/(2*pi)*17+.5*(np.floor(y_)%2))%1; return (.085*(y_%1)*(1-(2*u_-1)**2)**.5+.03*S(t*9+th))*sm(.02,.10,t)      # escama de verdade: cada fileira cobre a de baixo
    b.tubo(ES,'cauda',PC_,RC_,A(RC_)*[.80,.80,.82,.88,.95,1.,1.,1.,.95,.7],n=170,nu=68,rep=(17,21),desl=esc_,dec=.55,cor=lambda V,K:K*(1-(m:=sm(.0,.10,V[:,2]-I(V[:,1],[.07,.10,.20,.32,.455,yq-.30,yq-.13,yq],[-.25,-.17,-.085,.0,.07,.08,.04,0]))*.55)[:,None])+hexa('c9c79a')*m[:,None]*.8)
    def leque(w,o,D,L,R,ab,k=NA,n=9,rug=.010,cv=.0,k2=None):
        """nadadeira: raios que abrem de o na direcao D (L e o lado), com pano entre eles"""
        D,L=n1(D),n1(L); N=np.cross(D,L); a=np.linspace(-ab,ab,n*4+1); r=np.linspace(.12,1,9)[:,None]; ln=R*(1-.10*np.abs(S(a*n*pi/(2*ab)))[None]*r**2)*(1-.18*(np.abs(a)/ab)[None]**2); X=A(o)+(D*(C(a)[None]*r*ln)[...,None]+L*(S(a)[None]*r*ln)[...,None]+N*((rug*C(a*n*pi/ab)[None]*r)+cv*r**2*R)[...,None]); X=X if (np.cross(np.gradient(X,axis=1),np.gradient(X,axis=0))@N).sum()>0 else X[:,::-1]; b.folha(k,w,X,.009,k2)
        for i in range(n): q=-ab+2*ab*i/(n-1); d=D*C(q)+L*S(q); b.tubo(('17605c',MAD),w,[A(o)+d*R*.08,A(o)+d*R*.55+N*cv*R*.3,A(o)+d*R*.98*(1-.18*(abs(q)/ab)**2)+N*cv*R*.96],A([.0115,.0085,.0035])*min(1,R/.22+.25),n=10,nu=6)
    for s in (1,-1): leque('cauda',(.055+s*.010,.085,-.300),(s*.72,.34 if s>0 else .16,-.62),(.66*s,.10,.74),.36 if s>0 else .31,.66,n=8,cv=.16*s,rug=.022); leque('cauda',(s*.115,yq-.02,.0),(s*.85,-.62,-.05),(0,.4,.9),.22,.55,n=6,cv=.12*s,rug=.014)
    leque('cauda',(.020,.47,-.030),(-.1,-.45,-.9),(0,.9,-.45),.20,.6,n=6,cv=.10,rug=.012)
    for i in range(7): a=.5+i*.88; p=b.corpo(yq+.03,a,.014); L=.16+.08*S(i*2.); b.mecha(AL,'saia',[p,p+A([S(a)*.03,-L*.5,C(a)*.03]),p+A([S(a)*.02,-L,C(a)*.035])],.022,.008,n=10,m=6,cen=A([0,yq,0]))
    for i in range(15): a=i/15*2*pi; b.bola(PER,'hips',b.corpo(yq+.035,a,.020),.0125 if i%3 else .017,6)
    b.cabeca(PE,larg=1.10,testa=1.04,quei=.60,comp=-.085,olho=(.192,-.030),nariz=.40,nl=.12,boca=1.75,labio=1.15,canto=-.040,by=-.238,lab='1d4648',cova=.35,maca=.9,arcada=.45,orb=1.35,orelha=0,cor='1c4a4c',inc=-.10,pintas=(((.21,.14,.25),(.05,.05,.08),'2f7f78',.7),((.13,.20,.28),(.035,.035,.06),'2f7f78',.6),((.27,.03,.18),(.04,.05,.08),'2f7f78',.7)),couro='1f4a34')
    b.olhos('0c2a30','06161a','02080a',R=.118,z=.222,palp=('4f8a82',ARG),abre=.14,baixo=.12,ri=.80,rp=.45)
    for s in (1,-1): b.bola(('9ffff0',BRA),'head',b.c(s*.206,.018,.330),A([.017,.017,.010])*U,5); leque('head',b.c(s*.300,.0,-.02),(s*.9,.28,-.45),(0,1,0),.155,.75,n=6,cv=.0,rug=.006)
    for s in (1,-1):
        for i in range(3): b.tubo(('3a7a74',ARG),'head',[A([s*.030,b.yn+.045-.018*i,b.zc+.018]),A([s*.041,b.yn+.040-.018*i,b.zc-.002])],.0035,n=6,nu=5)
    # coroa de coral
    rg=np.random.default_rng(4)
    def ramo(p,d,L,r,n):
        q=p+d*L; m=(p+q)/2+rg.normal(size=3)*L*.10; b.tubo(CO,'head',[p,m,q],[r,r*.85,r*.6],n=6,nu=7); b.bola(CO,'head',q,r*.95,4)
        if n:
            for e in (1,-1): ramo(p+(q-p)*(.55+.3*rg.random()),n1(d+n1(np.cross(d,(0,0,1))+.001)*e*rg.uniform(.5,.9)+rg.normal(size=3)*.15),L*.62,r*.72,n-1)
    for i in range(9): a=(i/8-.5)*2*1.45; p=b.raio((S(a),1.02-.18*abs(a),C(a)))*1.05; ramo(p*U+b.cx,n1([S(a)*.45,1,C(a)*.22]),(.155-.045*abs(a)/1.45+.02*(i%2))*U*1.05,.017*U,2 if i%2==0 else 1)
    a=np.linspace(-1.75,1.75,36); b.tubo(CO,'head',[b.raio((S(t),1.0-.20*abs(t),C(t)))*1.055*U+b.cx for t in a],.017*U,n=36,nu=8); b.bola(PER,'head',b.raio((0,.93,1))*1.09*U+b.cx,.034*U,8)
    b.longo(lambda i,u:(('1f4a34','2a6046','173c33')[i%3],CAB),19,b.yq-.02,larg=.096,alt=.068,abre=2.25,flare=.36,onda=.110,topo=1.42,fino=([0,.15,.45,.8,1],[.5,1.05,.70,.85,.08]),pts=30)
    b.longo(lambda i,u:(('2a6046','173c33')[i%2],CAB),9,b.yc,larg=.052,alt=.050,abre=2.1,flare=.52,onda=.16,topo=1.30,sem=19,fino=([0,.2,.6,1],[.4,1,.8,.06]),pts=26)
    b.penteado(('2a6046',CAB),((-.05,8,.55),),larg=.075,alt=.034,vol=.03,abre=1.5,lat0=.95)
    for i in range(13): a=(i/12-.5)*2.4; b.bola(PER,'chest',A([S(a)*.090,b.ys-.012-.050*C(a),I(b.ys-.06,b.cv[:,0],b.cv[:,2])*C(a)+.022]),.0095,5)
    b.bola(('35d0c0',GEM),'chest',A([0,b.ys-.080,I(b.ys-.09,b.cv[:,0],b.cv[:,2])+.026]),(.018,.024,.013),8)
@braco('sereia')
def _(b,l,pega):
    PE=('6fa79c',ARG); b.manga(PE,l,[.026,.034,.029,.031,.026],des=0,cor=lambda V,K:K); e=1 if l=='L' else -1; p,d=b.no_braco(l,.12); q,_=b.no_braco(l,.86); o=A([e,0,-.5]) if not b.fp else A([e,0,-.3]); o=n1(o-d*(o@d)); v=np.linspace(0,1,17)[:,None]; u=np.linspace(0,1,7)[None]; X=p+(q-p)*v[...,None]+(o*.025)+o*((u*.085*S(v*pi*.92+.12)*(1-.18*np.abs(S(v*pi*5))))[...,None])+d*(-u*.06)[...,None]; N=np.cross(d,o); X=X if (np.cross(np.gradient(X,axis=1),np.gradient(X,axis=0))@N).sum()>0 else X[:,::-1]; b.folha(('3fb39c',SED),'fa'+l,X,.009)
    b.aro(('d0604e',MAD),l,.93,.031,.0065); 
    for i in range(7): a=i/7*2*pi; x=n1(np.cross(d,(0,0,1) if abs(d[2])<.9 else (1,0,0))); y=np.cross(d,x); b.bola(('e8e0d2',CON),'fa'+l,b.no_braco(l,.83)[0]+(x*C(a)+y*S(a))*.034,.0082,5)
    b.mao(PE,l,'pega' if pega else 'solta',1.26,1.20,gr=.82,membrana=None if pega else ('58b8a4',SED),garra=None,eix=ex(b),curva=(.12,.18,.24,.32))

# ---------------------------------------------------------------- VAN HELSING
@boneco(.45,1.38,.865)
def helsing(b):
    CS=('5b3a22',COU); CF=('3d2618',COU); PN=('2c2a26',FEL); LI=('b6a88a',GAZ); CH=('9c2a22',FEL); BA=('8a7a68',CAB); U=b.U
    b.tronco(.186,.128,.135,prof=.64,pesc=.050); b.casca(LI,b.yc,b.ys+.02,.001,.003); b.casca(('4a4a3a',FEL),b.yq-.05,b.ys-.01,lambda y:.02+.45*sm(b.yp-.08,b.ys,y),.010)
    V=lambda y:.30+.42*sm(b.yc,b.ys,y); b.casca(CS,b.yq-.02,b.ys+.015,V,.024,esp=.011,nu=60); b.saia(CS,b.yq+.01,.27,.330,th0=lambda v:.34+.34*v,of=.026,preg=6,fundo=.030,esp=.011,k2=CF,rasgo=.03,forma=.8)
    for s in (1,-1): v=np.linspace(0,1,22)[:,None]; y=b.yq-.0+(b.ys+.012-b.yq)*v; u=np.linspace(0,1,7)[None]; w=I(v,[0,.5,.72,.76,1],[.12,.36,.56,.34,.30]); th=(V(y)-.03+w*u)*s; X=b.corpo(y+0*th,th,.036+.010*S(u*pi)); b.folha(CF,'tronco',b.fora(X,(0,b.yp,0)),.008)
    # capeleta sobre os ombros
    v=np.linspace(0,1,14)[:,None]; u=np.linspace(-1,1,70)[None]; th=pi+u*2.45; R=.075+(.262)*v**.75; X=np.stack([S(th)*R*1.02,b.ys+.045-.215*v**1.5+.010*S(th*9)*v,C(th)*R*.70-.010],-1); X=b.fora(X,(0,b.ys-.4,0)); b.folha(CS,'chest',X,.011,CF); b.ponto(('c8a878',GAZ),'chest',X[-2] if 1 else 0,(X[-2]-[0,b.ys-.4,0]),r=.0030,passo=.024)
    # cinto, bandoleira, estacas e frascos
    t=np.linspace(0,2*pi,40); b.tubo(CF,'hips',b.corpo(b.yq+.045+0*t,t,.040),.017,.008,n=40,nu=8,ref=(0,1,0)); p=b.corpo(b.yq+.045,0.,.052); b.anel(PRATA,'hips',p,(0,0,1),.026,.006,4,6); 
    P=[b.corpo(y,th,.054) for y,th in cat([(b.ys+.010,1.15),(b.ys-.04,.75),(b.yp-.02,.20),(b.yc+.02,-.35),(b.yq+.06,-.95)],26)]; N=[(q-[0,q[1],0]) for q in P]; N=[n1(q) for q in N]; b.tira(CF,'tronco',P,A(N),.042,.007)
    for i in range(6): j=5+i*3; p,n=P[j],N[j]; d=n1(P[j+1]-P[j-1]); up=n1(np.cross(d,n)); up=up if up[1]>0 else -up; o=p+n*.014; b.tubo(('9a7748',MAD),'tronco',[o-up*.040,o+up*.030,o+up*.044],[.0095,.0105,.009],n=7,nu=7) if i%3 else (b.tubo(('4fd0a0',GEM),'tronco',[o-up*.028,o+up*.014,o+up*.026],[.012,.012,.006],n=8,nu=8),b.tubo(('6a4a2c',MAD),'tronco',[o+up*.024,o+up*.036],.007,n=5,nu=6)); b.tubo(CF,'tronco',[o-up*.010-d*.014-n*.010,o-up*.010-d*.010+n*.011,o-up*.010+d*.010+n*.011,o-up*.010+d*.014-n*.010],.005,n=10,nu=5,ref=up)
    b.quadril(PN,.074)
    for l,s in (('L',1),('R',-1)): b.perna(PN,l,[.072,.066,.050,.048]); b.perna(CF,l,[.064,.056,.050,.052],de=.60,des=.05); b.pe(CF,l,1.45,bico=.7); [b.anel(('2a1a10',COU),'ll'+l,b.tornozelo(l)+[0,h,-.004],(0,1,.05),.056,.0065) for h in (.06,.20)]
    # cachecol
    for r,y,f in ((.082,.030,0.),(.078,.066,1.)): b.tubo(CH,'chest',[(S(a)*r*1.12,b.ys+y+.012*C(a+f)-.012*C(a),C(a)*r*.98+b.zc*.5+.006) for a in np.linspace(0,2*pi,17)],.030,n=48,nu=12,desl=lambda t,th:.10*S(th*5+t*50))
    b.tira(CH,'chest',cat([(.040,b.ys+.02,.105),(.055,b.ys-.07,.142),(.060,b.ys-.18,.150),(.070,b.ys-.29,.150)],16),(.1,.15,1),.072,.012,arco=.010); b.tira(CH,'chest',cat([(.075,b.ys+.02,.095),(.105,b.ys-.06,.130),(.120,b.ys-.17,.138)],12),(.25,.15,1),.062,.012,arco=.010)
    PZ=('b98a6a',ARG); b.tubo(PZ,'head',[(0,b.ys-.03,-.01),(0,b.yn+.07,b.zc-.01)],.044,n=8)
    b.cabeca(PZ,larg=.96,quei=1.02,olho=(.128,.015),inc=.30,nariz=1.15,nl=1.05,adunco=.35,boca=.7,by=-.25,cova=1.3,maca=1.15,arcada=1.4,cor='3a2018',couro='5c5046',pintas=(((0,-.09,.42),(.05,.05,.06),'b0503c',.6),))
    b.olhos('5f8f98','ddd0b8',R=.050,z=.268,palp=('a57858',ARG),abre=.44,baixo=.14,ri=.62,rp=.30)
    q=[b.c(-x,y,b.supf(-x,y)+.003) for x,y in cat([(.085,.13),(.125,.02),(.165,-.10),(.170,-.15)],12)]; b.tubo(('d8a48c',ARG),'head',q,.0065*U,n=16,nu=6); b.ponto(('5a2c22',GAZ),'head',q[7:],(-.3,0,1),r=.0022,passo=.013)
    for s in (1,-1):
        b.mecha(BA,'head',[b.c(s*x,y,b.supf(s*x,y)+.014) for x,y in ((.03,.085),(.09,.122),(.16,.130),(.21,.095))],.040*U,.030*U,n=10,m=8)
        for i in range(3): b.mecha(BA,'head',[b.c(s*.012,-.170-.012*i,b.supf(0,-.19)+.022),b.c(s*(.075+.01*i),-.185-.022*i,b.supf(s*.07,-.19)+.028),b.c(s*(.15+.012*i),-.225-.030*i,b.supf(s*.14,-.22)+.024),b.c(s*(.185),-.30-.02*i,b.supf(s*.15,-.27)+.02)],.044*U,.030*U,n=12,m=8)
    rg=np.random.default_rng(8)
    for i in range(38):                                                              # barba: tufos de tamanho, rumo e altura diferentes
        a=((i%13)/12-.5)*2*1.55+rg.normal()*.09; fl=i//13; me=1-abs(a)/1.6; y=-.205-.075*fl-.03*me+rg.normal()*.018; p=b.raio((S(a),0,C(a)),o=(0,y,.02)); o=n1([S(a),0,C(a)]); L=(.16+.17*me*(fl>0)+.05*fl)*rg.uniform(.75,1.35); v_=rg.normal()*.055; so=.045+.045*rg.random()
        b.mecha(BA,'head',[b.c(*(p-o*.02)),b.c(*(p+o*so+[v_*.4,-L*.30,0])),b.c(*(p*[.86,1,.95]+o*so*.9+[v_,-L*.70,0])),b.c(*(p*[.70,1,.88]+o*(so*.5+.03*S(i))+[v_*1.6+.03*S(i*2.),-L,.01]))],.058*U*rg.uniform(.6,1.35),.046*U*rg.uniform(.8,1.3),sul=2+i%2,n=13,m=9,cor=lambda V,K,g=1+rg.normal()*.17:K*g,perfil=([0,.2,.55,.85,1],[.5,1,.80,.40,.04]))
    b.nuca(('6c5e50',CAB),13,-.80,ini=1.45,alt=.06,topo=.22,fim=.10,var=.16)
    # chapeu
    th=np.linspace(0,2*pi,73)[None]; H0=b.c(0,.225,-.02); inc=lambda X:X@np.array([[1,0,0],[0,C(.10),S(.10)],[0,-S(.10),C(.10)]]).T+H0
    v=np.linspace(0,1,15)[:,None]; R=.35+.40*v; X=np.stack([S(th)*R*1.02,.075*np.abs(S(th))**2*v**2-.05*v**2*(C(th)>0)*C(th)-.020*v+.030*S(th*2+.7)*v**2+.045*S(th+2.4)*v**2+.012*S(th*5)*v**2,C(th)*R*(.98+.04*S(th*3+1))],-1)*U; b.folha(CF,'head',inc(b.fora(X,(0,-1,0))),.013,('2a1a11',COU))
    v=np.linspace(0,1,22)[:,None]; R=I(v,[0,.45,.72,.86,.95,1],[.365,.345,.315,.24,.12,.004]); Y=I(v,[0,.45,.72,.86,.95,1],[-.02,.17,.285,.305,.270,.255]); X=np.stack([S(th)*R*(1-.10*np.exp(-((th%(2*pi)-pi)/1.)**2*0)),Y+0*th-.035*np.exp(-(S(th)*R/.09)**2)*sm(.6,.9,v),C(th)*R*1.04],-1)*U; X=X+A([.045,0,-.02])*(sm(.2,1.,v)[...,None])*U*1.; X=X*(1+.018*S(th*3+v*4)[...,None]*A([1,0,1])); X=b.fora(X,(0,0,0)); b.grade(CF,'head',inc(X),N=None); b.tubo(CH,'head',inc(np.stack([S(th[0])*.372,0*th[0]+.030,C(th[0])*.385],-1)*U),.030*U,.012*U,n=72,nu=8,ref=(0,1,0)); b.anel(PRATA,'head',inc(A([[.10,.034,.392]])*U)[0],(.25,0,1),.036*U,.009*U,4,6)
@braco('helsing')
def _(b,l,pega):
    CS=('5b3a22',COU); CF=('3d2618',COU); b.manga(CS,l,[.036,.062,.050,.048,.050],des=.07); p,d=b.no_braco(l,.80); q,_=b.no_braco(l,1.02); b.tubo(CF,'fa'+l,[p,(p+q)/2,q,q+d*.004],[.054,.060,.066,.050],n=12); b.bola(PRATA,'fa'+l,(p+q)/2+A([(1 if l=='L' else -1)*.060,0,.004]),.0095,5); b.ponto(('c8a878',GAZ),'fa'+l,[p+(n*.0575) for n in [np.cross(d,n1([C(a),.01,S(a)])) for a in np.linspace(0,2*pi,18)]],(0,0,1),r=.0022,passo=.024); b.mao(('4a2f1e',COU),l,'pega' if pega else 'solta',1.38,1.0,gr=1.06,eix=ex(b))

# ---------------------------------------------------------------- MEDUSA
@boneco(.45,1.24,.875)
def medusa(b):
    PE=('8b8f5e',ARG); VE=('b9a98a',GAZ); BR=('9a6a38',MET); SE=('4c5a2c',ESC); U=b.U; rg=np.random.default_rng(12)
    b.tronco(.146,.092,.122,peito=.138,prof=.64,pesc=.042); b.casca(PE,b.yp-.02,b.yn+.02,0,.0)
    b.casca(VE,b.yq-.03,b.yp+.055,0,.010,nu=90,esp=.007,des=lambda th,y:.004*np.abs(S(th*15+y*30))+.020*np.exp(-((np.abs(np.where(th>pi,th-2*pi,th))-.50)/.33)**2)*np.exp(-((y-b.yp-.005)/.055)**2))
    b.saia(VE,b.yq+.02,.02,.262,of=.020,preg=13,fundo=.034,nv=36,nu=170,cau=.07,quina=.55,forma=1.10,rasgo=.03)
    # manto cruzado
    P=[b.corpo(y,th,.030) for y,th in cat([(b.ys+.020,-.95),(b.yp+.05,-.45),(b.yc+.03,.35),(b.yq+.04,1.1)],22)]
    for i in range(5): Q=[p+[0,-.024*i+.0,0] for p in P]; b.tubo(('6a3f2a',FEL),'tronco',Q,[.010,.016,.016,.012],n=26,nu=8)
    b.saia(('6a3f2a',FEL),b.yq+.035,.36,.225,th0=lambda v:.02+1.35*v**.8,of=.042,preg=9,fundo=.034,forma=1.0,rasgo=.06,quina=.55)
    t=np.linspace(0,2*pi,44); [b.tubo(BR,'hips',b.corpo(b.yc-.030+o+.006*S(t*2),t,.024),.0065,n=44,nu=6,ref=(0,1,0)) for o in (0,.016,.032)]; p=b.corpo(b.yc-.014,0.,.036); b.bola(BR,'hips',p,(.034,.034,.013),9); b.bola(('7ad04a',GEM),'hips',p+[0,0,.008],(.018,.018,.011),7)
    for s in (1,-1): b.bola(BR,'chest',b.corpo(b.ys+.0,s*.95,.034),(.026,.026,.014),8,frente=(s*.4,.5,1))
    for l,s in (('L',1),('R',-1)): b.pe(PE,l,1.10,bota=False,dedos=True)
    t=np.linspace(-2.4,2.4,24); b.tubo(BR,'chest',[(S(a)*.066,b.ys+.014-.022*C(a),C(a)*.060+.006) for a in t],.0075,n=30,nu=7)
    b.cabeca(PE,larg=.98,testa=1.12,quei=.80,gume=.62,comp=.0,olho=(.158,.030),inc=.70,nariz=.55,nl=.62,boca=1.55,labio=.85,by=-.250,lab='4a2c30',cova=1.7,maca=1.75,arcada=1.1,orelha=.6,ponta=.8,cor='3c3a1c',canto=.034,pintas=tuple(((.24-.03*(i%3),.13-.055*i,.20-.02*i),(.026,.026,.05),'5c6a34',.75) for i in range(6))+(((0,.22,.33),(.035,.05,.06),'5c6a34',.7),((.07,.25,.30),(.03,.04,.06),'5c6a34',.6)),couro='3a4422')
    b.olhos('d8d03a','c8c890','101004',R=.066,z=.262,palp=('6c7044',ARG),abre=.30,baixo=.10,ri=.92,rp=.10,fenda=True)
    for s in (1,-1): b.mecha(('2e341a',CAB),'head',[b.c(s*x,y,b.supf(s*x,y)+.010) for x,y in ((.050,.095),(.12,.145),(.20,.195),(.262,.220))],.020*U,.013*U,n=9,m=7); b.tubo(('e4d8bd',MAD),'head',[b.c(s*.036,-.246,b.zb+.002),b.c(s*.038,-.290,b.zb+.014),b.c(s*.036,-.318,b.zb+.008)],[.0085*U,.007*U,.001],n=6,nu=6)
    a=np.linspace(-1.5,1.5,34); b.tubo(BR,'head',[b.raio((S(t),.66+.08*C(t*2),C(t)))*1.085*U+b.cx for t in a],.019*U,.012*U,n=36,nu=8); b.bola(('7ad04a',GEM),'head',b.raio((0,.72,1))*1.11*U+b.cx,A([.030,.040,.020])*U,7)
    # serpentes
    def cobra(p0,p1,p2,p3,p4,r,cor,i):
        # dois ossos por cobra: a raiz fica na cabeca, o meio e a ponta ondulam em js/render/anim.js
        P=cat([p0,p1,p2,p3,p4],30)*U+b.cx; va,vb=f'v{i}a',f'v{i}b'; b.J[va],b.J[vb]=P[6],P[16]; b.ossos+=[[k_,*np.round(b.J[k_],4).tolist()] for k_ in (va,vb)]; b.nomes+=[va,vb]; PD=cat(P,240)
        def w(V): t_=cKDTree(PD).query(V)[1]/239.; x=sm(.12,.34,t_); y=sm(.40,.72,t_); W=np.zeros((len(V),len(b.nomes))); W[:,b.nomes.index('head')]=1-x; W[:,b.nomes.index(va)]=x*(1-y); W[:,b.nomes.index(vb)]=x*y; return W
        R=r*U; cc=lambda V,K:K*np.where((S(np.linspace(0,1,len(V))*95)>.2)[:,None],1.25,.72); b.tubo((cor,ESC),w,P,A(((.80,1.05,1.42,1.18,.82,1.02,.88,.56),(.95,1.30,1.05,.80,1.12,.95,.70,.52),(.75,.90,1.20,1.50,1.10,.78,.72,.54))[int(abs(p4[0])*97)%3])*R,n=44,nu=13,rep=(9,34),cor=cc,desl=lambda t,th:.07*S(t*75)*(S(th)>-.2)+.06*S(t*13+th)); d=n1(P[-1]-P[-3]); up=n1(A([0,1,0])-d*d[1]+1e-3); sd=np.cross(up,d); q=P[-1]; B=np.stack([sd,up,d])
        def cab(G): Q=(G-q)@B.T/R; X_=np.stack([np.abs(Q[...,0]),Q[...,1],Q[...,2]],-1); g=su(eli(X_,(0,.08,.35),(1.05,.66,1.15)),eli(X_,(0,-.05,1.35),(.62,.44,.85)),.5); g=su(g,eli(X_,(.55,.42,.75),(.30,.26,.40)),.2); return sx(g,-cap(X_,(0,-.12,2.2),(.75,-.02,.7),.07,.03),.06)*R
        b.sdf((cor,ARG),w,cab,q-3.0*R,q+3.0*R,.19*R,tri=420)
        for s in (1,-1): b.bola(('e8c02a',CON),w,q+A([s*.70,.50,.95])@B*R,.25*R,5,frente=A([s,.3,.5])@B); b.tubo(('e4d8bd',MAD),w,[q+A([s*.28,-.12,1.75])@B*R,q+A([s*.28,-.50,1.85])@B*R],[.10*R,.01*R],n=4,nu=5)
        b.tubo(('b02a30',ARG),w,[q+A([0,-.12,1.9])@B*R,q+A([0,-.10,2.7])@B*R,q+A([.22,.05,3.2])@B*R],[.09*R,.07*R,.02*R],n=6,nu=5)
    cs=('4c5a2c','5e5426','3a4a34','6a5a30')
    for i,(a,la,f) in enumerate(((-.55,1.0,(-.30,.62,.42)),(.45,1.05,(.22,.78,.40)),(0,1.35,(-.04,.98,.10)),(-1.15,.80,(-.72,.42,.30)),(1.15,.85,(.70,.52,.32)),(-1.75,.62,(-.80,.02,.24)),(1.75,.60,(.82,.08,.22)),(-2.1,.95,(-.62,.80,-.20)),(2.1,1.0,(.60,.86,-.16)),(-2.5,.35,(-.66,-.36,.12)),(2.5,.35,(.66,-.32,.10)),(-2.9,.75,(-.32,.62,-.66)),(2.9,.65,(.34,.36,-.76)),(3.14,.30,(.02,-.10,-.82)))):
        p=b.raio((S(a)*C(la),S(la),C(a)*C(la))); f=A(f); o=n1(p); m=(p+f)/2; sd=n1(np.cross(f-p,(0,1,.3))); w=.10*(1 if i%2 else -1); fr=A([S(a)*.35,.0,.55*max(C(a),.2)]); cobra(p*.90,p+o*.10+sd*w*.5,m+o*.10-sd*w,f-n1(fr)*.05+sd*w*.5+[0,.045,0],f+n1(fr)*.07,.064-.007*(i%3),cs[i%4],i)
    b.nuca(('3a4422',ESC),13,-.60,ini=1.45,alt=.05,larg=.10)
@braco('medusa')
def _(b,l,pega):
    PE=('8b8f5e',ARG); BR=('9a6a38',MET); b.manga(PE,l,[.027,.036,.031,.032,.027],des=0); f,h=b.J['fa'+l],b.J['ha'+l]; D=h-f
    a=np.linspace(0,1,46); d=n1(D); x=n1(np.cross(d,(0,0,1) if abs(d[2])<.9 else (1,0,0))); y=np.cross(d,x); P=[f+D*(.30+.55*t)+(x*C(t*19)+y*S(t*19))*(.036-.003*t) for t in a]; b.tubo(BR,'fa'+l,P,[.004,.0085,.0085,.0085,.0095],n=60,nu=7); b.bola(BR,'fa'+l,P[-1]+d*.008,(.012,.010,.017),6,frente=d)
    if not b.fp: u=b.J['ua'+l]; p=u+(f-u)*.45; [b.anel(BR,'ua'+l,p+n1(f-u)*o,f-u,.038,.006) for o in (0,.014)]
    b.mao(PE,l,'pega' if pega else 'solta',1.24,1.16,gr=.80,osso=.05,garra=('4a4a28',MAD) if not pega else None,eix=ex(b),curva=(.16,.26,.40,.52))

# ---------------------------------------------------------------- MORGANA
@boneco(.45,1.22,.875)
def morgana(b):
    PE=('c7a58e',ARG); VE=('174a3a',FEL); VF=('0f2f28',SED); PN=('263350',PEN); CH=('c9b591',MAD); CB=('16141a',CAB); U=b.U; rg=np.random.default_rng(21)
    b.tronco(.142,.084,.118,peito=.132,prof=.62,pesc=.040); b.casca(PE,b.yp-.02,b.yn+.02,0,.0); b.casca(VE,b.yq-.03,b.ys-.005,lambda y:.02+.62*sm(b.yp,b.ys,y),.010,des=lambda th,y:.018*np.exp(-((np.abs(np.where(th>pi,th-2*pi,th))-.50)/.34)**2)*np.exp(-((y-b.yp)/.055)**2))
    b.saia(VE,b.yq+.02,.015,.330,of=.022,preg=9,fundo=.066,nv=42,nu=170,cau=.22,forma=1.30,k2=VF,quina=.52,vento=.03)
    t=np.linspace(0,1,14)
    for s in (1,-1): P=A([b.corpo(y,s*(.02+.62*sm(b.yp,b.ys,y)),.018) for y in np.linspace(b.yq,b.ys-.005,20)]); b.tubo(OURO,'tronco',P,.0052,n=26,nu=6)
    a=np.linspace(0,2*pi,44); b.tubo(OURO,'hips',b.corpo(b.yq+.040-.030*C(a),a,.024),.0095,.006,n=44,nu=8,ref=(0,1,0)); p=b.corpo(b.yq+.010,0.,.034); b.anel(OURO,'hips',p,(0,0,1),.024,.006); b.bola(('8a4ad8',GEM),'hips',p,(.018,.018,.012),7); b.tira(OURO,'saia',cat([p-[0,.02,-.004],p+[0,-.20,.045],p+[0,-.42,.085]],14),(0,.15,1),.026*np.linspace(1,1.5,14),.006); b.bola(OURO,'saia',p+[0,-.435,.090],.018,6)
    # penas nos ombros
    def pena(p,d,n,L,la,w='chest'):
        d=n1(d); v=np.linspace(0,1,10)[:,None]; u=np.linspace(-1,1,7)[None]; sd=n1(np.cross(d,n)); W=la*np.sqrt(S(np.clip(v*.93+.07,0,1)*pi))*(1-.35*v); X=A(p)+d*(L*(v-.10*np.abs(u)*(1-v)))[...,None]+sd*(W*u)[...,None]+A(n)*((.012*(1-u**2)-.02*v**2+.025*S(v*pi)))[...,None]; X=X if (np.cross(np.gradient(X,axis=1),np.gradient(X,axis=0))@A(n)).sum()>0 else X[:,::-1]; g=rg.uniform(.75,1.5); b.folha(PN,w,X,.004,cor=lambda V,K:K*g)
    for j,(R,y,L,n_) in enumerate(((.225,-.075,.15,21),(.185,-.030,.14,19),(.135,.006,.13,15),(.092,.030,.105,12))):
        for i in range(n_): a=pi+((i+.5*(j%2))/(n_-1)-.5)*2*2.5; o=A([S(a),0,C(a)]); p=A([S(a)*R*1.02,b.ys+y,C(a)*R*.68-.012]); pena(p,o*.62+[0,-.85+.12*rg.normal(),0],n1(o*.85+[0,.55,0]),L*rg.uniform(.9,1.15),.024)
    for l in 'RL': b.pe(('2a2018',COU),l,1.05,bico=.35)
    # caveira de corvo no peito
    q=A([0,b.ys-.110,I(b.ys-.11,b.cv[:,0],b.cv[:,2])+.040]); b.sdf(CH,'chest',lambda G:(lambda Q:sx(su(eli(Q,(0,.004,0),(.024,.024,.022)),cap(Q,(0,-.004,.012),(0,-.052,.020),.013,.002),.016),-eli(Q,(.013,.004,.019),(.0085,.0085,.012)),.003))((lambda P:np.stack([np.abs(P[...,0]),P[...,1],P[...,2]],-1))(G-q)),q-[.04,.07,.04],q+[.04,.04,.05],.0028,tri=700)
    for s in (1,-1): b.tubo(('5a4632',COU),'chest',[(s*.070,b.ys+.012,.02),(s*.060,b.ys-.030,.075),q+[s*.012,.022,-.004]],.0038,n=14,nu=5)
    b.cabeca(PE,larg=.78,testa=1.02,quei=.86,gume=.62,comp=.085,lua=.52,olho=(.140,.050),inc=.48,nariz=.80,nl=1.30,adunco=1.15,boca=.95,labio=1.10,by=-.300,lab='5a1230',cova=1.5,maca=1.5,arcada=1.0,orelha=.8,ponta=1.,cor='2a2438',canto=.022,couro='16141a',pintas=(((0,.27,.32),(.012,.075,.06),'23685a',.9),((.045,.25,.32),(.010,.045,.06),'23685a',.8),((.15,-.12,.28),(.07,.05,.10),'b07868',.4)))
    b.olhos('58d08a','e8e0d0','0a0a0a',R=.062,z=.258,palp=('4a2c50',ARG),abre=.46,baixo=.08,ri=.74,rp=.28); b.cilios(('16141a',COU),4,L=.075,R=.066,z=.258,abre=(.5,1.25))
    for s in (1,-1): b.mecha(CB,'head',[b.c(s*x,y,b.supf(s*x,y)+.010) for x,y in ((.040,.125),(.105,.178),(.175,.215),(.225,.200))],.020*U,.014*U,n=9,m=7)
    # galhada
    def galho(P,r,w='head',cor=None):
        P=cat(P,12); L=np.linalg.norm(P[-1]-P[0]); f=np.sin(np.linspace(0,pi,12))[:,None]; sd=rg.uniform(0,6,3); P=P+f*L*.055*np.stack([S(np.linspace(0,9,12)+q_) for q_ in sd],-1); nos=rg.uniform(.10,.78,4); R_=cat(A(r),12)[:,0]*np.linspace(1.08,.80,12); R_[-3:]*=[.75,.45,.12]
        b.tubo(CH,w,P*U+b.cx,R_*U,n=44,nu=11,desl=lambda t,th:sum((.38-.05*i)*np.exp(-((t-z)/.022)**2)*(1+.7*S(th+i*2)) for i,z in enumerate(nos))+.10*S(th*3+t*30)*S(t*17),cor=lambda V,K:K*(1-.45*sm(.9,.35,(V[:,1:2]-b.cx[1])/U)))
        for i,z in enumerate(nos[:2]):                                               # toco de galho quebrado
            j_=int(z*11); p_=P[j_]*U+b.cx; d_=n1(rg.normal(size=3)+[0,.8,0]); b.tubo(CH,w,[p_,p_+d_*R_[j_]*U*1.5,p_+d_*R_[j_]*U*2.3],[R_[j_]*U*.75,R_[j_]*U*.55,R_[j_]*U*.30],n=6,nu=7)
    for s in (1,-1):
        o=b.raio((s*.55,1.0,.10)); R=lambda *q:A([s*q[0],q[1],q[2]]); h=lambda q:R(*q); base=A([abs(o[0]),o[1]-.03,o[2]])
        M=[base,base+[.06,.14,-.05],(.42,.72,-.12),(.62,.90,-.08),(.68,1.12,.02),(.60,1.30,.08)]; galho([h(q) for q in M],[.044,.038,.033,.028,.020,.004])
        for i,(p,e1,e2,r) in enumerate((((.30,.55,-.03),(.28,.64,.16),(.20,.78,.24),.026),((.46,.76,-.12),(.40,.94,-.04),(.32,1.10,.0),.026),((.60,.88,-.08),(.80,.94,-.06),(.92,1.08,-.02),.024),((.67,1.05,-.01),(.80,1.16,.02),(.84,1.30,.04),.018))): galho([h(p),h(e1),h(e2)],[r,r*.75,.003])
        q=h((.62,.90,-.08))*U+b.cx; b.tubo(OURO,'head',[q,q-[0,.05,0],q-[0,.09,0]],.0022,n=8,nu=4); b.bola(('8a4ad8',GEM),'head',q-[0,.105,0],(.011,.017,.011),6); q=h((.44,.74,-.12))*U+b.cx; b.tubo(OURO,'head',[q,q-[0,.08,0]],.0022,n=6,nu=4); b.bola(OURO,'head',q-[0,.09,0],(.012,.012,.004),6)
    a=np.linspace(-1.55,1.55,34); b.tubo(OURO,'head',[b.raio((S(t),.72-.10*C(t)**4,C(t)))*1.055*U+b.cx for t in a],.012*U,n=36,nu=7); b.bola(('8a4ad8',GEM),'head',b.raio((0,.58,1))*1.07*U+b.cx,A([.024,.040,.018])*U,7)
    b.longo(lambda i,u:(('16141a',CAB) if i not in (3,) else ('a8a4a8',CAB)),25,b.yq+.02,larg=.082,alt=.036,abre=2.38,flare=.24,onda=.012,topo=1.45,frente=.10)
    b.penteado(CB,((-.10,8,.60),),larg=.078,alt=.026,vol=.012,abre=1.6,lat0=1.05,var=.05)
@braco('morgana')
def _(b,l,pega):
    VE=('174a3a',FEL); VF=('0f2f28',SED); b.manga(VE,l,[.028,.042,.034,.036,.034],des=.04); p,d=b.no_braco(l,.40); q,_=b.no_braco(l,.98); e=1 if l=='L' else -1
    # manga sino: boca larga que cai para tras do pulso
    v=np.linspace(0,1,16)[:,None]; th=np.linspace(0,2*pi,41)[None]; bk=A([e*.25,0,-1.]) if not b.fp else A([e*.6,0,-1.]); bk=n1(bk-d*(bk@d)); sd=np.cross(d,bk); R=.040+.040*v**1.5; X=p+(q-p)*v[...,None]*1.04+bk*(R*C(th)*(1.+1.1*v**1.6*(C(th)>0)*(1 if not b.fp else .45)))[...,None]+sd*(R*S(th)*.82)[...,None]+d*((.17 if not b.fp else .05)*v**2*np.maximum(C(th),0)**1.5)[...,None]; X=b.fora(X,(p+q)/2); b.folha(VE,'fa'+l,X,.007,VF); b.tubo(OURO,'fa'+l,X[-1],.0052,n=60,nu=6)
    b.aro(OURO,l,.95,.030,.005); b.mao(('c7a58e',ARG),l,'pega' if pega else 'solta',1.22,1.20,gr=.78,osso=.06,garra=('221a26',MAD) if not pega else None,eix=ex(b),curva=(.10,.22,.36,.50))

# ---------------------------------------------------------------- NOIVA
@boneco(.45,1.20,.885)
def noiva(b):
    PE=('c3bcc6',ARG); VE=('cfc3a4',GAZ); VR=('b7a583',GAZ); RE=('d8d0ba',SED); CR=('7c2c1a',CAB); RO=('7c1c26',FEL); ES=('3a2a22',MAD); U=b.U; rg=np.random.default_rng(31)
    b.tronco(.128,.070,.096,peito=.116,prof=.62,pesc=.034); b.casca(PE,b.yp,b.yn+.02,0,.0); mancha=lambda V,K:(lambda e:K*(1-e)+hexa('6a1418')*e)((np.exp(-((V[:,0]-.035)/.050)**2-((V[:,1]-b.yp+.03)/.075)**2)*(V[:,2]>0)*.92)[:,None])
    b.casca(VE,b.yq-.02,b.yp+.060,0,.010,nu=80,esp=.007,des=lambda th,y:.003*np.abs(S(th*14)),cor=mancha)
    for i in range(6): y=b.yc-.055+i*.028; p,q=b.corpo(y,.17,.020),b.corpo(y+.020,-.17,.020); b.tubo(('6a5a48',COU),'tronco',[p,q],.0032,n=6,nu=5); b.tubo(('6a5a48',COU),'tronco',[p*[-1,1,1],q*[-1,1,1]],.0032,n=6,nu=5)
    # tres camadas de sino
    b.saia(VR,b.yq+.0,.012,.375,of=.016,preg=15,fundo=.028,nv=40,nu=150,cau=.10,forma=.62,rasgo=.02,pz=.92,cor=lambda V,K:K*(1-.55*sm(.26,.0,V[:,1]+.05*S(V[:,0]*30)))[:,None])
    b.saia(VE,b.yq+.012,.30,.325,of=.026,preg=11,fundo=.030,nv=30,nu=130,cau=.05,forma=.60,rasgo=.05,pz=.92); b.saia(VE,b.yq+.020,.56,.240,of=.034,preg=9,fundo=.026,nv=22,nu=110,forma=.60,rasgo=.05,pz=.92,cor=mancha)
    t=np.linspace(0,2*pi,44); b.tubo(('6a5a48',SED),'hips',b.corpo(b.yq+.042+0*t,t,.028),.011,.007,n=44,nu=8,ref=(0,1,0))
    X=b.corpo(b.yp+.060+.012*np.abs(S(t*5)),t,.018); b.tubo(RE,'tronco',X,.0062,n=60,nu=6)
    def rosa(p,n,r,w,k=RO):
        n=n1(n); x=n1(np.cross((0,1,.2),n)); y=np.cross(n,x)
        for j,(R,m) in enumerate(((1.,6),(.68,5),(.38,3))):
            for i in range(m): a=(i+.5*j)/m*2*pi; o=x*C(a)+y*S(a); b.mecha(k,w,[A(p)+o*r*R*.25,A(p)+o*r*R*.85+n*r*.25,A(p)+o*r*R*.95+n*r*(.55+.35*j)],r*.52*(1-.2*j),r*.16,n=6,m=6,cen=A(p)-n*r,cor=lambda V,K,g=rg.uniform(.7,1.3):K*g)
        b.bola(k,w,A(p)+n*r*.55,r*.30,4)
    for i,(x,y) in enumerate(((.10,b.yq+.03),(.135,b.yq-.02),(.085,b.yq-.04))): rosa((x,y,.090-.015*i),(x*5,.2,1),.030-.004*i,'hips',(RO,('b89a7a',FEL),RO)[i])
    for l in 'RL': b.pe(('b7a583',SED),l,.95,bico=.3)
    b.ponto(('4a2a30',GAZ),'head',[(S(a)*.0335,b.yn+.018,C(a)*.0335+b.zc-.008) for a in np.linspace(-1.6,1.6,12)],(0,0,1),r=.0022,passo=.013)
    b.cabeca(PE,larg=1.06,testa=1.10,quei=.66,gume=.40,comp=-.045,olho=(.168,-.020),inc=-.28,nariz=.42,nl=.30,boca=.52,labio=1.25,by=-.262,lab='6a1c30',cova=.8,maca=.75,arcada=.45,orb=1.30,orelha=.6,cor='241c2a',canto=-.016,couro='7a2c1c',pintas=(((.168,-.165,.27),(.015,.075,.08),'1c161e',.9),((.150,-.235,.24),(.010,.05,.08),'1c161e',.7)))
    b.olhos('8fb0cc','e2dcd0','16141c',R=.108,z=.222,palp=('8d7f90',ARG),abre=.20,baixo=.10,ri=.46,rp=.17); b.cilios(('2a1c24',COU),5,L=.085,R=.112,z=.222,abre=(.15,1.2))
    q=[b.c(x,y,b.supf(x,y)+.003) for x,y in cat([(-.225,-.10),(-.190,-.18),(-.135,-.24)],10)]; b.ponto(('4a2a30',GAZ),'head',q,(-.4,0,1),r=.0024,passo=.016)
    for s in (1,-1): b.mecha(CR,'head',[b.c(s*x,y,b.supf(s*x,y)+.008) for x,y in ((.075,.165),(.14,.190),(.215,.165),(.265,.115))],.015*U,.011*U,n=9,m=7)
    # coroa de espinhos e rosas secas
    for f in (0,2.1): a=np.linspace(0,2*pi,50); P=A([b.raio((S(t),.80+.10*S(t*5+f),C(t)))*1.085 for t in a])*U+b.cx; b.tubo(ES,'head',P,.013*U,n=60,nu=6); [b.tubo(ES,'head',[P[i],P[i]+n1(P[i]-b.cx+[0,.02*(-1)**i,0])*.062*U],[.010*U,.001],n=4,nu=5) for i in range(0,50,4)]
    for i,a in enumerate((-1.25,-.75,-.25,.30,.80,1.30)): p=b.raio((S(a),.86,C(a)))*1.10*U+b.cx; rosa(p,p-b.cx,(.072-.010*(i%2))*U,'head',(RO,('a8886c',FEL),RO,('5c1a22',FEL))[i%4])
    b.longo(lambda i,u:(('7c2c1a','8e3820','64241a')[i%3],CAB),19,b.yp-.05,larg=.100,alt=.066,abre=2.28,flare=.34,onda=.125,topo=1.40,frente=.0,pts=32,fino=([0,.15,.45,.75,.90,1],[.5,1,.78,.95,.50,.05]))
    b.longo(lambda i,u:(('8e3820','7c2c1a')[i%2],CAB),8,b.yc-.02,larg=.056,alt=.050,abre=2.35,flare=.30,onda=.11,topo=1.30,sem=23,pts=28,fino=([0,.2,.6,.9,1],[.4,1,.9,.7,.08])); b.penteado(('7c2c1a',CAB),((-.10,8,.62),),larg=.080,alt=.038,vol=.035,abre=1.55,lat0=.95)
    # veu: sai da coroa e cai ate o chao
    v=np.linspace(0,1,40)[:,None]; u=np.linspace(-1,1,90)[None]; th=pi+u*1.45; r0=.36*U; y0=b.cx[1]+.36*U; R=I(v,[0,.10,.30,.6,1],[.22*U,.60*U,.86*U,1.00*U,1.12*U]); fo=(np.abs(S(th*6.5+.6*S(v*3)))**.7-.5)*(.075*sm(.10,.7,v)+.075*sm(.55,1,v))+.045*S(th*13+v*7)*sm(.62,1,v)+.05*S(th*2.3+v*5)*sm(.4,1,v); Y=y0-I(v,[0,.10,.30,1],[-.035,.05,.30,y0-.03]); X=np.stack([S(th)*(R+fo),np.maximum(Y+(.075*np.abs(S(th*3.7+.5))+.045*S(th*9))*sm(.72,1,v)+.02*S(th*5+v*16)*sm(.6,1,v),.02)+0*u,C(th)*(R*.86+fo)+b.cx[2]-.02-.10*v**1.5],-1); X=b.fora(X,(0,1,0)); W=lambda V:(lambda a_,b_:a_*(1-(m:=sm(b.cx[1]-.02,b.cx[1]-.22,V[:,1]))[:,None])+b_*m[:,None])(b.peso('head',V),b.peso('capa',V)); b.folha(('bdb6a6',GAZ),W,X,.008)
@braco('noiva')
def _(b,l,pega):
    RE=('b9b4a8',LIS); PE=('c3bcc6',ARG); b.manga(PE,l,[.022,.029,.025,.026,.021],des=0); f,h=b.J['fa'+l],b.J['ha'+l]; d=n1(h-f); b.tubo(RE,'fa'+l,[f+d*.05,f+(h-f)*.6,h-d*.004,h+d*.012],[.031,.030,.027,.036],n=20,des=None if 0 else None) if 0 else b.tubo(RE,'fa'+l,[f+d*.05,f+(h-f)*.6,h-d*.030,h-d*.012,h-d*.002],[.031,.031,.027,.030,.040],n=24,desl=lambda t,th:.05*S(th*7+t*20)); p,_=b.no_braco(l,.28); b.tubo(RE,'fa'+l,[p-d*.012,p,p+d*.012],[.030,.042,.030],n=8,nu=24,desl=lambda t,th:.12*S(th*9))
    [b.bola(('6a5a48',CON),'fa'+l,b.no_braco(l,.45+.12*i)[0]+A([0,0,.030]) if not b.fp else b.no_braco(l,.45+.12*i)[0]+A([(1 if l=='L' else -1)*.030,0,0]),.0105,5) for i in range(5)]
    b.mao(PE,l,'pega' if pega else 'solta',1.20,1.30,gr=.70,osso=.30,garra=('5a4a5c',MAD) if not pega else None,eix=ex(b),curva=(.14,.26,.38,.50))
    if l=='L': D,P,T=ex(b) or b.eixos(l,h-f,(-1,0,0)); q=h+(D*.110-T*.0090)*1.20; b.anel(OURO,'ha'+l,q,D,.0165,.0036,14,6) if not pega else None


if __name__=='__main__':
    import time
    for k in sys.argv[1:] or QUEM: t=time.time(); grava(k,QUEM[k],QUEM[k].esc); print(k,round(time.time()-t),'s')

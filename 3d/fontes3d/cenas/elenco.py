"""Leva os bonecos para o Blender na resolucao inteira, com rosto, palpebra e mao trocaveis (como as pecas de reposicao do stop-motion),
e cria quem so existe nas cenas finais. python3 elenco.py <quem> -> <saida>/<quem>.npz
Partes: corpo · rosto:<expressao> · palp:<aberta|meia|fechada> · mao:<R|L>:<solta|aberta|pega|concha>. Ossos extras: oj0 oj1 (olhos), cl0 cl1 (cilios)."""
import sys,os,copy; AQUI=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(AQUI,'..','bonecos'))
import oficina as O; from oficina import *; import quem as Q; from quem import *
SAIDA=os.environ.get('CENAS','/tmp/cenas')
PAIH=dict(hips='root',chest='hips',nk='chest',head='nk',uaR='chest',faR='uaR',haR='faR',uaL='chest',faL='uaL',haL='faL',ulR='hips',llR='ulR',ulL='hips',llL='ulL',cA='chest',cB='cA',cC='cB',xA='hips',xB='xA',xC='xB',oj0='head',oj1='head',cl0='head',cl1='head',sb0='head',sb1='head')
FINA=.55
class Ator(Boneco):
    """boneco que guarda cada pedido de rosto, palpebra e mao para refazer nas variantes"""
    def __init__(s,id,cab): super().__init__(id,cab); s.tag='corpo'; s.extraosso={}; s.expr=EXPR.get(id,{}); s.maos=MAOS.get(id,('solta','aberta','pega','concha')); s.pref=''; s.livre=False
    def add(s,*a,**q):
        p=super().add(*a,**q); p['tag']=s.tag
        if s.livre: p['tom']=1                                                       # cor ja certa: nao passa pela paleta do jogo
        return p
    def sdf(s,k,w,f,lo,hi,h,dec=None,cor=None,tri=None): return super().sdf(k,w,f,lo,hi,h*(FINA if w in('head',) else .75),dec,cor,tri)
    def rosto(s,f,eixo='y',c=None): return s.p[-1]                                    # sem textura: aqui a malha ja e fina
    def cabeca(s,k,**q):
        q['couro']=None
        t=s.tag; r=None
        for n,d in {'neutra':{},**s.expr}.items():
            if n=='neutra': continue
            s.tag='rosto:'+s.pref+n; z={**q,**{a:b for a,b in d.items() if a not in('abre','sorri')}}
            if 'abre' in d: z['extra']=boca(d['abre'],z.get('by',-.235),z.get('boca',1.)); z['pintas']=tuple(z.get('pintas',()))+(((0,z.get('by',-.235)-.02-.3*d['abre'],.30),(.075*z.get('boca',1.),.030+.5*d['abre'],.045),'12060a',1.),)
            Boneco.cabeca(s,k,**z); 'sorri' in d and sorriso(s,z.get('by',-.235),z.get('boca',1.),d['sorri'])
        s.tag='rosto:'+s.pref+'neutra'; r=Boneco.cabeca(s,k,**q); s.tag=t; return r
    def olhos(s,*a,**q):
        q={**q,**OLHO.get(s.id,{})}; a=list(a); a[2:]=[q.pop('pup',a[2])] if len(a)>2 else []; t=s.tag; ab=q.get('abre',.45); palp=q.get('palp')
        for n,v,b in (('aberta',ab,q.get('baixo',0)),('meia',ab+.24,max(.12,q.get('baixo',0))),('fechada',.90,.10)) if palp else ():
            i=len(s.p); s.tag='palp:'+n; Boneco.olhos(s,*a,**{**q,'abre':v,'baixo':b}); s.p[i:]=[p for p in s.p[i:] if p['m'] not in (CON,BRA)]; [p.update(K=p['K']*.70) for p in s.p[i:]]      # a quina clara de fecha() deixava a palpebra branca
        i=len(s.p); s.tag='olho'; Boneco.olhos(s,*a,**{**q,'palp':None}); s.tag=t; R=q.get('R',.058); z=q.get('z',.262)
        for p in s.p[i:]: e=0 if p['V'][:,0].mean()>s.cx[0] else 1; p['osso']='oj%d'%e; p['tag']='hum' if s.pref else 'corpo'
        for j,e in enumerate((1,-1)): s.extraosso['oj%d'%j]=s.c(e*s.ex,s.oy,z); s.extraosso['cl%d'%j]=s.c(e*s.ex,s.oy,z)
    def cilios(s,*a,**q):
        i=len(s.p); Boneco.cilios(s,*a,**q)
        for p in s.p[i:]: p['osso']='cl%d'%(0 if p['V'][:,0].mean()>s.cx[0] else 1)
    def mecha(s,k,w,P,larg,alt,*a,**q):
        r=Boneco.mecha(s,k,w,P,larg,alt,*a,**q); m=np.mean(np.asarray(P,float),0)
        if w=='head' and s.extraosso and len(P) in (3,4,5) and hasattr(s,'cx') and larg<.03*s.U and alt<.02*s.U and (m-s.cx)[2]>.12*s.U and abs((m-s.cx)[1])<.24*s.U: j='sb%d'%(0 if m[0]>s.cx[0] else 1); s.p[-1]['osso']=j; s.p[-1]['tag']='hum' if s.pref else s.tag; s.extraosso.setdefault(j,m)      # sobrancelha com junta propria
        return r
    def mao(s,k,l,tipo='solta',*a,**q):
        t=s.tag; r=None; g=q.pop('garra',None) or (('8a7a72',MAD) if s.id in('dracula',) and l=='R' else None)
        for n in s.maos:
            s.tag='mao:%s:%s'%(l,n); cv={'solta':q.get('curva'),'aberta':(.02,.03,.05,.07),'concha':(.34,.36,.40,.46),'pega':None}[n]; r=Boneco.mao(s,k,l,'pega' if n=='pega' else 'solta',*a,**{**q,'curva':cv,'garra':g})
        s.tag=t; return r
def sorriso(s,by,bo,f):
    """puxa os cantos da boca para cima e para fora e enche a maca do rosto: a pintura vai junto"""
    p=s.p[-1]; P=s.loc(p['V']); x,y,z=P.T; fr=sm(.02,.14,z); a=np.abs(x)/(.088*bo); w=np.exp(-((y-by)/.062)**2)*np.exp(-((a-1.05)/.50)**2)*fr; m=np.exp(-((np.abs(x)-.15*bo**.5)/.055)**2-((y-by-.115)/.050)**2)*fr; p['V']=p['V']+np.stack([np.sign(x)*(.030*w+.006*m),.062*w+.010*m,-.014*w+.020*m],-1)*f*s.U
def boca(ab,by,bo):
    """abre a boca: cava o labio e puxa o queixo junto"""
    return lambda P,Q,d: sx(d,-eli(Q,[0,by-.012-.35*ab,.36],[.060*bo,.016+.42*ab,.13]),.02)
OLHO={'dracula':dict(z=.246,pup='160406',ri=.70,rp=.34,R=.058,abre=.20,baixo=.04,palp=('9c8c98',ARG))}
EXPR={'dracula':{'terno':dict(sorri=.75),'fala':dict(canto=-.005,abre=.060)}}; MAOS={}
# ---------------------------------------------------------------- secundarios
def nova(id,de,cab,K,esc,enc=1.,foco=(),tinta=(1.,.98,.96)):
    j=copy.deepcopy(BASE[de]); j['ossos']=[[o[0],*(float(v)*enc for v in o[1:])] for o in j['ossos']]; j['alt']*=enc; BASE[id]=j; FINO[id]=FINO.get(de,.84); O.FOCO[id]=foco; O.TINTA[id]=tinta
    def d(f): f.cab,f.K,f.esc=cab,K,esc; QUEM[id]=f; return f
    return d
from oficina import FINO
VINHO=('8a2436',FEL); MARFIM=('dccdb2',GAZ); DOURO=('caa04e',MET)
EXPR['esposa']={'terno':dict(sorri=.85),'fala':dict(canto=.020,abre=.045)}
@nova('esposa','noiva',.43,1.20,.86,foco=('caa04e','a8642a','8a2436'),tinta=(1.10,.98,.90))
def esposa(b):
    """condessa: trancas em coroa, rosto em coracao, vestido marfim sob sobretudo vinho"""
    PE=('e0b79c',ARG); CB=('3a2018',CAB); U=b.U; rg=np.random.default_rng(5)
    b.tronco(.130,.074,.100,peito=.118,prof=.62,pesc=.033); b.casca(PE,b.yp-.02,b.yn+.02,0,.0); b.casca(MARFIM,b.yq-.02,b.yp+.040,0,.010,nu=80,esp=.007)
    V=lambda y:.16+.55*sm(b.yc,b.ys,y); b.casca(VINHO,b.yq-.02,b.ys-.004,V,.019,nu=70)
    b.saia(MARFIM,b.yq+.01,.014,.315,of=.016,preg=11,fundo=.026,nv=40,nu=150,cau=.05,forma=.78); b.saia(VINHO,b.yq+.02,.02,.365,th0=lambda v:.20+.34*v**.8,of=.028,preg=10,fundo=.034,nv=40,nu=150,cau=.16,forma=.80)
    for s in (1,-1): t=np.linspace(0,1,22); b.tubo(DOURO,'tronco',[b.corpo(y,s*V(y),.026) for y in np.linspace(b.yq,b.ys-.01,18)],.0050,n=30,nu=7)
    for i in range(5): y=b.yc-.045+i*.030; p,q=b.corpo(y,.15,.022),b.corpo(y+.022,-.15,.022); b.tubo(DOURO,'tronco',[p,q],.0026,n=6,nu=5); b.tubo(DOURO,'tronco',[p*[-1,1,1],q*[-1,1,1]],.0026,n=6,nu=5)
    t=np.linspace(0,2*pi,44); b.tubo(DOURO,'hips',b.corpo(b.yq+.045-.022*C(t),t,.034),.0085,.006,n=44,nu=8,ref=(0,1,0)); p=b.corpo(b.yq+.024,0.,.046); b.bola(('a8642a',GEM),'hips',p,(.014,.017,.010),7); b.anel(DOURO,'hips',p,(0,0,1),.019,.005)
    for l in 'RL': b.pe(('6a3a2a',COU),l,.92,bico=.3)
    b.cabeca(PE,larg=1.0,testa=1.02,quei=.92,gume=.12,comp=-.040,olho=(.152,-.010),inc=-.10,nariz=.56,nl=.42,boca=.98,labio=1.10,by=-.250,lab='9a3038',cova=.55,maca=.95,arcada=.35,orb=1.15,orelha=.55,cor='5a2c2a',canto=.006,couro='3a2018',pintas=(((.20,-.10,.25),(.075,.060,.09),'c8604c',.50),((.105,-.215,.33),(.010,.010,.03),'2a1410',.9)))
    b.olhos('7a4a1e','efe6d8','140a08',R=.088,z=.232,palp=('b98a78',ARG),abre=.24,baixo=.07,ri=.56,rp=.26); b.cilios(('1c100c',COU),6,L=.070,R=.092,z=.232,abre=(.1,1.2))
    for s in (1,-1): b.mecha(CB,'head',[b.c(s*x,y,b.supf(s*x,y)+.008) for x,y in ((.065,.120),(.12,.155),(.19,.150),(.24,.105))],.015*U,.011*U,n=9,m=7)
    b.penteado(CB,((-.06,9,.85),(.45,9,.95),(.95,8,.8)),larg=.084,alt=.050,vol=.03,abre=1.75,lat0=.88,var=.08); b.nuca(CB,13,-.55,larg=.085,alt=.055,fim=.02)
    b.longo(lambda i,u:CB,15,b.yc+.02,larg=.082,alt=.050,abre=1.75,flare=.20,onda=.05,topo=1.25,frente=.05,pts=30,fino=([0,.15,.6,.9,1],[.5,1,.9,.6,.08]))
    for f in range(3):                                                                  # tranca em coroa
        a=np.linspace(0,2*pi,70); b.tubo(CB,'head',[b.raio((S(t),.92+.10*S(t*11+f*2.09),C(t)))*(1.09+.035*C(t*11+f*2.09))*U+b.cx for t in a],.030*U,.026*U,n=150,nu=9)
    for a in np.linspace(.3,2*pi-.3,9): p=b.raio((S(a),.92,C(a)))*1.17*U+b.cx; b.bola(('e8dcc4',CON),'head',p,.014*U,6)
def _(b,l,pega):
    b.manga(VINHO,l,[.026,.040,.032,.030,.030,.046],des=.05); b.aro(DOURO,l,.975,.050,.0050); p,d=b.no_braco(l,1.); b.tubo(MARFIM,'fa'+l,[p-d*.05,p-d*.01,p+d*.020],[.022,.028,.036],n=9,desl=lambda t,th:.12*S(th*8)*t); b.mao(('e0b79c',ARG),l,'solta',1.15,1.18,gr=.72,osso=.14); D,P,T=b.eixos(l,b.J['ha'+l]-b.J['fa'+l],(1 if l=='R' else -1,0,0))
    if l=='L': b.anel(DOURO,'haL',b.J['haL']+(D*.108-T*.0090)*1.15,D,.0160,.0034,14,6)
esposa.braco=_
EXPR['menina']={'riso':dict(abre=.070,boca=1.30,sorri=1.0),'terno':dict(boca=1.15,sorri=1.1)}
@nova('menina','noiva',.330,.80,.86,enc=.47,foco=('ff2a1c','caa04e','a01d30'),tinta=(1.02,.97,1.0))
def menina(b):
    """a filha: o bico de viuva do pai, os olhos da mae, a capa dele arrastando"""
    PE=('dcbcb0',ARG); CB=('1d1518',CAB); U=b.U
    b.tronco(.078,.056,.066,peito=.074,prof=.72,pesc=.024,ys=b.J['uaR'][1]+.026); b.casca(PE,b.yp,b.yn+.01,0,.0); b.casca(('e2d6c0',GAZ),b.yq-.02,b.ys-.002,0,.008,nu=60,esp=.005)
    b.saia(('e2d6c0',GAZ),b.yq+.02,.060,.165,of=.012,preg=8,fundo=.016,nv=28,nu=110,forma=.85); X=np.linspace(0,2*pi,40); b.tubo(('a01d30',SED),'hips',b.corpo(b.yq+.030+0*X,X,.018),.0085,.005,n=40,nu=7,ref=(0,1,0))
    for l in 'RL': b.perna(PE,l,[.030,.028,.022,.020],des=0); b.pe(('2a1a1c',COU),l,.66,bico=.7)
    b.capa(('1c1a22',SED),('a01d30',SED),.012,.120,preg=6.,x=(.05,.95,1.15,1.35,1.75),z=(.045,.07,.10,.15,.24),fundo=.024,rasgo=.0,esp=.007); b.gola(('1c1a22',SED),('a01d30',SED),.085,.045,r=.046,pico=.6,tm=2.2,ass=.2,esp=.006); b.bola(DOURO,'chest',[0,b.ys+.004,b.corpo(b.ys-.01,0.,.02)[2]+.010],(.013,.013,.007),6)
    b.cabeca(PE,larg=1.08,testa=1.05,quei=1.02,gume=.0,comp=-.105,olho=(.158,-.045),inc=.10,nariz=.40,nl=.16,boca=.95,labio=.80,by=-.240,lab='a04048',cova=.25,maca=1.1,arcada=.25,orb=1.25,orelha=.8,ponta=.65,cor='6a3a40',canto=.018,couro='1d1518',pintas=(((.20,-.14,.25),(.07,.055,.09),'d0705c',.55),))
    b.olhos('a8642a','f2eadc','140a08',R=.100,z=.222,palp=('c49c92',ARG),abre=.16,baixo=.05,ri=.58,rp=.30); b.cilios(('1c100c',COU),4,L=.050,R=.104,z=.222,abre=(.2,1.2))
    for s in (1,-1): b.mecha(CB,'head',[b.c(s*x,y,b.supf(s*x,y)+.008) for x,y in ((.070,.095),(.125,.130),(.20,.115))],.016*U,.012*U,n=8,m=7); b.tubo(('f4ecdc',MAD),'head',[b.c(s*.034,-.238,b.zb+.002),b.c(s*.035,-.260,b.zb+.014),b.c(s*.034,-.280,b.zb+.010)],[.010*U,.008*U,.001],n=6,nu=6)
    b.penteado(CB,((-.10,8,.9),(.35,9,1.),(.85,8,.9)),larg=.085,alt=.060,vol=.03,abre=1.8,lat0=.86,var=.1,fim=.03); b.nuca(CB,11,-.50,larg=.09,alt=.06,fim=.05)
    b.mecha(CB,'head',[b.c(0,.215,b.supf(0,.215)+.006),b.c(.004,.29,b.supf(0,.29)+.028),b.c(0,.39,.19),b.c(-.01,.45,.02)],.075*U,.050*U,sul=2,n=14,m=9,perfil=([0,.25,.6,1],[.04,.8,1,.5]))
    for s in (1,-1):                                                                     # duas maria-chiquinhas
        o=A([s*.36,.20,-.10]); b.bola(('a01d30',SED),'head',b.c(*o),.050*U,6)
        for i in range(5): a=i/5*2*pi; d=A([s*.16+.05*C(a),-.10,.05*S(a)]); b.mecha(CB,'head',[b.c(*o),b.c(*(o+d*.9+[s*.03,.05,0])),b.c(*(o+d*1.5+[0,-.14,0])),b.c(*(o+d*1.4+[-s*.03,-.30,0]))],.050*U,.042*U,n=12,m=8,cen=b.c(*o))
def _(b,l,pega): b.manga(('e2d6c0',GAZ),l,[.018,.030,.026,.024,.024,.034],des=.05); b.mao(('dcbcb0',ARG),l,'solta',.74,.92,gr=1.05,osso=.10)
menina.braco=_
# ---- o Fantasma com os dois rostos: o do jogo, de mascara, e o que a Chama devolve
MAOS['erik']=('solta','aberta','concha','pega'); EXPR['erik']={'terno':dict(sorri=.70),'fala':dict(abre=.055)}
BASE['erik']=BASE['fantasma']; FINO['erik']=FINO.get('fantasma',.84); O.FOCO['erik']=O.FOCO['fantasma']; O.TINTA['erik']=O.TINTA['fantasma']
def erik(b):
    cab,pen=b.cabeca,b.penteado; n0=[0]
    def so_mascara(k,**q): n0[0]=len(b.p); b.tag='rosto:mascara'; r=Boneco.cabeca(b,k,**q); b.p[-1]['rosto']=1; return r
    def cabelo(*a,**q): b.tag='corpo'; b.cabeca=cab; return pen(*a,**q)
    b.cabeca,b.penteado=so_mascara,cabelo; Q.QUEM['fantasma'](b); b.penteado=pen; U=b.U; b.solta=[p for p in b.p[n0[0]:] if p['tag']=='rosto:mascara' and (p['m'] in (POR,GEM) or p['m']==MET)]; cx0=b.cx.copy(); b.cx0=cx0
    b.livre=True; b.pref='h_'; t_=O.tom; O.tom=lambda K,f,t=None:np.clip(K,0,1); PE=('d9a88a',ARG); b.cabeca(PE,larg=.93,testa=1.0,quei=1.12,gume=.06,comp=.0,olho=(.140,.022),inc=.10,nariz=.72,nl=.62,boca=1.02,labio=1.0,by=-.245,lab='a8584c',cova=.55,maca=1.0,arcada=.8,orelha=.95,cor='8a5a4c',pintas=(((.19,-.10,.25),(.07,.06,.09),'c87a60',.45),((.0,-.37,.30),(.15,.07,.12),'b08a76',.35)))
    b.olhos('b87818','f0e8da','140a06',R=.063,z=.242,palp=('d09c7e',ARG),abre=.24,baixo=.07,ri=.64,rp=.30)
    for s in (1,-1): b.mecha(('3a2418',CAB),'head',[b.c(s*x,y,b.supf(s*x,y)+.010) for x,y in ((.052,.122),(.115,.150),(.180,.142),(.232,.105))],.021*U,.014*U,n=9,m=7)
    for s in (1,-1): b.mecha(('3a2723',CAB),'head',[b.c(s*.322,.16,.02),b.c(s*.330,.03,.03),b.c(s*.305,-.10,.07)],.045*U,.020*U,n=8,m=8)
    b.livre=False; O.tom=t_
erik.cab,erik.K,erik.esc=Q.QUEM['fantasma'].cab,Q.QUEM['fantasma'].K,Q.QUEM['fantasma'].esc; erik.braco=Q.QUEM['fantasma'].braco; QUEM['erik']=erik
# ---- plateia
@nova('senhor','helsing',.45,1.28,.86,tinta=(1,1,1))
def senhor(b):
    CA=('23242c',FEL); b.tronco(.168,.120,.125,prof=.66); b.casca(('e6e0d4',SED),b.yc,b.ys+.02,0,.003); b.casca(('7a2230',SED),b.yq-.02,b.ys-.03,lambda y:.02+.55*sm(b.yp-.1,b.ys,y),.010); b.casca(CA,b.yq-.02,b.ys+.010,lambda y:.26+.55*sm(b.yc,b.ys,y),.022,nu=60); b.saia(CA,b.yq+.005,b.yq-.52,.20,th0=lambda v:.5+.9*v**.6,of=.022,preg=6,fundo=.012)
    b.quadril(CA,.066)
    for l in 'RL': b.perna(('2b2c34',FEL),l,[.066,.060,.046,.044]); b.pe(('1a1412',COU),l,1.2)
    b.tubo(('e6e0d4',SED),'chest',[(-.055,b.ys-.004,.088),(0,b.ys-.012,.100),(.055,b.ys-.004,.088)],[.022,.010,.022],n=12)
    b.cabeca(('cf9f86',ARG),larg=1.02,quei=1.05,comp=-.02,nariz=1.0,nl=.7,boca=1.0,by=-.25,lab='9a5a50',cova=.5,orelha=1.1,pintas=(((.19,-.10,.25),(.08,.07,.09),'c8705c',.5),)); b.olhos('4a5a6a','ece4d8','120c0a',R=.056,z=.255,palp=('bb8b76',ARG),abre=.26,baixo=.08)
    K=('8a8580',CAB); b.penteado(K,((-.02,9,1.0),(.45,9,1.),(1.0,8,.8)),larg=.074,alt=.050,vol=.02,abre=1.9,lat0=.86); b.nuca(K,13,-.55,larg=.08,alt=.05)
    for s in (1,-1): b.mecha(K,'head',[b.c(s*x,y,b.supf(s*x,y)+.010) for x,y in ((.045,.105),(.11,.135),(.19,.115),(.24,.075))],.026*b.U,.018*b.U,n=9,m=7); b.mecha(K,'head',[b.c(0,-.175,b.supf(0,-.175)+.012),b.c(s*.07,-.185,b.supf(s*.07,-.185)+.016),b.c(s*.15,-.20,b.supf(s*.15,-.20)+.012),b.c(s*.19,-.16,b.supf(s*.19,-.16)+.03)],.034*b.U,.030*b.U,n=10,m=8)
def _(b,l,pega): b.manga(('23242c',FEL),l,[.030,.054,.042,.038,.036,.040]); b.mao(('e8e2d6',SED),l,'solta',1.30,1.0)
senhor.braco=_; MAOS['senhor']=('aberta',)
# ---------------------------------------------------------------- grava
TOM=O.tom; LIVRE={'esposa','menina','senhor'}                                                    # os de fora do jogo ja vem com a cor certa
def leva(id,faz=None):
    faz=faz or QUEM[id]; O.tom=(lambda K,f,t=None:np.clip(K,0,1)) if id in LIVRE else TOM; b=Ator(id,faz.cab); faz(b); [faz.braco(b,l,False) for l in 'RL']; esc=faz.esc*b.reduz; P=b.p
    if id=='dracula': [p.update(K=np.tile([.36,.35,.37],(len(p['K']),1))*(p['K'][:,:1]/max(.05,p['K'][:,:1].mean())),tom=1) for p in P if p['m']==CAB and p['K'].mean()>.4]
    tags=list(dict.fromkeys(p['tag'] for p in P)); nomes=b.nomes+list(b.extraosso); J={**{k:v for k,v in b.J.items()},**b.extraosso}; sai={}
    for i,t in enumerate(tags):
        b.p=[p for p in P if p['tag']==t]; m=b.fecha(10**9); W=np.zeros((len(m['V']),len(nomes)),np.float32); W[:,:m['W'].shape[1]]=m['W']
        if t in('corpo','hum'):
            k=0
            for p in b.p:
                n=len(p['V'])
                if 'osso' in p:
                    if p['osso'][:2]=='oj' and len(p['V'])>100: v_=m['V'][k:k+n]; J[p['osso']]=J['cl'+p['osso'][2]]=(v_.min(0)+v_.max(0))/2          # o entortado moveu o globo: a junta vai junto
                    W[k:k+n]=0; W[k:k+n,nomes.index(p['osso'])]=1
                k+=n
        if t.startswith(('rosto','palp')): W[:]=0; W[:,nomes.index('head')]=1
        W/=W.sum(1)[:,None]+1e-9; ix=np.argsort(-W,1)[:,:4]
        for k,v in dict(V=(m['V']*esc).astype(np.float32),F=m['F'].astype(np.int32),K=m['K'].astype(np.float32),M=m['M'].astype(np.uint8),I=ix.astype(np.uint8),W=np.take_along_axis(W,ix,1)).items(): sai[t+'|'+k]=v
        print(id,t,len(m['V']),len(m['F']))
    sai['nomes']=A(nomes); sai['juntas']=A([J[n] for n in nomes])*esc; sai['pais']=A([PAIH.get(n,'') if n!='root' else '' for n in nomes]); sai['cabeca']=np.r_[b.cx,b.U]*esc; sai['tags']=A(tags); os.makedirs(SAIDA,exist_ok=True)
    if hasattr(b,'solta'):
        b.p=b.solta; m=b.fecha(10**9); np.savez_compressed(os.path.join(SAIDA,id+'_solta.npz'),V=((m['V']-b.cx0)*esc).astype(np.float32),F=m['F'].astype(np.int32),K=m['K'].astype(np.float32),M=m['M'].astype(np.uint8),C=b.cx0*esc)
    np.savez_compressed(os.path.join(SAIDA,id+'.npz'),**sai); print(id,'altura',round(float(sai['corpo|V'][:,1].max()),2),os.path.getsize(os.path.join(SAIDA,id+'.npz'))//1024,'kB')
if __name__=='__main__':
    for q in sys.argv[1:]: leva(q)

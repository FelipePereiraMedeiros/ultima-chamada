"""Oficina dos bonecos de stop-motion. Tudo em metros, no repouso do jogo: bracos ao lado do corpo, frente em +z,
a direita do personagem em -x. As juntas sao as mesmas do jogo; so a forma por cima muda.

MAO: tres eixos. D para onde vao os dedos, P para onde olha a palma, T o lado do polegar.
Na mao direita T = D x P; na esquerda T = P x D. Nao existe outro jeito de montar, entao mao trocada nao passa."""
import numpy as np, json, struct, sys, os, trimesh
from skimage.measure import marching_cubes
from scipy.spatial import cKDTree
import fast_simplification as fs
S,C,pi=np.sin,np.cos,np.pi; A=np.array; I=np.interp
AQUI=os.path.dirname(os.path.abspath(__file__)); R3=os.path.join(AQUI,'..','..','real3d')
ARG,FEL,GAZ,COU,MAD,MET,CAB,GEM,CON,PEL,POR,ESC,SED,BRA,PEN,LIS=range(16)
def sm(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
def n1(v): v=np.asarray(v,float); return v/(np.linalg.norm(v)+1e-12)
hexa=lambda h:A([int(h[i:i+2],16) for i in (0,2,4)])/255. if isinstance(h,str) else np.asarray(h,float)
def cat(P,n):
    P=np.asarray(P,float); P=P[:,None] if P.ndim==1 else P; Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); t=np.linspace(0,len(P)-1-1e-6,n); i=t.astype(int); f=(t-i)[:,None]; a,b,c,d=Q[i],Q[i+1],Q[i+2],Q[i+3]
    return .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f**2+(3*b-a-3*c+d)*f**3)
def quadro(P,ref):
    T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; r=np.asarray(ref,float); X=[];Z=[]
    for t in T: r=r-t*(r@t); r=n1(r); Z.append(r); X.append(np.cross(t,r))
    return T,A(X),A(Z)
su=lambda a,b,k:(lambda h:np.minimum(a,b)-h*h*k*.25)(np.maximum(k-np.abs(a-b),0)/k)
sx=lambda a,b,k:-su(-a,-b,k)
def cap(P,a,b,r0,r1=None):
    a,b=np.asarray(a,float),np.asarray(b,float); r1=r0 if r1 is None else r1; d=b-a; t=np.clip(((P-a)@d)/(d@d+1e-12),0,1); return np.linalg.norm(P-a-t[...,None]*d,axis=-1)-(r0+(r1-r0)*t)
def eli(P,c,r): r=np.asarray(r,float); q=(P-np.asarray(c))/r; k=np.linalg.norm(q,axis=-1); return (k-1)*k/(np.linalg.norm(q/r,axis=-1)+1e-6)
BASE=json.load(open(os.path.join(AQUI,'juntas.json')))

# ---- guia de estilo: o que vale para todos ----
LARGO={'lobisomem':1.10,'criatura':.97}; TORTO={'ogro':{'head':(.01,-.105,.115),'uaL':(.055,-.01,.02),'uaR':(-.055,-.035,.03),'faL':(.075,-.02,.02),'faR':(-.075,-.045,.03),'haL':(.06,-.03,.04),'haR':(-.06,-.05,.05)},'criatura':{'uaL':(.012,.026,0),'faL':(.014,.016,0),'haL':(.014,.010,0),'uaR':(-.004,-.022,.010),'faR':(-.004,-.020,.010),'haR':(-.004,-.018,.010)}}
CABECA={'golem':1.30,'troll':1.25,'ogro':1.50,'lobisomem':1.42,'criatura':1.50}; FINO={'lobisomem':.95,'criatura':.93,'helsing':.90}
FOCO={'troll':('e09a34',),'fantasma':('c49647','ffd27a'),'dracula':('ff2a1c','c49647'),'lobisomem':('e8b020','ffb020','f0b428','d89a1a','e2b13c'),'mumia':('c49647',),'criatura':('b8841e',),'sereia':('d0604e',),'helsing':('9c2a22',),'medusa':('d8d03a',),'morgana':('c49647',),'noiva':('7c2c1a','8e3820','64241a')}
# para onde a cor de cada um escorre: ardosia, vinho-roxo, musgo, petroleo, bege velho
TINTA={'esqueleto':(1.06,1.0,.92),'goblin':(.92,1.02,.92),'lobo':(1.02,.96,1.10),'aranha':(1.10,.88,1.24),'ogro':(.95,.99,1.06),'golem':(.98,1.0,.98),'wyrm':(.88,1.02,1.06),'espectro':(.76,1.0,1.26),'troll':(.98,1.05,.78),'fantasma':(.80,.94,1.38),'dracula':(1.36,.80,1.22),'lobisomem':(1.12,.99,.84),'mumia':(1.10,1.0,.86),'criatura':(.98,1.04,.86),'sereia':(.74,1.06,1.10),'helsing':(1.22,.99,.70),'medusa':(.98,1.05,.80),'morgana':(1.05,.88,1.28),'noiva':(.98,.96,1.14)}
def tom(K,foco,tinta=(.86,.97,1.22)):
    """paleta fria e apagada; so a cor de foco de cada um fica quente, puxada para ambar e laranja queimado"""
    K=np.clip(K,0,1); l=(K@A([.30,.55,.15]))[:,None]; mx=K.max(1); mn=K.min(1); sat=((mx-mn)/(mx+1e-6))[:,None]; q=(K[:,:1]-np.maximum(K[:,1:2]*.55+K[:,2:3]*.45,0))/(mx[:,None]+1e-6); quente=sm(.12,.45,q)
    if foco: alvo=l*A([1.66,.95,.44]); return np.clip(K*.45+alvo*.55,0,1)*.96
    f=.74-.50*quente-.10*sm(.5,.9,sat); fria=l*A(tinta); m=.26+.30*quente*sm(.75,.35,l); return np.clip((l+(K-l)*f)*(1-m)+fria*m,0,1)
def torto(V,sem,amp):
    """assimetria: um campo suave empurra a peca inteira, entao nada fica espelhado e nada se solta"""
    f=np.random.default_rng(sem).uniform(0,6.28,(3,3)); return V+amp*np.stack([S(V[:,1]*5.1+f[i,0])*.6+S(V[:,0]*7.3+V[:,2]*4+f[i,1])*.5+S(V[:,1]*11.+V[:,0]*6+f[i,2])*.35 for i in range(3)],-1)*A([1,.7,.7])

class Boneco:
    def __init__(s,id,cab=.46):
        s.id=id; s.J={o[0]:A(o[1:],float) for o in BASE[id]['ossos']}; s.gui=BASE[id].get('tipo','human')=='human'; s.fin=FINO.get(id,.84) if s.gui else 1.
        if s.gui:                                                                # ombro caido e para a frente, braco comprido, pescoco esticado, cabeca de boneco
            y0=s.J['head'][1]-.015+cab; cab*=CABECA.get(id,1.60); s.J['head'][1]+=.045
            for l in 'RL':
                for k,m,y,z in (('ua',LARGO.get(id,.92),-.032,.020),('fa',LARGO.get(id,.92),-.050,.022),('ha',LARGO.get(id,.93),-.085,.022)): s.J[k+l]=s.J[k+l]*[m,1,1]+[0,y,z]
            for k,(x,y,z) in TORTO.get(id,{}).items(): s.J[k]=s.J[k]+[x,y,z]
            s.reduz=y0/(s.J['head'][1]-.015+cab)*1.03
        else: s.reduz=1.
        if 'chest' in s.J and 'uaR' in s.J: h,u=s.J['head'],s.J['uaR'][1]; s.J['nk']=A([h[0]*.4,u+.045+.22*(h[1]-u-.045),h[2]*.4-.012])     # pescoco: metade do giro da cabeca sai daqui
        s.ossos=[[k,*np.round(v,4).tolist()] for k,v in s.J.items()]; s.nomes=[o[0] for o in s.ossos]; s.alt=BASE[id]['alt']; s.U=cab; s.p=[]; s.meta={}; s.fp=None
        s.yn=s.J['head'][1]-.015; s.zc=s.J['head'][2]
    # ---- pesos ----
    def peso(s,q,V):
        n=len(V); W=np.zeros((n,len(s.nomes))); K=lambda b:s.nomes.index(b); y=V[:,1]; J=s.J
        if callable(q): return q(V)
        if q in s.nomes: W[:,K(q)]=1; return W
        q,l=(q.split(':')+[''])[:2]
        if q=='tronco': t=sm(J['chest'][1]-.11,J['chest'][1]+.15,y); W=s.pescoco(V)*t[:,None]; W[:,K('hips')]+=1-t
        elif q=='braco':
            a,b,c=J['ua'+l],J['fa'+l],J['ha'+l]; u,v=n1(b-a),n1(c-b); L1=np.linalg.norm(b-a); L2=np.linalg.norm(c-b); s1=(V-a)@u; s2=(V-b)@v; m=n1(u+v); la=(V-b)@m; f=sm(-.05,.05,la); h=sm(L2-.075,L2-.003,s2); ch=1-sm(-.050,.012,s1)     # ombro de bola: gira inteiro no lugar, sem murchar de braco erguido
           
            W[:,K('ha'+l)]=f*h; W[:,K('fa'+l)]=f*(1-h); W[:,K('ua'+l)]=(1-f)*(1-ch); W[:,K('chest')]=(1-f)*ch
        elif q=='perna':
            k=J['ll'+l][1]; f=sm(k+.06,k-.06,y); h=sm(J['ul'+l][1]-.10,J['ul'+l][1]+.03,y); W[:,K('ll'+l)]=f; W[:,K('hips')]=(1-f)*h; W[:,K('ul'+l)]=(1-f)*(1-h)
        elif q=='quadril':
            e=sm(-.03,.03,V[:,0])[:,None]; return s.peso('perna:L',V)*e+s.peso('perna:R',V)*(1-e)
        elif q=='saia':
            yq=J['ulR'][1]; t=sm(yq+.03,yq-.36,y)*.80*(.6+.4*sm(-.08,.10,V[:,2])); e=sm(-.13,.13,V[:,0]); W[:,K('ulL')]=t*e; W[:,K('ulR')]=t*(1-e); W[:,K('hips')]=1-t
        elif q=='capa':
            a,b,c=(J[k][1] for k in ('cA','cB','cC')); w1=sm(a+.02,a-.16,y); w2=sm(b+.17,b-.17,y); w3=sm(c+.17,c-.17,y); W[:,K('chest')]=1-w1; W[:,K('cA')]=w1*(1-w2); W[:,K('cB')]=w1*w2*(1-w3); W[:,K('cC')]=w1*w2*w3
        elif q=='cabelo': t=sm(s.yn+.02,s.yn-.32,y); W[:,K('head')]=(1-t)**2; W[:,K('nk')]=2*t*(1-t); W[:,K('chest')]=t*t
        elif q=='cauda':
            a=J['ulR'][1]; b=J['llR'][1]; t=sm(a+.10,a-.16,y); f=sm(b+.14,b-.14,y)
            for l_ in 'RL': W[:,K('ul'+l_)]=t*(1-f)/2; W[:,K('ll'+l_)]=t*f/2
            W[:,K('hips')]=1-t
        else: raise KeyError(q)
        return W
    def pescoco(s,V):
        """peito -> pescoco -> cabeca. Longe do eixo (trapezio, gola larga) quem manda e o peito: girar a cabeca nao arrasta o ombro"""
        K=s.nomes.index; W=np.zeros((len(V),len(s.nomes))); y=V[:,1]; a,b=getattr(s,'ys',s.J['uaR'][1]+.045),s.yn; R=getattr(s,'pescr',.06); h=s.J['head']; k=np.clip((y-a)/max(b-a,.02),0,1)
        fora=1-sm(1.35*R,2.4*R,np.hypot(V[:,0]-h[0]*k,V[:,2]-h[2]*k)); m=max(b-a,.05); c=sm(a-.15*m-.01,a+.45*m,y)*fora; d=sm(a+.45*m,b+.012,y)*fora
        W[:,K('chest')]=1-c; W[:,K('nk')]=c*(1-d); W[:,K('head')]=c*d; return W
    def une(s,V,W,pid,quem):
        """peca rigida encostada em pele ou pano que dobra anda com o que esta debaixo dela: miuda, inteira; grande, vertice a vertice"""
        if 'uaR' not in s.J: return W
        def pele(q): L=q[-1]; return dict(fa=('braco:'+L,),ua=('braco:'+L,),ul=('perna:'+L,'quadril'),ll=('perna:'+L,),ch=('tronco',),hi=('tronco','quadril'))[q[:2]]     # so a do proprio membro
        W=W.copy()
        for i,q in enumerate(quem):
            if callable(q): continue
            m=np.where(pid==i)[0]; P=V[m]
            if q=='head' and P[:,1].min()<s.yn-.035 and np.hypot(P[:,0]-s.J['head'][0],P[:,2]-s.J['head'][2]).max()<.16: W[m]=s.pescoco(P); continue
            if q[:2] not in ('fa','ua','ul','ll','ch','hi'): continue
            mole=np.isin(pid,[k for k,o in enumerate(quem) if not callable(o) and o in pele(q)])
            if mole.sum()<8: continue
            d,j=cKDTree(V[mole]).query(P,k=4); w=1/(d+.002); G=(W[mole][j]*w[...,None]).sum(1)/w.sum(1)[:,None]; d=d[:,0]
            if d.min()>.02: continue
            if np.linalg.norm(np.ptp(P,axis=0))<.075: W[m]=(G*(1/(d+.003))[:,None]).sum(0)/(1/(d+.003)).sum()
            else: a=(1-sm(.018,.050,d))[:,None]; W[m]=G*a+W[m]*(1-a)
        return W
    # ---- malhas ----
    def add(s,k,w,V,F,uv=None,dec=1.,N=None,cor=None,fixo=False):
        V=np.asarray(V,float); F=np.asarray(F,int); c=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); o=(c*N[F[:,0]]).sum() if N is not None else (c*(V[F[:,0]]-V.mean(0))).sum(); F=F[:,::-1] if o<0 else F
        K=np.tile(hexa(k[0]),(len(V),1)); K=K if cor is None else np.clip(cor(V,K),0,1); s.p.append(dict(V=V,F=F,K=K,m=k[1],w=w,foco=len(k)>2 or isinstance(k[0],str) and k[0] in FOCO.get(s.id,()),uv=np.zeros((len(V),2)) if uv is None else np.asarray(uv,float),dec=dec,fixo=fixo or (uv is not None and k[1]==ESC))); return s.p[-1]
    def grade(s,k,w,X,fecha=False,rep=(1,1),**q):
        nv,nu=X.shape[:2]; i=np.arange(nv*nu).reshape(nv,nu); a,b=i[:-1],i[1:]; r=lambda t:np.roll(t,-1,1) if fecha else t[:,1:]; l=lambda t:t if fecha else t[:,:-1]; F=np.concatenate([np.stack([l(a),r(a),r(b)],-1).reshape(-1,3),np.stack([l(a),r(b),l(b)],-1).reshape(-1,3)])
        uu,vv=np.meshgrid(np.linspace(0,rep[0],nu),np.linspace(0,rep[1],nv)); return s.add(k,w,X.reshape(-1,3),F,np.stack([uu,vv],-1).reshape(-1,2),**q)
    def folha(s,k,w,X,esp,k2=None,avesso=True,**q):
        esp=max(esp*1.5,.0085) if s.gui and esp>.0025 else esp; N=np.cross(np.gradient(X,axis=1),np.gradient(X,axis=0)); N/=np.linalg.norm(N,axis=2)[...,None]+1e-9; D=X-N*esp; s.grade(k,w,X,N=N.reshape(-1,3),**q); avesso and s.grade(k2 or k,w,D,N=-N.reshape(-1,3),**q)
        # borda: meia-cana que varia de espessura, como massa aparada a mao
        for a,b,e in ((X[0],D[0],X[0]-X[1]),(X[-1],D[-1],X[-1]-X[-2]),(X[:,0],D[:,0],X[:,0]-X[:,1]),(X[:,-1],D[:,-1],X[:,-1]-X[:,-2])):
            if np.linalg.norm(a-a[0],axis=1).max()<2.5*esp: s.grade(k,w,np.stack([b,a]),N=np.tile(e,(2,1)),**{x:y for x,y in q.items() if x!='cor'}); continue
            e=e/(np.linalg.norm(e,axis=1)[:,None]+1e-9); m_=(a+b)/2; h_=(a-b)/2; g_=(1+.35*S(np.arange(len(a))*.9+len(a)))[:,None]*esp*.5; f_=np.linspace(0,pi,3 if q.get('fixo') else 5)[:,None,None]; M_=m_[None]+h_[None]*C(f_)+e[None]*g_[None]*S(f_); n_=h_[None]*C(f_)/(esp*.5)+e[None]*S(f_); s.grade(k,w,M_[::-1],N=n_[::-1].reshape(-1,3),**{x:y for x,y in q.items() if x!='cor'})
        return N
    def fora(s,X,c):
        """vira a grade para a normal apontar para longe de c"""
        N=np.cross(np.gradient(X,axis=1),np.gradient(X,axis=0)); return X if (N*(X-np.asarray(c))).sum()>0 else X[:,::-1]
    def tubo(s,k,w,P,rx,rz=None,n=40,nu=18,ref=(0,0,1),pot=2.,desl=None,redondo=0,**q):
        P=cat(P,n); T,X,Z=quadro(P,ref); f=lambda r:cat(r,n)[:,0] if np.ndim(r) else np.full(n,float(r)); a,b=f(rx),f(rx if rz is None else rz); t=np.linspace(0,1,n); th=np.linspace(0,2*pi,nu+1)[:-1]; e=2/pot; cx=np.sign(C(th))*np.abs(C(th))**e; sz=np.sign(S(th))*np.abs(S(th))**e; d=np.ones((n,nu)) if desl is None else 1+desl(t[:,None],th[None]); q_=float(np.max(a)); sd_=float(P[0,0]*37+P[0,1]*23+P[-1,2]*41); d=d*(1+(.035*S(t[:,None]*9+sd_)*S(th[None]+sd_*2)+.030*S(th[None]*2+t[:,None]*5+sd_*3)+.018*S(t[:,None]*23+th[None]*3+sd_)) if s.gui and q_>.009 else 1)
        V=P[:,None]+X[:,None]*(a[:,None]*cx[None]*d)[...,None]+Z[:,None]*(b[:,None]*sz[None]*d)[...,None]; cp=lambda i,sg:[P[i]+(V[i]-P[i])*C(x)+T[i]*sg*S(x)*min(a[i],b[i]) for x in (.45,.9,1.25)]; V=np.concatenate([V[:1]*.05+(P[0]-(T[0]*min(a[0],b[0]) if redondo&1 else 0))*.95+(P[0]*.0 if 1 else 0),*([A(cp(0,-1)[::-1])] if redondo&1 else []),V,*([A(cp(-1,1))] if redondo&2 else []),V[-1:]*.05+(P[-1]+(T[-1]*min(a[-1],b[-1]) if redondo&2 else 0))*.95]); s.grade(k,w,V,True,**q); return P
    def sdf(s,k,w,f,lo,hi,h,dec=None,cor=None,tri=None):
        ax=[np.arange(a,b+h,h) for a,b in zip(lo,hi)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1); D=f(G)
        if D.min()>0 or D.max()<0: print('vazio',s.id,k); return
        V,F,_,_=marching_cubes(D,0,spacing=(h,)*3); V=V+A(lo)
        if 0: V,F=fs.simplify(V.astype(np.float32),F.astype(np.int32),target_count=int(tri)); V=V.astype(float)
        return s.add(k,w,V,F,cor=cor,dec=dec or (min(1,tri/len(F))*3.4 if tri else 1.))
    def bola(s,k,w,c,r,n=9,frente=None,cor=None,**q):
        """esfera com o polo virado para frente (aneis concentricos: bom para olho e botao)"""
        r=np.broadcast_to(np.asarray(r,float),3); f=n1(frente if frente is not None else (0,0,1)); x=n1(np.cross((0,1,0),f)) if abs(f[1])<.95 else A([1.,0,0]); y=np.cross(f,x); u=np.linspace(0,2*pi,2*n+1)[:-1]; v=np.linspace(1e-3,pi-1e-3,n+1); L=np.stack([S(v)[:,None]*C(u)*r[0],S(v)[:,None]*S(u)*r[1],np.repeat(C(v)[:,None],2*n,1)*r[2]],-1); V=np.asarray(c)+L@np.stack([x,y,f]); q.setdefault('fixo',2 if cor is not None else False); c_=None if cor is None else (lambda V_,K:cor(np.repeat(v,2*n),K)); s.grade(k,w,V,True,cor=c_,**q)
    def anel(s,k,w,c,nor,R,r,n=22,nu=8,ax=(1,1)):
        f=n1(nor); x=n1(np.cross((0,1,0),f)) if abs(f[1])<.95 else A([1.,0,0]); y=np.cross(f,x); a=np.linspace(0,2*pi,n+1)[:-1]; e=np.linspace(0,2*pi,nu+1)[:-1]; d=x*(C(a)*ax[0])[:,None]+y*(S(a)*ax[1])[:,None]; V=np.asarray(c)+d[:,None]*(R+r*C(e))[None,:,None]+f*(r*S(e))[None,:,None]; V=np.concatenate([V,V[:1]]); s.grade(k,w,V,True,N=(V-(np.asarray(c)+np.concatenate([d,d[:1]])[:,None]*R)).reshape(-1,3))
    def ponto(s,k,w,P,n,r=.0032,passo=.018,cruz=True):
        """costura de boneco: linha grossa que entra e sai do pano. P caminho, n normal"""
        P=np.asarray(P,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; m=max(2,int(L[-1]/passo)); t=np.linspace(0,L[-1],m); Q=np.stack([np.interp(t,L,P[:,i]) for i in range(3)],-1); N=np.broadcast_to(np.asarray(n,float),P.shape); NN=np.stack([np.interp(t,L,N[:,i]) for i in range(3)],-1); T=np.gradient(Q,axis=0)
        for q,nn,d in zip(Q,NN,T): d=n1(d); nn=n1(nn); e=n1(np.cross(nn,d)); a=(e*.8+d*.25) if cruz else d; h=passo*(.42 if cruz else .36); s.tubo(k,w,[q-a*h-nn*r,q-a*h*.5+nn*r*1.1,q+a*h*.5+nn*r*1.1,q+a*h-nn*r],r,n=6,nu=5,ref=nn)
    # ---- mao ----
    def eixos(s,l,D,P):
        D=n1(D); P=np.asarray(P,float); P=n1(P-D*(P@D)); T=np.cross(D,P) if l=='R' else np.cross(P,D); return D,P,T
    def mao(s,k,l,tipo='solta',K=1.35,dedo=1.,gr=1.,garra=None,membrana=None,eix=None,w=None,anel=None,h=None,cor=None,curva=None,tri=2600,osso=0.):
        osso=max(osso,.17) if s.gui else osso; W=s.J['ha'+l]; D,P,T=eix or s.eixos(l,s.J['ha'+l]-s.J['fa'+l],(1 if l=='R' else -1,0,0)); B=np.stack([D,P,T]); pt=lambda q:W+A(q)@B*K; g=dedo; seg=[]; pontas=[]
        rg=.0125; Dc,Pc=.074,.014+rg+.004; f_=[(.0265,1.),(.0090,1.10),(-.0090,1.04),(-.0258,.84)]
        for i,(t,L) in enumerate(f_):
            r0=.0112*gr*(1-.06*(i==3))
            if tipo=='pega':
                rr=rg+r0*.95; an=[-.55,.62,1.75,2.75]; q=[A([Dc+rr*C(a)*(1.05 if j<2 else 1.),Pc+rr*S(a),t*(1-.04*j)]) for j,a in enumerate(an)]; q[0]=A([.084,.001,t*1.02])
            else:
                cv=(curva or (.20,.30,.42,.55))[i]; a=0.; q=[A([.086-.004*abs(i-1),.0,t])]; ab=(t/.0265)*.16
                for j,(b,m) in enumerate(((.046,.75),(.031,1.),(.026,.85))): a+=cv*m; q.append(q[-1]+A([C(a)*C(ab),S(a),S(ab)*C(a)])*b*L*g)
            for j in range(3): seg.append((q[j],q[j+1],r0*(1-.09*j),r0*(1-.09*(j+1))))
            pontas.append((q[2],q[3],r0*.75))
        if tipo=='pega': q=[(.016,.006,.024),(.030,.031,.046),(.056,.060,.040),(.074,.0655,.016)]
        else: q=[(.012,.004,.024),(.034,.017,.052),(.056,.026,.071),(.078,.030,.080)]; q=[A(x) if i<2 else A(q[1])+(A(x)-A(q[1]))*g**.6 for i,x in enumerate(q)]
        q=[A(x,float) for x in q]; rt=[.0165*gr,.0140*gr,.0125*gr,.0105*gr]
        for j in range(3): seg.append((q[j],q[j+1],rt[j],rt[j+1]))
        pontas.append((q[2],q[3],rt[3]*.8))
        def f(G):
            Q=(G-W)@B.T/K; x,y,z=Q[...,0],Q[...,1],Q[...,2]; larg=.0335-.007*sm(.05,.0,x); d=np.linalg.norm(np.maximum(np.stack([np.abs(x-.046)-.034,np.abs(y+.001)-.0045,np.abs(z)-larg+.012],-1),0),axis=-1)-.0125; d=su(d,cap(Q,(-.045,0,0),(.012,0,0),.0215*gr**.5,.0225*gr**.5),.022)
            d=su(d,eli(Q,(.030,.010,.022),(.030,.013,.016)),.012)            # monte do polegar
            for a,b,r0,r1 in seg: d=su(d,cap(Q,a,b,r0,r1),.0055)
            if osso:                                                         # no dos dedos
                for a,b,r0,r1 in seg: d=su(d,np.linalg.norm(Q-a,axis=-1)-r0*(1+osso),.005)
            return d*K
        ps=A([pt(x) for a,b,*_ in seg for x in (a,b)]+[pt((-.05,0,0))]); lo,hi=ps.min(0)-.035*K,ps.max(0)+.035*K; w=w or 'ha'+l; s.sdf(k,w,f,lo,hi,(h or .0042)*K,cor=cor,tri=tri)
        for a,b,r in pontas:
            if garra: d=n1(b-a); c_=.55 if tipo=='pega' else 1.; s.tubo(garra,w,[pt(b-d*.004),pt(b+d*.020*c_+A([0,.004,0])*c_),pt(b+d*.040*c_+A([-.006,.012,0])*c_)],[r*K,r*.75*K,.0012*K],n=7,nu=7)
        if membrana:
            for i in range(3):
                a0,a1,_=[(x[0],x[1],0) for x in seg[i*3:i*3+1]][0]; b0,b1=seg[(i+1)*3][0],seg[(i+1)*3][1]; u=np.linspace(0,1,5)[:,None]; m=(a1+b1)/2-A([.010,0,0]); X=np.stack([pt_ for pt_ in A([[pt(a0+(a1-a0)*t),pt((a0+b0)/2+(m-(a0+b0)/2)*t),pt(b0+(b1-b0)*t)] for t in np.linspace(0,1,5)])]); s.folha(membrana,w,X,.0025*K)
        # o que o teste confere: raiz e ponta dos dedos, ponta do polegar
        raiz=np.mean([pt(seg[i*3][0]) for i in range(4)],0); s.meta.setdefault('maos',{})[l]=dict(D=D.tolist(),P=P.tolist(),T=T.tolist(),pulso=W.tolist(),raiz=raiz.tolist(),ponta=np.mean([pt(p[1]) for p in pontas[:4]],0).tolist(),polegar=pt(q[3]).tolist(),indicador=pt(seg[0][0]).tolist(),minimo=pt(seg[9][0]).tolist(),tipo=tipo)
        if tipo=='pega' and l=='R': s.meta['cabo']=pt((Dc,Pc,0)).tolist(); s.meta['eixo']=T.tolist()
        s.centro=pt((Dc,Pc,0)); return pt
    # ---- cabeca ----
    def cabeca(s,k,larg=1.,quei=1.,comp=0.,olho=(.128,.020),oy=.02,inc=.10,nariz=1.,nl=1.,adunco=0.,boca=1.,by=-.235,lab=None,cova=1.,maca=1.,arcada=1.,orelha=1.,ponta=0.,dentro=None,pintas=(),cor=None,couro=None,canto=0.,testa=1.,lua=0.,labio=1.,orb=1.,gume=0.,h=.0085,extra=None,tri=6500,w='head',nuca=1.):
        """comp alonga o queixo (negativo encurta); testa alarga so o cranio; lua joga o queixo para a frente; gume afina a mandibula ate a ponta; labio e orb: grossura da boca e tamanho da orbita; tudo em alturas de cabeca (U)"""
        if s.gui: nariz*=.80; nl=nl*1.08+.22; cova=cova*1.1+.1
        U=s.U; s.cx=A([s.J['head'][0],s.yn+U*.5,s.zc+.010*U/.24]); s.hl=larg; c=s.c=lambda x,y,z:A([x,y,z])*U+s.cx; loc=s.loc=lambda G:(G-s.cx)/U
        def cran(P):
            if gume: P=np.stack([P[...,0]/(1-gume*sm(-.12,-.46-comp,P[...,1])),P[...,1],P[...,2]],-1)
            d=su(eli(P,[0,.12,-.05],[.335*larg*testa,.37,.39*nuca]),eli(P,[0,-.16-comp*.5,.06],[.255*larg*quei,.30+comp*.5,.27]),.10); return su(d,eli(P,[0,-.36-comp,.17],[.10*quei,.09,.10]),.12)
        s.cran=cran; ex,er=olho
        nu=[1]; zb=zk=0.; g_=lambda y:lua*np.maximum(0,-y-.10)**1.3; loc0=loc; loc=s.loc=lambda G:(lambda P:np.stack([P[...,0],P[...,1],P[...,2]-g_(P[...,1])],-1))(loc0(G))
        def f(G):
            P=loc(G); Q=np.stack([np.abs(P[...,0]),P[...,1],P[...,2]],-1); d=cran(P); d=su(d,cap(Q,[.02,oy+.085,.318],[.20*larg,oy+.115+.25*inc,.235],.040*arcada,.028*arcada),.06)
            nz=.335+.115*nl; d=su(d,su(cap(Q,[0,oy+.055,.330],[0,oy-.135*max(nl,0)**.5,nz-.03*adunco],.024*nariz,.036*nariz),eli(Q,[.032*nariz,oy-.150*max(nl,0)**.5,nz-.050],[.036*nariz,.029,.042]),.025),.045)
            if adunco: d=su(d,cap(Q,[0,oy+.0,.375+.03*adunco],[0,oy-.075,.405+.035*adunco],.022*nariz,.024*nariz),.03)
            d=su(d,cap(Q,[.165*larg,oy-.085,.255],[.240*larg,oy-.03,.13],.045*maca,.038*maca),.08); d=sx(d,-eli(Q,[.185*larg,by+.02,.36],[.060,.10,.085*cova]),.09)
            d=sx(d,-eli(Q,[ex*larg,oy,.355],[.082*orb,.060*orb,.075]),.05)                                       # orbita
            if nariz>.05:                                                                                        # quilha: enche do dorso ate o rosto, depois da orbita, para o nariz nunca ser uma lamina solta de perfil
                yB=oy-.135*max(nl,0)**.5; y,x,z=Q[...,1],Q[...,0],Q[...,2]; zt=nz-.03*adunco+.030*nariz; zl=lambda v:.346+(zt-.346)*(oy+.055-v)/(oy+.055-yB); hp=lambda v,c:max(zl(v),c) if adunco and v>yB+.01 else zl(v)
                ys=[yB-.06,yB,max(oy-.075,yB+.005),max(oy,yB+.010),oy+.055,oy+.13]; zp=zt-.014; zs=[zp,zp,hp(oy-.075,.405+.035*adunco+.020*nariz) if oy-.075>yB else zt,hp(oy,.375+.03*adunco+.018*nariz) if oy>yB+.01 else zt,.350+.012*adunco,.318]
                zr=sum(np.interp(y+o,ys,zs) for o in (-.02,-.01,0,.01,.02))/5-.008; w=np.minimum(.015*nariz+.40*np.maximum(zr-z,0),min(.062*nariz+.012,ex*larg-.066)); e=sx(sx((x-w)*.93,(z-zr)*.9,.022),sx(y-oy-.12,yB-.020*nariz+.010*min(adunco,1.6)-.10*np.maximum(zt-z,0)-y,.01),.022); d=su(d,np.maximum(e,.12-z),.030)
            if boca and not nu[0]: z=zb; d=su(d,cap(Q,[0,by+.024,z-.004],[.072*boca,by+.010+canto*.5,zk-.002],.022*labio,.012*labio),.020); d=su(d,cap(Q,[0,by-.028,z-.006],[.056*boca,by-.022+canto*.35,zk+.002],.027*labio,.014*labio),.020); d=sx(d,-cap(Q,[0,by-.002,z+.022],[.080*boca,by+.002+canto*.7,zk+.016],.0100,.0045),.008)
            d=su(d,eli(Q,[0,-.375-comp,.24],[.065*quei,.050,.060]),.06)
            if orelha: d=su(d,sx(eli(Q,[.338*larg,oy-.02,-.04],[.034,.090*orelha,.060*orelha]),-eli(Q,[.375*larg,oy-.01,-.015],[.030,.055*orelha,.036*orelha]),.02),.02)
            if ponta: d=su(d,cap(Q,[.335*larg,oy+.03,-.05],[.395*larg+.05*ponta,oy+.10+.11*ponta,-.12],.034,.006),.03)
            if extra is not None: d=extra(P,Q,d)
            return d*U
        s.ex,s.oy=ex*larg,oy; s.zb=s.supf(0,by,f); zb=s.zb-g_(by); zk=s.supf(.070*boca,by,f)-g_(by); nu[0]=0; s.face=f
        def cf(V,K):
            P=loc(V); Q=np.stack([np.abs(P[:,0]),P[:,1],P[:,2]],-1)
            for ce,ra,hx,fo in ((lab and [((0,by-.002,zb),(.085*boca,.042,.09),lab,.9)] or [])+[((ex*larg,oy-.005,.30),(.095,.075,.12),cor or '3a2a30',.55*cova)]+[((0,by-.001,zb),(.090*boca,.011,.07),'140a0c',1.)] if boca else [((ex*larg,oy-.005,.30),(.095,.075,.12),cor or '3a2a30',.55*cova)])+list(pintas):
                q=P if len(ce)==4 else Q; e=np.exp(-(((q-A(ce[:3]))/A(ra))**2).sum(1)*1.4)[:,None]*fo; K=K*(1-e)+hexa(hx)*e
            if couro: m=np.maximum(sm(.13,.05,P[:,2]-.25*np.maximum(P[:,1]-.05,0))*sm(-.34,-.26,P[:,1])*sm(.345*larg,.325*larg,np.abs(P[:,0])*(np.abs(P[:,2]+.03)<.10)*(P[:,1]<.13)),sm(.30,.35,P[:,1]))[:,None]; K=K*(1-m)+hexa(couro)*m
            return K
        s.sdf(k,w,f,s.cx-U*A([.62,.62+comp,.56]),s.cx+U*A([.62,.60,.66]),h*U,cor=cf,tri=tri); s.rosto(f); s.p[-1]['nariz']=(c(0,oy-.07*max(nl,0)**.5,.36+.05*nl),.17*U) if nariz>.05 else None; s.ex,s.er,s.oy,s.by=ex*larg,er,oy,by; return c
    def rosto(s,f,eixo='y',c=None):
        """marca a ultima peca como rosto: cor e relevo dela vao para uma textura, tirados da propria formula"""
        s.p[-1].update(rosto=f,eixo=eixo,centro=s.cx if c is None else A(c)); return s.p[-1]
    def cilios(s,k,n=5,L=.07,R=.06,z=.262,abre=(.1,1.15),alt=1.02,gr=.0060):
        """cilios de arame colados na palpebra de cima, abrindo para fora"""
        for e in (1,-1):
            for i in range(n): a=abre[0]+(abre[1]-abre[0])*i/max(1,n-1); d=A([e*S(a),.55+.25*C(a),C(a)*.8]); d=n1(d); o=A([e*s.ex,s.oy,z])+A([e*S(a)*R,R*.50,C(a)*R*.86])*alt; s.tubo(k,'head',[s.c(*o),s.c(*(o+d*L*.5+[0,.004,0])),s.c(*(o+d*L+[e*.008,.022,0]))],[gr*s.U,gr*.8*s.U,.0008],n=6,nu=5)
    def raio(s,dr,o=(0,.06,-.04),f=None):
        dr=n1(dr); t=np.linspace(.10,.95,220)[:,None]; P=A(o)+t*dr; D=s.cran(P) if f is None else f(P*s.U+s.cx)/s.U; i=np.argmax(D>0); return P[i]
    def supf(s,x,y,f=None):
        """z da frente do rosto em (x,y), em alturas de cabeca"""
        z=np.linspace(.62,-.1,240); P=np.stack([np.full(240,x),np.full(240,y),z],-1); D=(f or s.face)(P*s.U+s.cx); return z[np.argmax(D<0)] if (D<0).any() else s.supf(x*.94,y,f)     # fora do contorno: recua ate achar rosto
    def olhos(s,iris,branco='e9dfc8',pup='120a0c',R=.058,z=.262,palp=None,abre=.45,baixo=.0,brilho=False,ri=.62,rp=.28,fenda=False,lado=(1,1),vira=(0,0)):
        U=s.U
        pi_=lambda h:tom(hexa(h)[None],h in FOCO.get(s.id,()),TINTA.get(s.id,(.86,.97,1.22)))[0] if s.gui else hexa(h); ia=iris in FOCO.get(s.id,()); branco,iris,pup=(hexa(branco)*[.86,.90,.92] if s.gui else branco),pi_(iris),hexa(pup); iris=iris if ia or not s.gui else np.clip(iris*1.15,0,1); n0=len(s.p)
        abre+=.07 if s.gui and palp else 0
        for i,e in enumerate((1,-1)):
            if not lado[i]: continue
            c=s.c(e*s.ex,s.oy,z); f=n1([e*.10+vira[0],vira[1],1.]); cf=lambda v,K:np.where((v<rp)[:,None],hexa(pup),np.where((v<ri)[:,None],hexa(iris)*(.55+.75*sm(rp,ri,v))[:,None],np.where((v<ri+.12)[:,None],hexa(iris)*.35,K)))
            R=R*(1.+.045*e) if s.gui else R; s.bola((branco,BRA if brilho else CON),'head',c,R*U,14,frente=f,cor=cf)
            if fenda: s.bola((pup,CON),'head',c+f*R*U*.965,(R*U*.10,R*U*.52,R*U*.07),6,frente=f)
            if palp:
                for sg,ab in ((1,abre),(-1,baixo)):
                    if ab<=0: continue
                    # palpebra: calota que gira por cima da conta
                    a=np.linspace(-pi*.5,pi*.5,13); b=np.linspace(0,1,6); th=pi*.5-(pi*.5-.0)*ab*2*b[:,None] if sg>0 else -pi*.5+(pi*.5)*ab*2*b[:,None]; X=np.stack([S(a)[None]*np.ones_like(th),C(a)[None]*S(th),C(a)[None]*C(th)],-1)*R*1.10*U; s.folha(palp,'head',s.fora(c+X,c),.008*U)
        for p in s.p[n0:]:
            if p['m'] in(CON,BRA): p['tom']=1
    def bone_dir(s,a,b): return n1(s.J[b]-s.J[a])
    # ---- roupa ----
    def tronco(s,ombro,cint,quad,peito=None,prof=.62,barr=0.,pesc=.055,pot=2.3,ys=None,ztras=0.,yc=None):
        if s.gui: ombro*=.90; peito=(peito or ombro)*.90; cint*=s.fin; quad*=s.fin; pesc*=s.fin*.92
        J=s.J; yq=J['ulR'][1]; s.yq=yq; s.ys=ys or J['uaR'][1]+.045; s.yc=yc or yq+(s.ys-yq)*.36; s.yp=yq+(s.ys-yq)*.74; Y=A([yq-.10,yq,s.yc,s.yp,s.ys-.045,s.ys-.008,s.ys+.022,s.yn+.03]); RX=A([quad*.93,quad,cint,peito or ombro*.86,ombro*.86,ombro*.60,pesc*1.5,pesc]); RZ=A([quad*.80,quad*.80,cint*.80+barr,(peito or ombro*.86)*prof,ombro*prof*.82,ombro*prof*.66,pesc*1.3,pesc]); Z=A([0,0,.008+barr*.5,.012,-.002-ztras,-.005-ztras*.5,-.006,s.zc-.004]); q=cat(np.c_[Y,RX,RZ,Z],200); s.cv=q; s.pot=pot; s.ombro=ombro; s.pescr=pesc; s.J['nk'][1]=s.ys+.22*(s.yn-s.ys); s.ossos=[[k,*np.round(v,4).tolist()] for k,v in s.J.items()]
    def corpo(s,y,th,of=0.):
        q=s.cv; a=I(y,q[:,0],q[:,1])+of; b=I(y,q[:,0],q[:,2])+of; k=2/s.pot; return np.stack([np.sign(S(th))*np.abs(S(th))**k*a,y*np.ones_like(th),I(y,q[:,0],q[:,3])+np.sign(C(th))*np.abs(C(th))**k*b],-1)
    def casca(s,k,y0,y1,th0=0.,of=.004,nv=26,nu=44,esp=.007,w='tronco',des=None,k2=None,**q):
        if y1>=s.yn+.005: y1=s.yn+.40*s.U; nv+=4
        v=np.linspace(0,1,nv)[:,None]; y=y1+(y0-y1)*v; f=(th0(y) if callable(th0) else th0+0*y); u=np.linspace(0,1,nu)[None]; th=f+u*(2*pi-2*f); X=s.corpo(y*np.ones_like(th),th,of+(0 if des is None else des(th,y))); X=s.fora(X,(0,(y0+y1)/2,0))
        if not callable(th0) and th0==0:
            N=np.cross(np.gradient(X,axis=1),np.gradient(X,axis=0)); N/=np.linalg.norm(N,axis=2)[...,None]+1e-9; Y=np.concatenate([X,X[-1:]-N[-1:]*esp,X[-2:-1]-N[-2:-1]*esp*2]); s.grade(k,w,Y[:,:-1],True,**q)
        else: s.folha(k,w,X,esp,k2,**q)
        return X
    def saia(s,k,y0,y1,r1,th0=0.,of=.012,preg=8,fundo=.02,nv=30,nu=96,esp=.008,w='saia',k2=None,rasgo=0.,cau=0.,vento=0.,quina=.8,abre=None,pz=.86,forma=.85,**q):
        """pano que desce da cintura: y0 em cima, y1 na barra, r1 raio da barra"""
        v=np.linspace(0,1,nv)[:,None]; u=np.linspace(0,1,nu)[None]; f=th0(v) if callable(th0) else th0+0*v; th=f+u*(2*pi-2*f); a0=I(y0,s.cv[:,0],s.cv[:,1])+of; b0=I(y0,s.cv[:,0],s.cv[:,2])+of; fo=(np.abs(S(th*preg/2+.5*S(v*2.4+th)))**quina-.5)*2*fundo*sm(0,.85,v); g=v**forma; y=y0+(y1-y0)*v-rasgo*np.abs(S(th*7.3+1))*np.abs(S(th*3.1+.4))*sm(.72,1,v)
        X=np.stack([S(th)*(a0+(r1-a0)*g+fo)+vento*v**2,np.maximum(y,.012),C(th)*(b0+(r1*pz-b0)*g+fo)-cau*v**2*sm(.2,-1,C(th))],-1); X=s.fora(X,(0,(y0+y1)/2,0)); s.folha(k,w,X,esp,k2,**q); return X
    def capa(s,k,k2,yb,larg,tm=(2.5,2.0,1.7,1.65,1.9),preg=7.,fundo=.045,z=(.075,.12,.17,.24,.33),x=(.09,.9,1.12,1.25,1.5),esp=.012,rasgo=.05,vento=.0,nv=44,nu=88,quina=.7,yt=None,w='capa'):
        v=np.linspace(0,1,nv)[:,None]; u=np.linspace(-1,1,nu)[None]; vv=[0,.07,.16,.5,1]; th=u*I(v,vv,tm); xx=A(x)*larg; xx[0]=x[0]; a=I(v,vv,xx); b=I(v,vv,z); yt=yt or s.ys+.035; f=sm(.10,.8,v); fo=(np.abs(S(th*preg*.5+.5*S(th*2+v*2)+.3))**quina-.55)*2*fundo*f; y=yt-(yt-yb)*v-rasgo*np.abs(S(th*5.3+1))*sm(.75,1,v); X=np.stack([-S(th)*(a+fo)+vento*v**1.8,np.maximum(y,.012),-C(th)*(b+fo)-.015-.05*v],-1); X=s.fora(X,(0,yt-.4,.25)); s.folha(k,w,X,esp,k2); return X
    def gola(s,k,k2,alt,abre=.10,r=.082,tm=2.25,pico=.5,w='chest',nu=60,fio=None,ass=.13,esp=.010):
        if s.gui: alt*=1.35; abre*=1.55; pico*=1.35
        sd_=sum(map(ord,s.id)); as_=ass if s.gui else 0.
        v=np.linspace(0,1,14)[:,None]; u=np.linspace(-1,1,nu)[None]; th=u*tm; q=np.abs(u); hg=alt*(1+pico*sm(.42,.88,q)-.80*sm(.90,1,q)); ra=r+v*.02+v**1.8*(abre+.8*abre*sm(.3,.85,q)); hg=hg*(1+as_*S(th*.9+sd_)+as_*.45*S(th*3.1+sd_*2)*v); ra=ra+(as_*.16*S(th*2.3+sd_)*v**1.5+as_*.10*S(v*4.2+th)*v+.10*v**5*alt); X=np.stack([-S(th)*ra*1.12,s.ys-.005-.03*sm(.6,1,q)+hg*v,-C(th)*ra*.95+s.zc-.022-.02*v],-1); X=s.fora(X,(0,s.ys,0)); s.folha(k,w,X,esp,k2)
        if fio: s.tubo(fio,w,X[-1,::3],.0052,n=70,nu=6)
        return X
    def manga(s,k,l,r,ate=1.,des=.05,n=46,nu=18,pot=2.,ini=0.,rug=30,**q):
        """tubo do ombro ate o pulso; ate<1 para antes"""
        a,b,c=(s.J[x+l] for x in ('ua','fa','ha')); e=1 if l=='L' else -1; d=n1(b-a); P=[a+A([-e*.080,.030,-.004]),a+A([-e*.026,.014,-.002]),a+(b-a)*.16+A([e*.002,0,0]),(a+b)/2,b,(b+c)/2,c]; r=[max(r[0],r[1]*.55),r[1]*.88,r[1]*1.02,r[1]*.55+r[2]*.45,*r[2:]] if np.ndim(r) else r; r=A(r)*(s.fin if s.gui else 1)
        if ate<1: P=cat(P,60)[:max(6,int(60*ate))][::4]
        if s.fp: P=[a,(a+b)/2,b,(b+c)/2,c] if ate>=1 else P
        pele=not des; ct=.5 if s.fp else .667; inteiro=ate>=1; ga=(.26 if pele else .13) if s.gui else 0.
        def junta(t,th): z=-S(th); return ga*(np.exp(-((t-ct)/.040)**2)*(1.+.7*z)-.50*np.exp(-((t-ct+.13)/.065)**2)+.42*np.exp(-((t-ct-.13)/.075)**2)*(1+.3*C(th))-.62*np.exp(-((t-.90)/.055)**2)+.55*np.exp(-((t-.985)/.022)**2)*(1+.6*C(th)**2)) if inteiro else 0.
        f=lambda t,th:junta(t,th)+des*(np.abs(S(t*rug+th))*np.exp(-((t-.55)/.14)**2)*1.3+.5*S(t*rug*1.7+2*th)*np.exp(-((t-.15)/.12)**2)); s.tubo(k,'braco:'+l,P,r,n=n,nu=nu,pot=pot,desl=f if des or ga else None,ref=(0,.2,1),redondo=1,dec=1.7,**q)
    def no_braco(s,l,t):
        """ponto e direcao no antebraco: t=0 cotovelo, 1 pulso"""
        b,c=s.J['fa'+l],s.J['ha'+l]; return b+(c-b)*t,n1(c-b)
    def aro(s,k,l,t,r,g=.007,n=20): p,d=s.no_braco(l,t); s.anel(k,'fa'+l,p,d,r*(.5+.5*s.fin),g,n)
    def tornozelo(s,l): k=s.J['ll'+l]; e=1 if l=='L' else -1; return A([k[0]*1.10,.095,k[2]*.2-.012])
    def perna(s,k,l,r,de=0.,ate=1.,des=.04,n=34,nu=16,pot=2.,**q):
        h,m,t=s.J['ul'+l]+A([0,-.0,0]),s.J['ll'+l],s.tornozelo(l); P=cat([h,(h+m)/2+A([0,0,.012]),m,(m+t)/2+A([0,0,-.014]),t],60)[int(60*de):max(6,int(60*ate))]; gj=(.13 if des else .24) if s.gui else 0.
        def d_(u,th):
            t=de+(ate-de)*u; fr=S(th); return des*S(u*34+2*S(th))*np.exp(-((u-.5)/.16)**2)+gj*(np.exp(-((t-.50)/.040)**2)*(1+.8*fr)-.45*np.exp(-((t-.415)/.05)**2)+.55*np.exp(-((t-.23)/.12)**2)*(1+.4*fr)+.85*np.exp(-((t-.665)/.085)**2)*np.maximum(-fr,0)**.7-.60*np.exp(-((t-.87)/.06)**2)+.55*np.exp(-((t-.985)/.03)**2)*(1+.6*C(th)**2))
        s.tubo(k,'perna:'+l,P[::3],A(r)*(s.fin if s.gui else 1),n=n+10,nu=nu,pot=pot,desl=d_,redondo=1 if de==0 else 0,**q)
    def quadril(s,k,rc,alto=.055):
        """bacia inteira, com o comeco das coxas: fecha a passagem do tronco para as pernas"""
        a=I(s.yq,s.cv[:,0],s.cv[:,1]); b=I(s.yq,s.cv[:,0],s.cv[:,2]); U_=[s.J['ulR'],s.J['ulL']]; M=[s.J['llR'],s.J['llL']]; c=A([0,s.yq+.01,0])
        def f(G):
            d=eli(G,c,(a+.010,.115,b+.012)); d=np.maximum(d,G[...,1]-s.yq-alto)
            for u,m in zip(U_,M): d=su(d,cap(G,u+A([0,-.02,0]),u+(m-u)*.32,rc*1.03,rc*.99),.045)
            return d
        s.sdf(k,'quadril',f,c-[a+.12,.33,b+.12],c+[a+.12,.14,b+.12],.0095,tri=2600)
    def pe(s,k,l,K=1.2,bota=True,bico=.55,dedos=False,garra=None,tri=1500,cor=None):
        a=s.tornozelo(l); e=1 if l=='L' else -1; g=.16*e; d=A([S(g),0,C(g)]); x_=A([C(g),0,-S(g)]); base=A([a[0],0,a[2]]); med=-e       # med: lado de dentro do pe
        def f(G):
            r=G-base; Q=np.stack([r@x_,r[...,1],r@d],-1)/K; q=su(eli(Q,(0,.034,-.012),(.048,.085,.066)),cap(Q,(0,.028,.02),(0,.020,.135),.040,.040*(bico if not dedos else .95)+.004),.035)
            if dedos:
                for i,(t,L,rr) in enumerate(((.030,.050,.0165),(.010,.046,.012),(-.006,.040,.0115),(-.021,.033,.011),(-.034,.024,.0105))): q=su(q,cap(Q,(med*t,.018,.130),(med*t*1.08,.013,.130+L),rr,rr*.85),.007)
            q=np.maximum(q,.004-Q[...,1])
            if bota: q=su(q,np.maximum(np.maximum(np.abs(Q[...,0])-.036,np.abs(Q[...,2]+.036)-.026),np.maximum(Q[...,1]-.026,.0-Q[...,1])),.008)
            return q*K
        s.sdf(k,'ll'+l,f,base-A([.13,.004,.13])*K,base+A([.13,.14,.24])*K,.0062*K,tri=tri,cor=cor)
        if garra:
            for t,L in ((.030,.050),(.010,.046),(-.006,.040),(-.021,.033),(-.034,.024)): p=lambda x,y,z:base+(x_*x+d*z)*K+A([0,y*K,0]); s.tubo(garra,'ll'+l,[p(med*t,.016,.130+L),p(med*t,.020,.150+L),p(med*t,.006,.172+L)],[.0085*K,.007*K,.001],n=6,nu=6)
    def mecha(s,k,w,P,larg,alt,sul=4,n=16,m=14,cen=None,cor=None,perfil=([0,.12,.6,1],[.55,1,.85,.05])):
        P=cat(P,n)
        if s.gui and w in('head','cabelo') and larg>.02*s.U and len(P)>9 and np.linalg.norm(P[-1]-P[0])>.62*s.U:            # ponta em caracol
            t=np.linspace(0,1,n); T_=n1(P[-1]-P[0]); a_=n1(np.cross(T_,(0,0,1.) if abs(T_[2])<.9 else (0,1.,0))); b_=np.cross(T_,a_); q=sm(.55,1,t)[:,None]; g_=(t-.55)*13*(1 if P[-1,0]>0 else -1); P=P+q*larg*.95*(a_*(C(g_)-1)[:,None]+b_*S(g_)[:,None])
        cen=s.cx if cen is None else cen; T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; N=P-cen; N-=T*(N*T).sum(1)[:,None]; N/=np.linalg.norm(N,axis=1)[:,None]+1e-9; L=np.cross(T,N); t=np.linspace(0,1,n); W=larg*I(t,*perfil); H=alt*I(t,[0,.15,.7,1],[.35,1,.75,.05]); a=np.linspace(0,2*pi,m+1)[:-1]; g=1-.34*(1-np.abs(S(a*sul*.5+P[0,0]*50)))**1.5*(S(a)>0); s.grade(k,w,P[:,None]+L[:,None]*(C(a)[None]*W[:,None])[...,None]+N[:,None]*(S(a)[None]*g*H[:,None])[...,None],True,cor=cor,dec=1.45 if w=='cabelo' and s.gui else 1.)
    def penteado(s,k,filas,w='head',larg=.078,alt=.060,vol=.03,sem=4,abre=2.15,lat0=.70,fim=0.,var=.12,sul=4):
        """mechas da testa para a nuca. filas: (avanco, quantas, comprimento)"""
        rg=np.random.default_rng(sem); U=s.U
        for fl,(el,n,La) in enumerate(filas):
            for i in range(n):
                x=(i/max(1,n-1)-.5)*2; az=x*(abre-.15*fl); P=[]
                for j in range(9):
                    t=j/8; lon=az*(1+.25*t*(1-abs(x))); la=lat0+.12*(1-x*x)+.05*S(i*2.3+fl)+el*.62+La*1.45*t; la-=.42*abs(x)**2.2*(1-.4*t); dr=A([S(lon)*max(.18,abs(C(la*.55))),S(min(la,pi)) if la<pi/2 else 1-(la-pi/2)*.72,C(la)*C(lon*.6)]); p=s.raio(dr); P.append(p+n1(dr)*(.024+vol*S(t*pi)+.014*(i%2)+fim*max(0,t-.7)*3*(.5+rg.random())))
                b=1+rg.normal()*var; s.mecha(k,w,A(P)*U+s.cx,larg*U*rg.uniform(.85,1.2),alt*U,cor=lambda V,K,b=b:K*b)
    def nuca(s,k,n=13,desce=-.62,larg=.085,alt=.05,sem=5,w='head',ini=1.7,topo=1.25,fim=.02,var=.10,pula=0.):
        """mechas curtas da coroa ate a nuca, atras das orelhas"""
        rg=np.random.default_rng(sem)
        for i in range(n):
            a=ini+(2*pi-2*ini)*i/(n-1); q=abs(i/(n-1)-.5)*2; P=[s.raio((S(a)*C(t),S(t),C(a)*C(t)))*(1.+.05+fim*(j/7)**2+.018*(i%2)) for j,t in enumerate(np.linspace(topo-.25*q,desce+.10*q+rg.normal()*.04,8))]; g=1+rg.normal()*var; s.mecha(k,w,A(P)*s.U+s.cx,larg*s.U*rg.uniform(.9,1.15),alt*s.U,cor=lambda V,K,g=g:K*g)
    def longo(s,k,n,yf,larg=.085,alt=.045,abre=2.3,flare=.30,sem=6,onda=.0,var=.12,topo=1.30,frente=0.,desl=.06,fino=None,pts=22,risca=0.):
        """cabelo comprido: sai da risca, cobre a cabeca e cai pelas costas e ombros ate yf (metros)"""
        rg=np.random.default_rng(sem); U=s.U; y0=(s.cx[1]-yf)/U
        for i in range(n):
            u=(i+.5)/n*2-1; a=pi+u*abre; q=abs(u); P=[]; L=y0*rg.uniform(.86,1.06)*(1-frente*q)
            for t in np.linspace(topo,-.12,8): d=A([S(a)*C(t)*(1.02),S(t),C(a)*C(t)]); p=s.raio(d); P.append(p*(1.055+.02*(i%2)))
            e=P[-1]; o=n1(A([S(a),0,C(a)]))
            for t in np.linspace(.12,1,8): P.append(e+A([o[0]*flare*t*(1-.3*q)+onda*S(t*9+i*1.7)*t,-(L+e[1])*t,o[2]*flare*.55*t-.05*t+onda*C(t*8+i)*.6*t]))
            g=1+rg.normal()*var; s.mecha(k if not callable(k) else k(i,u),'cabelo',A(P)*U+s.cx,larg*U*rg.uniform(.85,1.2),alt*U,n=pts,m=10,cor=lambda V,K,g=g:K*g,perfil=fino or ([0,.15,.7,1],[.5,1,.85,.08]))
    def faixas(s,k,w,P,rx,rz=None,voltas=5,larg=.05,of=.004,fase=0.,n=None,esp=.004,ref=(0,0,1),torto=.010,cor=None):
        """atadura em espiral sobre um membro: a mesma moldura do tubo"""
        n=n or int(voltas*14); P=cat(P,n); T,X,Z=quadro(P,ref); f=lambda r:cat(r,n)[:,0] if np.ndim(r) else np.full(n,float(r)); a,b=f(rx)+of,f(rx if rz is None else rz)+of; t=np.linspace(0,1,n); th=2*pi*voltas*t+fase; d=X*(C(th)*a)[:,None]+Z*(S(th)*b)[:,None]; u=np.linspace(-1,1,3)[None,:,None]; Xg=(P+d)[:,None]+T[:,None]*(u*larg*.5+(torto*S(th*.5+fase))[:,None,None])+(d/(np.linalg.norm(d,axis=1)[:,None]+1e-9))[:,None]*(.0035*(1-u**2)+.0025*(u+1)); s.folha(k,w,s.fora(Xg,P[n//2]) if 0 else Xg if (np.cross(np.gradient(Xg,axis=1),np.gradient(Xg,axis=0))*d[:,None]).sum()>0 else Xg[:,::-1],esp,avesso=False,cor=cor,fixo=getattr(s,'tfix',2))
    def tira(s,k,w,P,N,larg,esp=.005,k2=None,cor=None,m=3,arco=.004,avesso=True):
        """tira de pano ao longo de um caminho P com normal N"""
        P=np.asarray(P,float); N=np.broadcast_to(np.asarray(N,float),P.shape); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; L=np.cross(N,T); L/=np.linalg.norm(L,axis=1)[:,None]+1e-9; W=np.broadcast_to(np.asarray(larg,float),(len(P),)); u=np.linspace(-1,1,m)[None,:,None]; X=P[:,None]+L[:,None]*u*(W*.5)[:,None,None]+N[:,None]*(arco*(1-u**2)); X=X if (np.cross(np.gradient(X,axis=1),np.gradient(X,axis=0))*N[:,None]).sum()>0 else X[:,::-1]; s.folha(k,w,X,esp,k2,avesso,cor=cor,fixo=getattr(s,'tfix',2)); return X
    # ---- grava ----
    def fecha(s,alvo=42000):
        out=[]
        for p in s.p:
            if p['m']==BRA and 'br' not in p and (p['foco'] or p['K'][:,0].mean()>p['K'][:,2].mean()*1.25): p['br']=1; p['K']=np.clip(p['K']*A([.95,.46,.13]),0,1); p['tom']=1
            if 'tom' not in p: p['tom']=1; p['K']=tom(p['K'],p['foco'],TINTA.get(s.id,(.86,.97,1.22)))
        P=s.p; tot=sum(len(p['F'])*(.55 if 'rosto' in p else 1) for p in P)
        for p in P:
            V,F,K,uv=p['V'],p['F'],p['K'],p['uv']; q=int(max(14,alvo*len(F)/tot*p['dec']))
            N0=solda(V,F); ro=p.get('rosto') if alvo>9500 else None; q=max(q,min(len(F),110 if alvo>30000 else 44)) if p['fixo'] or alvo>9500 else q
            if q<len(F)*.93 and not (p['fixo'] and (alvo>30000 or p['fixo']==2 and alvo>4000)):
                t=trimesh.Trimesh(V,F,process=False); t.merge_vertices(merge_tex=True,merge_norm=True); lu=p.get('nariz') if ro is not None else None; v2,f2=fs.simplify(np.asarray(lupa(t.vertices,*lu) if lu else t.vertices,np.float32),np.asarray(t.faces,np.int32),target_count=int(q*1.06) if lu else q); v2=v2.astype(float); v2=lupa(v2,*lu,volta=True) if lu else v2; f2=f2.astype(int); g=solda(v2,f2); d,i=cKDTree(V).query(v2,k=6); i=i[np.arange(len(v2)),np.argmax((N0[i]*g[:,None]).sum(-1)-d/(d.max(1)[:,None]+1e-9)*.35,1)]; ok=(N0[i]*g).sum(1)>.35; V,F,K,uv,N0=v2,f2,K[i],uv[i],np.where(ok[:,None],N0[i],g)
            if ro is not None: V,F,uv,N0=desdobra(V,F,N0,p); K=p['K'][cKDTree(p['V']).query(V)[1]]; s.tex,dob=assa_rosto(p,V,F,N0,uv,1024 if alvo>30000 else 512); f2=F[dob]; F=F[~dob]
            out.append((V,F,K if ro is None else np.ones((len(V),3)),uv,p['m']+(20 if ro is not None else 0),p['w'],N0))
            if ro is not None and len(f2): j,i=np.unique(f2,return_inverse=True); L_=len(s.tex); q_=np.c_[np.round(uv[j,0]*L_-.5).astype(int)%L_,np.clip(np.round(uv[j,1]*L_-.5).astype(int),0,L_-1)]; out.append((V[j],i.reshape(-1,3),s.tex[q_[:,1],q_[:,0],:3]/255.,uv[j]*0,p['m']+40,p['w'],N0[j]))
        k=np.cumsum([0]+[len(o[0]) for o in out]); V=np.concatenate([o[0] for o in out]); F=np.concatenate([o[1]+k[i] for i,o in enumerate(out)]); K=np.concatenate([o[2] for o in out]); UV=np.concatenate([o[3] for o in out]); M=np.concatenate([np.full(len(o[0]),o[4]) for o in out]); W=s.une(V,np.concatenate([s.peso(o[5],o[0]) for o in out]),np.concatenate([np.full(len(o[0]),i) for i,o in enumerate(out)]),[o[5] for o in out]) if s.fp is None else None
        a=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1); F=F[a>1e-10]; fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); pid=np.concatenate([np.full(len(o[0]),i) for i,o in enumerate(out)]); _,inv=np.unique(np.c_[np.round(V/4e-5).astype(np.int64),pid],axis=0,return_inverse=True); inv=inv.ravel(); N=np.concatenate([o[6] for o in out])
        ruim=np.linalg.norm(N,axis=1)<.5
        if ruim.any(): N[ruim]=N[~ruim][cKDTree(V[~ruim]).query(V[ruim])[1]]        # vertice sem face boa: herda do vizinho; normal zero vira ponto branco na tela
        from trimesh.ray.ray_pyembree import RayMeshIntersector as R; r=R(trimesh.Trimesh(V,F,process=False)); rg=np.random.default_rng(1); ac=np.zeros(len(V)); n=40
        for _ in range(n): d=rg.normal(size=V.shape); d/=np.linalg.norm(d,axis=1)[:,None]; d+=N; d/=np.linalg.norm(d,axis=1)[:,None]+1e-9; ac+=r.intersects_any(V+N*.0025,d)
        AO=1-ac/n
        # luz pintada: quina clara, vao escuro
        E=np.concatenate([inv[F[:,[0,1]]],inv[F[:,[1,2]]],inv[F[:,[2,0]]]]); nk=inv.max()+1; Vk=np.zeros((nk,3)); Vk[inv]=V; Nk=np.zeros((nk,3)); Nk[inv]=N; dv=Vk[E[:,0]]-Vk[E[:,1]]; dl=np.linalg.norm(dv,axis=1)+1e-9; cu=np.zeros(nk); ct=np.zeros(nk)
        for a_,sg in ((0,1),(1,-1)): np.add.at(cu,E[:,a_],(Nk[E[:,a_]]*dv).sum(1)*sg/dl); np.add.at(ct,E[:,a_],1)
        cu/=np.maximum(ct,1)
        for _ in range(2): z=np.zeros(nk); np.add.at(z,E[:,0],cu[E[:,1]]); np.add.at(z,E[:,1],cu[E[:,0]]); cu=.5*cu+.5*z/np.maximum(ct,1)
        c=cu[inv]; K=K*(1+.42*sm(.03,.22,c)-.38*sm(.02,.20,-c))[:,None]*(.74+.30*sm(.0,.9,V[:,1]) if s.fp is None else 1.)[:,None] if s.fp is None else K*(1+.42*sm(.03,.22,c)-.38*sm(.02,.20,-c))[:,None]
        K[(M>=20)&(M<40)]=1; K=np.where((M>=40)[:,None],np.concatenate([o[2] for o in out]),K); M=np.where(M>=40,M-40,M)
        if s.fp is None and s.gui: g=np.ones(len(V))[:,None]; g[:,0]=np.minimum(1,np.min([np.linalg.norm(V-s.J['ha'+l],axis=1) for l in 'RL'],0)/.22-.4).clip(0); V=torto(V,sum(map(ord,s.id)),1.)*g*.0095+V*(1-g*.0095) if 0 else V+(torto(V,sum(map(ord,s.id)),.0135)-V)*g*sm(.0,.12,V[:,1])[:,None]
        return dict(V=V,F=F,N=N,K=np.clip(K,0,1),UV=UV,M=M,W=W,AO=AO)
def lupa(V,c,R,volta=False,a=1.3):
    """incha a regiao do nariz antes de simplificar e desincha depois: o simplificador gasta ali os triangulos que tira da nuca"""
    V=np.asarray(V,float); t=np.linspace(0,12,6000); g=t*(1+a*np.exp(-t*t)); u=(V-c)/R; r=np.linalg.norm(u,axis=1)+1e-12; n=np.interp(r,g,t) if volta else np.interp(r,t,g); return np.where((r<11)[:,None],A(c)+u*(n/r)[:,None]*R,V)
def desdobra(V,F,N,p):
    """abre a cabeca em volta do eixo (y: cranio; z: focinho), com mais espaco para a frente; a emenda fica atras"""
    q=V-p['centro']; U_=np.abs(q).max()
    if p['eixo']=='y': th=np.arctan2(q[:,0],q[:,2]); v=np.arccos(np.clip(q[:,1]/(np.linalg.norm(q,axis=1)+1e-9),-1,1))/pi; u=.5+.5*np.sign(th)*np.abs(th/pi)**.68
    else: th=np.arctan2(q[:,0],q[:,1]); v=1-(q[:,2]-q[:,2].min())/np.ptp(q[:,2]); u=.5+.5*th/pi
    v=.02+.96*v; ro=(u[F].max(1)-u[F].min(1))>.5; G=F.copy(); nv=len(V); novo={}; V,N,u,v=map(list,(V,N,u,v))
    for t in np.where(ro)[0]:
        for j in range(3):
            i=F[t,j]
            if u[i]<.5:
                if i not in novo: novo[i]=len(V); V.append(V[i]); N.append(N[i]); u.append(u[i]+1); v.append(v[i])
                G[t,j]=novo[i]
    return A(V),G,np.stack([A(u),A(v)],-1),A(N)
def assa_rosto(p,V,F,N,uv,L):
    """para cada ponto da textura: acha a superficie verdadeira pela formula, guarda a cor, o vao e a normal no referencial da malha leve"""
    from scipy.ndimage import distance_transform_edt; f=p['rosto']; E=np.full((L,2*L),-1); prof=np.full((L,2*L),-1.); area=np.zeros(len(F)); di=np.linalg.norm((V-p['centro'])[F]*(1 if p['eixo']=='y' else A([1,1,0])),axis=2); sinal=np.zeros(len(F)); B=np.zeros((L,2*L,3)); X=uv*A([L,L])-.5
    for t,(a,b,c) in enumerate(F):
        P=X[[a,b,c]]; lo=np.floor(P.min(0)).astype(int)-1; hi=np.ceil(P.max(0)).astype(int)+2; lo=np.maximum(lo,0); hi=np.minimum(hi,[2*L,L]); gx,gy=np.meshgrid(np.arange(lo[0],hi[0]),np.arange(lo[1],hi[1])); M_=np.stack([P[1]-P[0],P[2]-P[0]],-1); de=np.linalg.det(M_)
        sinal[t]=de
        if abs(de)<1e-9 or gx.size==0: continue
        w=np.stack([gx-P[0,0],gy-P[0,1]],-1)@np.linalg.inv(M_).T; k=np.stack([1-w.sum(-1),w[...,0],w[...,1]],-1); d=k.min(-1)>-.02; area[t]=d.sum(); d&=(k@di[t])>prof[gy,gx]; prof[gy[d],gx[d]]=(k@di[t])[d]; E[gy[d],gx[d]]=t; B[gy[d],gx[d]]=k[d]
    certo=np.sign(np.median(np.sign(sinal))); dob=(np.sign(sinal)!=certo)|(np.bincount(E[E>=0],minlength=len(F))<.45*area); E[(E>=0)&dob[E]]=-1; y,x=np.where(E>=0); t=E[y,x]; b=B[y,x][...,None]; T=F[t]; P=(V[T]*b).sum(1); n=(N[T]*b).sum(1); n/=np.linalg.norm(n,axis=1)[:,None]+1e-9; H=P.copy(); U_=np.ptp(V[:,1])
    for _ in range(5): H-=n*np.clip(f(H),-.012,.012)[:,None]
    e=.0022*U_; g=np.stack([f(H+A(o)*e)-f(H-A(o)*e) for o in np.eye(3)],-1); g/=np.linalg.norm(g,axis=1)[:,None]+1e-9; ruim=(g*n).sum(1)<.1; g[ruim]=n[ruim]
    ao=np.mean([np.clip(f(H+g*r)/r,0,1) for r in (.02*U_,.05*U_,.11*U_)],0); d,i=cKDTree(p['V']).query(H,k=4); w=1/(d+1e-4); K=(p['K'][i]*w[...,None]).sum(1)/w.sum(1)[:,None]; K=K*(.42+.62*ao**1.25)[:,None]
    q0,q1=V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]; a_,b_=uv[T[:,1]]-uv[T[:,0]],uv[T[:,2]]-uv[T[:,0]]; tr=np.cross(q1,n)*a_[:,:1]+np.cross(n,q0)*b_[:,:1]; bt=np.cross(q1,n)*a_[:,1:]+np.cross(n,q0)*b_[:,1:]; k=1/np.sqrt(np.maximum((tr**2).sum(1),(bt**2).sum(1))+1e-18); M_=np.stack([tr*k[:,None],bt*k[:,None],n],-1)+np.eye(3)*1e-7; z=np.linalg.solve(M_,g[...,None])[...,0]; z/=np.linalg.norm(z,axis=1)[:,None]+1e-9; z[z[:,2]<.2]=[0,0,1]
    Q=np.zeros((L,2*L,6)); Q[...,3:5]=.5; Q[...,5]=1; Q[y,x]=np.c_[K,(1+z[:,0])/2,(1-z[:,1])/2,np.ones(len(z))]; ch=E>=0; m=np.concatenate([ch[:,:L],],1); Q[:,:L][~ch[:,:L]]=Q[:,L:][~ch[:,:L]]; ch=ch[:,:L]|ch[:,L:]; j=distance_transform_edt(~ch,return_distances=False,return_indices=True); Q=Q[:,:L][j[0],j[1]]; return (np.clip(Q,0,1)*255).round().astype(np.uint8),dob
def solda(V,F):
    fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); _,inv=np.unique(np.round(V/4e-5).astype(np.int64),axis=0,return_inverse=True); inv=inv.ravel(); G=np.zeros((inv.max()+1,3)); [np.add.at(G,inv[F[:,j]],fn) for j in range(3)]; N=G[inv]; return N/(np.linalg.norm(N,axis=1)[:,None]+1e-12)
def empacota(m):
    V,F=m['V'],m['F']; lo,hi=V.min(0),V.max(0)+1e-6; n=len(V); u0,u1=m['UV'].min(0),m['UV'].max(0)+1e-6; b=np.c_[np.round((V-lo)/(hi-lo)*65535),np.round(m['AO']*65535)].astype('<u2').tobytes()+np.c_[np.round(m['N']*127),m['M']].astype(np.int8).tobytes()+np.c_[np.round(m['K']*255),np.zeros(n)].astype(np.uint8).tobytes()+np.round((m['UV']-u0)/(u1-u0)*65535).astype('<u2').tobytes()
    if m['W'] is not None: ix=np.argsort(-m['W'],1)[:,:4]; w=np.take_along_axis(m['W'],ix,1); w/=w.sum(1)[:,None]; w=np.round(w*255); w[:,0]+=255-w.sum(1); b+=ix.astype(np.uint8).tobytes()+w.astype(np.uint8).tobytes()
    big=n>65535; f=F.astype('<u4' if big else '<u2').tobytes(); b+=f; b+=b'\0'*(-len(b)%4); return dict(nv=n,ni=int(F.size),big=big,lo=lo.tolist(),hi=hi.tolist(),dl=u0.tolist(),dh=u1.tolist(),osso=m['W'] is not None),b
def grava_fera(id,faz):
    b=Boneco(id,faz.cab); faz(b); B=BASE[id]; h=max(p['V'][:,1].max() for p in b.p); esc=round(B['escala']*b.reduz,4)
    for sub,alvo,so in (('b',52000,5200),('m/b',19000,3300)):
        b.tex=None; ms=[('corpo',b.fecha(alvo)),('somb',b.fecha(so))]; J={'id':id,'ossos':b.ossos,'alt':B['alt'],'escala':esc,'tipo':B['tipo'],'malhas':{},**({'pai':B['pai']} if B['tipo']!='human' else {}),**({'tex':1} if b.tex is not None else {})}; solta(id,sub,b,ms,J); print(id,sub,{n:len(m['F']) for n,m in ms},'altura',round(h*esc,2))
def solta(id,sub,b,ms,J):
    dados=b''
    for n,m in ms: i,d=empacota(m); i['o']=len(dados); J['malhas'][n]=i; dados+=d
    t=json.dumps(J,separators=(',',':')).encode(); t+=b' '*(-len(t)%4); os.makedirs(os.path.join(R3,sub),exist_ok=True); open(os.path.join(R3,sub,id+'.bin'),'wb').write(struct.pack('<I',len(t))+t+dados)
    if b.tex is not None:
        from PIL import Image
        for n,c,q in (('c',slice(0,3),84),('n',slice(3,6),86)): Image.fromarray(b.tex[...,c]).save(os.path.join(R3,sub,id+'_'+n+'.webp'),quality=q,method=6)
    return len(t)+len(dados)
def grava(id,faz,escala):
    """faz(b,parte): monta o corpo; faz.braco(b,l,pega) desenha braco e mao, tambem para a primeira pessoa"""
    b=Boneco(id,faz.cab); faz(b); [faz.braco(b,l,l=='R') for l in 'RL']
    fps={}
    for l in 'RL':
        q=Boneco(id,faz.cab); q.fp=l; D,P,T=q.eixos(l,(0,-1,0),(1 if l=='R' else -1,0,0)); assert T[2]>.99; K=faz.K; W=-(D*.074+P*.0305)*K; q.J['ha'+l]=W; q.J['fa'+l]=W-D*.27; q.J['ua'+l]=W-D*.56; q.eix=(D,P,T); faz.braco(q,l,True); fps[l]=q
    h=b.p and max(p['V'][:,1].max() for p in b.p)
    for sub,alvo,am,so in (('b',84000,12000,6500),('m/b',27000,5000,3600)):
        b.tex=None; ms=[('corpo',b.fecha(alvo)),('somb',b.fecha(so)),('maoR',fps['R'].fecha(am)),('maoL',fps['L'].fecha(am))]; J={'id':id,'ossos':b.ossos,'alt':b.alt,'escala':round(escala*b.reduz,4),'cabo':b.meta['cabo'],'eixo':b.meta['eixo'],'maos':b.meta['maos'],'maosfp':{l:fps[l].meta['maos'][l] for l in 'RL'},'malhas':{},**({'tex':1} if b.tex is not None else {}),**getattr(b,'extra',{})}
        kb=solta(id,sub,b,ms,J)
        print(id,sub,{n:len(m['F']) for n,m in ms},round(kb/1e3),'kB altura',round(h*escala*b.reduz,2),'cabeca',round(b.U/(b.yn+b.U),3),'com cabelo',round((h-b.yn)/h,3))

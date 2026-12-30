"""pelo, cabelo e sobrancelha em cartões finos: mechas que se fecham em ponta, direção de crescimento e subpelo assado na textura"""
from roupas import *
from scipy.spatial import cKDTree
def junta_dir(d,nn,f=.95): d=d-nn*(d@nn)*f; return d/(np.linalg.norm(d)+1e-9)
def janela(rg,k):
    """fatia da folha de fios: k partes; às vezes espelhada"""
    if k<=1: a=(0,1)
    else: j=rg.integers(k); a=(j/k,(j+1)/k)
    return a if rg.random()<.5 else a[::-1]
def pelo(o,n,comp,larg,cor,peso,campo,sem=0,filtro=None,levanta=.16,seg=2,ao0=.45,tufo=7,junta=.55,cai=.10,fatia=3,raiz=.0025,fora=None,var=.35):
    """pelagem em tufos. campo(p,n): para onde cresce. cor(p): número da rampa. tufo: cartões por mecha; junta: quanto as pontas se fecham na ponta da mecha. fora(P,N): máscara de pontos cobertos"""
    P,N=espalha(o,n,sem,filtro); rg=np.random.default_rng(sem+9)
    if fora is not None: k=~fora(P,N); P,N=P[k],N[k]
    G=P[rg.permutation(len(P))[:max(1,len(P)//tufo)]]; kd=cKDTree(P); gi=kd.query(G)[1]; pg=[]
    def via(p,nn,L,des):
        lv=levanta(p) if callable(levanta) else levanta; d=junta_dir(np.array(campo(p,nn),float),nn)+des; dd=junta_dir(d*(1-lv)+nn*lv,nn,0); q=[p-nn*raiz]
        for k in range(seg): q.append(q[-1]+dd*L/seg); dd=dd+junta_dir(d,nn)*.45-nn*lv*.25+np.array([0,0,-cai]); dd/=np.linalg.norm(dd)
        return np.array(q)
    f=lambda x,p:float(x(p) if callable(x) else x)
    for i in gi: pg.append(via(P[i],N[i],f(comp,P[i])*rg.uniform(.95,1.25),rg.normal(size=3)*.12))
    pg=np.array(pg); vz=cKDTree(P[gi]).query(P)[1]; t=np.linspace(0,1,seg+1)[:,None]**1.3
    for p,nn,g in zip(P,N,vz):
        q=via(p,nn,f(comp,p)*rg.uniform(.7,1.1),rg.normal(size=3)*.10); d=pg[g][-1]-q[-1]; m=np.linalg.norm(d); d*=min(1,f(comp,p)*.55/(m+1e-9)); q=q+d*junta*t; w=f(larg,p)*rg.uniform(.75,1.25); FIOS.fita(q,np.linspace(1.,.55,seg+1)*w,nn+rg.normal(size=3)*.09,8,cor(p,rg),peso,ao=(ao0,1),var=var,du=janela(rg,fatia),dv=(.16,1),curva=.25)
def subpelo(o,n,comp,raio,cor,campo,sem=0,filtro=None,levanta=.10,nome='subpelo'):
    """camada curta e densa que só existe na textura: fios de verdade, assados por cima da pele. Devolve o objeto para passar em parte(...,alto=[...])"""
    P,N=espalha(o,n,sem,filtro); rg=np.random.default_rng(sem+3); L=np.array([comp(p) if callable(comp) else comp for p in P])*rg.uniform(.7,1.2,len(P)); D=np.array([junta_dir(np.array(campo(p,nn),float),nn) for p,nn in zip(P,N)])+rg.normal(size=P.shape)*.16; D/=np.linalg.norm(D,axis=1)[:,None]; S_=np.cross(D,N); S_/=np.linalg.norm(S_,axis=1)[:,None]+1e-9
    V_=[]; al=(0,.45,.8,1.); wd=(.8,1.,.7,.05); r=raio*rg.uniform(.7,1.3,len(P))[:,None]
    for a,w in zip(al,wd): c_=P+D*(L*a)[:,None]+N*(levanta*L*(a*(1.6-a)))[:,None]; V_+= [c_-S_*r*w,c_+N*r*w*.8,c_+S_*r*w]
    V_=np.stack(V_,1); m=len(P); K=np.array([cor(p,rg) for p in P]); K=K*rg.uniform(.65,1.3,(m,1)); K=np.repeat(K[:,None],12,1)*np.repeat(np.array([.45,.85,1.1,1.25]),3)[None,:,None]
    f=[]; q=[(3*j+i,3*j+i+1,3*j+i+4,3*j+i+3) for j in range(3) for i in range(2)]; F_=(np.array(q)[None]+np.arange(m)[:,None,None]*12).reshape(-1,4); me=bpy.data.meshes.new(nome); me.from_pydata(V_.reshape(-1,3),[],F_.tolist()); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); s=O.new(nome,me); sc.collection.objects.link(s); return pinta(s,K.reshape(-1,3),.8)
def pontos_raiz(casco,n,sem,filtro=None):
    """raízes bem espalhadas (as mais afastadas entre muitas)"""
    P,N=espalha(casco,n*7,sem,filtro); kd=cKDTree(P); viva=np.ones(len(P),bool); r=np.sqrt(sum(p.area for p in casco.data.polygons)/n)*.73; S_=[]
    for i in np.random.default_rng(sem).permutation(len(P)):
        if viva[i]: S_.append(i); viva[kd.query_ball_point(P[i],r)]=False
    return P,N,np.array(S_)
def cabelo_mechas(c,casco,guias,por,L,rps,obst,larg=.012,sem=2,risca=0.,zc=.04,tras=.7,lado=.55,folga=.004,vol=.010,onda=(.010,.17),frente=0.,seg=11,raio=.012,junta=.75,peso='cabelo',cai=1.,avulsos=.10,campo=None,filtro=None,fatia=2,id=7,cola=.4,ao0=.45,abre=.9,afina=.30):
    """cabelo comprido em mechas: cada guia nasce no couro, segue o campo, ganha onda própria e junta 'por' cartões que se fecham na ponta. onda=(amplitude, comprimento de onda) em metros. avulsos: fração de fios soltos bem finos"""
    rg=np.random.default_rng(sem); P,N,gi=pontos_raiz(casco,guias,sem,filtro); kdp=cKDTree(P); ce=np.array([0,c.co[1]+.095*c.e]); z0=c.co[2]; fa=ruido(P*np.array([1,1,.3]),22,sem+4,2)*4
    for i in gi:
        p,nn=P[i],N[i]; q=c.q(p[None])[0]; s=np.sign(p[0]-risca) or 1; l=(L(q) if callable(L) else L)*rg.uniform(.86,1.10); fr=rg.random()<frente and q[2]>-.10
        def cp(P_,d,t):
            if campo: return np.array(campo(P_,d,t,s,fr))*.6+d*.4
            z=P_[2]-z0; o_=np.array([P_[0],P_[1]-ce[1],0]); o_/=np.linalg.norm(o_)+1e-9; fren=P_[1]<ce[1]-.015
            if z>zc: w=np.array([s*lado*(1 if fren else .15),tras*(.35 if fr else 1),.05 if fren else -.8])
            else: w=np.array([o_[0]*.05,(.08 if not fr else -.10)*(P_[1]<ce[1]+.03),-cai])
            if P_[1]<ce[1]-.02 and z<.0: w=w+np.array([s*abre*max(0,.066-abs(P_[0]-risca))/.066,0,0])
            return d*.45+w*.55
        n_=seg*3; h_=l/n_; pp=p.copy(); d=np.array([s*.2,.8*tras,.25]) if not campo else np.array(campo(p,nn,0,s,fr),float); d/=np.linalg.norm(d); pts=[p-nn*.002]; NN=[nn]; g_=folga+vol*rg.random(); nv=nn
        for k in range(n_):
            d=cp(pp,d,k/n_); d/=np.linalg.norm(d)+1e-9; alto=pp[2]>z0-.01
            if alto and k: d=d-nv*max(0,d@nv)*.95; d/=np.linalg.norm(d)+1e-9
            pp=pp+d*h_; best=None
            for b in obst:
                r=b.find_nearest(Vector(pp),.10)
                if r[0] is None: continue
                no=np.array(r[1]); s2=(pp-np.array(r[0]))@no
                if s2<g_: pp=pp+no*(g_-s2); d=d-no*min(0,d@no)*.9
                elif alto and s2<.05: pp=pp-no*(s2-g_)*cola
                if best is None or r[3]<best[0]: best=(r[3],no)
            if best is not None: nv=nv*.6+best[1]*.4; nv/=np.linalg.norm(nv)+1e-9
            pts.append(pp.copy()); NN.append(nv)
        pts=np.array(pts); NN=np.array(NN)
        for _ in range(12): pts[1:-1]=(pts[:-2]+2*pts[1:-1]+pts[2:])/4; NN[1:-1]=(NN[:-2]+2*NN[1:-1]+NN[2:])/4
        s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]; tt=s_/s_[-1]; T_=np.gradient(pts,axis=0); T_/=np.linalg.norm(T_,axis=1)[:,None]+1e-9; B=np.cross(T_,NN); B/=np.linalg.norm(B,axis=1)[:,None]+1e-9; NN=np.cross(B,T_); am=onda[0]*np.clip(s_/.16,0,1)**1.2*rg.uniform(.7,1.25); ph=fa[i]+rg.normal()*.35; lo=onda[1]*rg.uniform(.85,1.15); w_=2*pi*s_/lo*(1+.25*tt)+ph
        pts=pts+B*(am*(S(w_)-S(ph)*(1-tt)))[:,None]+NN*(am*.55*(1+C(w_)))[:,None]
        for b in obst: # a onda não entra no corpo
            for k in range(1,len(pts)):
                h=b.find_nearest(Vector(pts[k]),.06)
                if h[0] is not None:
                    n_=np.array(h[1]); s2=(pts[k]-np.array(h[0]))@n_
                    if s2<folga: pts[k]+=n_*(folga-s2)
        for _ in range(2): pts[1:-1]=(pts[:-2]+2*pts[1:-1]+pts[2:])/4
        viz=kdp.query(p,por*3)[1]; viz=[i,*rg.permutation(viz[1:])[:por-1]]; tq=np.linspace(0,1,seg+1); R_=lambda A,t:np.stack([np.interp(t,tt,A[:,k]) for k in range(3)],1); rp=rps[rg.integers(len(rps))]
        for j,v in enumerate(viz):
            solto=rg.random()<avulsos; cp_=tq*rg.uniform(.78,1.0); x=R_(pts,cp_); n_=R_(NN,cp_); b_=R_(B,cp_); of=P[v]-p; fe=(1-tq)[:,None]**.8*(1-junta)+junta*(1-tq)[:,None]**2.2; a=rg.uniform(0,6.3); r_=raio*rg.uniform(.2,1)*(1-.75*tq)*np.clip(tq*5,0,1); lt=S(a+tq*rg.uniform(1,3))
            x=x+of*fe+b_*(r_*lt)[:,None]+n_*(r_*.6*C(a+tq*2))[:,None]; w=larg*rg.uniform(.7,1.25)
            if solto: x=x+(b_*rg.normal()+n_*abs(rg.normal())*.9)*(tq[:,None]**1.4)*.020; w*=.45
            W=w*np.interp(tq,[0,.15,.6,1],[.75,1,.85,afina]); FIOS.fita(x,W,n_+b_*(lt*.55)[:,None],id,rp if rg.random()<.75 else rps[rg.integers(len(rps))],peso,ao=(ao0,1),curva=.35,du=janela(rg,3 if solto else fatia),var=.45)
def cabelo_curto(c,casco,n,L,rps,obst,campo,larg=.009,sem=2,seg=4,folga=.0025,vol=.010,id=7,filtro=None,levanta=.35,tufo=6,junta=.5,peso='head',afina=.25,fatia=2,cola=.25,ao0=.45,var=.45):
    """cabelo curto penteado: fios que seguem campo(p,n,t,s) com altura (vol) e se juntam em mechas"""
    P,N=espalha(casco,n,sem,filtro); rg=np.random.default_rng(sem+1); kg=rg.permutation(len(P))[:max(1,n//tufo)]; vz=cKDTree(P[kg]).query(P)[1]; V_=[]
    alt=vol*(.4+.6*rg.random(len(kg))); el=rg.uniform(.85,1.2,len(kg)); ds=rg.normal(size=(len(kg),3))*.22
    for i,(p,nn) in enumerate(zip(P,N)):
        g=vz[i]; l=(L(c.q(p[None])[0]) if callable(L) else L)*el[g]*rg.uniform(.8,1.1); d0=junta_dir(np.array(campo(p,nn,0)),nn)*(1-levanta)+nn*levanta+ds[g]; pts,NN=anda(p-nn*.001,d0,l,seg,lambda P_,d,t:d*.45+(np.array(campo(P_,nn,t))+ds[g])*.55,obst,folga+alt[g]*rg.uniform(.5,1.),cola); V_.append((pts,NN,g,p))
    M=np.zeros((len(kg),seg+1,3)); ct=np.zeros(len(kg)); 
    for pts,_,g,_ in V_: M[g]+=pts; ct[g]+=1
    M/=np.maximum(ct,1)[:,None,None]; t=np.linspace(0,1,seg+1)[:,None]**1.4
    for pts,NN,g,p in V_: q=pts+(M[g]-pts)*junta*t; w=larg*rg.uniform(.7,1.25); FIOS.fita(q,w*np.interp(t[:,0],[0,.3,1],[.8,1,afina]),NN+rg.normal(size=3)*.10,id,rps[(g*7+int(rg.random()<.25))%len(rps)],peso,ao=(ao0,1),curva=.3,du=janela(rg,fatia),var=var)
def fio(p,d,nn,L,w,rp,curva=(0,0,0),id=7,seg=3,ao=(.85,1),peso='head',var=.3):
    """um fio só, sólido e em ponta: sobrancelha, cílio, penugem da testa e da nuca"""
    q=[np.array(p,float)]; d=np.array(d,float); d/=np.linalg.norm(d)
    for k in range(seg): q.append(q[-1]+d*L/seg); d=d+np.array(curva)/seg; d/=np.linalg.norm(d)
    FIOS.fita(q,w*np.interp(np.linspace(0,1,seg+1),[0,.35,1],[.7,1,.12]),nn,id,rp,peso,ao=ao,du=(.52,.58),dv=(.12,.30),var=var)
def _sob(c,alt,arco,x0,x1,queda): return lambda u:((x0+(x1-x0)*u)*c.e,(alt+arco*S(min(1,u*1.3)*pi*.62)-queda*max(0,u-.6)/.4)*c.e)
class Sobrancelha:
    """fios um a um sobre uma sombra pintada na pele. tinge(q,k) escurece a pele; fios(rst,rp) põe os pelos. esq: desvio do lado esquerdo dela (assimetria)"""
    def __init__(s,c,alt=.0165,arco=.0062,x0=.012,x1=.053,queda=.007,alt_l=.0035,cor=(.05,.04,.035),forca=.6,esq=(0,0),fina=.5): s.c=c; s.k=(alt,arco,x0,x1,queda); s.h=alt_l; s.cor=np.array(cor); s.f=forca; s.esq=esq; s.fina=fina
    def curva(s,l): a,b,x0,x1,q=s.k; return _sob(s.c,a+(s.esq[0] if l>0 else 0),b+(s.esq[1] if l>0 else 0),x0,x1,q)
    def larg(s,u): return s.h*np.interp(u,[0,.12,.45,.8,1],[.55,1.,.95,s.fina,.18])
    def tinge(s,q,k):
        for l in (1,-1):
            g=s.curva(l); U=np.linspace(0,1,30); Y=np.array([g(u) for u in U]); x=q[:,0]*l; u=np.clip((x-Y[0,0])/(Y[-1,0]-Y[0,0]),-.05,1.05); y=np.interp(x,Y[:,0],Y[:,1]); h=s.larg(np.clip(u,0,1))*s.c.e; m=np.exp(-((q[:,1]-y)/(h*.62+1e-5))**2)*sm(-.05,.08,u)*sm(1.04,.92,u)*(q[:,2]>-.05)*(x>0)*s.f*(.8+.35*ruido(q*np.array([1,.35,1]),900,3,1)); k=k*(1-np.clip(m,0,1)[:,None])+s.cor*np.clip(m,0,1)[:,None]
        return k
    def fios(s,rst,rp,n=110,comp=.0085,w=.00095,sem=7,ang0=0,falha=0.):
        c=s.c; b=bvh(rst); rg=np.random.default_rng(sem)
        for l in (1,-1):
            g=s.curva(l)
            for i in range(n):
                u=((i+rg.random())/n)**.92; x,y=g(u); v=rg.uniform(-1,1); y+=v*s.larg(u)*c.e*.85; x+=rg.normal()*.0008
                if rg.random()<falha: continue
                h=b.ray_cast(Vector((c.co[0]+l*x,-1,c.co[2]+y)),Vector((0,1,0)))
                if not h[0]: continue
                nn=np.array(h[1]); a=np.radians(np.interp(u,[0,.15,.5,1],[78,48,16,-22])-v*np.interp(u,[0,.3,1],[4,20,14])+ang0+rg.normal()*7); d=junta_dir(np.array([l*C(a),0,S(a)]),nn); fio(np.array(h[0])-nn*.0005,d+nn*.22,nn,comp*c.e*np.interp(u,[0,.2,.6,1],[.8,1.05,1,.7])*rg.uniform(.75,1.2),w*rg.uniform(.7,1.2),rp,-nn*.45+np.array([l*.25,0,-.15]),id=7)
def cilios_fio(c,rst,rp,comp=.0080,n=34,w=.0009,baixo=.4,ang=0.):
    """cílios um a um na borda das pálpebras, mais longos por fora"""
    P=c.P; nb=np.unique(np.concatenate([c.F[k] for k in c.body])); rg=np.random.default_rng(3)
    for e,(s,lado) in enumerate(((1,'left'),(-1,'right'))):
        m=c.alvo(f'expression/units/caucasian/eye-{lado}-closure')[nb]; m/=m.max(); q=P[nb]-c.olho[e]; k=np.where((m>.62)&(np.abs(q[:,0])<.022*c.e)&(-q[:,1]>0))[0]
        if len(k)<6: continue
        x=q[k,0]; f=np.polyfit(x,q[k,2],3); g=np.polyfit(x,-q[k,1],3)
        for i in range(n):
            u=(i+rg.random())/n; xx=x.min()+(x.max()-x.min())*u; fo=(u*2-1)*s; p=c.olho[e]+np.array([xx,-np.polyval(g,xx)-.0004,np.polyval(f,xx)]); d=np.array([s*fo*.62+rg.normal()*.10,-.85,.10+ang]); fio(p,d,np.array([0,-.35,1.]),comp*c.e*(.72+.38*max(0,fo))*rg.uniform(.8,1.1),w,rp,(s*fo*.2,.0,1.1),seg=2,ao=(.9,1))

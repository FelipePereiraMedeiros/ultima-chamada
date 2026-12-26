from roupa import *
pi=np.pi
import opera
from opera import Peca, ORO, MAD
J0=lambda n,k='h': B[n][k].copy()
def fora(p,n0):
    # garante faces para fora: volume com sinal
    VV=np.array(p.V); v=0
    for q in p.F[n0:]:
        a=VV[q[0]]-VV[p.F[n0][0]]
        for i in range(1,len(q)-1): v+=np.dot(a,np.cross(VV[q[i]]-VV[p.F[n0][0]],VV[q[i+1]]-VV[p.F[n0][0]]))
    print('volume',round(v/6e-6,1)); 
    if v<0: p.F[n0:]=[q[::-1] for q in p.F[n0:]]
_tubo=Peca.tubo
def tubo(self,pts,*a,**k):
    n0=len(self.F); _tubo(self,pts,*a,**k); VV=np.array(self.V); pt=np.array(pts); d=0
    for q in self.F[n0:]:
        c=VV[list(q)].mean(0); n=np.cross(VV[q[1]]-VV[q[0]],VV[q[2]]-VV[q[1]]); d+=np.dot(n,c-pt[np.argmin(np.linalg.norm(pt-c,axis=1))])
    if d<0: self.F[n0:]=[q[::-1] for q in self.F[n0:]]
Peca.tubo=tubo
def mao(s,nome):
    q=1 if s=='L' else -1; f2,f5,w=J0(f'finger2-1.{s}'),J0(f'finger5-1.{s}'),J0(f'wrist.{s}'); d=(f2+f5)/2-w; d/=np.linalg.norm(d); lad=f2-f5; lad/=np.linalg.norm(lad); n=np.cross(d,lad)*(1 if s=='R' else -1); n/=np.linalg.norm(n)
    # n deve sair do dorso; o polegar fica do lado da palma
    th=J0(f'finger1-3.{s}')-w; n=n if np.dot(n,th)<0 else -n; pz={}
    for f in range(2,6):
        for j,a in ((1,58),(2,84),(3,46)):
            b=f'finger{f}-{j}.{s}'; dr=J0(b,'t')-J0(b); dr/=np.linalg.norm(dr); ax=np.cross(dr,-n); ax/=np.linalg.norm(ax); pz[b]=[(tuple(ax),a+(f-2)*(2 if j==1 else 0)-(8 if f==5 and j==2 else 0))]
    t1,t2,t3=(f'finger1-{j}.{s}' for j in (1,2,3)); dt=J0(t2)-J0(t1); dt/=np.linalg.norm(dt); a1=np.cross(dt,-n); a1/=np.linalg.norm(a1); pz[t1]=[(tuple(a1),20),(tuple(d),q*26*(1))]; 
    for b,a in ((t2,22),(t3,38)): dr=J0(b,'t')-J0(b); dr/=np.linalg.norm(dr); ax=np.cross(dr,-lad); ax/=np.linalg.norm(ax); pz[b]=[(tuple(ax),a)]
    # pega de verdade: o eixo do cabo encosta na palma e cada falange fica tangente a ele
    from scipy.optimize import minimize
    def rot(ax,g): ax=np.asarray(ax)/np.linalg.norm(ax); g=np.radians(g); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+np.sin(g)*K+(1-np.cos(g))*K@K
    H={b:(J0(b),J0(b,'t')) for f in range(1,6) for j in (1,2,3) for b in [f'finger{f}-{j}.{s}']}; RC=.0125 if s=='L' else .0145; ESP=(.0092,.0084,.0074); U=.1
    mcp=[J0(f'finger{f}-1.{s}') for f in range(2,6)]; ex=(mcp[0]-mcp[3]); ex=ex/np.linalg.norm(ex)+d*.16; ex/=np.linalg.norm(ex); dn=n-ex*np.dot(n,ex); dn/=np.linalg.norm(dn); c0=np.mean(mcp,0)-dn*(RC+.0150)/U-d*(.017)/U
    dist=lambda P_:np.linalg.norm((P_-c0)-ex*np.dot(P_-c0,ex))*U
    def cadeia(f,angs,axs):
        M=np.eye(3); p_=H[f'finger{f}-1.{s}'][0]; out=[]
        for j in (1,2,3):
            h,t=H[f'finger{f}-{j}.{s}']
            for ax,g in zip(axs[j-1],angs[j-1]): M=M@rot(ax,g)
            q_=p_+M@(t-h); out.append((p_,q_)); p_=q_
        return out
    for f in range(2,6):
        axs=[[pz[f'finger{f}-{j}.{s}'][0][0]] for j in (1,2,3)]; an=[[0],[0],[0]]
        for j in range(3):
            best=None
            for g in np.arange(8,112,1.):
                an[j]=[g]; P0,P1=cadeia(f,an,axs)[j]; dm=min(dist(P0+(P1-P0)*u) for u in np.linspace(.15,1,9)); e_=abs(dm-RC-ESP[j]); 
                if best is None or e_<best[0]-1e-5: best=(e_,g)
                if dm<RC+ESP[j]-.0004 and g>30: break
            an[j]=[best[1]]
        for j in (1,2,3): pz[f'finger{f}-{j}.{s}']=[(axs[j-1][0],an[j-1][0])]
        print(nome,f,'dobra',[a_[0] for a_ in an],'erro mm',[round((min(dist(P0+(P1-P0)*u) for u in np.linspace(0,1,9))-RC-ESP[j])*1000,1) for j,(P0,P1) in enumerate(cadeia(f,an,axs))])
    axT=[[tuple(a1),tuple(d)],[pz[t2][0][0]],[pz[t3][0][0]]]; ind=cadeia(2,[[pz[f'finger2-{j}.{s}'][0][1]] for j in (1,2,3)],[[pz[f'finger2-{j}.{s}'][0][0]] for j in (1,2,3)])
    def seg(P0,P1,Q0,Q1): return min(np.linalg.norm((P0+(P1-P0)*u)-(Q0+(Q1-Q0)*v_)) for u in np.linspace(0,1,6) for v_ in np.linspace(0,1,6))*U
    def custo(x):
        c_=cadeia(1,[[x[0],x[1]],[x[2]],[x[3]]],axT); m2,m3=(c_[1][0]+c_[1][1])/2,(c_[2][0]+c_[2][1])/2; r=(dist(m3)-RC-.0105)**2*3e6+(dist(c_[2][1])-RC-.011)**2*3e6+(max(0,RC+.012-dist(m2)))**2*3e6
        for a_ in c_[1:]:
            for b_ in ind: r+=max(0,.0185-seg(*a_,*b_))**2*2e6
        z3=np.dot(m3-c0,ex)-np.dot(mcp[0]-c0,ex); lado=np.dot(c_[2][1]-c0,dn)*U; return r+(z3*U-.004)**2*1.5e5+max(0,lado+.012)**2*4e5+(x[0]**2+x[1]**2)*2e-3+(min(0,x[2])**2+min(0,x[3])**2)*.5+max(0,x[2]-60)**2*.1+max(0,x[3]-75)**2*.1
    bx=min((minimize(custo,x0,method='Nelder-Mead',options=dict(maxiter=500,xatol=.2,fatol=1e-3)) for x0 in ([20,q*26,22,38],[40,-q*20,20,30],[-15,q*10,30,30],[10,-q*40,25,40])),key=lambda r:r.fun); print(nome,'polegar',bx.x.round(),round(bx.fun,2)); pz[t1]=[(tuple(a1),bx.x[0]),(tuple(d),bx.x[1])]; pz[t2]=[(axT[1][0],bx.x[2])]; pz[t3]=[(axT[2][0],bx.x[3])]
    Z,Mx=posar(V,B,W,pz); X=Z*.1; eixo=ex.copy(); o=c0*.1; o=o+eixo*np.dot(np.mean(mcp,0)*.1-o,eixo); ctr=np.array([o]*4)
    braco_=-(d-eixo*np.dot(d,eixo)); braco_/=np.linalg.norm(braco_); lat=np.cross(eixo,braco_); R_=np.array([lat,braco_,eixo]); T_=lambda A:(np.asarray(A)-o)@R_.T
    X=T_(X); ks=[k for k in body if min(sm[F[k]])>.02 and C(k)[0]*(1 if s=='L' else -1)>0]; m=malha('m',X,[tuple(F[k])[::-1] for k in ks]); mod(m,'SUBSURF',levels=1); aplica(m); infla(m,.0012,4); c=co(m); c+=nor(m)*(.0006*np.sin(c@np.array([310,190,260]))*np.sin(c@np.array([-150,330,120])))[:,None]
    p=Peca(nome); p.add(c,[tuple(f.vertices) for f in m.data.polygons],'luva',None,True); fora(p,0)
    e,wr=T_(J0(f'lowerarm01.{s}')*.1),T_(w*.1); dx=wr-e; L=np.linalg.norm(dx); dx/=L; a=np.cross(dx,[0,0,1.]); a/=np.linalg.norm(a); b=np.cross(dx,a); print(nome,'braço',e.round(3),wr.round(3),'raio dedos',np.linalg.norm(ctr-o-np.outer((ctr-o)@eixo,eixo),axis=1).round(3))
    P_=lambda t,r,l:tuple(wr-dx*l+(np.cos(t)*a+np.sin(t)*b)*r)
    # cano da luva, costura, manga com pregas e punho virado com galão
    p.grade(lambda u,v:P_(u*2*pi,.0430+.004*v+.0010*np.sin(u*2*pi*3+v*9)+.0012*np.sin(v*26),.022+.052*v),40,8,'luva',vira=True); p.tubo([P_(t,.0475,.072) for t in np.linspace(0,2*pi,40)],.0022,'couroesp',6)
    pi_=np.pi; mg=lambda u,v:P_(u*2*pi_,.050+.016*v+(.0062*np.sin(v*31+2.4*np.sin(u*2*pi_+1))+.0055*np.sin(v*17-3*np.sin(u*2*pi_*2))+.0022*np.sin(v*58+4*np.sin(u*2*pi_+2)))*np.minimum(1,v*5),.045+.33*v); p.grade(mg,46,56,'pano',vira=True); p.grade(lambda u,v:P_(u*2*pi_,.0560-.0110*v,.043+.007*v),56,3,'pano')
    p.grade(lambda u,v:P_(u*2*pi_,[.0555,.0575,.0595,.0610,.0600,.052][int(round(v*5))],[.041,.044,.075,.108,.112,.113][int(round(v*5))]),56,5,'punho',vira=True); 
    for l,r in ((.050,.0588),(.104,.0616)): p.tubo([P_(t,r,l) for t in np.linspace(0,2*pi_,60)],.0021,'couroesp',6)
    for k in range(3): t=2.2+k*.42; cc=np.array(P_(t,.0612,.078)); n_=(np.cos(t)*a+np.sin(t)*b); p.grade(lambda u,v:tuple(cc+n_*.004*np.sin(v*pi_/2)+(np.cos(u*2*pi_)*dx+np.sin(u*2*pi_)*np.cross(n_,dx))*.0075*np.cos(v*pi_/2)),14,5,ORO)
    p.fim(alc=.12)
wg={n for n in W if n.startswith(('wrist','finger','metacarpal','lowerarm02'))}; sm=np.zeros(len(V))
for n in wg:
    if W[n]: a_=np.array(W[n]); sm[a_[:,0].astype(int)]+=a_[:,1]
mao('L','mao_d'); mao('R','mao_e')  # a base (lat,braço,eixo) é espelhada: L vira a mão direita
p=Peca('tocha'); rn=np.random.default_rng(4); p.grade(lambda u,v:(lambda r:(np.cos(u*2*np.pi)*r,np.sin(u*2*np.pi)*r,-.30+.62*v))(.0138+.0014*np.sin(v*7)+.0009*np.sin(u*2*np.pi*5+v*11)+.0006*np.sin(u*2*np.pi*13)),40,30,'nogueira')
for z in (.17,.31): p.torno([(.019,z),(.026,z+.003),(.0265,z+.016),(.019,z+.019)],0,0,'ferro',24)
p.grade(lambda u,v:(lambda r:(np.cos(u*2*np.pi)*r,np.sin(u*2*np.pi)*r,.33+.13*v))(.012+.036*np.sin(np.pi*min(1,.12+v*.8))**.6+.0035*np.sin(v*44+u*2*np.pi)+.003*np.sin(u*2*np.pi*7+v*23)),44,40,'estopa')
for k in range(6):
    t=k*np.pi/3; q=[(np.cos(t)*r,np.sin(t)*r,z) for r,z in ((.022,.32),(.040,.335),(.054,.375),(.057,.42),(.062,.465),(.070,.482))]; p.tubo(q,[.0045,.0045,.004,.004,.0035,.002],'ferro',7)
for z,r in ((.375,.0545),(.43,.0585)): p.tubo([(np.cos(t)*r,np.sin(t)*r,z) for t in np.linspace(0,2*np.pi,34)],.0038,'ferro',7)
for k in range(4): p.torno([(.0138,-.09+k*.03),(.0148,-.085+k*.03),(.0148,-.066+k*.03),(.0138,-.062+k*.03)],0,0,'luva',20)
p.fim(alc=.1)

# espada: lâmina com canal e gume, guarda curva dourada com pontas de aço, safira, punho de couro com arame
p=Peca('espada'); LB=.80; z0=.078; larg=lambda t:(.0265-.0085*t)*(1 if t<.86 else np.sqrt(max(0,1-((t-.86)/.14)**1.7)))
sec=[(-1,.00),(-.985,.045),(-.72,.72),(-.70,.75),(-.42,1.0),(-.37,1.0),(-.31,.70),(-.18,.52),(0,.47),(.18,.52),(.31,.70),(.37,1.0),(.42,1.0),(.70,.75),(.72,.72),(.985,.045),(1,0)]
def lam(lado):
    n=len(sec)-1
    def f(u,v):
        y,h=sec[int(round(u*n))]; w=larg(v); e=.0036*(1-.42*v)*min(1,w/.012); k=np.clip((v-.68)/.08,0,1); hh=(1-abs(y))**.8 if abs(y)>.4 else 1.; h=h*(1-k)+k*min(1,(1-abs(y))*1.25+.02*(abs(y)<1)); den=0
        if .06<v<.9 and abs(y)>.985: den=.0004*max(0,np.sin(v*190)*np.sin(v*77+1.3)-.80)*5
        return (lado*h*e,y*w-np.sign(y)*den,z0+LB*v)
    return f
p.grade(lam(1),len(sec)-1,190,'aco'); p.grade(lam(-1),len(sec)-1,190,'aco',vira=True)
gq=lambda t:(0,t*.098,.066+.030*abs(t)**2.2); ts=np.linspace(-1,1,41); p.tubo([gq(t) for t in ts],[.0056+.0022*abs(np.sin(abs(t)*np.pi*2.2+.4))*(1-abs(t))+.0012*(abs(t)>.93) for t in ts],ORO,14)
for q in (-1,1):
    c0=np.array(gq(q)); dr=np.array(gq(q))-np.array(gq(q*.95)); dr/=np.linalg.norm(dr); a_=np.array([1.,0,0]); b_=np.cross(dr,a_)
    p.grade(lambda u,v:tuple(c0+dr*np.interp(v*4,range(5),[-.004,.0,.008,.012,.034])+(np.cos(u*2*pi)*a_*.8+np.sin(u*2*pi)*b_)*np.interp(v*4,range(5),[.004,.0072,.0074,.0088,.0002])),4,4,'aco',liso=False)
p.grade(lambda u,v:(lambda r:(np.sign(np.cos(u*2*pi))*abs(np.cos(u*2*pi))**.55*r*.0125,np.sign(np.sin(u*2*pi))*abs(np.sin(u*2*pi))**.55*r*.0205,np.interp(v*7,range(8),[.053,.055,.057,.075,.079,.083,.085,.085])))(np.interp(v*7,range(8),[.70,1,.96,.96,1.03,.98,.86,.4])),48,7,ORO)
for q in (-1,1):
    p.grade(lambda u,v:(q*(.0118+.0028*v),np.cos(u*2*pi)*(.0112-.002*v),.0675+np.sin(u*2*pi)*(.0112-.002*v)),30,2,ORO,vira=q>0); p.grade(lambda u,v:(q*(.0135+.0058*np.interp(v,[0,.6,1],[0,.9,1])),np.cos(u*2*pi)*np.interp(v,[0,.6,1],[.0088,.0058,.0001]),.0675+np.sin(u*2*pi)*np.interp(v,[0,.6,1],[.0088,.0058,.0001])),10,2,'safira',liso=False,vira=q>0)
cb=lambda z:.0118+.0022*np.exp(-((z+.002)/.035)**2)-.0012*np.exp(-((z+.075)/.02)**2)
p.grade(lambda u,v:(lambda z:(lambda r:(np.cos(u*2*pi)*r*.86,np.sin(u*2*pi)*r*1.08,z))(cb(z)+.0011*abs(np.sin((z*62-u)*pi))**.6))(-.092+.147*v),40,120,'couroesp')
hel=lambda q,off:[(lambda z,t:(np.cos(t)*(cb(z)+.0004)*.86,np.sin(t)*(cb(z)+.0004)*1.08,z))(-.092+.147*k/420,2*pi*(62*(-.092+.147*k/420)+off)) for k in range(421)]
p.tubo(hel(1,0),.00075,ORO,5)
for z in (-.094,.052): p.torno([(.0125,z-.003),(.0172,z-.002),(.0178,z),(.0172,z+.002),(.0125,z+.003)],0,0,ORO,30)
p.torno([(.0001,-.143),(.006,-.1425),(.0085,-.139),(.0100,-.136),(.0215,-.130),(.0245,-.120),(.0215,-.110),(.0120,-.103),(.0110,-.099),(.0140,-.096)],0,0,ORO,40)
p.fim(alc=.08)

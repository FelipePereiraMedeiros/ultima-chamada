"""Trilha das cenas finais, toda sintetizada aqui: caixinha de musica, cordas, orgao, vento, sino, passos, brilho.
Cada cena diz os acordes, a melodia e os barulhos com a hora em segundos. python3 trilha.py <cena> -> <cena>.wav"""
import numpy as np, sys, wave
R=44100; PI2=2*np.pi
nota=lambda n:440*2**((n-69)/12)
NM={c:i for i,c in zip((0,2,4,5,7,9,11),'CDEFGAB')}
def N(s): a=NM[s[0]]+(s.count('#')-s[1:].count('b')); return a+12*(int(s[-1])+1)
class Mesa:
    def __init__(s,dur): s.n=int(dur*R); s.e=np.zeros(s.n+R*6); s.d=np.zeros(s.n+R*6); s.rv=np.zeros(s.n+R*6); s.rg=np.random.default_rng(7)
    def poe(s,x,t,g=1.,pan=0.,rev=.3):
        i=int(t*R); x=x[:max(0,len(s.e)-i)]; j=i+len(x); s.e[i:j]+=x*g*np.cos((pan+1)*np.pi/4); s.d[i:j]+=x*g*np.sin((pan+1)*np.pi/4); s.rv[i:j]+=x*g*rev
    def caixinha(s,n,t,g=.16,pan=0.,dur=2.6):
        f=nota(n); k=np.arange(int(dur*R))/R; x=sum(a*np.sin(PI2*f*m*k+p)*np.exp(-k*d) for m,a,d,p in ((1,1,2.2,0),(2.01,.35,3.6,1),(4.07,.22,7,2),(6.3,.10,12,.5),(9.1,.05,22,0))); x[:60]*=np.linspace(0,1,60); x+=s.rg.normal(size=len(k))*np.exp(-k*260)*.25; s.poe(x,t,g,pan,.55)
    def cordas(s,ns,t,dur,g=.055,at=1.2,br=.5):
        k=np.arange(int((dur+1.6)*R))/R; env=np.clip(k/at,0,1)**1.4*np.clip((dur+1.6-k)/1.6,0,1)**1.3
        for i,n in enumerate(ns):
            for v in range(4):
                f=nota(n)*(1+s.rg.normal()*.0022); ph=PI2*np.cumsum(f*(1+.0035*np.sin(PI2*(4.8+.3*v)*k+v)*np.clip(k-.4,0,1)))/R; x=sum(np.sin(ph*m+v)/m**(1.25+.9*(1-br)) for m in range(1,9)); s.poe(x*env,t,g/4/len(ns)**.5,(-.7,.7,-.25,.25)[v]*(.5+.5*i/len(ns)),.5)
    def grave(s,n,t,dur,g=.12): k=np.arange(int(dur*R))/R; f=nota(n); s.poe((np.sin(PI2*f*k)+.35*np.sin(PI2*2*f*k))*np.clip(k/.25,0,1)*np.clip((dur-k)/.8,0,1),t,g,0,.15)
    def sopro(s,t,dur,g=.02,f0=300,f1=900,pan=0.,lento=.13):
        n=int(dur*R); x=s.rg.normal(size=n); F=np.fft.rfft(x); q=np.fft.rfftfreq(n,1/R); F*=np.exp(-((np.log(q+1)-np.log((f0*f1)**.5))/(.5*np.log(f1/f0)))**2); x=np.fft.irfft(F,n); x/=np.abs(x).max()+1e-9; k=np.arange(n)/R; s.poe(x*(.6+.4*np.sin(PI2*lento*k+1))*np.clip(k/1.2,0,1)*np.clip((dur-k)/1.5,0,1),t,g,pan,.3)
    def brilho(s,t,dur=3.,n=40,g=.03,base=84,esc=(0,3,5,7,10,12,15)):
        for i in range(n): u=s.rg.random()**.8; s.caixinha(base+esc[s.rg.integers(len(esc))]+12*(s.rg.random()<.3),t+u*dur,g*(1-.5*u)*s.rg.uniform(.4,1),s.rg.uniform(-.8,.8),1.2)
    def sino(s,t,n=48,g=.10,dur=6.):
        k=np.arange(int(dur*R))/R; f=nota(n); s.poe(sum(a*np.sin(PI2*f*m*k)*np.exp(-k*d) for m,a,d in ((.5,.6,.5),(1,1,.7),(1.19,.6,1.),(1.5,.4,1.3),(2,.55,1.5),(2.74,.3,2.4),(4.1,.15,4.))),t,g,0,.6)
    def passo(s,t,g=.08,pan=0.,f=170): k=np.arange(int(.10*R))/R; s.poe(np.sin(PI2*f*k*(1-1.8*k))*np.exp(-k*55)+s.rg.normal(size=len(k))*np.exp(-k*130)*.35,t,g,pan,.5)
    def fosforo(s,t,g=.05,pan=0.): n=int(.5*R); k=np.arange(n)/R; x=np.diff(s.rg.normal(size=n+1)); s.poe(x*(np.exp(-k*9)*np.clip(k/.03,0,1)),t,g,pan,.3)
    def fogo(s,t,dur,g=.02):
        s.sopro(t,dur,g*.7,90,380,0,.5)
        for _ in range(int(dur*9)): n=int(.02*R); s.poe(s.rg.normal(size=n)*np.exp(-np.arange(n)/R*300),t+s.rg.random()*dur,g*s.rg.uniform(.3,1.6),s.rg.uniform(-.5,.5),.2)
    def coracao(s,t,g=.25): [s.poe(np.sin(PI2*52*(k:=np.arange(int(.25*R))/R)*(1-.8*k))*np.exp(-k*17),t+d,g*a,0,.1) for d,a in ((0,1),(.24,.7))]
    def grava(s,arq,fim=1.5):
        n=len(s.rv); L=int(2.8*R); k=np.arange(L)/R; out=[]
        for seed,x in ((1,s.e),(2,s.d)):
            ir=np.random.default_rng(seed).normal(size=L)*np.exp(-k*2.3); I=np.fft.rfft(ir,n+L); q=np.fft.rfftfreq(n+L,1/R); I*=1/(1+(q/3800)**2); y=np.fft.irfft(np.fft.rfft(s.rv,n+L)*I,n+L)[:n]; out.append(x+y*.030)
        m=np.stack(out,1)[:s.n]; m*=np.clip((s.n-np.arange(s.n))/R/fim,0,1)[:,None]; m=np.tanh(m/np.abs(m).max()*1.25)*.80; w=wave.open(arq,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((m*32767).astype('<i2').tobytes()); w.close()
def dracula():
    m=Mesa(29.2); q=lambda f:(f-1)/24
    m.sopro(0,15,.05,180,600,-.3); m.sopro(0,20,.03,500,1400,.4,.21); m.fogo(0,9,.02)
    m.cordas([N('D2'),N('A2')],0,5.2,.07); m.cordas([N('D3'),N('F3'),N('A3')],1.2,4.2,.045); m.cordas([N('Bb1'),N('F2'),N('D3'),N('G3')],5.0,4.0,.07); m.grave(N('D1'),0,8,.06)
    for t,n in ((.6,'A4'),(1.3,'D5'),(2.0,'C5'),(2.7,'F4'),(5.2,'G4'),(5.9,'Bb4'),(6.6,'A4')): m.caixinha(N(n),t,.05)
    for t in (7.0,8.1,9.0): m.coracao(t,.16)
    m.brilho(q(200),3.6,46,.022,81); m.cordas([N('G2'),N('D3'),N('G3'),N('Bb3')],8.9,3.0,.075,2.2); m.cordas([N('A2'),N('E3'),N('C#4'),N('G4')],11.0,2.0,.075,1.5)
    for i in range(10): m.fosforo(q(318+i*3),.022,(-.5,.5)[i%2])
    # acorda: re maior
    m.cordas([N('D2'),N('A2'),N('F#3'),N('A3'),N('D4')],12.6,4.0,.10,.8,.7); m.cordas([N('B1'),N('F#2'),N('D3'),N('B3'),N('F#4')],16.0,2.4,.10,.9,.7); m.cordas([N('G2'),N('D3'),N('B3'),N('D4')],17.9,2.2,.10,.9,.7)
    for t,n in ((12.6,'F#5'),(13.3,'E5'),(13.7,'D5'),(14.5,'A4'),(15.9,'B4'),(16.6,'D5'),(17.2,'F#5'),(17.9,'E5'),(18.6,'D5')): m.caixinha(N(n),t,.085)
    # anos depois: valsa da menina
    b=.33; T=19.66; ac=(('D3','A3','F#4'),('G2','B3','D4'),('A2','A3','C#4'),('D3','A3','F#4'),('B2','B3','D4'),('G2','B3','D4'),('A2','G3','C#4'),('D3','A3','F#4'),('D2','A3','F#4'))
    for i,(x,y,z) in enumerate(ac): t=T+i*3*b; m.caixinha(N(x),t,.085,-.2); [m.caixinha(N(w),t+k*b,.036,.25) for k in (1,2) for w in (y,z)]; m.cordas([N(x),N(y),N(z)],t,3*b+.3,.055,.35,.6)
    for k,n in enumerate('F#5 . A5 B5 A5 G5 E5 . C#5 D5 . . F#5 . B5 D6 B5 G5 E5 . G5 F#5 . A5 D6'.split()): n!='.' and m.caixinha(N(n),T+k*b,.11,.05)
    for i in range(22): m.passo(q(517+i*4),.05*(1-.3*abs(i-11)/11),.8-i*.07,210+30*(i%2))
    m.fogo(19.6,9.4,.018); m.grava('/tmp/cenas/dracula.wav')
def fantasma():
    m=Mesa(26.8); q=lambda f:(f-1)/24
    def orgao(ns,t,dur,g=.05,claro=.5):
        k=np.arange(int((dur+.25)*R))/R; env=np.clip(k/.05,0,1)*np.clip((dur+.25-k)/.25,0,1)
        for i,n in enumerate(ns): f=nota(n); m.poe(sum(a*np.sin(PI2*f*h*k+h+.25*np.sin(PI2*5.2*k)*(h>2)) for h,a in ((.5,.5),(1,1),(2,.7),(3,.28*claro),(4,.45*claro),(6,.2*claro),(8,.16*claro)))*env,t,g/len(ns)**.5,(i%3-1)*.4,.6)
    def palmas(t,dur,g=.05,den=230,sobe=2.5):
        for _ in range(int(den*dur)):
            x=t+m.rg.random()*dur; 
            if m.rg.random()>min(1,(x-t)/sobe+.05): continue
            n=int(.018*R); c=np.diff(m.rg.normal(size=n+1)); c=np.convolve(c,np.ones(int(m.rg.integers(3,9)))/5,'same'); m.poe(c*np.exp(-np.arange(n)/R*m.rg.uniform(180,420)),x,g*m.rg.uniform(.2,1),m.rg.uniform(-.95,.95),.5)
    # camarim: orgao ao longe e gotas
    orgao([N('D2'),N('A2'),N('D3'),N('F3')],.1,2.3,.040,.25); orgao([N('Bb1'),N('F2'),N('D3'),N('G3')],2.4,2.1,.040,.25); orgao([N('A1'),N('E2'),N('C#3'),N('G3')],4.5,1.5,.045,.3); m.fogo(0,10,.014); m.sopro(0,10,.02,160,500)
    for t,n in ((.5,'D5'),(1.0,'F5'),(1.5,'E5'),(2.5,'D5'),(3.0,'Bb4'),(3.6,'G4'),(4.6,'A4'),(5.2,'C#5')): m.caixinha(N(n),t,.045,.2)
    m.brilho(q(120),3.2,44,.022,81,(0,3,7,10,12,15)); m.grave(N('D1'),4.6,2.5,.08); m.cordas([N('D3'),N('G3'),N('Bb3'),N('D4')],q(141),2.2,.07,1.0); m.cordas([N('C#3'),N('E3'),N('A3'),N('G4')],q(186),1.5,.07,.8)
    m.cordas([N('D2'),N('A2'),N('F#3'),N('D4')],q(212),2.6,.085,.7,.6); [m.caixinha(N(n),t,.07) for t,n in ((8.8,'A4'),(9.1,'D5'),(9.5,'F#5'),(10.1,'E5'),(10.6,'D5'))]; m.passo(q(243),.05,.2,420)
    # a estreia: orquestra e orgao em re maior
    T=q(289); b=.46
    for i,(ns,d) in enumerate(((('D2','A2','F#3','A3','D4'),2),(('G2','D3','B3','D4','G4'),2),(('A2','E3','C#4','E4','A4'),2),(('B2','F#3','D4','F#4','B4'),2),(('G2','D3','B3','G4','B4'),2),(('A2','E3','C#4','G4','A4'),2),(('D2','A2','D3','F#4','A4','D5'),4),(('G2','D3','B3','D4','G4'),2),(('E2','B2','G3','E4','B4'),2),(('A2','E3','C#4','G4'),2),(('D2','A2','D3','F#4','A4'),6))):
        t=T+sum((2,2,2,2,2,2,4,2,2,2,6)[:i])*b; ns=[N(x) for x in ns]; m.cordas(ns,t,d*b+.15,.095,.22,.9); m.grave(ns[0]-12 if ns[0]>36 else ns[0],t,d*b,.10); i<7 and orgao(ns[1:],t,d*b,.030,.7)
    for t,n in zip(np.cumsum([0,1,.5,.5,1,1,1.5,.5,1,1,1,1,1,1,1,1,2,.5,.5,1,1,1,1,1,1,1])-0,'A4 D5 E5 F#5 G5 F#5 E5 C#5 D5 F#5 B5 A5 G5 B5 A5 G5 A5 F#5 D5 B5 A5 G5 E5 F#5 E5 D5'.split()): t_=T+t*b; m.cordas([N(n)],t_,b*1.1,.060,.10,1.); m.caixinha(N(n)+12,t_,.030,.3)
    for f in (300,310,321): m.sino(q(f),84,.018,2.5)
    m.brilho(q(300),2.0,40,.018,86,(0,4,7,11,12,16)); m.sopro(q(296),2.,.04,300,1200,0,.5)
    for i in range(6): m.passo(q(292+i*15),.07,0,140)
    palmas(q(444),8.4,.060,300,2.2); m.grava('/tmp/cenas/fantasma.wav')
if __name__=='__main__': [globals()[c]() for c in sys.argv[1:]]

"""Modula uma voz gravada: mais grave, garganta maior, drive em paralelo e sala. uso: python modula.py entrada saida.mp3 tom_st formante drive sub sala [ini dur]"""
import sys, subprocess, numpy as np, soundfile as sf, parselmouth as pm
from parselmouth.praat import call
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve, resample_poly
TETO=165
def modula(ent, sai, st, fo, drive, sub, sala, ini=0., dur=None):
    subprocess.run(['ffmpeg','-y','-v','error','-ss',str(ini)]+(['-t',str(dur)] if dur else [])+['-i',ent,'-ac','1','-ar','48000','-c:a','pcm_f32le','-af','highpass=f=70,afftdn=nr=14:nf=-42:tn=1','/tmp/e.wav'],check=True)
    w,sr=sf.read('/tmp/e.wav'); w/=abs(w).max(); s=pm.Sound(w,sr); p=s.to_pitch_ac(None,65,15,True,.03,.45,.01,.35,.14,450).selected_array['frequency']; med=np.median(p[p>0]); st=max(st-4.5,min(st,12*np.log2(TETO/med)))     # grito sobe o tom: desce mais, para continuar sendo o mesmo homem
    f=lambda k,o,t:(lambda x:np.pad(x,(0,max(0,len(w)-len(x))))[:len(w)])(call(s,'Change gender',60,450,o,med*2**(k/12),1.0,t).values[0])
    x=f(st,fo,1.); x/=abs(x).max(); F=lambda b,t,y:sosfiltfilt(butter(2,b,t,fs=sr,output='sos'),y)
    env=np.sqrt(np.maximum(F(18,'low',x**2),1e-9)); n=x/(env+.03)                                        # drive igual no fraco e no forte: rouquidao, nao estouro
    up=resample_poly(n*(1.2+2.2*drive),4,1); d=resample_poly(np.tanh(up+.25)-np.tanh(.25),1,4)[:len(x)]*env; d=F([180,3800],'band',d)
    y=x+drive*.55*d
    if sub: z=f(st-12,fo*.97,1.); z=F([45,260],'band',z); y=y+sub*z/abs(z).max()
    y=y+.22*F([90,210],'band',y)-.18*F([350,650],'band',y)+.12*F(5000,'high',y)
    y/=abs(y).max(); r=np.random.default_rng(4); L=int(1.5*sr); t=np.arange(L)/sr; ir=r.normal(size=L)*np.exp(-t*5.2); ir=sosfilt(butter(1,[180,2800],'band',fs=sr,output='sos'),ir); ir[:int(.028*sr)]=0; ir/=np.sqrt((ir**2).sum())
    y=np.pad(y,(0,int(.9*sr))); y=y+sala*fftconvolve(y,ir)[:len(y)]; y[-int(.3*sr):]*=np.linspace(1,0,int(.3*sr)); sf.write('/tmp/s.wav',y/abs(y).max()*.9,sr)
    subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/s.wav','-af','acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,loudnorm=I=-17:TP=-1.5','-ar','44100','-ac','1','-b:a','160k',sai],check=True)
    o=pm.Sound('/tmp/s.wav'); q=o.to_pitch(None,45,350).selected_array['frequency']; h=lambda a:np.nanmean([v for v in call(a,'To Harmonicity (cc)',.01,60,.1,1.).values[0] if v>-100]); print(sai.split('/')[-1],'tom',round(med),'->',round(np.median(q[q>0])),'limpeza dB',round(h(s),1),'->',round(h(o),1),'dur',round(o.duration,1))
if __name__=='__main__': a=sys.argv; modula(a[1],a[2],*map(float,a[3:]))

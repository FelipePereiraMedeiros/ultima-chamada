import sys,json,numpy as np,parselmouth as pm,subprocess,os
from parselmouth.praat import call
from scipy.signal import butter,sosfiltfilt
N=['escolha','inicio','golpe','magia','dano','abate','morte','vitoria']
ESC=dict(conde=([2,3,3,3,2,3,3,2],108),cripta=([3,1,1,3,0,3,2,2],94),nobre=([1,2,1,0,2,3,1,3],128))
def trata(f,alvo,sai):
    s=pm.Sound(f); sr=int(s.sampling_frequency); p=s.to_pitch(None,60,400).selected_array['frequency']; p=p[p>0]; med=np.median(p)
    k=1.12 if 'golpe' in f or 'dano' in f else 1.0; o=call(s,'Change gender',60,400,1.0,min(med,alvo*k),1.0,1.0) if med>alvo*k else s
    w=o.values[0]; e=np.convolve(np.abs(w),np.ones(480)/480,'same'); i=np.where(e>e.max()*.02)[0]; w=w[max(0,i[0]-600):i[-1]+3600]; w[-2400:]*=np.linspace(1,0,2400)
    g=sosfiltfilt(butter(2,[80,220],'band',fs=sr,output='sos'),w); w=w+.35*g; w=w/np.abs(w).max()*.95
    import soundfile as sf; sf.write('/tmp/x.wav',w,sr); subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/x.wav','-af','acompressor=threshold=-20dB:ratio=3:attack=5:release=90,loudnorm=I=-17:TP=-1.5:LRA=7','-ar','44100','-ac','1','-b:a','64k',sai],check=True); return med,len(w)/sr

"""Voz de homem modulada direto para feminina, sem sintese: tom, formante e ar. uso: python femea.py entrada saida.mp3 tom_alvo formante ar sala"""
import sys,subprocess,numpy as np,soundfile as sf,parselmouth as pm
from parselmouth.praat import call
from scipy.signal import butter,sosfiltfilt,fftconvolve
ent,sai=sys.argv[1:3]; alvo,fo,ar,sala=map(float,sys.argv[3:])
w,sr=sf.read(ent); w/=abs(w).max(); s=pm.Sound(w,sr); F=lambda b,t,y:sosfiltfilt(butter(2,b,t,fs=sr,output='sos'),y)
x=call(s,'Change gender',60,450,fo,alvo,.75,1.0).values[0]; x/=abs(x).max()
env=np.sqrt(np.maximum(F(25,'low',x**2),0)); r=np.random.default_rng(2); y=x-.55*F([80,230],'band',x)+.25*F([2500,6000],'band',x)+ar*F([2500,9000],'band',r.normal(size=len(x)))*env
L=int(1.4*sr); ir=r.normal(size=L)*np.exp(-np.arange(L)/sr*5); ir=F([250,4500],'band',ir); ir[:int(.03*sr)]=0; ir/=np.sqrt((ir**2).sum()); y=np.pad(y,(0,int(.9*sr))); y=y+sala*fftconvolve(y,ir)[:len(y)]; sf.write('/tmp/fe.wav',y/abs(y).max()*.85,sr)
subprocess.run(['ffmpeg','-nostdin','-y','-v','error','-i','/tmp/fe.wav','-ar','44100','-b:a','128k',sai],check=True); q=pm.Sound('/tmp/fe.wav').to_pitch().selected_array['frequency']; print(sai,np.median(q[q>0]))

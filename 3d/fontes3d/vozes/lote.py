"""Corta a gravacao corrida nas falas do roteiro e modula cada uma. uso: python lote.py gravacao pasta_saida"""
import sys, os, subprocess, modula as M
B=(-4.5,.88,.7,.12,.07); S=(-4.5,.88,.40,.06,.05); C=(-6.5,.84,1.1,.28,.10)
F=dict(escolha=(1.14,4.73,S,-18),inicio=(6.14,11.07,S,-18),golpe=(12.34,12.92,B,-15),golpe2=(14.19,15.09,B,-15),golpe3=(15.83,16.87,B,-15),magia=(18.35,20.12,B,-16),magia2=(21.94,24.31,B,-17),dano=(26.13,27.46,B,-16),dano2=(28.96,30.83,B,-16),dano3=(32.44,33.60,B,-16),fraco=(35.06,37.10,B,-16),esquiva=(38.86,40.64,B,-16),encontro=(42.25,44.07,S,-17),encontro_helsing=(45.29,48.54,S,-17),encontro_noiva=(49.93,52.66,S,-18),abate=(53.77,56.05,B,-17),abate2=(57.37,59.48,S,-18),monstro=(61.07,62.79,B,-18),lendario=(64.11,66.24,S,-17),nevoa=(67.88,69.79,S,-17),final=(70.84,73.62,S,-17),vitoria=(74.66,78.63,S,-17),supremo=(79.96,81.99,C,-14),morte=(83.37,86.82,C,-18))
if __name__=='__main__':
    os.makedirs(sys.argv[2],exist_ok=True)
    for n,(a,e,t,l) in F.items():
        s=f'{sys.argv[2]}/dracula_{n}.mp3'; M.modula(sys.argv[1],'/tmp/z.mp3',*t,max(0,a-.10),e-a+.32)
        subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/z.mp3','-af',f'afade=t=in:d=0.03,loudnorm=I={l}:TP=-1.5','-ar','44100','-ac','1','-b:a','64k',s],check=True)

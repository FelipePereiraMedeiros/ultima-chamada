"""crânio leve para nichos e ossadas (js/render/cranio.js): malha esculpida em bicho.py, reduzida, com o tom da cavidade em cada vértice"""
from bicho import *
import base64
F=Campo((-.11,-.15,-.20),(.11,.13,.05),.0035); cranio(F,(0,0,0),1.,abre=.0); [F.tubo([(x-.0025,-.071,-.019+.034*C(x*31)),(x+.0025,-.071,-.019+.034*C(x*31))],(.0045,),.001) if False else None for x in ()]
o=F.malha('c',2); alto=copia(o,'alto'); mod(o,'DECIMATE',ratio=620/len(o.data.polygons)); aplica(o); b=bvh(alto); X=co(o); N=nor(o); rg=np.random.default_rng(1); D=rg.normal(size=(60,3)); D/=np.linalg.norm(D,axis=1)[:,None]; t=[]
for x,n in zip(X,N): h=0; q=[un(d+n*1.02) for d in D]; h=sum(1 for d in q if b.ray_cast(Vector(x+n*.004),Vector(d),.09)[0]); t.append(1-h/len(q))
t=np.array(t); Y=J2(X); M=J2(N); den=(np.abs(Y[:,1]+.073)<.0065)*(Y[:,2]>-.03)*(np.abs(Y[:,0])<.034); t=np.clip(t**1.5*(1-.55*den),.03,1); f=np.array([p.vertices[:] for p in o.data.polygons]); P_=np.round(Y*2.05/.35*32767).astype('<i2')
e=lambda a:base64.b64encode(a.tobytes()).decode(); L=dict(P=e(P_),N=e(np.round(M*127).astype('i1')),T=e(np.round(t*255).astype('u1')),I=e(f.astype('<u2'))); arq='/home/claude/ua-arte/3d/js/render/cranio.js'; import re; s=open(arq).read(); s=re.sub(r"malhaB64\('[^']+', '[^']+', '[^']+', '[^']+'","malhaB64('%(P)s', '%(N)s', '%(T)s', '%(I)s'"%L,s); open(arq,'w').write(s); print(len(X),len(f))

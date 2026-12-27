"""carpideira encapuzada de pedra (js/render/carpideira.js): esculpida, reduzida, com o tom das cavidades e a normal do original em cada vértice"""
from bicho import *
import base64
F=Campo((-.52,-.02,-.45),(.52,1.95,.50),.0085)
F.tubo([(0,.0,0),(.0,.35,0),(.01,.80,.0),(.02,1.12,-.01),(.02,1.36,-.02)],(.345,.285,.215,.190,.185),.04,esc=(1,1,1.18)); F.tubo([(-.165,1.40,-.03),(.02,1.45,-.045),(.205,1.40,-.03)],(.095,.110,.095),.07)
F.tubo([(.02,1.45,-.03),(.03,1.60,.02)],(.115,.110),.06); F.elip((.032,1.665,.035),(.135,.165,.160),.05); F.elip((.045,1.76,-.045),(.085,.085,.115),.05); F.tubo([(.03,1.80,.125),(.032,1.74,.185),(.10,1.62,.175),(.105,1.50,.13)],(.026,.030,.028,.03),.03); F.tubo([(.032,1.74,.185),(-.040,1.62,.180),(-.050,1.50,.13)],(.030,.028,.03),.03)
F.elip((.030,1.615,.190),(.070,.115,.105),.015,corta=True); F.elip((.030,1.625,.085),(.060,.086,.066),.01); F.tubo([(.030,1.650,.143),(.030,1.612,.162)],(.010,.014),.012); F.elip((.030,1.562,.120),(.028,.022,.026),.015); [F.elip((.030+s*.026,1.638,.150),(.018,.012,.018),.010,corta=True) for s in (-1,1)]; F.tubo([(.010,1.586,.146),(.050,1.586,.146)],(.006,.006),.006)
# braço esquerdo cruzado, com a manga larga; o direito quebrado no cotovelo
F.tubo([(.215,1.38,-.02),(.285,1.18,.02),(.225,1.02,.12)],(.090,.085,.085),.04); F.tubo([(.235,1.03,.11),(.08,1.08,.215),(-.02,1.14,.215)],(.085,.078,.060),.03); F.tubo([(.17,.99,.15),(.15,.80,.19),(.14,.66,.19)],(.060,.050,.012),.04); F.tubo([(-.02,1.14,.215),(-.085,1.20,.200)],(.034,.030),.012); [F.tubo([(-.080,1.195+.014*(j-1.5),.215),(-.125,1.225+.016*(j-1.5),.205),(-.150,1.225+.014*(j-1.5),.165)],(.012,.011,.008),.006) for j in range(4)]
F.tubo([(-.180,1.38,-.02),(-.255,1.19,.0),(-.275,1.10,.02)],(.090,.082,.080),.04); F.elip((-.285,1.050,.025),(.12,.055,.12),.004,corta=True,rot=(.3,0,.35))
o=F.malha('est',2); a_=lambda X:np.arctan2(X[:,0]-.01,X[:,2]+.02)
def pr(X):
    a=a_(X); y=X[:,1]; b=sm(1.05,.55,y); c_=sm(1.42,1.50,y); return b*(.030*S(a*6+1.6*S(a*2+y*1.5))+.016*S(a*13+2*S(a*3)+y*2))*(.45+.55*sm(.9,.1,y))+(1-b)*(1-c_)*.012*S((y*1.1+.55*np.abs(X[:,0]))*2*pi/.105+2*ruido(X,6,3))+.0045*ruido(X,16,5)-.010*sm(.45,.65,ruido(X,9,8))
desl(o,pr); alto=copia(o,'alto'); mod(o,'DECIMATE',ratio=720/len(o.data.polygons)); aplica(o); b=bvh(alto); NA=nor(alto); from scipy.spatial import cKDTree; ka=cKDTree(co(alto)); X=co(o); N=NA[ka.query(X)[1]]; rg=np.random.default_rng(1); D=rg.normal(size=(60,3)); D/=np.linalg.norm(D,axis=1)[:,None]; t=[]
for x,n in zip(X,N): t.append(1-sum(1 for d in D if b.ray_cast(Vector(x+n*.010),Vector(un(d+n*1.02)),.30)[0])/60)
t=np.clip(np.array(t)**1.4,.06,1); Y=J2(X); M=J2(N); f=np.array([p.vertices[:] for p in o.data.polygons]); E_=2.2; P_=np.round(Y/E_*32767).astype('<i2'); e=lambda a:base64.b64encode(a.tobytes()).decode()
open('/home/claude/ua-arte/3d/js/render/carpideira.js','w').write("/* carpideira de pedra: gerada por fontes3d/gente/estatua_pedra.py; mesmo formato do crânio */\nimport { malhaB64 } from './cranio.js';\nlet g = null;\nexport const carpideira = () => (g ||= malhaB64('%s', '%s', '%s', '%s', 2.2));\n"%(e(P_),e(np.round(M*127).astype('i1')),e(np.round(t*255).astype('u1')),e(f.astype('<u2')))); print(len(X),len(f))

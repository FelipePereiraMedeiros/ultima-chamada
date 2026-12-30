from esculpe import *
luz(1.)
D_='macrodetails/'; c=Corpo('lobisomem',[(D_+'caucasian-male-young',.8),(D_+'caucasian-male-old',.2),(D_+'universal-male-young-maxmuscle-averageweight',.55),(D_+'universal-male-young-maxmuscle-minweight',.45),('armslegs/l-hand-scale-incr',.7),('armslegs/r-hand-scale-incr',.55),('armslegs/l-foot-scale-incr',.6),('armslegs/r-foot-scale-incr',.6),('armslegs/l-hand-fingers-length-incr',.5),('armslegs/r-hand-fingers-length-incr',.2),('torso/torso-vshape-incr',.8),('torso/torso-muscle-dorsi-incr',.8),('torso/torso-muscle-pectoral-incr',.5),('armslegs/l-upperarm-shoulder-muscle-incr',.9),('armslegs/r-upperarm-shoulder-muscle-incr',.9),('armslegs/l-lowerarm-scale-vert-incr',.5),('armslegs/r-lowerarm-scale-vert-incr',.35),('neck/neck-scale-horiz-incr',1.),('neck/neck-scale-depth-incr',1.)],1.90)
e=c.e; zp=c.zp; rg=np.random.default_rng(9); O0=c.co+np.array([0,-.020,-.010]); PT=lambda x,y,z:O0+np.array([x*(1-.10*float(sm(-.03,-.10,y))),y if y>-.02 else -.02+(y+.02)*1.13,z])*e; Ja={s:eixo_braco(c,s) for s in 'LR'}
# ---- cabeça de lobo, esculpida por volumes ----
def tb(pts,r,ach=1.): o=tubo('t',[PT(*p) for p in pts],[a*e for a in r],22); X=co(o); m=np.mean([PT(*p) for p in pts],0); X[:,2]=m[2]+(X[:,2]-m[2])*ach if False else X[:,2]; return setco(o,X)
el=lambda p,r:bola(PT(*p),e,r,32)
V_=[el((0,.085,.020),(.080,.105,.078)),el((0,.010,.018),(.056,.050,.036)),el((.040,.060,-.030),(.046,.066,.050)),el((-.040,.060,-.030),(.046,.066,.050)),tb([(0,.050,-.010),(0,-.010,-.012),(0,-.070,-.026),(0,-.125,-.036),(0,-.152,-.038)],[.060,.050,.0350,.0255,.0195]),
 el((.016,-.115,-.044),(.0135,.047,.0135)),el((-.016,-.115,-.044),(.0135,.047,.0135)),el((0,-.055,.004),(.021,.075,.018)),tb([(0,.090,-.010),(0,.115,-.090),(0,.120,-.190)],[.082,.092,.105]),*[tb([(k*.009,-.022,.0240),(k*.024,-.0245,.0275),(k*.041,-.010,.0285),(k*.052,.010,.0190)],[.0105,.0135,.0130,.007]) for k in (1,-1)],el((.0300,.030,-.058),(.0150,.032,.034)),el((-.0300,.030,-.058),(.0150,.032,.034)),*[tb([(k*.0275,.010,-.050),(k*.0285,-.030,-.053),(k*.0255,-.070,-.055),(k*.0205,-.108,-.0475),(k*.0135,-.138,-.0455)],[.010,.0105,.0100,.0085,.0065]) for k in (1,-1)]]
cb=junte('cabeca',V_); remesh(cb,.0036*e,9); X=co(cb); EY=[PT(s*.0345,-.012,.0105) for s in (1,-1)]; N=nor(cb)
q=(X-O0)/e; ax=np.abs(q[:,0]); d=np.zeros(len(X))
for p in EY: d-=.0105*np.exp(-(np.linalg.norm((X-p)/e*np.array([1,1,1.25]),axis=1)/.0155)**4)
rg_=lambda pts,l,p:p*np.exp(-(linha(ax,q[:,1],suave(np.array(pts)))/l)**2)*(q[:,2]>-.03)
d-=rg_([(.010,-.030),(.017,-.060),(.015,-.095)],.0035,.0022)+rg_([(.018,-.040),(.024,-.070),(.021,-.100)],.0030,.0020)+rg_([(.006,-.010),(.010,-.030),(.004,-.050)],.0030,.0022); 
for i,y0 in enumerate((-.052,-.067,-.082,-.097)): # pregas de rosnado atravessando o dorso do focinho
    l=linha(ax,q[:,1],suave(np.array([(0,y0),(.010,y0+.003),(.020,y0+.012),(.028,y0+.026)]))); d+=(q[:,2]>-.036)*(-.0030*np.exp(-(l/.0026)**2)+.0024*np.exp(-((l-.0060)/.0032)**2))*(1-.12*i)
d-=.0034*np.exp(-((ax-.0065)/.0026)**2)*sm(.006,.018,q[:,2])*sm(.062,.040,q[:,2])*(q[:,1]<.03)   # testa franzida
d+=ruido(X,60,3,3)*.0016; setco(cb,X+N*d[:,None]); X=co(cb); q=(X-O0)/e; ax=np.abs(q[:,0])
# ---- cor da pelagem: dorso escuro, flanco cinza-pardo, ventre e focinho claros, cinza de velho no focinho ----
DOR=np.array([.030,.0275,.0265]); FLA=np.array([.078,.067,.057]); CLA=np.array([.225,.200,.168]); VEL=np.array([.235,.230,.222]); P0,P1=FLA,CLA
def tom_cab(q):
    """0 dorso, 1 claro; e quanto há de cinza de velho"""
    x,y,z=np.abs(q[...,0]),q[...,1],q[...,2]; t=.20+.62*sm(-.005,-.050,z)+.34*sm(.030,.046,x)*sm(-.05,.03,y)*sm(.055,.0,z)*1.-.34*np.exp(-(x/.013)**2)*sm(-.045,.02,z)-.30*sm(.035,.075,z)+.22*np.exp(-(((x-.021)/.0080)**2+((z-.043)/.0075)**2+((y+.008)/.02)**2)); t=t-.62*sm(.055,.105,y)*sm(.075,.035,x); v=sm(-.055,-.120,y)*sm(-.10,-.02,z)*.75+.35*sm(-.03,-.09,y); return np.clip(t,0,1),np.clip(v,0,1)
def cor_tom(t,v=0.): t=np.asarray(t)[...,None]; k=np.where(t<.5,DOR+(FLA-DOR)*t*2,FLA+(CLA-FLA)*(t*2-1)); return k*(1-np.asarray(v)[...,None])+VEL*np.asarray(v)[...,None]
t_,v_=tom_cab(q); k=cor_tom(np.clip(t_+.10*ruido(X,70,2),0,1),v_)*.62
for p in EY: g=np.exp(-(np.linalg.norm((X-p)/e,axis=1)/.0225)**3)[:,None]*.9; k=k*(1-g)+np.array([.012,.009,.008])*g
g=(np.exp(-(np.maximum(0,q[:,2]+.0605-.0050*np.exp(-((q[:,1]+.128)/.026)**2))/.0032)**2)*(q[:,1]<.02))[:,None]; k=k*(1-g)+np.array([.014,.010,.010])*g; pinta(cb,k*(1+.2*ruido(X,90,2)[:,None]),.8)
mj=junte('mandibula',[tb([(0,.045,-.074),(0,-.010,-.092),(0,-.070,-.101),(0,-.116,-.099),(0,-.128,-.096)],[.038,.030,.0215,.0165,.010]),el((0,-.116,-.097),(.016,.016,.011))]); remesh(mj,.0036*e,6); X=co(mj); q=(X-O0)/e; X[:,2]=np.where(q[:,1]<.0,np.minimum(X[:,2],O0[2]+e*(-.086+.0*q[:,1])),X[:,2]); setco(mj,X); liso(mj,3); X=co(mj); N=nor(mj); tp=sm(.4,.8,N[:,2])[:,None]*((X-O0)[:,1]/e<.0)[:,None]; qm=(X-O0)/e; k=cor_tom(np.full(len(X),.85),sm(-.02,-.10,qm[:,1])*.8)*.62; g=(np.exp(-((qm[:,2]+.0885)/.0045)**2)*(qm[:,1]<.03))[:,None]; k=k*(1-g)+np.array([.014,.010,.010])*g; k=k*(1-tp)+np.array([.085,.024,.026])*tp; pinta(mj,k,.7-.45*tp[:,0])
SOBE=.0185
def ergue(o): X=co(o); y=(X[:,1]-O0[1])/e; X[:,2]+=e*(SOBE*sm(.050,.010,y)+.0062*sm(-.030,-.105,y)); return setco(o,X)
ergue(mj)
arc=lambda s,t:(s*np.interp(t,[0,.12,.3,.6,1],[.0025,.0100,.0168,.0205,.0265]),np.interp(t,[0,.12,.3,.6,1],[-.1400,-.1330,-.1140,-.0700,-.0050]))   # arcada de cima: 0 incisivo, 1 fundo
arb=lambda s,t:(s*np.interp(t,[0,.12,.3,.6,1],[.0018,.0072,.0118,.0165,.0235]),np.interp(t,[0,.12,.3,.6,1],[-.1220,-.1160,-.1010,-.0620,-.0030]))
dep=lambda y:sm(-.115,-.030,y)   # escurece para o fundo
def tinge_boca(o,c0,sem,rug=.24): X=co(o); y=(X[:,1]-O0[1])/e; m=ruido(X,170,sem,2); k=np.array(c0)*(1+.30*m)[:,None]; mn=sm(.25,.6,ruido(X,95,sem+3,2))[:,None]*.6; k=k*(1-mn)+np.array([.030,.0085,.009])*mn; k=k*(1-.93*dep(y))[:,None]; return pinta(o,k,rug)
bo=bola(PT(0,-.040,-.0635),e,(.0225,.080,.0125),32); X=co(bo); y=(X[:,1]-O0[1])/e; infla(bo,lambda P:.0009*e*S((P[:,1]-O0[1])/e*900)*(P[:,2]>O0[2]-.070*e)); tinge_boca(bo,(.050,.0135,.0145),1)
gen=[]
for s in (1,-1):
    gen.append(tubo('gen',[PT(*arc(s,t),-.0500-.0015*S(t*40)) for t in np.linspace(0,1,40)],[(.0043-.0008*t+.0007*S(t*75))*e for t in np.linspace(0,1,40)],10)); gen.append(tubo('gen',[PT(*arb(s,t),-.0935+.0012*S(t*38)) for t in np.linspace(0,1,40)],[(.0040-.0006*t+.0006*S(t*70))*e for t in np.linspace(0,1,40)],10))
    ergue(gen[-1]); gen.append(tubo('comis',[PT(s*.0285,.004,-.054),PT(s*.0300,-.006,-.061),PT(s*.0285,-.004,-.068),PT(s*.0250,.004,-.074)],[.004*e,.0052*e,.0052*e,.004*e],10))
ge=tinge_boca(junte('gengivas',gen),(.120,.034,.036),5,.22)
L_=np.array([PT(0,.0,-.083),PT(0,-.035,-.0825),PT(.001,-.065,-.0825),PT(.002,-.090,-.0835),PT(.003,-.106,-.0850)]); L_=suave(L_,8); lg=tubo('lingua',L_,np.interp(np.linspace(0,1,len(L_)),[0,.3,.7,.9,1],[.0150,.0160,.0140,.0110,.004])*e,24); X=co(lg); ix=cKDTree(L_).query(X)[1]; tg=np.gradient(L_,axis=0); tg/=np.linalg.norm(tg,axis=1)[:,None]; la=np.array([1.,0,0]); up=np.cross(la,tg); up*=np.sign(up[:,2:3]+1e-6); up/=np.linalg.norm(up,axis=1)[:,None]; d=X-L_[ix]; h=(d*up[ix]).sum(1); lx=d@la; X=X-up[ix]*(h*.60)[:,None]-up[ix]*(.0028*e*np.exp(-(lx/(.0032*e))**2)*(h>0))[:,None]; X+=up[ix]*(.0016*e*(np.abs(lx)/(.014*e))**2)[:,None]; setco(lg,X); infla(lg,lambda P:.00035*ruido(P,900,4,2)); tinge_boca(ergue(lg),(.150,.042,.046),9,.30); BOC=[bo,ge,lg]
de=[]; rd=np.random.default_rng(12)
def dente(p,d,L,r,curva,n=9):
    p=PT(*p); d=np.array(d,float); d/=np.linalg.norm(d); o=cone(p-d*.004*e,p+d*L*e,r*e,n,r*.10*e,7,np.array(curva)*e); X=co(o); t=np.clip(((X-p)@d)/(L*e),0,1); k=np.array([.40,.32,.19])*(1-t)[:,None]**1.+np.array([.60,.54,.41])*t[:,None]; k=k*(1-.45*sm(.28,.0,t))[:,None]; k*=rd.uniform(.72,1.08); return pinta(o,k,.20)
for s in (1,-1):
    for i,(t,L,r) in enumerate(((.015,.0062,.0024),(.060,.0068,.0026),(.115,.0082,.0030))): x,y=arc(s,t); de.append(dente((x,y,-.0545),(s*.05+rd.normal()*.06,-.22,-1),L*rd.uniform(.85,1.1),r,(0,-.0006,0)))
    x,y=arc(s,.205); de.append(dente((x,y-.001,-.0525),(s*.34,-.24,-1),.0265 if s>0 else .0200,.0050,(0,-.0030,0),12))   # canino direito quebrado
    for t,L,r in ((.33,.0068,.0032),(.43,.0092,.0037),(.53,.0098,.0040),(.645,.0150,.0056),(.775,.0100,.0052),(.88,.0065,.0044)): x,y=arc(s,t); de.append(dente((x,y,-.0535),(s*.10+rd.normal()*.07,rd.normal()*.08,-1),L*rd.uniform(.85,1.12),r,(0,.0008,0)))
    for i,(t,L,r) in enumerate(((.02,.0050,.0021),(.065,.0054,.0022),(.110,.0062,.0025))): x,y=arb(s,t); de.append(ergue(dente((x,y,-.0900),(s*.05+rd.normal()*.06,-.25,1),L*rd.uniform(.85,1.1),r,(0,-.0005,0))))
    x,y=arb(s,.175); de.append(ergue(dente((x,y,-.0915),(s*.16,-.16,1),.0215,.0045,(0,-.0028,0),12)))
    for t,L,r in ((.33,.0055,.0028),(.44,.0080,.0034),(.55,.0088,.0036),(.67,.0125,.0050),(.79,.0085,.0044)):
        if s<0 and t==.44: continue   # falta um
        x,y=arb(s,t); de.append(ergue(dente((x,y,-.0910),(s*.10+rd.normal()*.07,rd.normal()*.08,1),L*rd.uniform(.85,1.12),r,(0,.0006,0))))
nz=junte('nariz',[el((0,-.163,-.026),(.0170,.0120,.0125)),el((.0085,-.164,-.030),(.0085,.0105,.0085)),el((-.0085,-.164,-.030),(.0085,.0105,.0085))]); remesh(nz,.0016*e,4); X=co(nz); q=(X-O0)/e; d=-.0055*sum(np.exp(-(((q[:,0]-s*.0085)/.0034)**2+((q[:,2]+.029)/.0030)**2)) for s in (1,-1))*(q[:,1]<-.182); infla(nz,lambda P:d+.0004*ruido(P,500,3))
# olhos de gente num lobo: branco aparecendo, íris âmbar apagada, olhar baixo; pálpebra de cima pesada e caída por fora
ol=[]; pp=[]; RO_=.0130*e
for p in EY:
    s=np.sign(p[0]-O0[0]); eixo=np.array([s*.42,-1.,-.02]); eixo/=np.linalg.norm(eixo); cen=p+np.array([0,.0030,0])*e
    o=bola((0,0,0),RO_,seg=72); a=co(o)@np.array(Vector((0,0,1)).rotation_difference(Vector((0,-1,0))).to_matrix()).T; u=a/RO_; an=np.arccos(np.clip(-u[:,1],-1,1)); th=np.arctan2(u[:,2],u[:,0]); f=S(th*21+3*S(th*5))*.5+.5; k=np.array([.36,.170,.030])*(.35+.75*f*sm(.62,.25,an)+.25)[:,None]; k*=(1-.85*sm(.50,.62,an))[:,None]; w=sm(.61,.66,an)[:,None]; ve=sm(.55,.95,S(th*15+4*S(an*6+th*3)))*sm(.6,1.1,an)*.7; k=k*(1-w)+np.array([.105,.078,.058])*(1-ve[:,None]*np.array([.15,.6,.62]))*(1-.75*sm(.80,1.25,an))[:,None]*w; pu=sm(.27,.235,an)[:,None]; k=k*(1-pu)+.003*pu
    a=a*(1+.05*np.exp(-(an/.42)**2))[:,None]; olh=Vector((s*.26,-1,-.03)); setco(o,a@np.array(Vector((0,-1,0)).rotation_difference(olh).to_matrix()).T+cen); pinta(o,k,.06); ol.append(o)
    la=np.cross(eixo,[0,0,1.])*-s; la/=np.linalg.norm(la); la*=np.sign(la[0]*s); up=np.cross(la,eixo); up*=np.sign(up[2])
    for cima in (1,0):
        def pal(u,v,cima=cima,la=la,up=up,eixo=eixo,cen=cen):
            t=u*2-1; te=t*1.12; arq=np.sqrt(max(0,1-t*t)); f0=(.19+.05*t)*arq**.8+.20*t if cima else -(.50-.06*t)*arq**.9+.20*t; f1=1.42 if cima else -1.42; f_=f0+(f1-f0)*v**1.15; R=RO_*(1.080+(.17 if cima else .09)*np.exp(-(v/.10)**2)+.10*v); return tuple(cen+(la*S(te)*C(f_*.92)+up*S(f_)+eixo*C(te)*C(f_))*R)
        o=grade('pal',pal,30,16); fora(o,eixo); v=np.repeat(np.linspace(0,1,17),31); X=co(o); q=(X-O0)/e; t_,v_=tom_cab(q); k=cor_tom(np.clip(t_*.8,0,1),v_*.4)*.55; g=sm(.34,.10,v)[:,None]; k=k*(1-g)+np.array([.016,.011,.010])*g; pinta(o,k,.75-.45*g[:,0]); solid(o,.0012*e,-1); pp.append(o)
of=junte('olhos',ol)
# orelhas: folha funda, borda rasgada de um lado
or_=[]
for s in (1,-1):
    p0=PT(s*.050,.084,.066); ei=np.array([s*.66,.34,.86]); ei/=np.linalg.norm(ei); la=np.cross(ei,[s*.25,-1.,0]); la/=np.linalg.norm(la); fr=np.cross(la,ei); fr*=-1 if fr[1]>0 else 1
    def fo(u,v,s=s): w=.040*e*(S(min(1,(v*.86+.14))*pi)**.62)*(1-.30*v); x=(u-.5)*2; return tuple(p0+ei*.108*e*v+la*x*w+fr*(-.024*e*(1-x*x)*(1-v)**.6+.010*e*v*v)*1.)
    o=grade('orelha',fo,24,40); fora(o,-fr); X=co(o); 
    if s<0: esgarca(o,lambda X:np.maximum(.010-np.linalg.norm(X-(p0+ei*.074*e+la*.030*e),axis=1),-1))
    solid(o,.0040*e,0,1); X=co(o); pinta(o,np.tile(DOR*1.6,(len(X),1))*(1+.3*ruido(X,70,3)[:,None])*(1-.6*sm(.028*e,.002*e,np.linalg.norm(X-p0-ei*.03*e,axis=1)))[:,None],.8); or_.append(o)
tinta('pelo',1,cav=.55); tinta('couroor',0,(.20,.105,.080),.55,ruido=(40,.25),cav=.8); tinta('olho',10,cav=0); tinta('dente',9,ruido=(160,.12),mancha=((.24,.15,.06),110,.55,.2,.5),cav=.75); tinta('nariz',4,(.016,.013,.013),.20,ruido=(420,.35,.25),cav=.85); tinta('boca',10,cav=.75); tinta('subpelo',1,cav=0); tinta('palp',0,cav=.5); tinta('garra',9,(.030,.024,.019),.32,ruido=(60,.3),desg=((.20,.16,.11),.54,.6))
# ---- corpo ----
bd=c.peca('corpo2',lambda q:(q[2]>.93*e or c.braco(q)) and q[2]<zp+.03,2); X=co(bd); w=sm(.02,-.05,X[:,1])[:,None]*sm(.16,.08,np.abs(X[:,0])/e)[:,None]*sm(1.0*e,1.1*e,X[:,2])[:,None]; Ja_=Ja
def tom_corpo(X):
    """0 dorso, 1 ventre"""
    x,y,z=np.abs(X[...,0])/e,X[...,1],X[...,2]/e; bra=(x>.175); fr=sm(.055,-.075,y); t=np.where(bra,.34+.30*sm(.06,-.05,y),.12+.80*fr*sm(.20,.06,x)); return np.clip(t-.18*sm(1.36,1.46,z)*(y>-.03),0,1)
k=cor_tom(np.clip(tom_corpo(X)+.12*ruido(X,24,2),0,1))*.62; mh=np.zeros(len(X))
for s in 'LR': mh=np.maximum(mh,sm(-.01,.05,(X-Ja[s][2])@((Ja[s][2]-Ja[s][1])/np.linalg.norm(Ja[s][2]-Ja[s][1])))*(np.abs(X[:,0])>.17*e))
k=k*(1-mh[:,None]*.75)+np.array([.028,.022,.020])*mh[:,None]*.75; k*=1+.25*ruido(X,40,3)[:,None]; infla(bd,lambda P:.0016*ruido(P,55,7)); 
CI=[[(-.10,1.36),(.02,1.29),(.07,1.27)],[(-.09,1.33),(.03,1.26),(.08,1.235)],[(-.08,1.30),(.03,1.23),(.08,1.205)]]; X=co(bd); dd=np.minimum.reduce([linha(X[:,0]/e,X[:,2]/e,suave(np.array(l))) for l in CI]); fz=(X[:,1]<0)*np.exp(-(dd/.0042)**2); k=k*(1-fz[:,None]*.9)+np.array([.26,.085,.065])*fz[:,None]*.9; infla(bd,lambda P:-.0026*fz); pinta(bd,k,.75-.3*mh)
pe_=c.peca('pes',lambda q:q[2]<.60*e and not c.braco(q),2); X=co(pe_); pinta(pe_,cor_tom(np.clip(.34+.15*ruido(X,24,2),0,1))*.62,.8)
gar=[]
for s in 'LR':
    for p,d,f in dedos(c,s): gar.append(cone(p-d*.016,p+d*(.034 if s=='L' else .024)+[0,-.004*(s=='L'),-.010],.0074,11,.0005,7,(0,0,.004)))
for s in 'LR':
    X=co(pe_); q=1 if s=='L' else -1; b=X[(q*X[:,0]>0)&(X[:,2]<.05)]
    for i in range(1,6): p=c.J(f'toe{i}-{2 if i==1 else 3}.{s}','t'); gar.append(cone(p+[0,.012,.006],p+[0,-.026,-.010+.0],.0075 if i==1 else .0060,10,.0006,6,(0,0,.006)))
def listra(x):
    for i in range(6): x.set_source_rgba(.055,.060,.075,1); x.set_line_width(.028); x.move_to((i+.5)/6,0); x.line_to((i+.5)/6,1); x.stroke(); x.set_line_width(.008); x.move_to((i+.5)/6+.036,0); x.line_to((i+.5)/6+.036,1); x.stroke()
# ---- calça de passeio, em farrapos, com suspensórios caídos ----
def risca(x):
    for i in range(12): x.set_source_rgba(.085,.075,.060,1); x.set_line_width(.012); x.move_to((i+.5)/12,0); x.line_to((i+.5)/12,1); x.stroke()
tinta('calca',1,(.030,.028,.032),.9,img=(papel('risca',risca),7,7),ruido=(14,.4),mancha=((.075,.055,.038),6,.53,.2,.6),desg=((.13,.11,.09),.54,.6),barra=(.35,.85,(.085,.062,.042),.8),cav=.85); tinta('couro',4,(.055,.028,.015),.52,ruido=(26,.4),desg=((.17,.10,.055),.52,.8)); tinta('ferro',6,(.115,.105,.10),.45,1,ruido=(40,.4,.3),mancha=((.12,.050,.022),18,.47,.16,.8,.88),desg=((.46,.44,.42),.525,.8),cav=.85); tinta('ouro',5,(.62,.43,.17),.26,1,cav=.6); tinta('camisa',2,(.205,.190,.160),.9,img=(papel('listra',listra),9,9),ruido=(16,.25),mancha=((.20,.13,.075),6,.50,.2,.7),mancha2=((.13,.030,.022),9,.60,.12,.75),cav=.9)
tr=colide(sub(c.peca('corpo',lambda q:True,0,'t'),1)); cal=c.peca('calca',lambda q:.22*e<q[2]<1.035*e and not c.braco(q),2,'t'); infla(cal,.013,5); z=co(cal)[:,2]/e; pano(cal,26,np.clip((z-.96)/.05,0,1),grow=.03,dobra=.6,coli=.006,massa=.4); uvplano(cal)
esgarca(cal,lambda X:(.36*e+.09*ruido(X,26,2,3)+.055*np.abs(S(np.arctan2(X[:,1],np.abs(X[:,0])-.13)*4))+.13*(X[:,0]<0))-X[:,2])
for p_,rr_ in (((.14*e,-.10,.60*e),.040),((-.16*e,-.06,.76*e),.030),((.10*e,.10,.55*e),.036)): esgarca(cal,lambda X:rr_-np.linalg.norm((X-np.array(p_))*np.array([1,.5,.55]),axis=1)+.016*ruido(X,70,4))
solid(cal,.003,0); ce,rr=contorno(cal,.985*e); cin=grade('cinto',lambda u,v:(lambda t:(ce[0]+S(t)*(rr(t)+.008),ce[1]-C(t)*(rr(t)+.008),.965*e+.042*v))(u*2*pi),110,6); solid(cin,.004,1); yb=ce[1]-rr(0)-.016; fe=[tubo('fiv',[(x,yb,.986*e+z) for x,z in ((-.026,-.026),(.026,-.026),(.026,.026),(-.026,.026))],.0042,8,True)]; cour=[cin]
for s in (1,-1):
    t=s*.75; p=np.array([ce[0]+S(t)*(rr(t)+.016),ce[1]-C(t)*(rr(t)+.016),.985*e]); q=[p+np.array([s*(.004+.045*S(v*pi)),-.012*S(v*pi)-.004,-.36*e*S(v*pi*.5)*(1 if v<.9 else 1)+0]) for v in np.linspace(0,1,24)]; t2=s*2.4; p2=np.array([ce[0]+S(t2)*(rr(t2)+.014),ce[1]-C(t2)*(rr(t2)+.014),.985*e]); q=[p*(1-v)+p2*v+np.array([s*.105*S(v*pi),-.0,-.30*e*S(v*pi)]) for v in np.linspace(0,1,34)]; o=tubo('susp',q,.0145,10); X=co(o); from scipy.spatial import cKDTree; _,ix=cKDTree(np.array(q)).query(X); tg=np.gradient(np.array(q),axis=0); n_=np.array([s*.9,-.3,0]); n_/=np.linalg.norm(n_); dv=X-np.array(q)[ix]; setco(o,X-np.outer(dv@n_,n_)*.84); cour.append(o)
# resto de camisa: um colarinho e uma manga rasgada no braço esquerdo
mg=tronco(c,'camisa',1.10,1.50,.013,2,5); X=co(mg); a,b,w_=Ja['L']; d0=(X-a)@((b-a)/np.linalg.norm(b-a)); m=(X[:,0]<.03*e+.03*ruido(X,24,2))|(X[:,2]<(1.30+.05*ruido(X,20,5)-.35*np.maximum(0,.16-X[:,0]/e))*e)&(X[:,0]<.17*e)|(X[:,0]>.15*e)&(d0>.21*e+.045*ruido(X,28,6)); apaga(mg,m); borda(mg,2); uvcil(mg,c); infla(mg,lambda P:.0030*(1-np.abs(ruido(P*np.array([1,1,.55]),46,6,2)))**3*1.6-.0012); solid(mg,.0026,0)
# ---- grilhões partidos, coleira e a chave que ele mesmo jogou fora ----
def grilhao(p,d,R_,L,g=.0065): f1=np.cross(d,[0,1.,0]); f1/=np.linalg.norm(f1); f2=np.cross(d,f1); o=grade('gr',lambda u,v:tuple(p+d*L*(v-.5)+(f1*C(u*2*pi)+f2*S(u*2*pi))*R_),44,6); solid(o,g,1); return [o,anel(p-d*L*.5,R_+.004,.0042,40,d),anel(p+d*L*.5,R_+.004,.0042,40,d)]
Xb=co(bd)
def medida(X_,p,d,lim=.10): m=np.abs((X_-p)@d)<.008; r_=X_[m]-p; r_=r_-np.outer(r_@d,d); n_=np.linalg.norm(r_,axis=1); r_=r_[n_<lim]; ce_=(r_.max(0)+r_.min(0))/2; return p+ce_,np.linalg.norm(r_-ce_,axis=1).max()
for s,L in (('L',.42),('R',.26)):
    a,b,w_=Ja[s]; d=(w_-b)/np.linalg.norm(w_-b); q=1 if s=='L' else -1; p,R_=medida(Xb,w_-d*.040,d); fe+=grilhao(p,d,R_+.010,.044); k0=p+np.array([q*.72,.55,0])/np.linalg.norm([q*.72,.55,0])*(R_+.022); fe.append(anel(k0,.012,.0038,16,(0,1,.3))); fe+=corrente([k0+np.array([q*(.02+.05*v),.012+.02*v,-L*v]) for v in np.linspace(0,1,16)],.030,.0038,.64)
p,R_=medida(co(pe_),c.J('foot.R')+np.array([0,0,.075]),np.array([0,0,1.]),.12); fe+=grilhao(p,np.array([0,0,1.]),R_+.010,.048); fe+=corrente([p+np.array([-R_-.012-.05*v,.03+.30*v,-.0-(p[2]-.014)*min(1,v*2.2)]) for v in np.linspace(0,1,22)],.032,.0040,.64)
yn=c.J('neck01'); dn=np.array([0,-.22,1.]); dn/=np.linalg.norm(dn); pc_,Rc=medida(co(cb),PT(0,.112,-.135),dn,.2); fe+=grilhao(pc_,dn,Rc+.012,.046,.0075); k0=pc_+np.array([0,-Rc-.022,-.020]); fe.append(anel(k0,.017,.0050,18,(1,0,.1))); fe+=corrente([k0+np.array([.010*S(v*5),-.030*S(v*1.2),-.02-.20*v]) for v in np.linspace(0,1,9)],.032,.0042,.64)
nn_=1 if not RAP else .5; K=lambda n:int(n*nn_); bc=bvh(bd,mg); q=[]; 
for t in np.linspace(-1,1,34): x=.075*t; z=zp-.045-.21*(1-t*t)**.6; y=ray(bc,x,z,-.10)-.030; q.append((x,y,z))
cd=tubo('cordao',q,.0024,6); p=np.array(q[17])+[0,-.004,-.012]; ch=[anel(p,.0115,.0026,18),tubo('hc',[p-[0,0,.011],p-[0,0,.052]],.0028,8),caixa(p-[-.0065,0,.047],(.012,.0035,.0055),.0006),caixa(p-[-.0050,0,.037],(.009,.0035,.0045),.0006)]
# ---- pelagem: subpelo assado na textura, pelo curto, pelo de guarda e crina ----
R1=[rampa((.024,.022,.021),(.052,.046,.042),.62),rampa((.030,.027,.025),(.080,.070,.061),.6),rampa((.018,.017,.0165),(.034,.031,.030),.6)]   # dorso
R2=[rampa((.055,.047,.040),(.150,.129,.108),.62),rampa((.046,.040,.035),(.112,.098,.084),.62),rampa((.062,.054,.046),(.200,.176,.150),.62)]   # flanco
R3=[rampa((.115,.100,.082),(.33,.295,.245),.62),rampa((.095,.082,.067),(.265,.233,.192),.62),rampa((.135,.120,.102),(.40,.365,.310),.62)]   # ventre
R4=[rampa((.105,.102,.098),(.38,.372,.358),.6),rampa((.075,.072,.069),(.25,.243,.233),.6)]   # cinza de velho
def escolhe(t,v,rg): t=t+rg.normal()*.13; return R4[rg.integers(2)] if rg.random()<v else (R1 if t<.27 else R2 if t<.62 else R3)[rg.integers(3)]
def cor_c(p,rg): t,v=tom_cab((p-O0)/e); return escolhe(float(t),float(v),rg)
def cor_b(p,rg): return escolhe(float(tom_corpo(p)),.05,rg)
def cor_p(p,rg): return escolhe(.36,.05,rg)
kc=lambda p,rg:cor_tom(float(tom_cab((p-O0)/e)[0]),float(tom_cab((p-O0)/e)[1]))*1.25
kb=lambda p,rg:cor_tom(float(tom_corpo(p)))*1.25
def fcab(p,n): # do nariz para trás; na bochecha desce e abre; na nuca escorre para as costas
    q=(p-O0)/e; x,y,z=q; s=np.sign(x) or 1
    if y<-.03: return np.array([s*.22*min(1,abs(x)/.02),.95,-.28*(z<-.02)-.10*(z>0)])
    if y<.060: return np.array([s*.95*min(1,abs(x)/.03),.70,.45 if z>.040 else -.55-1.2*max(0,-z)/.05*.4])
    return np.array([x*5,.45,-.85])
olho_=lambda X:np.minimum.reduce([np.linalg.norm((X-p)/e,axis=1) for p in EY])
livre=lambda X:(lambda q:1.*(q[:,1]>-.166)*(olho_(X)>.0165)*((q[:,2]>-.0575)|(q[:,1]>.022)))((X-O0)/e)
perto=lambda X:(X[:,1]-O0[1])/e   # -.15 focinho, +.12 nuca
lc=lambda p:float(np.interp((p-O0)[1]/e,[-.15,-.09,-.03,.02,.07,.12],[.0065,.0100,.0160,.044,.088,.100]))
wc=lambda p:float(np.interp((p-O0)[1]/e,[-.15,-.09,-.03,.02,.07,.12],[.0042,.0050,.0062,.0080,.0100,.0110]))
SC=subpelo(cb,K(26000),lambda p:lc(p)*1.05 if lc(p)<.03 else .026,.00082*e,kc,fcab,31,lambda X:1.*(olho_(X)>.0155)*(1+3.5*sm(.03,-.05,perto(X)))); SM=subpelo(mj,K(5000),.012,.00080*e,lambda p,rg:cor_tom(.85,float(sm(-.02,-.10,perto(p[None])[0]))*.8)*1.2,lambda p,n:np.array([0,.9,-.3]),32,lambda X:1.*((X[:,2]-O0[2])/e<-.0710))
HC=Massa(); HB=Massa()
talhado(HC,pelo,cb,K(420),lc,wc,cor_c,'head',fcab,1,lambda X:livre(X)*(perto(X)<.015)*(perto(X)>-.045)*(olho_(X)>.030),levanta=.10,seg=1,ao0=.62,tufo=5,junta=.35,fatia=2,fat=2.1,cor=lambda p:kc(p,None),alt=.45,sul=3,ns=10,m=9,perfil=TUFO)
talhado(HC,pelo,cb,K(900),lc,wc,cor_c,'head',fcab,2,lambda X:livre(X)*(perto(X)>=.0),levanta=lambda p:float(np.interp((p-O0)[1]/e,[-.01,.05,.10],[.12,.34,.30])),seg=3,ao0=.42,tufo=7,junta=.6,fat=2.1,cor=lambda p:kc(p,None),alt=.45,sul=3,ns=10,m=9,perfil=TUFO)
talhado(HC,pelo,mj,K(130),lambda p:.012+.032*float(sm(-.09,.03,(p-O0)[1]/e)),.0055,lambda p,rg:escolhe(.85,.55 if (p-O0)[1]/e<-.06 else .1,rg),'head',lambda p,n:np.array([0,.8,-.55]),3,lambda X:1.*((X[:,2]-O0[2])/e<-.0720),levanta=.16,seg=2,ao0=.5,tufo=6,fat=2.0,cor=lambda p:cor_tom(.75,.2),alt=.45,sul=3,ns=10,m=9,perfil=TUFO)
for o,s in zip(or_,(1,-1)):
    fr=np.array([s*.10,-1.,.1]); pelo(o,K(260),.016,.0062,lambda p,rg:R1[rg.integers(3)],'head',lambda p,n:np.array([s*.6,.30,.85]),5+s,lambda X:1.,levanta=.08,seg=1,ao0=.6,tufo=4,fora=lambda P,N:N@fr>.1)
    p0=PT(s*.050,.084,.066); ei=np.array([s*.66,.34,.86]); ei/=np.linalg.norm(ei); pelo(o,K(110),.024,.0050,lambda p,rg:R2[rg.integers(3)],'head',lambda p,n:np.array([-s*.05,-.35,1.]),8+s,lambda X:1.*(((X-p0)@ei)<.062*e),levanta=.12,seg=2,ao0=.35,tufo=6,junta=.7,fora=lambda P,N:N@fr<.1)
bg=[]  # vibrissas do focinho
for s in (1,-1):
    for i in range(11 if nn_==1 else 5): h=bvh(cb).find_nearest(Vector(PT(s*.024,-.095-.012*(i%4),-.040+.008*(i//4)))); fio(h[0],np.array(h[1])*.8+np.array([s*.3,.55,-.10+.1*S(i)]),h[1],.052*(.7+.4*S(i*2)**2),.0008,R1[2],(0,.5,-.45),id=8,seg=3)
bracos=lambda X:(np.abs(X[:,0])>.165*e)&(X[:,2]<1.44*e)
def fcorpo(p,n):
    for s in 'LR':
        a,b,w_=Ja[s]; q=1 if s=='L' else -1
        if q*p[0]>.165*e and p[2]<1.42*e: d=(b-a) if (p-b)@(w_-b)<0 else (w_-b); d=d/np.linalg.norm(d); return d+np.array([q*.10,.55,0])   # escorre para o lado do cotovelo
    if p[1]<0: return np.array([-p[0]*2.2,-.10,-1.]) if abs(p[0])<.10*e else np.array([-np.sign(p[0])*.35,0,-1.])   # peito fecha no meio
    return np.array([p[0]*1.6,.30,-1.])
nao_mao=lambda X:1.-np.maximum.reduce([sm(-.015,.035,(X-Ja[s][2])@((Ja[s][2]-Ja[s][1])/np.linalg.norm(Ja[s][2]-Ja[s][1])))*(np.abs(X[:,0])>.17*e) for s in 'LR'])*.93
crina=lambda X:np.clip(sm(1.22*e,1.42*e,X[:,2])*(1-bracos(X))*(X[:,1]>-.02)+np.exp(-((X[:,0]/.075)**2+((X[:,2]-1.36*e)/.10)**2))*(X[:,1]<0)*1.1,0,1)
corte=lambda X:1-.92*np.exp(-(np.minimum.reduce([linha(X[:,0]/e,X[:,2]/e,suave(np.array(l))) for l in CI])/.007)**2)*(X[:,1]<0)
bmg=bvh(mg)
def sob_pano(P,N): return np.array([(lambda h:h[0] is not None and h[3]<.034)(bmg.ray_cast(Vector(p),Vector(n),.034)) or (lambda h:h[0] is not None and h[3]<.012)(bmg.find_nearest(Vector(p),.012)) for p,n in zip(P,N)])
cot=lambda p:max(np.exp(-(np.linalg.norm(p-(Ja[s][1]+np.array([0,.03,-.02])))/.07)**2) for s in 'LR')   # franja no cotovelo
comp_b=lambda p:(.050 if abs(p[0])>.165*e else .058)+.045*cot(p)
SB=subpelo(bd,K(30000),.032,.0014,kb,fcorpo,33,lambda X:nao_mao(X)*corte(X)); SP=subpelo(pe_,K(7500),.028,.0013,lambda p,rg:cor_tom(.34)*1.25,lambda p,n:np.array([0,-.35 if p[2]<.09 else .25,-1. if p[2]>.05 else -.2]),34)
talhado(HB,pelo,bd,K(1782),comp_b,.0112,cor_b,'corpo',fcorpo,11,lambda X:nao_mao(X)*(1-.55*crina(X))*corte(X)*(X[:,2]>.98*e*(np.abs(X[:,0])<.2*e)),levanta=.13,seg=2,ao0=.45,tufo=7,fora=sob_pano,fat=2.1,cor=lambda p:kb(p,None)*np.array([.92,.96,1.]),alt=.45,sul=3,ns=10,m=9,perfil=TUFO)
talhado(HB,pelo,bd,K(713),lambda p:.115+.03*float(sm(1.30*e,1.44*e,p[2])),.0145,cor_b,'corpo',fcorpo,12,lambda X:crina(X)*corte(X)*(X[:,1]>-.03)*(1+2.*sm(1.40*e,1.47*e,X[:,2])),levanta=.27,seg=3,ao0=.35,tufo=9,junta=.7,fora=sob_pano,fat=2.1,cor=lambda p:kb(p,None)*np.array([.92,.96,1.]),alt=.45,sul=3,ns=10,m=9,perfil=TUFO)
talhado(HB,pelo,bd,K(325),.098,.0135,cor_b,'corpo',fcorpo,13,lambda X:crina(X)*corte(X)*(X[:,1]<=-.03),levanta=.20,seg=3,ao0=.35,tufo=9,junta=.7,fora=sob_pano,fat=2.1,cor=lambda p:kb(p,None)*np.array([.92,.96,1.]),alt=.45,sul=3,ns=10,m=9,perfil=TUFO)
talhado(HB,pelo,bd,K(201),.085,.0125,cor_b,'corpo',lambda p,n:np.array([p[0]*2,(p[1]-.02)*2,-1.]),15,lambda X:1.*(X[:,2]>1.445*e)*(np.abs(X[:,0])<.13*e),levanta=.22,seg=3,ao0=.4,tufo=8,junta=.6,fora=sob_pano,fat=2.1,cor=lambda p:kb(p,None)*np.array([.92,.96,1.]),alt=.45,sul=3,ns=10,m=9,perfil=TUFO)
talhado(HB,pelo,pe_,K(589),lambda p:.020 if p[2]<.075 else .046,lambda p:.0060 if p[2]<.075 else .0098,cor_p,'corpo',lambda p,n:np.array([0,-.55 if p[2]<.09 else .35,-1.]),14,lambda X:1.*(X[:,2]>.02)*(X[:,2]<.56*e),levanta=.12,seg=2,ao0=.45,fat=2.1,cor=lambda p:cor_tom(.30)*np.array([.92,.96,1.]),alt=.45,sul=3,ns=10,m=9,perfil=TUFO)
def PF(X): # ferros: cada um no seu membro
    o={n:np.zeros(len(X)) for n in ('head','chest','hips','faL','faR','haL','haR','llR')}; z=X[:,2]/e; ch_=(z>1.10)&(np.abs(X[:,0])<.19*e); hp=(z<=1.10)&(z>.90)&(np.abs(X[:,0])<.17*e)&(X[:,1]<0); fl=X[:,0]>.19*e; ll=(~fl)&(z<.45)|(X[:,0]<0)&(z<.40); fr_=~(ch_|hp|fl|ll); o['chest']=ch_*1.; o['hips']=hp*1.; o['faL']=(fl&~ll)*1.; o['llR']=ll*1.; o['faR']=fr_*1.; return o
[o.data.materials.append(MATS['subpelo'][0]) for o in (SC,SM,SB,SP)]; tinta('talha',13,cav=.55); hcA,hcB=HC.fecha('pelocab',.0026,.55,1); hbA,hbB=HB.fecha('pelocorpo',.0046,.6,1); parte(hcA,7600,1.7,'head',(.006,.013),['talha'],baixo=hcB,leve=.45); parte(hbA,11500,.95,'corpo',(.009,.018),['talha'],baixo=hbB,leve=.32); parte(cb,5200,2.3,'head',(.0040,.0065),['pelo'],alto=[SC],leve=.55); parte(mj,1500,1.5,'head',(.0030,.005),['pelo'],alto=[SM]); parte(junte('bocadentro',BOC),1100,1.2,'head',(.001,.002),['boca']); parte(junte('dentes',de),1250,1.3,'head',(.0005,.001),['dente']); parte(nz,500,1.5,'head',(.0008,.0016),['nariz'],leve=.7); parte(of,900,1.8,'head',(.0006,.0012),['olho'],leve=.8); parte(junte('palpebras',pp),700,1.4,'head',(.0006,.0012),['palp'],leve=.8); parte(junte('orelhas',or_),900,1.1,'head',(.0012,.003),['pelo','couroor'])
parte(bd,5200,.8,'corpo',(.0045,.009),['pelo'],alto=[SB]); parte(pe_,2400,.75,'pernas',(.004,.008),['pelo'],alto=[SP]); parte(junte('garras',gar),1100,1.1,'corpo',(.0008,.0016),['garra']); parte(cal,4400,.95,'calca',(.0015,.003),['calca']); SU=lambda X:(lambda f:dict(hips=1-f,ulL=f*(X[:,0]>0),ulR=f*(X[:,0]<=0)))(np.clip((.93*e-X[:,2])/.22,0,1)*.8); parte(junte('couros',cour),900,.9,SU,(.0014,.0028),['couro']); parte(mg,1600,.9,'corpo',(.0014,.0028),['camisa']); parte(junte('ferros',fe),5200,1.1,PF,(.0009,.0018),['ferro']); parte(cd,200,.6,'chest',(.0006,.0012),['couro']); parte(junte('chave',ch),300,1.2,'chest',(.0006,.0012),['ouro'])
O.remove(tr); assa(c)

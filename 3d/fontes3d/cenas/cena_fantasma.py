"""Fantasma: diante do espelho a mascara sai e ha um rosto; na estreia ele entra pela frente do palco e a plateia se levanta."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from castelo import *
ATO,QS,PCT,AM=sys.argv[sys.argv.index('--')+1:][:4]; PCT,AM=int(PCT),int(AM); s=limpa(); w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.008,.010,.016,1); pi=math.pi; rr=random.Random(12)
def parede(eixo,pos,a0,a1,alt,m,esp=.4,y0=0.):
    y=y0
    while y<alt:
        h=rr.uniform(.26,.36); a=a0-rr.uniform(0,.3)
        while a<a1: b=rr.uniform(.38,.72); c=(a+b/2,y+h/2,pos+rr.uniform(-.015,.015)) if eixo=='x' else (pos+rr.uniform(-.015,.015),y+h/2,a+b/2); caixa('bloco',c,(b-.013,h-.013,esp) if eixo=='x' else (esp,h-.013,b-.013),m,.020,ama=.008); a+=b
        y+=h
def curva(L,r,m,ciclo=False,aguda=0):
    cu=bpy.data.curves.new('curva','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=3; sp=cu.splines.new('POLY'); sp.points.add(len(L)-1); [setattr(sp.points[i],'co',(*J(q),1)) for i,q in enumerate(L)]; sp.use_cyclic_u=ciclo; o=bpy.data.objects.new('curva',cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(m); return o
# ---------------------------------------------------------------- camarim
def ato1():
    FIM=290; P=pedra('parede',(.19,.185,.20),1.35); C=pedra('chao',(.13,.125,.13),1.5,.6); mad=madeira('mesa',(.13,.06,.03),.38,(1,12,12)); ou=metal('ouro',(.80,.53,.20),.28,.45); ve=pano('veludo',(.30,.025,.045))
    parede('x',-2.25,-3.2,3.2,3.6,P); parede('x',3.6,-3.6,3.6,3.8,P); parede('z',-3.2,-2.4,3.6,3.6,P); parede('z',3.2,-2.4,3.6,3.6,P)
    for i in range(-7,8):
        for k in range(-5,9): caixa('laje',(i*.46,-.05+rr.uniform(-.006,.006),k*.46),(.446,.1,.446),C,.014,ama=.004)
    # penteadeira e espelho
    caixa('tampo',(.10,.80,-1.52),(2.3,.06,.56),mad,.016); caixa('saia',(.10,.70,-1.55),(2.16,.14,.44),mad,.012)
    for x in (-.95,1.15):
        for z in (-1.72,-1.32): torno('pe',[(0,0),(.03,0),(.045,.05),(.025,.12),(.05,.40),(.03,.52),(.05,.64),(0,.66)],mad,12,(x,0,z))
    ex,ey,ew,eh,ez=.27,1.50,.46,.62,-1.80; em,n=material('espelho'); g=n('ShaderNodeTexCoord',saida=None).outputs['Object']; mancha=n.faixa(n.ruido(g,3.2,6.,.7),.56,.78); b=n('ShaderNodeBsdfPrincipled',saida=None); n.liga(n.mist(mancha,(.86,.87,.86,1),(.10,.09,.08,1)),b.inputs['Base Color']); b.inputs['Metallic'].default_value=1.; n.liga(n.conta('MULTIPLY_ADD',mancha,.35,.015),b.inputs['Roughness']); fecha(n,b.outputs[0])
    t=np.linspace(0,2*pi,64,endpoint=False); esp=[obj('vidro',[J(ex+ew*math.cos(a),ey+eh*math.sin(a),ez) for a in t],[tuple(range(64))],em)]
    esp.append(curva([(ex+(ew+.03)*math.cos(a),ey+(eh+.03)*math.sin(a),ez+.02) for a in t],.042,ou,True)); esp.append(curva([(ex+(ew+.09)*math.cos(a)*(1+.03*math.sin(a*12)),ey+(eh+.09)*math.sin(a)*(1+.03*math.sin(a*12)),ez) for a in t],.030,ou,True))
    for i in range(16): a=i/16*2*pi; esp.append(torno('conta',[(0,-.03),(.03,-.01),(.03,.01),(0,.03)],ou,10,(ex+(ew+.13)*math.cos(a),ey+(eh+.13)*math.sin(a),ez+.01)))
    for k in range(-3,4): esp.append(curva([(ex+k*.05*(1+u),ey+eh+.10+.20*u*(1-abs(k)*.13)+.05*math.sin(u*3),ez) for u in np.linspace(0,1,8)],.017,ou))
    esp+= [caixa('fundo',(ex,ey,ez-.03),(ew*1.7,eh*1.7,.02),mad,.0)]
    vs=[vela((x,.83,z),h,.024,1,1.5,10+i,ate=FIM) for i,(x,z,h) in enumerate(((-.72,-1.62,.24),(-.86,-1.46,.14),(-.60,-1.44,.10),(1.00,-1.66,.20),(1.10,-1.48,.28)))]
    pp=liso('papel',(.62,.54,.40),.9); [caixa('partitura',(-.30+i*.05,.833+i*.003,-1.42+.02*i),(.24,.002,.32),pp,.0,.3*i-.2) for i in range(4)]; torno('tinteiro',[(0,0),(.035,0),(.04,.03),(.02,.05),(.022,.06),(0,.055)],liso('tinta',(.02,.02,.03),.1),16,(-.10,.83,-1.66)); rosa('flor',(.62,.865,-1.40),(.5,.5,.6),.05,3,True,.24)
    # atras dele: orgao, cortina, candelabros
    for i in range(-9,10): h=2.9-.10*abs(i)-.5*(abs(i)%3==0); x=i*.17; torno('tubo',[(0,.9),(.028,.92),(.064,1.15),(.064,h),(.055,h),(0,h-.02)],ou,16,(x,0,2.75+.03*(i%2)))
    caixa('orgao',(0,.45,2.85),(3.5,.95,.8),mad,.03); [caixa('tecla',(-.7+.045*i,.965,2.42),(.040,.03,.16),liso('marfim',(.75,.68,.55),.35) if i%3 else liso('ebano',(.02,.02,.02),.3),.004) for i in range(32)]
    cortina(-1.9,2.9,.9,3.5,(.24,.02,.035),-1); cortina(1.9,2.9,.9,3.5,(.24,.02,.035),1); candelabro(-1.55,1.7,1.5,1,1,2.2,ate=FIM); candelabro(1.65,1.9,1.62,1,2,2.2,ate=FIM); candelabro(-2.5,-.6,1.45,1,3,2.2,ate=FIM)
    d=Ator('erik'); Z=-.55; d.poe(0,Z,pi); d.rosto('mascara',1); d.palp('nada',1); some([d.part['hum']],141,300); m=peca('erik_solta',d.mats); ch=Chama('chama',.60,11,FIM,5); rs=lambda f,a:a*math.sin(f*.10)
    cab=lambda:d.onde('head')+V((0,0,.28))
    def corpo(f,inc=.06): d.gira('hips',(inc*.3,0,0),f); d.gira('chest',(inc*.7+rs(f,.014),rs(f+7,.02),0),f); d.sobe((0,0,0),f)
    KF=[1,16,32,48,64,80,92,104,109,118,126,134,140,148,156,166,178,190,202,214,226,240]
    for f in KF:
        corpo(f,.05 if f<109 else .05+.05*math.exp(-((f-178)/25)**2)); s.frame_set(f)
        # a chama vai da palma ao rosto
        k=min(1,max(0,(f-64)/56)); k=k*k*(3-2*k); pc=J(-.30,1.16,Z-.42).lerp(J(-.02,1.40,Z-.36),k)
        if f<=126: d.alcanca('L',pc+J(-.055,-.115,.02),J(-1,-.5,.2),palma=J(.1,1,-.1),dedos=J(.85,.1,-.45),f=f); ch.em(pc+V((0,0,-.03)),f,.60 if f<109 else .60*(1-.4*(f-109)/17),11)
        bx=J(.215,1.40,Z-.17); pegou=min(1,max(0,(f-84)/24)); pegou=pegou*pegou*(3-2*pegou); so=min(1,max(0,(f-140)/46)); so=so*so*(3-2*so)
        alvo=J(.34,.98,Z-.10).lerp(bx,pegou) if f<141 else bx.lerp(J(.27,1.00,Z-.36),so); d.alcanca('R',alvo,J(1,-.7,.3),palma=J(-.92,0,-.38) if f>=84 else J(-1,0,0),dedos=J(-.10,.92,-.35).lerp(J(-.25,.55,-.75),so) if f>=84 else J(0,-.6,-.8),f=f)
        if f>126:
            q=min(1,max(0,(f-190)/26)); q=q*q*(3-2*q); d.alcanca('L',J(-.31,.98,Z-.22).lerp(J(-.20,1.33,Z-.27),q),J(-1,-.7,.2),palma=J(.1,1,0).lerp(J(.9,.1,.35),q),dedos=J(.3,.2,-.9).lerp(J(.15,.95,.05),q),f=f)
        y=-.05 if f<140 else (-.05-.30*math.exp(-((f-168)/16)**2)); d.olha(J(.10,1.50+y,Z-2.4),f,1.,1.,tomba=rs(f,.03)+(.07 if f>200 else 0),desvio=J(.04,0,0))
    d.mao('L','concha',1); d.mao('L','aberta',190); d.mao('R','solta',1); d.mao('R','concha',100)
    # a troca: no quadro 141 a mascara passa do rosto para a mao
    TR=141; d.rosto('h_neutra',TR); d.palp('fechada',TR); d.palp('meia',184); d.palp('fechada',187); d.palp('meia',193); d.palp('aberta',198); d.pisca(228); d.rosto('h_terno',212); d.cenho(.30,TR); d.cenho(.55,190); d.cenho(.25,216)
    em_dois(d.arm); s.frame_set(TR); bpy.context.view_layer.update(); H=d.arm.pose.bones['head']; Mw=d.arm.matrix_world@H.matrix@d.arm.data.bones['head'].matrix_local.inverted(); c0=V((0,-d.cab[2],d.cab[1])); alvo=Mw@M.Translation(c0); m.parent=d.arm; m.parent_type='BONE'; m.parent_bone='haR'; bpy.context.view_layer.update(); m.matrix_world=alvo; some([m],TR,240); m.visible_shadow=True
    some([x for x in bpy.data.objects if x.parent==ch.e and x.type=='MESH'],1,125); faiscas((0,1.48,Z-.30),118,222,54,5,.6,.55)
    L=ponto('rosto',(.02,1.47,Z-.42),0,(1.,.62,.28),.16)
    for f,v in ((1,0),(112,0),(126,9),(140,17),(150,11),(178,7),(240,6)): L.data.energy=v; L.data.keyframe_insert('energy',frame=f)
    for f,v in ((1,11),(112,11),(126,0),(127,0)): ch.luz.data.energy=v; ch.luz.data.keyframe_insert('energy',frame=f)
    mk=d.part['rosto:mascara']; [(mk.__setitem__('calor',v),mk.keyframe_insert('["calor"]',frame=f)) for f,v in ((1,0.),(112,0.),(128,1.4),(141,2.4))]; m['calor']=2.0; m.keyframe_insert('["calor"]',frame=TR); m['calor']=0.; m.keyframe_insert('["calor"]',frame=170)
    some(esp,1,108)
    # a mascara fica
    m2=m.copy(); m2.animation_data_clear(); bpy.context.scene.collection.objects.link(m2); m2.parent=None; m2['calor']=0.; m2.location=J(.20,1.06,-1.50); m2.rotation_quaternion=Q((0,0,1),.30)@Q((1,0,0),-.42); some([m2],241,FIM); d.poe(0,Z,pi,f=240); d.poe(0,-60,0,f=241)
    vf=vs[3]; 
    area('ceu',(-1.9,3.2,.6),(.1,1.3,-.7),34,(.50,.66,1.),.9); area('fundo',(0,3.3,1.9),(0,1.4,3.2),70,(1.,.50,.22),1.2); area('recorte',(1.7,2.5,.9),(0,1.45,-.5),44,(.62,.74,1.),.5); area('mesa',(-.9,1.6,-1.3),(.2,.9,-1.5),5,(1.,.6,.3),.4)
    pt=area('porta',(2.9,1.7,-.3),(.1,.95,-1.45),0,(1.,.78,.50),.8)
    for f,v in ((1,0),(246,0),(284,95)): pt.data.energy=v; pt.data.keyframe_insert('energy',frame=f)
    nevoa((0,1.9,.6),(6.2,3.8,6.0),.020,(1.,.88,.75))
    a=Camera('a',44,2.4); a.em(1,(1.12,1.78,1.55),(.20,1.46,-1.9),(.02,1.5,-2.95)); a.em(108,(.96,1.66,.98),(.19,1.47,-1.9),(.02,1.5,-2.95))
    b=Camera('b',46,2.2); b.em(109,(.26,1.52,-1.97),(.03,1.38,Z),(0,1.5,Z-.28)); b.em(178,(.16,1.48,-1.94),(.02,1.36,Z),(0,1.5,Z-.25)); b.em(240,(.06,1.52,-1.84),(0,1.42,Z),(0,1.5,Z-.25))
    c=Camera('c',44,2.0); c.em(241,(.98,1.52,-.28),(.30,1.02,-1.48),(.22,1.0,-1.36)); c.em(FIM-2,(.72,1.42,-.34),(.28,1.02,-1.48),(.22,1.0,-1.36)); corta([(1,a),(109,b),(241,c)])
# ---------------------------------------------------------------- a estreia
def ato2():
    F0,FIM=289,640; tab=madeira('tabua',(.20,.10,.05),.40,(12,12,.8)); ou=metal('ouro',(.82,.55,.20),.26,.30); ve=pano('veludo',(.42,.022,.040),(.20,.01,.02)); mad=madeira('mesa',(.13,.06,.03),.38,(1,12,12)); P=pedra('parede',(.30,.21,.16),1.2)
    for i in range(-22,23): caixa('tab',(i*.20,-.04+rr.uniform(-.003,.003),-.5),(.192,.08,5.2),tab,.006,ama=.002)
    caixa('boca',(0,-.55,2.12),(9,1.02,.10),mad,.02); curva([(x,-.02,2.16) for x in np.linspace(-4.4,4.4,30)],.045,ou); [torno('roseta',[(0,-.02),(.07,0),(.05,.03),(0,.035)],ou,12,(x,-.5,2.20)) for x in np.linspace(-4,4,13)]
    for x in np.linspace(-2.6,2.6,7): torno('ribalta',[(.0,0),(.09,0),(.12,.10),(.11,.13),(.07,.03),(0,.02)],ou,14,(x,0,2.02)); ponto('rib',(x,.13,1.92),3.2,(1.,.66,.34),.05)
    # arco do palco
    for sg in (-1,1):
        torno('col',[(0,-1),(.30,-1),(.30,.0),(.24,.1),(.20,.25),(.20,3.1),(.26,3.2),(.32,3.3),(.32,3.5),(0,3.5)],ou,20,(sg*3.35,0,1.75))
        for k in range(10): a=k/10*2*pi; curva([(sg*3.35+.205*math.cos(a+y*1.2),y,1.75+.205*math.sin(a+y*1.2)) for y in np.linspace(.3,3.05,18)],.018,ou)
    AR=[(3.45*math.cos(a),3.35+1.15*math.sin(a),1.75) for a in np.linspace(0,pi,34)]; curva(AR,.17,ou); curva([(x*1.07,y+.20,1.68) for x,y,z in AR],.07,ou); [torno('bola',[(0,-.07),(.07,0),(0,.07)],ou,12,(x*.965,y-.10,1.90)) for x,y,z in AR[1:-1:2]]
    # fundo de raios, de madeira pintada
    c1,c2=pano('raio1',(.50,.30,.10),(.34,.18,.06)),pano('raio2',(.05,.12,.17),(.02,.05,.09))
    for i in range(26): a,b=i/26*pi-.0,(i+1)/26*pi; obj('raio',[J(0,.35,-2.9+.02*(i%2)),J(9*math.cos(a),.35+9*math.sin(a),-2.9+.02*(i%2)),J(9*math.cos(b),.35+9*math.sin(b),-2.9+.02*(i%2))],[(0,1,2)],c1 if i%2 else c2)
    lu=liso('luafalsa',(.95,.78,.45),.6,emi=.5); torno('disco',[(0,-.03),(1.15,-.03),(1.2,0),(1.15,.03),(0,.03)],lu,48,(0,1.55,-2.75)).rotation_euler=(pi/2,0,0)
    nv=liso('nuvem',(.10,.17,.24),.9)
    for k in range(3):
        for i in range(-5,6): torno('nuv',[(0,-.02),(.42,-.02),(.44,0),(.42,.02),(0,.02)],nv,26,(i*.72+.3*(k%2),.10+.16*math.sin(i*2.1+k)-.10*k,-2.5+.35*k)).rotation_euler=(pi/2,0,0)
    # cortinas: fecham o palco e abrem
    for sg in (-1,1):
        o=cortina(0,0,3.35,4.3,(.42,.022,.040),-sg,.02,'pano',.0); o.location=J(sg*3.25,0,1.15)
        for f,k in ((1,1.04),(294,1.04),(312,.80),(334,.42),(352,.27),(FIM,.27)): o.scale=(k,1,1); o.keyframe_insert('scale',frame=f)
        cortina(sg*3.25,1.35,.75,4.2,(.42,.022,.040),-sg,.02)
    for k in range(5): cu=[(-3.3+6.6*(k+u)/5,4.05-.38*math.sin(u*pi)+(.30*(1-abs(k+u-2.5)/2.5)),1.48) for u in np.linspace(0,1,14)]; o=curva(cu,.05,ou); vs_=[]; 
    # sala: tres andares de camarotes em ferradura
    Y0=-1.05; cz=2.4; caixa('plateia',(0,Y0-.05,6.2),(13,.1,8.2),pano('carpete',(.16,.012,.022)),.0); A_=np.linspace(-.30,pi+.30,58); esc=liso('fundoC',(.10,.012,.018),.9); gl=liso('globo',(1.,.70,.36),.5,emi=9.)
    def faixa(r0,r1,y0,y1,m):
        vs=[J(r*math.cos(a),y,cz+r*math.sin(a)) for a in A_ for r,y in ((r0,y0),(r0,y1),(r1,y1),(r1,y0))]; n=len(A_); return obj('faixa',vs,[(i*4+k,(i+1)*4+k,(i+1)*4+(k+1)%4,i*4+(k+1)%4) for i in range(n-1) for k in range(4)],m)
    mf=pano('marfimP',(.55,.44,.30),(.40,.29,.17)); pc=[liso('g%d'%i,c,.8) for i,c in enumerate(((.05,.045,.06),(.25,.03,.05),(.06,.10,.15),(.35,.27,.18),(.12,.05,.12)))]; pl=liso('pele',(.50,.30,.22),.7)
    for k,y in enumerate((.35,2.05,3.75)):
        R=5.3+.25*k; faixa(R,R+.10,y-.50,y+.02,mf); curva([(R*math.cos(a),y+.04,cz+R*math.sin(a)) for a in A_],.045,ou); curva([(R*math.cos(a),y-.50,cz+R*math.sin(a)) for a in A_],.04,ou); faixa(R,R+1.5,y-.56,y-.50,mad); faixa(R+1.45,R+1.55,y-.5,y+1.3,esc); [curva([(R*math.cos(a+d_),y-.10-.20*math.sin(u*pi),cz+(R-.02)*math.sin(a+d_)) for u in np.linspace(0,1,8) for d_ in ((u-.5)*.16,)],.022,ou) for a in np.linspace(.0,pi,18)]
        for i,a in enumerate(np.linspace(-.1,pi+.1,16)):
            torno('colC',[(.05,0),(.04,.1),(.04,1.05),(.07,1.15)],ou,10,(( R+.06)*math.cos(a),y,cz+(R+.06)*math.sin(a))); g=torno('gl',[(0,-.05),(.05,0),(0,.05)],gl,10,((R-.06)*math.cos(a),y+.30,cz+(R-.06)*math.sin(a))); 
            if i<15:
                for q in range(2): b_=a+(.06+.10*q)+rr.uniform(-.01,.01); x,z=(R+.42)*math.cos(b_),cz+(R+.42)*math.sin(b_); h=rr.uniform(.16,.34); torno('gente',[(0,0),(.15,0),(.17,.15),(.06,h+.10),(0,h+.12)],rr.choice(pc),10,(x,y-.05,z)); torno('cab',[(0,-.12),(.09,-.05),(.10,.03),(.06,.11),(0,.13)],pl,10,(x,y+h+.17,z)); torno('cabelo',[(0,.15),(.08,.12),(.115,.04),(.105,-.02),(.10,.03),(0,.10)],rr.choice(pc),10,(x,y+h+.18,z+.02))
        for a in (.35,1.1,1.57,2.05,2.8): ponto('lc',((R-.25)*math.cos(a),y+.35,cz+(R-.25)*math.sin(a)),13,(1.,.58,.28),.12)
    # lustre
    LY,LZ=3.55,4.6; cr=boneco_mat('lustre',8); cm,n=material('cristal'); g_=n('ShaderNodeBsdfPrincipled',saida=None); g_.inputs['Base Color'].default_value=(1,.95,.86,1); g_.inputs['Roughness'].default_value=.04; g_.inputs['Transmission Weight'].default_value=.85; g_.inputs['IOR'].default_value=1.5; g_.inputs['Emission Color'].default_value=(1,.7,.4,1); g_.inputs['Emission Strength'].default_value=.25; fecha(n,g_.outputs[0])
    gt=torno('gota',[(0,-.055),(.022,-.02),(.012,.02),(0,.03)],cm,6,(0,-60,0),False); ac,n=material('acesa'); at=n('ShaderNodeAttribute',_p=dict(attribute_name='on',attribute_type='OBJECT'),saida=None).outputs['Fac']; e_=n('ShaderNodeEmission',Color=(1.,.52,.16,1),Strength=n.conta('MULTIPLY',at,38.)); fecha(n,e_); ac.cycles.emission_sampling='NONE'; fl=torno('luz',[(0,-.035),(.022,-.01),(.014,.035),(0,.075)],ac,8,(0,-60,0)); k_=0
    for R,y,q in ((1.35,0.,22),(.95,.42,16),(.55,.78,10)):
        curva([(R*math.cos(a),LY+y,LZ+R*math.sin(a)) for a in np.linspace(0,2*pi,40,endpoint=False)],.035,ou,True)
        for i in range(q):
            a=i/q*2*pi; x,z=R*math.cos(a),LZ+R*math.sin(a); torno('bocal',[(0,0),(.035,0),(.02,.03),(.018,.13),(0,.13)],mf,8,(x,LY+y,z)); o=copia(fl,(x,LY+y+.17,z)); k_+=1; f0=300+int(i/q*26)+int(y*14)
            for f,v in ((1,0.),(f0,0.),(f0+4,1.6),(f0+9,1.)): o['on']=v; o.keyframe_insert('["on"]',frame=f)
            for j in range(4 if R>1 else 3): copia(gt,(x*(1-.02*j),LY+y-.09-.085*j,LZ+(z-LZ)*(1-.02*j)),a)
            if i%2==0: [copia(gt,(x*(1-u)+x*.62*u,LY+y+.02+.36*u-.16*math.sin(u*pi),LZ+(z-LZ)*(1-.38*u)),a,.8) for u in (.2,.4,.6,.8)]
    torno('eixo',[(0,-.35),(.05,-.3),(.10,-.1),(.05,.1),(.04,.8),(.12,1.),(.04,1.15),(.02,2.6),(0,2.6)],ou,16,(0,LY,LZ)); LL=ponto('lustreL',(0,LY+.25,LZ),0,(1.,.72,.42),.75)
    for f,v in ((1,0),(300,0),(322,520),(345,900),(FIM,900)): LL.data.energy=v; LL.data.keyframe_insert('energy',frame=f)
    # plateia de verdade
    so=('corpo','rosto:neutra','palp:aberta','mao:R:aberta','mao:L:aberta'); M_=Ator('senhor',so=so); D_=Ator('esposa',so=so); base=[M_,D_]; POS={}
    for a in base:
        a.poe(0,0,0); hh=a.onde('chest'); ab=0
        for nome,dx in (('abre',.17),('fecha',.035)):
            for l,sg in (('R',-1),('L',1)): a.alcanca(l,J(sg*dx,hh.z+.06,.36),J(sg,-.9,0),palma=J(-sg,.15,.1),dedos=J(-sg*.12,.85,.45))
            POS[a.nome,nome]={b.name:b.rotation_quaternion.copy() for b in a.arm.pose.bones if b.name[:2] in ('ua','fa','ha')}
    assento=[]; n_=0
    for r_,(z,xs) in enumerate(((3.55,(-2.3,-1.25,1.2,2.35)),(4.65,(-1.85,-.78,.80,1.80)),(5.75,(-2.25,-1.18,1.12,2.15)))):
        for i,x in enumerate((-3.2,-2.2,-1.2,-.4,.4,1.2,2.2,3.2)): caixa('enc',(x+.1*(r_%2),Y0+.55,z+.36),(.86,1.1,.13),ve,.05); curva([(x+.1*(r_%2)-.40+.8*u,Y0+1.10+.10*math.sin(u*pi),z+.36) for u in np.linspace(0,1,9)],.030,ou)
        for i,x in enumerate(xs):
            b0=base[(i+r_)%2]; a=clona(b0,f'p{n_}'); e_=rr.uniform(.95,1.06); a.arm.scale=(e_,)*3; n_+=1; up=440+rr.randint(0,26)+(2-r_)*5; gy=pi-math.atan2(-x,2.6+r_)*.5
            for f,y in ((1,Y0-.48),(up,Y0-.48),(up+5,Y0-.30),(up+11,Y0+.03),(up+15,Y0)): a.poe(x,z,gy,y,f=f)
            for o_ in ('hips','chest','head','nk'): a.gira(o_,(0,0,0),F0)
            a.gira('chest',(.30,0,0),up); a.gira('chest',(.34,0,0),up+5); a.gira('chest',(.0,0,0),up+14); f=F0; ab='fecha'
            [(setattr(a.arm.pose.bones[b_],'rotation_quaternion',q),a.arm.pose.bones[b_].keyframe_insert('rotation_quaternion',frame=F0)) for b_,q in POS[b0.nome,'fecha'].items()]; f=up+10
            while f<FIM:
                ab='abre' if ab=='fecha' else 'fecha'; [(setattr(a.arm.pose.bones[b_],'rotation_quaternion',q),a.arm.pose.bones[b_].keyframe_insert('rotation_quaternion',frame=f)) for b_,q in POS[b0.nome,ab].items()]; a.gira('hips',(0,0,.03*math.sin(f*.3+n_)),f); f+=rr.choice((3,4,4,5))
            em_dois(a.arm)
    for a in base: a.poe(0,-60,0)
    # ele
    d=Ator('erik'); d.rosto('h_neutra',F0); d.palp('aberta',F0); d.cenho(.30,F0); d.mao('R','solta',F0); d.mao('L','solta',F0)
    for f in range(F0,386,6):
        u=(f-F0)/96; z=-1.0+2.20*min(1,u); t=(f-F0)/15*pi; c_=math.sin(t); am=1 if u<.95 else .3; d.poe(0,z,0,f=f); d.sobe((0,-.012+abs(math.cos(t))*.018,0),f); d.gira('hips',(.02,0,.02*c_),f); d.gira('chest',(0,.06*c_*am,0),f); d.gira('head',(-.06*u,0,0),f)
        for l,sg in (('R',1),('L',-1)): a=c_*sg*am; d.gira('ul'+l,(-.42*a,0,0),f); d.gira('ll'+l,(.08+.5*max(0,-a+.15),0,0),f); d.gira('ua'+l,(.28*a-.05,0,-sg*.16),f); d.gira('fa'+l,(-.25-.12*a,0,0),f)
        d.gira('cA',(.10+.03*c_,0,0),f); d.gira('cB',(.10,.04*c_,0),f); d.gira('cC',(.12,0,0),f)
    for l in 'RL': [d.gira(o_+l,(0,0,0),392) for o_ in ('ul','ll')]
    d.poe(0,1.20,0,f=392); d.poe(0,1.20,0,f=FIM)
    def pose(f,inc,dr,ql,cabx,ol=(0,1.2,7)):
        d.gira('hips',(inc*.35,0,0),f); d.sobe((0,-.01,-.10*inc),f); d.gira('chest',(inc*.65,0,0),f); s.frame_set(f); o=d.onde('chest')
        R0,R1,R2=o+J(-.26,-.26,.14),o+J(-.58,.16,.22),o+J(-.05,.04,.26); L0,L1=o+J(.26,-.26,.14),o+J(.58,.16,.22)
        d.alcanca('R',(R0.lerp(R1,dr) if dr>=0 else R0.lerp(R2,-dr)),J(-1,-.6,-.2),palma=J(.4,.3,1) if dr>=0 else J(.2,0,-1),dedos=J(-.75,.35,.45) if dr>.3 else (J(1,.25,.1) if dr<0 else J(-.1,-.9,.3)),f=f); d.alcanca('L',L0.lerp(L1,ql),J(1,-.6,-.2),palma=J(-.4,.3,1),dedos=J(.75,.35,.45) if ql>.3 else J(.1,-.9,.3),f=f); d.olha(J(*ol),f,1. if cabx else .4); 
    for f,i,r_,l_ in ((396,0,0,0),(412,0,.05,.05),(430,-.05,.55,.55),(446,-.07,1,1),(466,-.07,1,1),(482,.0,-.7,.8),(494,.62,-1,.9),(508,.85,-1,.9),(522,.80,-1,.9),(540,.10,-1,.45),(541,.02,-1,.10),(556,-.02,-1,.05),(580,.01,-1,.05),(604,.03,-1,.05),(640,.0,-1,.05)): pose(f,i,r_,l_,i<.3,(0,1.0 if f<540 else 1.35,7) if f<541 else (-.5+.3*math.sin(f*.05),1.35,7))
    d.mao('R','aberta',430); d.mao('L','aberta',430); d.pisca(420); d.rosto('h_terno',452); d.pisca(552); d.palp('meia',584); d.palp('fechada',588); d.palp('aberta',606); d.cenho(.55,452); d.cenho(.50,FIM); em_dois(d.arm)
    # rosas que chegam ao palco
    for i in range(20):
        f0=462+i*7+rr.randint(0,4); x0,x1=rr.uniform(-2,2),rr.choice((-1,1))*rr.uniform(.45,1.9); z1=rr.uniform(.9,1.9); o=rosa(f'r{i}',(0,-50,0),(0,1,0),rr.uniform(.040,.050),i,True,.22)
        for k in range(0,23,2):
            u=k/20
            if u<=1: p=J(x0+(x1-x0)*u,-.1+.15*u+2.3*4*u*(1-u)*.55,5.2+(z1-5.2)*u)
            else: p=J(x1,.06,z1)
            o.location=p; o.rotation_quaternion=Q((1,0,0),u*7+i)@Q((0,1,0),i*1.3) if u<1 else Q((0,0,1),i*1.7)@Q((1,0,0),1.35); o.keyframe_insert('location',frame=f0+k); o.keyframe_insert('rotation_quaternion',frame=f0+k)
        o.location=J(0,-50,0); o.keyframe_insert('location',frame=f0-1); [setattr(z_,'interpolation','CONSTANT') for c in curvas(o) for z_ in c.keyframe_points if z_.co.x==f0-1]
    # petalas
    pt=torno('petala',[(0,0),(.016,.002),(.020,.006),(.012,.010),(0,.009)],pano('petalaP',(.50,.03,.05)),7,(0,-60,0))
    for i in range(70):
        o=copia(pt,(0,-60,0),0,rr.uniform(.8,1.5)); x,z=rr.uniform(-1.6,1.6),rr.uniform(.2,2.6); f0=rr.randint(470,600); v=rr.uniform(.020,.034); o.rotation_mode='XYZ'
        for k in range(0,150,10): o.location=J(x+.12*math.sin(k*.09+i),max(.01,3.3-v*k),z+.10*math.cos(k*.07+i)); o.rotation_euler=(k*.07+i,k*.05,i); o.keyframe_insert('location',frame=f0+k); o.keyframe_insert('rotation_euler',frame=f0+k)
        o.location=J(0,-60,0); o.keyframe_insert('location',frame=f0-1)
    sp=foco('seguidor',(.9,4.3,8.3),(0,1.0,1.2),0,(1.,.90,.74),.30,.10,.35); 
    for f,v in ((1,0),(330,0),(360,1500),(FIM,1500)): sp.data.energy=v; sp.data.keyframe_insert('energy',frame=f)
    area('contraluz',(0,3.6,-1.8),(0,1.1,1.2),120,(.45,.62,1.),1.2); area('fundoL',(0,3.9,-.6),(0,1.2,-2.9),170,(1.,.70,.42),2.4); area('tras',(-1.6,2.2,-3.0),(0,1.2,0),45,(.40,.55,1.),.8); nevoa((0,2.0,3.0),(10,6.6,11),.011,(1.,.86,.70))
    a=Camera('a',25,2.8); a.em(F0,(.40,1.10,-2.36),(.0,1.55,2.),(0,1.2,-1.0)); a.em(384,(.20,1.22,-1.35),(.0,1.95,4.),(0,1.3,1.1))
    b=Camera('b',42,2.8); b.em(385,(.50,.66,7.25),(.02,1.12,1.2),(0,1.2,1.2)); b.em(540,(.20,.86,6.55),(.0,1.05,1.2),(0,1.2,1.2))
    c=Camera('c',72,2.2); c.em(541,(-.62,1.42,4.15),(.02,1.33,1.2),(0,1.5,1.45)); c.em(FIM,(-.30,1.46,3.65),(.0,1.36,1.2),(0,1.5,1.45)); corta([(F0,a),(385,b),(541,c)])
globals()['ato'+ATO](); qs=[]; FINAL=PCT==100
for t in QS.split(','):
    if '-' in t: a,b=t.split('-'); qs+=list(range(int(a),int(b)+1))
    else: qs.append(int(t))
rende(os.path.join(AQUI,'fantasma' if FINAL else 'provaf'),qs,1152 if FINAL else 1280,864 if FINAL else 960,am=AM,pct=PCT,expo=.30 if ATO=='1' else .12)

# folhagem: um ramo cheio de folhas miúdas (R tom, G recorte) e uma touceira de capim (B tom, A recorte)
import cairocffi as c, numpy as np, math, random
from PIL import Image
S=1024; random.seed(7)
def sup():
    s=c.ImageSurface(c.FORMAT_ARGB32,S,S); x=c.Context(s); x.scale(S,S); return s,x
def arr(s): 
    a=np.frombuffer(s.get_data(),np.uint8).reshape(S,S,4).copy(); al=a[...,3].astype(np.float32); t=np.where(al>0,a[...,2]*255.0/np.maximum(al,1),0); return t.clip(0,255).astype(np.uint8),a[...,3]
def folha(x,px,py,a,l,w,t):
    x.save(); x.translate(px,py); x.rotate(a)
    for lado,dt in((1,-.07),(-1,.07)):
        x.move_to(0,0); x.curve_to(l*.25,lado*w*1.15,l*.7,lado*w*.95,l,0); x.line_to(0,0); g=c.LinearGradient(0,0,l,0); k=t+dt; g.add_color_stop_rgb(0,*[max(0,k-.16)]*3); g.add_color_stop_rgb(.6,*[k]*3); g.add_color_stop_rgb(1,*[min(1,k+.12)]*3); x.set_source(g); x.fill()
    x.set_line_width(w*.10); x.set_source_rgb(*[min(1,t+.2)]*3); x.move_to(0,0); x.line_to(l*.93,0); x.stroke(); x.set_line_width(w*.05); x.set_source_rgb(*[max(0,t-.12)]*3)
    for i in range(1,6):
        q=l*i/6.5
        for s in(1,-1): x.move_to(q,0); x.line_to(q+l*.13,s*w*.75*math.sin(math.pi*(i/6.5)**.8)); x.stroke()
    x.restore()
s,x=sup()
# três camadas, da mais funda e escura à mais alta e clara
for cam in range(3):
    for k in range(7):
        a=k*2*math.pi/7+cam*.45+random.uniform(-.2,.2); L=random.uniform(.34,.45)*(1-.13*cam); px=py=.5; b=a; n=9; x.set_source_rgb(*[.22+.05*cam]*3); P=[(px,py,b)]
        for i in range(n): b+=random.uniform(-.13,.13); px+=math.cos(b)*L/n; py+=math.sin(b)*L/n; P.append((px,py,b))
        x.set_line_width(.006); x.move_to(P[0][0],P[0][1]); [x.line_to(p[0],p[1]) for p in P[1:]]; x.stroke()
        for i in range(2,n+1):
            u=P[i]
            for sd in((1,-1) if i<n else(0,)):
                l=random.uniform(.075,.105)*(1-.25*abs(i/n-.5)); folha(x,u[0],u[1],u[2]+sd*random.uniform(.65,1.05),l,l*random.uniform(.2,.27),.30+.15*cam+random.uniform(-.08,.12))
R,G=arr(s)
s,x=sup()  # capim: base embaixo (v=0), pontas para cima
for i in range(46):
    f=i/46; bx=.5+random.gauss(0,.10); h=random.uniform(.45,.97)*(1-.0*f); tx=bx+random.gauss(0,.17); w=random.uniform(.011,.020); t=.26+.42*f+random.uniform(-.06,.1); tx=min(.96,max(.04,tx)); m=(bx+(tx-bx)*.25, h*.6)
    x.move_to(bx-w,0); x.curve_to(m[0]-w,h*.35,m[0]-w*.8,m[1],tx,h); x.curve_to(m[0]+w*.8,m[1],m[0]+w,h*.35,bx+w,0); g=c.LinearGradient(0,0,0,h); g.add_color_stop_rgb(0,*[t*.35]*3); g.add_color_stop_rgb(.4,*[t]*3); g.add_color_stop_rgb(1,*[min(1,t+.2)]*3); x.set_source(g); x.fill()
B,A=arr(s)
def sangra(t,a): # espalha a cor para fora do recorte, sem borda escura
    import cv2
    k=t.astype(np.float32)*(a>128); w=(a>128).astype(np.float32); o=t.astype(np.float32).copy(); f=np.zeros_like(o); ff=np.zeros_like(o)
    for r in(5,17,65): n=cv2.blur(k,(r,r)); d=cv2.blur(w,(r,r)); q=(ff==0)&(d>.002); f[q]=(n/np.maximum(d,1e-5))[q]; ff[q]=1
    return np.where(a>128,o,np.where(ff>0,f,110)).clip(0,255).astype(np.uint8)
R=sangra(R,G);B=sangra(B,A); O='/home/claude/real/real3d/t/'
Image.fromarray(np.dstack([R,G,B])).resize((512,512),Image.LANCZOS).save(O+'s_mato.webp',quality=88); Image.fromarray(np.dstack([A,A,A])).resize((512,512),Image.LANCZOS).save(O+'s_mato2.webp',quality=88)
v=np.dstack([np.where(G>97,R,60)]*3); u=np.dstack([np.where(A>97,B,60)]*3)[::-1]; Image.fromarray(np.hstack([v,u]).astype(np.uint8)).save('/tmp/mato.png')

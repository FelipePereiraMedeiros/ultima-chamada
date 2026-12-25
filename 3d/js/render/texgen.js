/* Texturas pintadas por código, geradas uma vez na placa de vídeo (nenhum arquivo de imagem para baixar).
   Cada canal guarda o claro e escuro de um material; a cor continua vindo do vértice. */
import * as THREE from '../vendor/three.module.min.js';

const NOISE = `
float h1(vec2 p){ p = fract(p*vec2(0.1031,0.1030)); p += dot(p,p.yx+33.33); return fract((p.x+p.y)*p.x*7.13); }
vec2 h2(vec2 p){ return vec2(h1(p),h1(p+71.7)); }
float vn(vec2 u, float p){ vec2 i = floor(u), f = fract(u); f = f*f*(3.0-2.0*f); return mix(mix(h1(mod(i,p)),h1(mod(i+vec2(1,0),p)),f.x),mix(h1(mod(i+vec2(0,1),p)),h1(mod(i+vec2(1,1),p)),f.x),f.y); }
float vn2(vec2 u, vec2 p){ vec2 i = floor(u), f = fract(u); f = f*f*(3.0-2.0*f); return mix(mix(h1(mod(i,p)),h1(mod(i+vec2(1,0),p)),f.x),mix(h1(mod(i+vec2(0,1),p)),h1(mod(i+vec2(1,1),p)),f.x),f.y); }
float fb(vec2 u, float p){ return vn(u*p,p)*0.5+vn(u*p*2.0,p*2.0)*0.27+vn(u*p*4.0,p*4.0)*0.15+vn(u*p*8.0,p*8.0)*0.08; }
/* células: x distância ao centro, y distância à borda, z sorteio, w luz de cima à esquerda */
vec4 cells(vec2 uv, float p, float jit){ vec2 u = uv*p, i = floor(u), f = fract(u); vec2 mr = vec2(0), mg = vec2(0); float md = 9.0; for (int y=-1;y<=1;y++) for (int x=-1;x<=1;x++){ vec2 g = vec2(x,y), r = g+0.5+(h2(mod(i+g,p))-0.5)*jit-f; float d = dot(r,r); if (d<md){ md=d; mr=r; mg=g; } }
  float e = 9.0; vec2 en = vec2(0); for (int y=-2;y<=2;y++) for (int x=-2;x<=2;x++){ vec2 g = mg+vec2(x,y), r = g+0.5+(h2(mod(i+g,p))-0.5)*jit-f; if (dot(mr-r,mr-r)>1e-4){ vec2 n = normalize(r-mr); float d = dot(0.5*(mr+r),n); if (d<e){ e=d; en=n; } } }
  return vec4(sqrt(md),e,h1(mod(i+mg,p)+13.0),dot(en,normalize(vec2(-0.8,0.6)))); }
/* pinceladas curtas: folhas de grama, fibras, palha */
float strokes(vec2 uv, float p, float len, float wid, float ang, float spread, float seed){ vec2 u = uv*p, i = floor(u), f = fract(u); float o = 0.0; for (int y=-2;y<=2;y++) for (int x=-2;x<=2;x++){ vec2 g = vec2(x,y), c = mod(i+g,p)+seed, r = f-g-h2(c); float a = ang+(h1(c+5.0)-0.5)*spread, s = sin(a), k = cos(a); vec2 q = vec2(r.x*k+r.y*s,-r.x*s+r.y*k); float l = len*(0.6+0.7*h1(c+9.0)), t = clamp(q.y/l,0.0,1.0); float w = wid*(1.0-t*0.85); float m = smoothstep(w,w*0.4,abs(q.x-t*t*(h1(c+3.0)-0.5)*0.5))*step(0.0,q.y)*step(q.y,l); o = max(o,m*(0.35+0.65*t)*(0.6+0.4*h1(c+1.0))); } return o; }
`;
const P = {
  /* R grama, G terra batida, B laje, A areia */
  chao: `float g = 0.2+0.32*fb(uv,6.0); g = max(g, strokes(uv,22.0,1.7,0.3,0.35,1.7,0.0)*0.72); g = max(g, strokes(uv+0.37,27.0,1.6,0.26,-0.4,2.0,40.0)*0.86); g = max(g, strokes(uv+0.71,17.0,1.7,0.2,0.1,2.4,80.0)*0.95);
    float d = 0.22+0.55*fb(uv,8.0); vec4 pe = cells(uv+0.01*vn(uv*20.0,20.0),30.0,0.9); float pm = step(0.8,pe.z)*smoothstep(0.36,0.3,pe.x+(pe.z-0.9)*0.9); d = mix(d*(1.0-0.35*step(0.8,pe.z)*smoothstep(0.52,0.3,pe.x)), 0.5+0.3*(pe.z-0.8)*3.0+0.26*pe.w*smoothstep(0.02,0.3,0.34-pe.x+0.2), pm); d -= 0.16*smoothstep(0.055,0.0,cells(uv+0.03*vn(uv*9.0,9.0),7.0,1.0).y)*smoothstep(0.45,0.7,vn(uv*5.0,5.0));
    vec2 w = uv+0.012*vec2(vn(uv*18.0,18.0),vn(uv*18.0+7.0,18.0)); vec4 l = cells(w,8.0,0.8); float st = 0.5+(l.z-0.5)*0.34+0.16*(fb(uv,16.0)-0.5)*2.0; st += 0.26*l.w*smoothstep(0.14,0.045,l.y); st *= smoothstep(0.012,0.06,l.y)*0.78+0.22; float cr = cells(uv+0.05*vn(uv*12.0+3.0,12.0),11.0,1.0).y; st -= 0.13*smoothstep(0.03,0.0,cr)*step(0.6,l.z); st += 0.1*strokes(uv,40.0,0.5,0.3,1.0,6.0,9.0)*smoothstep(0.06,0.0,l.y);
    float rp = uv.y*15.0+vn(uv*4.0,4.0)*1.5+vn(uv*9.0,9.0)*0.35, rf = fract(rp); float sa = 0.4+0.32*smoothstep(0.0,0.72,rf)*smoothstep(1.0,0.76,rf)*(0.55+0.7*vn(uv*7.0,7.0))+0.13*(vn(uv*220.0,220.0)-0.5)+0.12*(fb(uv,5.0)-0.5); vec4 sh = cells(uv,22.0,0.9); sa = mix(sa,0.78+0.2*sh.w,step(0.93,sh.z)*smoothstep(0.2,0.15,sh.x));
    o = vec4(g,d,st,sa);`,
  /* R madeira, G pedra, B casca, A folhagem maciça (o eixo x acompanha o comprimento da peça) */
  matA: `vec2 q = vec2(uv.x*2.0,uv.y*14.0); float kn = 0.0; vec4 k = cells(uv,3.0,0.7); float ring = k.x*9.0; float wr = vn2(vec2(uv.x*4.0,uv.y*30.0)+vec2(0.0,smoothstep(0.35,0.0,k.x)*2.0*step(0.6,k.z)),vec2(4.0,30.0)); float w = 0.36+0.34*wr+0.16*vn2(vec2(uv.x*10.0,uv.y*90.0),vec2(10.0,90.0)); w -= 0.24*smoothstep(0.62,0.9,vn2(vec2(uv.x*3.0+4.0,uv.y*44.0),vec2(3.0,44.0))); w = mix(w,0.28+0.2*sin(ring*6.0),step(0.72,k.z)*smoothstep(0.16,0.1,k.x));
    vec4 c = cells(uv+0.03*vn(uv*8.0,8.0),6.0,0.9), c2 = cells(uv,17.0,1.0); float s = 0.5+0.13*(c.z-0.5)+0.2*c.w*smoothstep(0.2,0.0,c.y)+0.3*(fb(uv,7.0)-0.5)+0.07*c2.w*smoothstep(0.3,0.0,c2.y); s -= 0.3*smoothstep(0.022,0.0,cells(uv+0.06*vn(uv*7.0+2.0,7.0),3.0,1.0).y)*smoothstep(0.35,0.6,vn(uv*4.0+9.0,4.0)); s -= 0.16*step(0.86,vn(uv*70.0,70.0));
    float bx = uv.y*11.0+0.9*vn2(uv*vec2(5.0,11.0),vec2(5.0,11.0)), bf = abs(fract(bx)-0.5)*2.0; float b = 0.18+0.55*smoothstep(0.1,0.75,bf)*(0.6+0.6*vn2(vec2(uv.x*9.0,floor(bx)),vec2(9.0,11.0)))+0.18*vn2(uv*vec2(18.0,60.0),vec2(18.0,60.0)); b *= 0.75+0.25*smoothstep(0.0,0.12,abs(fract(uv.x*7.0+h1(vec2(mod(floor(bx),11.0),1.0)))-0.5));
    vec4 f = cells(uv,12.0,0.9), f2 = cells(uv+0.31,17.0,0.9); float fo = max((0.62-f.x)*1.3*(0.5+0.6*f.z), (0.5-f2.x)*1.35*(0.4+0.6*f2.z))+0.12*f.w; o = vec4(w,s,b,clamp(fo+0.16,0.0,1.0));`,
  /* R reboco, G palha, B telhas, A metal gasto e tecido */
  matB: `float a = 0.55+0.34*(fb(uv,4.0)-0.5)+0.1*(vn(uv*90.0,90.0)-0.5); vec4 c = cells(uv+0.05*vn(uv*6.0,6.0),4.0,1.0); a -= 0.24*smoothstep(0.02,0.0,c.y)*smoothstep(0.5,0.75,vn(uv*3.0,3.0)); a -= 0.16*smoothstep(0.55,0.8,vn(uv*5.0+3.0,5.0));
    float s = 0.12+0.2*fb(uv,8.0); s = max(s,strokes(uv.yx,20.0,2.2,0.24,0.0,0.7,0.0)*0.8); s = max(s,strokes(uv.yx+0.43,24.0,2.0,0.2,0.15,1.1,50.0));
    vec2 t = vec2(uv.x*8.0,uv.y*8.0); float ry = floor(t.y); t.x += 0.5*mod(ry,2.0); vec2 id = vec2(mod(floor(t.x),8.0),mod(ry,8.0)), f = fract(t); float ti = 0.42+0.3*(h1(id+3.0)-0.5)+0.24*f.y+0.1*(fb(uv,12.0)-0.5)*2.0; float cu = 0.1+0.16*pow(abs(f.x-0.5)*2.0,2.5); ti *= smoothstep(cu-0.05,cu+0.06,f.y)*0.7+0.3; ti *= smoothstep(0.0,0.05,f.x)*smoothstep(1.0,0.95,f.x)*0.4+0.6;
    vec4 m1 = cells(uv,13.0,1.0); float m = 0.5+0.2*(0.5-m1.x)+0.1*m1.w*smoothstep(0.4,0.0,m1.y)+0.22*(fb(uv,6.0)-0.5)+0.14*strokes(uv,9.0,0.9,0.02,1.1,3.0,2.0); o = vec4(a,s,ti,m);`,
  /* cachos para as copas: R claro e escuro da folha larga, G recorte; B e A para agulhas */
  folha: `vec2 p = uv*2.0-1.0; float al = 0.0, sh = 0.5; for (int i=0;i<13;i++){ float fi = float(i), a = fi*2.4+0.4, r = 0.62*sqrt((fi+0.3)/13.0); vec2 c = vec2(cos(a),sin(a))*r; float d = a+(h1(vec2(fi,2.0))-0.5)*1.4; vec2 e = p-c, q = vec2(e.x*cos(d)+e.y*sin(d),-e.x*sin(d)+e.y*cos(d)); float t = (q.x+0.27)/0.56; float w = 0.155*sin(3.1416*clamp(t,0.0,1.0))*(1.15-0.45*t); float m = step(0.0,t)*step(t,1.0)*smoothstep(w,w-0.02,abs(q.y)); if (m>0.4){ al = 1.0; sh = 0.34+0.42*h1(vec2(fi,7.0))+0.2*t+0.12*sign(q.y)-0.18*smoothstep(0.02,0.0,abs(q.y)); } }
    float na = 0.0, ns = 0.5; vec2 n = vec2(p.x,uv.y); for (int i=0;i<5;i++){ float fi = float(i), a = (fi-2.0)*0.36; vec2 e = vec2(p.x,uv.y-0.02), q = vec2(e.x*cos(a)-e.y*sin(a),e.x*sin(a)+e.y*cos(a)); float L = 0.96-0.13*abs(fi-2.0), t = q.y/L; float tw = fract(q.y*19.0-abs(q.x)*13.0), w = 0.17*sin(3.1416*clamp(t*0.9+0.08,0.0,1.0)); float m = step(0.0,t)*step(t,1.0)*step(abs(q.x),w)*step(tw,0.62); m = max(m,step(abs(q.x),0.016)*step(0.0,t)*step(t,0.98)); if (m>0.5){ na = 1.0; ns = 0.24+0.5*t+0.18*h1(vec2(fi,floor(q.y*19.0-abs(q.x)*13.0))); } } o = vec4(sh,al,ns,na);`,
};
/* devolve { chao, matA, matB, folha } como texturas repetíveis com níveis de mip */
export function makeTextures(r, size = 512) {
  const sc = new THREE.Scene(), cam = new THREE.Camera(), out = {}, quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); quad.frustumCulled = false; sc.add(quad);
  const tm = r.toneMapping, cc = r.getClearAlpha(); r.toneMapping = THREE.NoToneMapping;
  for (const k in P) {
    const S = k === 'chao' ? size * 2 : k === 'folha' ? 256 : size, rt = new THREE.WebGLRenderTarget(S, S, { depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, anisotropy: size > 256 ? 4 : 1 });
    quad.material = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, blending: THREE.NoBlending, vertexShader: 'varying vec2 uv_; void main(){ uv_ = uv; gl_Position = vec4(position.xy,0.0,1.0); }', fragmentShader: `precision highp float; varying vec2 uv_; ${NOISE} void main(){ vec2 uv = uv_; vec4 o; ${P[k]} gl_FragColor = clamp(o,0.0,1.0); }` });
    r.setRenderTarget(rt); r.render(sc, cam); quad.material.dispose(); out[k] = rt.texture;
  }
  r.setRenderTarget(null); r.toneMapping = tm; r.setClearAlpha(cc); quad.geometry.dispose(); return out;
}

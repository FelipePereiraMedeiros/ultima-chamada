/* Pós-processamento próprio: cena -> brilho em 1/4, 1/8 e 1/16 -> acabamento numa passada só. */
import * as THREE from '../vendor/three.module.min.js';
const V = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy,0.0,1.0); }', V2 = THREE.Vector2;
const mt = (u, f) => new THREE.ShaderMaterial({ uniforms: u, vertexShader: V, fragmentShader: f, depthTest: false, depthWrite: false, toneMapped: false });
export class Pos {
  constructor(R, T) {
    this.R = R; const x = R.getContext(); this.tipo = x.getExtension('EXT_color_buffer_float') ? { type: THREE.UnsignedInt101111Type, format: THREE.RGBFormat } : { type: THREE.HalfFloatType };
    this.S = new THREE.Scene(); this.C = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); this.q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); this.q.frustumCulled = false; this.S.add(this.q);
    this.claro = mt({ t: { value: null }, p: { value: new V2() } }, 'varying vec2 vUv; uniform sampler2D t; uniform vec2 p; vec3 s(vec2 o){ vec3 c = clamp(texture2D(t,vUv+o*p).rgb,0.0,14.0); if (!(c.r+c.g+c.b < 100.0)) c = vec3(0.0); float l = dot(c,vec3(0.2126,0.7152,0.0722)); return c*smoothstep(1.35,1.9,l); } void main(){ gl_FragColor = vec4((s(vec2(-1.0,-1.0))+s(vec2(1.0,-1.0))+s(vec2(-1.0,1.0))+s(vec2(1.0,1.0)))*0.25,1.0); }');
    this.borra = mt({ t: { value: null }, d: { value: new V2() } }, 'varying vec2 vUv; uniform sampler2D t; uniform vec2 d; void main(){ vec3 c = texture2D(t,vUv).rgb*0.2270270; c += (texture2D(t,vUv+d*1.3846154).rgb+texture2D(t,vUv-d*1.3846154).rgb)*0.3162162; c += (texture2D(t,vUv+d*3.2307692).rgb+texture2D(t,vUv-d*3.2307692).rgb)*0.0702703; gl_FragColor = vec4(c,1.0); }');
    this.fim = mt({ t: { value: null }, a: { value: null }, b: { value: null }, c: { value: null }, uT: T, p: { value: new V2() }, uF: { value: 0 }, uE: { value: 1 }, uV: { value: 0.75 } }, `varying vec2 vUv; uniform sampler2D t,a,b,c; uniform vec2 p; uniform float uT,uF,uE,uV; float h(vec2 q){ return fract(sin(dot(q,vec2(12.9898,78.233)))*43758.5453); }
      vec3 le(vec2 u){ vec3 k = min(texture2D(t,u).rgb,vec3(14.0)); return (k.r+k.g+k.b < 100.0) ? k : vec3(0.0); } float lu(vec3 k){ float l = dot(k,vec3(0.3,0.59,0.11)); return sqrt(l/(l+0.35)); }
      vec3 aces(vec3 c){ const mat3 a = mat3(0.59719,0.07600,0.02840,0.35458,0.90834,0.13383,0.04823,0.01566,0.83777), b = mat3(1.60475,-0.10208,-0.00327,-0.53108,1.10813,-0.07276,-0.07367,-0.00605,1.07602); c = a*c; c = (c*(c+0.0245786)-0.000090537)/(c*(0.983729*c+0.4329510)+0.238081); return clamp(b*c,0.0,1.0); }
      void main(){ vec2 d = vUv-0.5; vec3 k = le(vUv);
        if (uF > 0.5) { float nw = lu(le(vUv+vec2(-p.x,-p.y)*0.75)), ne = lu(le(vUv+vec2(p.x,-p.y)*0.75)), sw = lu(le(vUv+vec2(-p.x,p.y)*0.75)), se = lu(le(vUv+p*0.75)), m = lu(k), mi = min(m,min(min(nw,ne),min(sw,se))), ma = max(m,max(max(nw,ne),max(sw,se)));
          if (ma-mi > max(0.035,ma*0.10)) { vec2 g = vec2(-((nw+ne)-(sw+se)),(nw+sw)-(ne+se)); float r = max((nw+ne+sw+se)*0.03125,0.0078); g = clamp(g/(min(abs(g.x),abs(g.y))+r),-6.0,6.0)*p; vec3 A = 0.5*(le(vUv-g*0.1667)+le(vUv+g*0.1667)), B = A*0.5+0.25*(le(vUv-g*0.5)+le(vUv+g*0.5)); float lb = lu(B); k = (lb < mi || lb > ma) ? A : B; } }
        k += (texture2D(a,vUv).rgb*0.30+texture2D(b,vUv).rgb*0.32+texture2D(c,vUv).rgb*0.38)*0.55;
        k *= 1.0-smoothstep(0.28,0.95,length(d*vec2(0.95,1.0)))*uV; k = aces(k*1.15*uE); k = pow(k,vec3(1.0/2.2)); float l = dot(k,vec3(0.3,0.59,0.11)); k = mix(vec3(l),k,0.96); k = mix(k,k*vec3(0.95,0.99,1.06),1.0-smoothstep(0.0,0.35,l)); k += (h(vUv*917.0+fract(uT))-0.5)*0.022; gl_FragColor = vec4(k,1.0); }`);
    this.n = [];
  }
  alvo(w, h, s = 0, z = false) { return new THREE.WebGLRenderTarget(Math.max(1, w | 0), Math.max(1, h | 0), { ...this.tipo, samples: s, depthBuffer: z, generateMipmaps: false }); }
  tamanho(w, h, s) { this.solta(); this.w = w; this.h = h; this.cena = this.alvo(w, h, s, true); for (const k of [4, 8, 16]) this.n.push([this.alvo(w / k, h / k), this.alvo(w / k, h / k)]); this.fim.uniforms.uF.value = s < 3 ? 1 : 0; this.fim.uniforms.p.value.set(1 / w, 1 / h); this.dois = null; }
  solta() { this.cena?.dispose(); this.dois?.dispose(); this.n.forEach((x) => x.forEach((y) => y.dispose())); this.n = []; }
  passa(m, rt) { this.q.material = m; this.R.setRenderTarget(rt); this.R.render(this.S, this.C); }
  render(S, cam, dt) {
    const R = this.R; R.setRenderTarget(this.cena); R.render(S, cam); let src = this.cena;
    if (this.ao) { this.dois ||= new THREE.WebGLRenderTarget(this.w, this.h, { type: THREE.HalfFloatType, depthBuffer: false }); const ac = R.autoClear; R.autoClear = false; this.ao.renderToScreen = false; this.ao.render(R, this.dois, src, dt); R.autoClear = ac; if (this.ao.needsSwap !== false) src = this.dois; }
    const n = this.n, c = this.claro.uniforms, b = this.borra.uniforms; c.t.value = src.texture; c.p.value.set(1 / this.w, 1 / this.h); this.passa(this.claro, n[0][0]);
    n.forEach(([x, y], i) => { let e = x; if (i) e = n[i - 1][0]; b.t.value = e.texture; b.d.value.set(1 / x.width, 0); this.passa(this.borra, y); b.t.value = y.texture; b.d.value.set(0, 1 / x.height); this.passa(this.borra, x); });
    const f = this.fim.uniforms; f.t.value = src.texture; f.a.value = n[0][0].texture; f.b.value = n[1][0].texture; f.c.value = n[2][0].texture; this.passa(this.fim, null);
  }
}

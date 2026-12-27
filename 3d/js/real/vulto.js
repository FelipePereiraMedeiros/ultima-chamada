/* Vulto: a silhueta de quem ainda está a caminho pela rede, parada na névoa. Uma folha só, com o recorte de cada um
   (fontes3d/assar/ a refaz), sempre virada para quem olha. */
import * as THREE from '../vendor/three.module.min.js';
import { RAIZ, novoEf } from './assets.js';
import { T0, RU } from './mat.js';
import { VULTOS } from './folhas.js';
let folha = null; const P = new THREE.PlaneGeometry(1, 1).translate(0, 0.5, 0);
export function vulto(id) {
  folha ||= new THREE.TextureLoader().load(RAIZ + 'vultos.webp'); const { cols, lins, quem } = VULTOS, [i, L, A] = quem[id] || [0, 1, 2], u = novoEf(), g = new THREE.Group(), inner = new THREE.Group();
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { ...u, t: { value: folha }, q: { value: new THREE.Vector4((i % cols) / cols, 1 - (((i / cols) | 0) + 1) / lins, 1 / cols, 1 / lins) }, d: { value: new THREE.Vector2(L, A) }, uT: T0, tRu: { value: RU } },
    vertexShader: 'varying vec2 v; uniform vec2 d; void main(){ v = uv; vec4 c = modelMatrix*vec4(0.0,0.0,0.0,1.0); float s = length(modelMatrix[1].xyz); vec3 r = normalize(vec3(viewMatrix[0][0],0.0,viewMatrix[2][0])); gl_Position = projectionMatrix*viewMatrix*vec4(c.xyz+r*position.x*d.x*s+vec3(0.0,position.y*d.y*s,0.0),1.0); }',
    fragmentShader: 'varying vec2 v; uniform sampler2D t; uniform vec4 q; uniform vec2 d; uniform float uT,uGhost,uFlash; uniform highp sampler3D tRu; void main(){ vec2 w = v*d; float n = texture(tRu,vec3(w*0.05,uT*0.012)).r*0.6+texture(tRu,vec3(w*0.13+0.4,uT*0.03)).r*0.4; vec2 o = (vec2(n,texture(tRu,vec3(w*0.07+0.7,uT*0.02)).r)-0.5)*0.05; vec2 p = clamp(v+o,0.0,1.0); float a = texture2D(t,q.xy+p*q.zw).a, b = smoothstep(0.25,0.75,a), f = b*smoothstep(0.0,0.35,v.y+n*0.25-0.05)*uGhost; if (f < 0.01) discard; float borda = b*(1.0-smoothstep(0.75,1.0,a)); gl_FragColor = vec4(vec3(0.006,0.008,0.012)*(0.6+n)+vec3(0.10,0.045,0.015)*borda+uFlash*0.4,f*0.94); }' });
  const o = new THREE.Mesh(P, m); o.frustumCulled = false; inner.add(o); g.add(inner); return { g, inner, bones: {}, u, scale: 1, kind: 'vulto', id, vulto: true, free: () => m.dispose() };
}

/* Materiais e uniformes comuns. Todos os objetos do mundo recebem a mesma névoa, o mesmo vento e o mesmo recorte
   que abre a visão quando algo alto fica entre a câmera e o jogador. */
import * as THREE from '../vendor/three.module.min.js';

export const U = {
  uTime: { value: 0 }, tMist: { value: null }, uMistCol: { value: new THREE.Color(0x8f8aa3) }, uHero: { value: new THREE.Vector3(0, -50, 0) },
  uHole: { value: new THREE.Vector4(0, 0, 0, 0) }, uRim: { value: new THREE.Color(0xffb48a) }, uNight: { value: 0 },
  tA: { value: null }, tB: { value: null }, tLeaf: { value: null },
};
const HEAD_V = `attribute vec2 fxa; varying vec2 vFx; varying vec3 vW; uniform float uTime;`;
const HEAD_F = `varying vec2 vFx; varying vec3 vW; uniform float uTime; uniform sampler2D tMist; uniform vec3 uMistCol; uniform vec4 uHole; uniform vec3 uRim;
float ign(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(0.06711056,0.00583715)))); }`;
export const MIST_F = `
  { vec4 mst = texture2D(tMist, vW.xz/208.0+0.5); float mv = mst.r; float hgt = clamp(1.15 - vW.y*0.11, 0.35, 1.0);
    vec3 gray = vec3(dot(gl_FragColor.rgb, vec3(0.3,0.5,0.2)));
    gl_FragColor.rgb = mix(gl_FragColor.rgb, mix(gray*0.7, uMistCol, 0.55), mv*0.8*hgt); }`;
export function patch(mat, { hole = false, wind = false, rim = 0, extraU = {}, vHead = '', fHead = '', vMain = '', fMain = '', fEnd = '', key = '' } = {}) {
  mat.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, U, extraU);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>\n${HEAD_V}\n${vHead}`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>\n vFx = fxa; ${wind ? `{ vec4 w0 = modelMatrix*vec4(transformed,1.0); float a = sin(uTime*1.3+w0.x*0.35+w0.z*0.22)+0.5*sin(uTime*2.7+w0.x*0.9); transformed.x += a*fxa.y; transformed.z += a*fxa.y*0.5; }` : ''} ${vMain}`)
      .replace('#include <project_vertex>', `#include <project_vertex>\n { vec4 wp = vec4(transformed,1.0);\n#ifdef USE_INSTANCING\n wp = instanceMatrix*wp;\n#endif\n vW = (modelMatrix*wp).xyz; }`);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>\n${HEAD_F}\n${fHead}`)
      .replace('#include <clipping_planes_fragment>', `#include <clipping_planes_fragment>\n ${hole ? `if (uHole.w > 0.0 && vW.y > 1.9) { float d = length((gl_FragCoord.xy-uHole.xy)*vec2(1.0,0.8)); if (gl_FragCoord.z < uHole.z && d < uHole.w && ign(gl_FragCoord.xy) > smoothstep(0.55,1.0,d/uHole.w)*1.0+0.12) discard; }` : ''}`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>\n totalEmissiveRadiance += diffuseColor.rgb*vFx.x; ${fMain}`)
      .replace('#include <opaque_fragment>', `${rim ? `{ float rf = pow(1.0-clamp(dot(normalize(vViewPosition), normal),0.0,1.0),3.0); outgoingLight += uRim*rf*${rim.toFixed(2)}; }` : ''} ${fEnd}\n#include <opaque_fragment>\n${MIST_F}`);
  };
  mat.customProgramCacheKey = () => `${hole}${wind}${rim}${key}`;
  return mat;
}
/* cenário */
export let envMat = patch(new THREE.MeshLambertMaterial({ vertexColors: true }), { hole: true, wind: true, key: 'env',
  vHead: 'attribute vec4 lp; varying vec4 vL;', vMain: 'vL = lp;',
  /* projeta a textura pelo plano dominante da peça; a parte fracionária de w guarda musgo (<0.5) ou areia (>0.5) */
  fHead: 'varying vec4 vL; uniform sampler2D tA,tB;',
  fMain: `if (vL.w > 1.5) { vec3 dx = dFdx(vL.xyz), dy = dFdy(vL.xyz), a = abs(cross(dx,dy)); vec2 q, gx, gy; if (a.z >= a.x && a.z >= a.y) { q = vL.xy; gx = dx.xy; gy = dy.xy; } else if (a.y >= a.x) { q = vL.xz; gx = dx.xz; gy = dy.xz; } else { q = vL.zy; gx = dx.zy; gy = dy.zy; }
      float id = floor(vL.w), ms = fract(vL.w)-0.02; vec4 s = id < 5.5 ? textureGrad(tA,q,gx,gy) : textureGrad(tB,q,gx,gy); float k = mod(id-2.0,4.0), t = k < 0.5 ? s.r : k < 1.5 ? s.g : k < 2.5 ? s.b : s.a;
      diffuseColor.rgb *= 0.5+t*0.98; diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb*vec3(1.1,1.0,0.86), (t-0.5)*1.2);
      float up = inverseTransformDirection(normal,viewMatrix).y; if (ms > 0.46) diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.62,0.42,0.22), smoothstep(0.45,0.95,up)*(ms-0.45)*1.6*(0.5+0.8*s.g)); else if (ms > 0.02 && (id == 3.0 || id == 8.0 || id == 4.0)) { float m = smoothstep(0.62-ms,0.92-ms*0.6,up*0.75+(s.a-0.4)*0.6+(0.55-t)*0.35)*(id == 4.0 ? 0.5 : id == 8.0 ? 0.42 : 1.0); diffuseColor.rgb = mix(diffuseColor.rgb, mix(vec3(0.07,0.12,0.04),vec3(0.24,0.33,0.1),s.a), m*0.8); } }` });
/* folhas: cartões recortados com a normal da copa, para a luz correr macia pela árvore inteira */
const LEAF = { vHead: 'attribute vec3 luv; varying vec3 vLu;', vMain: 'vLu = luv;', fHead: 'varying vec3 vLu; uniform sampler2D tLeaf;' };
export let leafMat = patch(new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }), { hole: true, wind: true, key: 'leaf', ...LEAF, fMain: '{ vec4 s = texture2D(tLeaf,vLu.xy); vec2 g = vLu.z < 0.5 ? s.rg : s.ba; if (g.y < 0.38) discard; diffuseColor.rgb *= 0.42+g.x*1.15; normal = normalize(vNormal); totalEmissiveRadiance += diffuseColor.rgb*0.06; }' });
export const leafDepth = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, side: THREE.DoubleSide });
leafDepth.onBeforeCompile = (sh) => { sh.uniforms.tLeaf = U.tLeaf; sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 luv; varying vec3 vLu;').replace('#include <begin_vertex>', '#include <begin_vertex>\n vLu = luv;'); sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vLu; uniform sampler2D tLeaf;').replace('#include <map_fragment>', 'vec4 s = texture2D(tLeaf,vLu.xy); if ((vLu.z < 0.5 ? s.g : s.a) < 0.38) discard;'); };
export let plainMat = patch(new THREE.MeshLambertMaterial({ vertexColors: true }), { key: 'plain' });

/* cabelo, serpentes, véus e chamas ondulam por vértice; o contorno usa a mesma conta */
const SWAY = '{ transformed += fxa.y*vec3(sin(uTime*2.3+position.y*9.0+position.x*7.0),0.6*sin(uTime*1.9+position.x*11.0+position.z*6.0),cos(uTime*2.0+position.z*8.0+position.y*6.0)); }';
/* personagens: três degraus de luz, contorno e reflexo de borda */
const ramp = new THREE.DataTexture(new Uint8Array([95, 95, 170, 170, 232, 255, 255, 255]), 8, 1, THREE.RedFormat);
ramp.minFilter = ramp.magFilter = THREE.LinearFilter; ramp.needsUpdate = true;
let NOVO = null;
/* troca de estilo: daqui em diante, quem pedir material recebe a versão realista */
export function usaRealista(F) { NOVO = F; envMat = F.env; leafMat = F.folha; plainMat = F.simples; }
export function charMat() {
  const u = { uFlash: { value: 0 }, uFlashCol: { value: new THREE.Color(0xffffff) }, uStone: { value: 0 }, uGhost: { value: 1 }, uTint: { value: new THREE.Color(0, 0, 0) } };
  if (NOVO) return NOVO.pessoa(u);
  const m = patch(new THREE.MeshToonMaterial({ vertexColors: true, gradientMap: ramp }), {
    rim: 0.34, extraU: u, key: 'char', vMain: SWAY, fHead: 'uniform float uFlash,uStone,uGhost; uniform vec3 uFlashCol,uTint;',
    fMain: 'if (uGhost < 0.99 && ign(gl_FragCoord.xy) > uGhost) discard; { float g = dot(diffuseColor.rgb, vec3(0.35,0.5,0.15)); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(g*0.9+0.09), uStone); totalEmissiveRadiance *= 1.0-uStone; }',
    fEnd: 'outgoingLight += uTint; outgoingLight = mix(outgoingLight, uFlashCol, uFlash);',
  });
  m.userData.u = u; return m;
}
export function outlineMat(w = 0.016) {
  const u = { uGhost: { value: 1 }, uLine: { value: new THREE.Color(0x120d14) }, uW: { value: w } };
  const m = new THREE.MeshBasicMaterial({ color: 0xffffff, side: THREE.BackSide });
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, U, u);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 snor; attribute vec2 fxa; uniform float uW,uTime; varying vec3 vW;').replace('#include <begin_vertex>', 'vec3 transformed = position + snor*uW; ' + SWAY + ' if (dot(snor,snor) < 0.0004) transformed = vec3(0.0,-99.0,0.0);')
      .replace('#include <project_vertex>', '#include <project_vertex>\n vW = (modelMatrix*vec4(transformed,1.0)).xyz;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>\nuniform vec3 uLine; uniform float uGhost; varying vec3 vW; uniform sampler2D tMist; uniform vec3 uMistCol;\nfloat ign(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(0.06711056,0.00583715)))); }`)
      .replace('#include <opaque_fragment>', `if (uGhost < 0.99 && ign(gl_FragCoord.xy) > uGhost) discard; outgoingLight = uLine;\n#include <opaque_fragment>\n${MIST_F}`);
  };
  m.customProgramCacheKey = () => 'outline'; m.userData.u = u; if (NOVO) m.visible = false; return m;
}

/* itens e armas: cada superfície tem desenho e reflexo próprios. O reflexo é um céu inventado, visto pela câmera,
   e por isso corre pela lâmina quando a mão balança; a força dele segue a luz que chega à peça. */
const itemRamp = new THREE.DataTexture(new Uint8Array([70, 104, 150, 186, 214, 236, 250, 255]), 8, 1, THREE.RedFormat); itemRamp.minFilter = itemRamp.magFilter = THREE.LinearFilter; itemRamp.needsUpdate = true;
export function itemMat(u) {
  if (NOVO) return NOVO.item(u);
  const m = patch(new THREE.MeshToonMaterial({ vertexColors: true, gradientMap: itemRamp }), {
    rim: 0.22, extraU: u, key: 'item', vHead: 'attribute float srf; varying float vS; varying vec3 vO;', vMain: 'vS = srf; vO = position;',
    fHead: `uniform float uFlash,uStone,uGhost; uniform vec3 uFlashCol,uTint; varying float vS; varying vec3 vO;
      float ih(vec3 p){ p = fract(p*0.3183+0.1); p *= 17.0; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
      float in3(vec3 p){ vec3 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(mix(ih(i),ih(i+vec3(1,0,0)),f.x),mix(ih(i+vec3(0,1,0)),ih(i+vec3(1,1,0)),f.x),f.y),mix(mix(ih(i+vec3(0,0,1)),ih(i+vec3(1,0,1)),f.x),mix(ih(i+vec3(0,1,1)),ih(i+vec3(1,1,1)),f.x),f.y),f.z); }`,
    fMain: `float sid = floor(vS+0.01), sax = fract(vS+0.01); vec3 q3 = sax < 0.2 ? vO : sax < 0.45 ? vO.xzy : vO.zyx; float sw = 0.0;
      if (uGhost < 0.99 && ign(gl_FragCoord.xy) > uGhost) discard;
      if (sid == 3.0) { float g = in3(vec3(q3.xy*46.0,q3.z*5.0)), g2 = in3(vec3(q3.xy*130.0,q3.z*9.0)); diffuseColor.rgb *= 0.62+0.5*g+0.24*g2; diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb*vec3(1.12,0.98,0.82), g); }
      else if (sid == 4.0) { float g = in3(vO*95.0), g2 = in3(vO*17.0); diffuseColor.rgb *= 0.74+0.28*g+0.24*g2; }
      else if (sid == 5.0) { float a = sin(q3.x*330.0)*sin(q3.z*330.0+q3.y*330.0); diffuseColor.rgb *= 0.9+0.09*a+0.16*(in3(vO*22.0)-0.4); }
      else if (sid == 6.0) { float g = in3(vec3(q3.xy*34.0,q3.z*7.0)); diffuseColor.rgb = mix(diffuseColor.rgb*vec3(0.84,0.74,0.58), diffuseColor.rgb, smoothstep(0.1,0.6,g)); }
      else if (sid == 7.0) { float g = in3(vO*26.0)*0.6+in3(vO*70.0)*0.4, c = abs(in3(vO*9.0)-0.5); diffuseColor.rgb *= (0.62+0.62*g)*mix(0.55,1.0,smoothstep(0.0,0.035,c)); }
      else if (sid == 10.0) { diffuseColor.rgb *= 0.84+0.3*in3(vO*30.0); }
      else if (sid == 11.0) { float g = in3(vO*21.0)*0.6+in3(vO*62.0)*0.4; sw = smoothstep(0.4,0.62,g); diffuseColor.rgb = mix(diffuseColor.rgb, mix(vec3(0.085,0.034,0.017),vec3(0.24,0.094,0.036),in3(vO*90.0)), sw); }
      else if (sid == 2.0) { diffuseColor.rgb *= 0.74+0.42*in3(vO*40.0); }
      { float g = dot(diffuseColor.rgb, vec3(0.35,0.5,0.15)); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(g*0.9+0.09), uStone); totalEmissiveRadiance *= 1.0-uStone; }`,
    fEnd: `if (sid > 0.5 && uStone < 0.5) { vec3 V = normalize(vViewPosition), R = reflect(-V,normal), L = min(reflectedLight.directDiffuse+reflectedLight.indirectDiffuse,vec3(4.0))/max(diffuseColor.rgb,vec3(0.03)); L = min(L,vec3(1.7)); float nv = clamp(dot(V,normal),0.0,1.0), fr = pow(1.0-nv,3.0), key = pow(max(dot(R,vec3(-0.42,0.66,0.62)),0.0),1.0), sky = smoothstep(-0.45,0.75,R.y+R.x*0.15), hz = smoothstep(0.16,0.0,abs(R.y+0.12+R.x*0.22));
        if (sid == 1.0 || sid == 2.0 || sid == 11.0) { float k = sid == 1.0 ? 1.0 : sid == 2.0 ? 0.55 : 0.6*(1.0-sw); vec3 met = diffuseColor.rgb*(0.16+0.72*sky*sky+0.42*hz)*L*0.98+(diffuseColor.rgb*0.7+0.3)*L*(1.5*pow(key,22.0)+0.35*fr); outgoingLight = mix(outgoingLight, met+totalEmissiveRadiance, k*0.88); }
        else if (sid == 8.0) { outgoingLight = outgoingLight*(0.55+0.6*nv)+L*(1.3*pow(key,40.0)+0.55*fr)+diffuseColor.rgb*L*0.5*smoothstep(0.1,-0.8,R.y); }
        else if (sid == 9.0) { float f = fract(dot(floor(normal*3.5),vec3(0.31,0.47,0.63))); outgoingLight = outgoingLight*(0.55+0.75*f)+diffuseColor.rgb*0.35*sky+L*(1.1*pow(key,16.0)+0.4*fr); }
        else if (sid == 12.0) { outgoingLight += (diffuseColor.rgb*0.7+0.12)*L*(0.9*pow(key,12.0)+0.5*fr); }
        else if (sid == 4.0 || sid == 6.0 || sid == 10.0) { outgoingLight += (diffuseColor.rgb*0.6+0.1)*L*(sid == 6.0 ? 0.45 : 0.32)*pow(key,9.0); } }
      outgoingLight += uTint; outgoingLight = mix(outgoingLight, uFlashCol, uFlash);`,
  });
  m.userData.u = u; return m;
}

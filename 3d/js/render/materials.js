/* Materiais e uniformes comuns. Todos os objetos do mundo recebem a mesma névoa, o mesmo vento e o mesmo recorte
   que abre a visão quando algo alto fica entre a câmera e o jogador. */
import * as THREE from '../vendor/three.module.min.js';

export const U = {
  uTime: { value: 0 }, tMist: { value: null }, uMistCol: { value: new THREE.Color(0x8f8aa3) }, uHero: { value: new THREE.Vector3(0, -50, 0) },
  uHole: { value: new THREE.Vector4(0, 0, 0, 0) }, uRim: { value: new THREE.Color(0xffb48a) }, uNight: { value: 0 },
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
export const envMat = patch(new THREE.MeshLambertMaterial({ vertexColors: true }), { hole: true, wind: true, key: 'env' });
export const plainMat = patch(new THREE.MeshLambertMaterial({ vertexColors: true }), { key: 'plain' });

/* personagens: três degraus de luz, contorno e reflexo de borda */
const ramp = new THREE.DataTexture(new Uint8Array([95, 95, 170, 170, 232, 255, 255, 255]), 8, 1, THREE.RedFormat);
ramp.minFilter = ramp.magFilter = THREE.LinearFilter; ramp.needsUpdate = true;
export function charMat() {
  const u = { uFlash: { value: 0 }, uFlashCol: { value: new THREE.Color(0xffffff) }, uStone: { value: 0 }, uGhost: { value: 1 }, uTint: { value: new THREE.Color(0, 0, 0) } };
  const m = patch(new THREE.MeshToonMaterial({ vertexColors: true, gradientMap: ramp }), {
    rim: 0.34, extraU: u, key: 'char', fHead: 'uniform float uFlash,uStone,uGhost; uniform vec3 uFlashCol,uTint;',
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
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 snor; uniform float uW; varying vec3 vW;').replace('#include <begin_vertex>', 'vec3 transformed = position + snor*uW; if (dot(snor,snor) < 0.0004) transformed = vec3(0.0,-99.0,0.0);')
      .replace('#include <project_vertex>', '#include <project_vertex>\n vW = (modelMatrix*vec4(transformed,1.0)).xyz;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>\nuniform vec3 uLine; uniform float uGhost; varying vec3 vW; uniform sampler2D tMist; uniform vec3 uMistCol;\nfloat ign(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(0.06711056,0.00583715)))); }`)
      .replace('#include <opaque_fragment>', `if (uGhost < 0.99 && ign(gl_FragCoord.xy) > uGhost) discard; outgoingLight = uLine;\n#include <opaque_fragment>\n${MIST_F}`);
  };
  m.customProgramCacheKey = () => 'outline'; m.userData.u = u; return m;
}

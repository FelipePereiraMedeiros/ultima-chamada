/* O que todos os objetos do cenário dividem: o relógio, a folha das copas e os três materiais do mundo (mundo.js os cria). */
import * as THREE from '../vendor/three.module.min.js';
export const U = { uTime: { value: 0 }, tLeaf: { value: null }, uMol: { value: 0.3 } };
export let envMat = null, leafMat = null, plainMat = null;
export function materiaisDoMundo(W) { envMat = W.env; leafMat = W.folha; plainMat = W.simples; }
/* a sombra da copa também é recortada folha a folha */
export const leafDepth = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, side: THREE.DoubleSide });
leafDepth.onBeforeCompile = (sh) => { sh.uniforms.tLeaf = U.tLeaf; sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 luv; varying vec3 vLu;').replace('#include <begin_vertex>', '#include <begin_vertex>\n vLu = luv;'); sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vLu; uniform sampler2D tLeaf;').replace('#include <map_fragment>', 'vec4 s = texture2D(tLeaf,vLu.xy); if ((vLu.z < 0.5 ? s.g : s.a) < 0.38) discard;'); };

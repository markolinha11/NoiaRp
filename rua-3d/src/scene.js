import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js';

// Sun + baked light. Large surfaces read lightmaps, details read light stored per vertex.
const MAT = { // roughness multiplier, normal strength, textured?
  asphalt:[1,1.3,1], asphalt2:[1.3,.9,1], cement:[1,1,1], concrete:[1,.9,1], plaster:[1,.9,1], brick:[1,1.4,1], roof:[1,1.5,1], rust:[.9,1,1], dirt:[1,1.3,1], grama:[1.1,1.2,1], mato:[1.1,1.1,1], placa:[.7,0,1], ramos:[.55,0,1],
  sand:[1,1,1], facade:[.75,1,1], floor:[.9,1,1], bark:[1,1.2,1], wood:[.8,.6,1], metal:[.42,0,0], gloss:[.26,0,0], flat:[.75,0,0], glass:[.06,0,0], prop:[.7,0,1], leaf:[.62,0,1] };

export async function loadCity(renderer, base = './', opt = {}) {
  const scene = new THREE.Scene();
  const cfg = await (await fetch(base + 'scene.json')).json();
  const sunDir = new THREE.Vector3(...cfg.sun), sunCol = new THREE.Color().setRGB(...cfg.sunColor);
  const aniso = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  const tl = new THREE.TextureLoader(opt.manager);
  const cache = {}, tex = (...a) => cache[a] ??= tex_(...a);
  const tex_ = async (f, srgb, wrap = true, flip = true) => { const t = await tl.loadAsync(base + 'tex/' + f); t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; if (wrap) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = aniso; t.flipY = flip; return t; };
  // phones with little memory get the 4096 mask at half size
  const half = t => { if (!opt.lowMem || t.image.width < 3000) return t; const c = document.createElement('canvas'); c.width = c.height = 2048; c.getContext('2d').drawImage(t.image, 0, 0, 2048, 2048); t.image = c; t.needsUpdate = true; return t; };
  const [env, sky] = await Promise.all([new HDRLoader(opt.manager).loadAsync(base + 'env.hdr'), tex('sky.jpg', false)]);
  env.mapping = THREE.EquirectangularReflectionMapping;
  const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromEquirectangular(env).texture;
  const light = new THREE.DirectionalLight(sunCol, 1); light.position.copy(sunDir).multiplyScalar(50); scene.add(light);
  const US = { uEnc:{value:cfg.enc}, uSun:{value:sunDir}, uSunCol:{value:sunCol}, uTime:{value:0}, uHaze:{value:.0034}, uIndGain:{value:1.12} };

  async function loadSector(k) {
  const [gltf, ind, mask] = await Promise.all([new GLTFLoader(opt.manager).loadAsync(base + `rua_${k}.glb`), tex(`lm_ind_${k}.webp`, false, false, false), tex(`lm_mask_${k}.webp`, false, false, false).then(half)]), U = { ...US, uInd: { value: ind }, uMask: { value: mask } };
  const made = {}, make = async key => {
    const lm = key[0] === 'L', name = key.slice(2), [ro, ns, tx] = MAT[name], leaf = name === 'leaf';
    const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: ro, metalness: 0 });
    if (tx) mat.map = await tex(leaf ? 'leaf_d.webp' : name + '_d.jpg', true, !leaf);
    if (ns) { mat.normalMap = mat.roughnessMap = await tex(name + '_n.jpg', false); mat.normalScale.setScalar(ns); }
    if (leaf) { mat.alphaTest = .42; mat.side = THREE.DoubleSide; mat.alphaToCoverage = true; }
    mat.defines = { ...mat.defines, ...(lm ? { LM:1 } : {}), ...(leaf ? { LEAF:1 } : {}), ...(['grama', 'mato', 'dirt'].includes(name) ? { SOIL:1 } : {}), ...(name === 'gloss' || name === 'glass' ? { SHINY:1 } : {}) };
    mat.onBeforeCompile = s => {
      Object.assign(s.uniforms, U);
      s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
        varying vec3 vW; uniform float uTime;
        #ifdef LM
          attribute vec2 uv1; varying vec2 vL;
        #else
          attribute vec4 _light; varying vec4 vLight;
        #endif`).replace('#include <begin_vertex>', `#include <begin_vertex>
        #ifdef LM
          vL = uv1;
        #else
          vLight = vec4(_light.rgb*_light.rgb, _light.a);
        #endif
        #ifdef LEAF
          float sw = smoothstep(.3, 3.5, position.y) * .035, ph = 0.;
          #ifdef USE_INSTANCING
            ph = instanceMatrix[3].x*.7+instanceMatrix[3].z;
          #endif
          transformed.xz += sw*vec2(sin(uTime*1.3+position.x*1.7+position.z+ph), cos(uTime*1.1+position.z*2.1+ph));
        #endif
        #ifdef USE_INSTANCING
          vW = (instanceMatrix*vec4(position, 1.)).xyz;
        #else
          vW = position;
        #endif`);
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
        varying vec3 vW; uniform vec3 uSun, uSunCol; uniform float uEnc, uHaze, uIndGain; vec3 gInd; float gSun;
        #ifdef LM
          uniform sampler2D uInd, uMask; varying vec2 vL;
        #else
          varying vec4 vLight;
        #endif`).replace('#include <color_fragment>', `#include <color_fragment>
        #ifdef LM
          vec3 li = texture2D(uInd, vL).rgb; gInd = li*li*uEnc; vec3 mk = texture2D(uMask, vL).rgb; gSun = mk.r;
          diffuseColor.rgb *= mk.g/.72; diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.30,.165,.095)*(.6+.4*mk.g), mk.b*.62);
        #else
          gInd = vLight.rgb*uEnc; gSun = vLight.a;
        #endif
        gInd *= uIndGain;`)
        .replace('#include <roughnessmap_fragment>', THREE.ShaderChunk.roughnessmap_fragment.replace('texelRoughness.g', 'texelRoughness.b'))
        .replace('#include <normal_fragment_begin>', leaf ? THREE.ShaderChunk.normal_fragment_begin.replace('gl_FrontFacing ? 1.0 : - 1.0', '1.0') : THREE.ShaderChunk.normal_fragment_begin)
        .replace('#include <normal_fragment_maps>', THREE.ShaderChunk.normal_fragment_maps.replace('mapN.xy *= normalScale;', 'mapN.z = sqrt(max(.05, 1.-dot(mapN.xy,mapN.xy))); mapN.xy *= normalScale;'))
        .replace('#include <lights_fragment_begin>', THREE.ShaderChunk.lights_fragment_begin.replace('getDirectionalLightInfo( directionalLight, directLight );', 'getDirectionalLightInfo( directionalLight, directLight ); directLight.color *= gSun;'))
        .replace('#include <lights_fragment_maps>', THREE.ShaderChunk.lights_fragment_maps.replace('irradiance += getIBLIrradiance( geometryNormal );', 'irradiance += gInd * PI;') + `
        { float oc = clamp(dot(gInd, vec3(.33))*1.3, 0., 1.);
        #ifdef SHINY
          oc = mix(oc, 1., .2)*.3; reflectedLight.directSpecular *= .2;
        #endif
        #ifdef LEAF
          oc = 0.; reflectedLight.directSpecular *= 0.;
        #endif
        #ifdef SOIL
          oc *= .12; reflectedLight.directSpecular *= .15;
        #endif
        radiance *= oc;
        #ifdef SHINY
          radiance = min(radiance, vec3(.5));
        #endif
        }
        #ifdef LEAF
          reflectedLight.directDiffuse += diffuseColor.rgb*vec3(.9,1.1,.35)*uSunCol*RECIPROCAL_PI*gSun*(.08+.22*saturate(-dot(normal, normalize((viewMatrix*vec4(uSun,0.)).xyz))));
        #endif`)
        .replace('#include <opaque_fragment>', `#include <opaque_fragment>
        { vec3 v = vW-cameraPosition; float d = length(v); v /= d; float f = 1.-exp(-d*uHaze); float s = max(dot(v,uSun),0.);
          vec3 hz = mix(vec3(.50,.55,.64), vec3(2.2,1.2,.52), pow(s,5.)*.75+.12); gl_FragColor.rgb = mix(gl_FragColor.rgb, hz, f); }`);
    };
    return mat; };
  await Promise.all(gltf.scene.children.map(async m => { const key = m.name.split('~')[0]; m.material = await (made[key] ??= make(key)); m.matrixAutoUpdate = false; if (key[0] === 'V' && 'ABSNQH'.includes(k)) { m.geometry.computeBoundingSphere(); m.userData.far = ({ flat: 75, prop: 80, wood: 170, bark: 120, dirt: 60, sand: 60, asphalt2: 70, cement: 90, glass: 170, gloss: 170, metal: 190, leaf: 260 })[key.slice(2)] || 300; } else if (key[0] === 'V' && k[0] === 'M') { m.geometry.computeBoundingSphere(); m.userData.rad = m.geometry.boundingSphere.radius; m.userData.far = { flat: 150, metal: 110, placa: 70, concrete: 170 }[key.slice(2)] || 130; } m.receiveShadow = key[0] === 'L' || ['V_cement', 'V_sand', 'V_dirt', 'V_asphalt2'].includes(key); }));
  gltf.scene.userData.textures = [ind, mask]; return gltf.scene;
  }
  const dome = new THREE.Mesh(new THREE.SphereGeometry(870, 48, 24), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: { t:{value:sky}, uSun:US.uSun },
    vertexShader: 'varying vec3 d; void main(){ d = position; gl_Position = projectionMatrix*vec4(mat3(viewMatrix)*position, 1.); gl_Position.z = gl_Position.w*.99999; }',
    fragmentShader: `varying vec3 d; uniform sampler2D t; uniform vec3 uSun;
      #include <common>
      void main(){ vec3 v = normalize(d); vec2 uv = vec2(atan(v.z,v.x)*.15915494+.5, 0.); float vv = asin(v.y)*.31830989+.5; uv.y = (vv-.48)/.52; uv.y = clamp(uv.y,.002,.998);
        vec3 c = textureGrad(t, uv, vec2(0.), vec2(0.)).rgb; c = c*c*9.; { float l = dot(c, vec3(.3,.6,.1)); c = mix(vec3(l), c, 1.5); c = pow(max(c,0.), vec3(1.25))*.72; } float s = max(dot(v,uSun),0.); c += vec3(1.,.62,.3)*(pow(s,900.)*14.+pow(s,60.)*1.1+pow(s,9.)*.35);
        gl_FragColor = vec4(c,1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }` }));
  dome.renderOrder = 10; dome.material.depthTest = true; dome.onBeforeRender = (r, s, cam) => dome.position.copy(cam.position); dome.frustumCulled = false; scene.add(dome);
  return { scene, uniforms: US, cfg, light, sunDir, loadSector };
}

// Light volume: how bright the air is, and whether the sun reaches it, every 25 cm. One per sector.
export async function loadAir(base, k) {
  const [im, inf] = await Promise.all([new THREE.ImageLoader().loadAsync(base + `tex/ar_${k}.webp`), fetch(base + `ar_${k}.json`).then(r => r.json())]), H = inf.h, W = im.width / 3, D = im.height / H, c = document.createElement('canvas'); c.width = im.width; c.height = im.height;
  const x = c.getContext('2d', { willReadFrequently: true, colorSpace: 'srgb' }); x.drawImage(im, 0, 0); const p = x.getImageData(0, 0, c.width, c.height).data;
  const a = new Uint8Array(W * D * H * 4), b = new Uint8Array(W * D * H * 4);
  for (let j = 0; j < D * H; j++) for (let i = 0; i < W; i++) { const o = (j * W + i) * 4, s = (j * im.width + i) * 4, u = s + W * 4, v = u + W * 4; for (let q = 0; q < 3; q++) { a[o + q] = p[s + q]; b[o + q] = p[u + q]; } a[o + 3] = p[v]; b[o + 3] = 255; }
  const mk = d => { const t = new THREE.Data3DTexture(d, W, D, H); t.minFilter = t.magFilter = THREE.LinearFilter; t.unpackAlignment = 1; t.needsUpdate = true; return t; };
  return { a: mk(a), b: mk(b), dim: [W, D, H], g0: inf.g0, cel: inf.cel || .25, hz: inf.hz || [0, 0], raw: [a, b] };
}
// each moving thing has its own set, pointed at the sector it is in
export const newAir = () => ({ uA: { value: null }, uB: { value: null }, uDim: { value: new THREE.Vector3(1, 1, 1) }, uO: { value: new THREE.Vector4() }, uRot: { value: 0 }, uCel: { value: new THREE.Vector3(.25, 0, 0) }, uGround: { value: 0 } });
export function setAir(air, vol, st) { if (!vol) return; air.uA.value = vol.a; air.uB.value = vol.b; air.uDim.value.set(...vol.dim); air.uO.value.set(st.o[0], st.o[1], vol.g0[0], vol.g0[1]); air.uRot.value = st.ang === undefined ? st.rot : 10 + st.ang; air.uCel.value.set(vol.cel, vol.hz[0], vol.hz[1]); }
export function patchDynamic(mat, air, U, paint) {
  if (paint) { mat.defines = { ...mat.defines, CAR: 1 }; }
  mat.customProgramCacheKey = () => paint ? 'car' : 'dyn';
  mat.onBeforeCompile = s => {
    Object.assign(s.uniforms, air, U, paint ? { uPaint: { value: paint } } : {});
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
      varying vec3 vWc;
      #ifdef CAR
        varying vec2 vC;
      #endif`).replace('#include <project_vertex>', `#include <project_vertex>
      vWc = (modelMatrix*vec4(transformed,1.)).xyz;
      #ifdef CAR
        vC = uv;
      #endif`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      varying vec3 vWc; uniform highp sampler3D uA, uB; uniform vec3 uDim, uCel; uniform vec4 uO; uniform float uRot, uGround, uEnc, uIndGain; vec3 gInd; float gSun;
      #ifdef CAR
        varying vec2 vC; uniform vec3 uPaint;
      #endif`)
      .replace('#include <color_fragment>', `#include <color_fragment>
      #ifdef CAR
        diffuseColor.rgb *= mix(vec3(1.), uPaint, step(.5, vC.x));
      #endif`)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
      #ifdef CAR
        roughnessFactor = vC.y;
      #endif`)
      .replace('#include <lights_fragment_begin>', `{ vec2 p = vec2(vWc.x, -vWc.z)-uO.xy; vec2 l = uRot > 5. ? vec2(cos(uRot-10.)*p.x+sin(uRot-10.)*p.y, cos(uRot-10.)*p.y-sin(uRot-10.)*p.x) : uRot > .5 ? vec2(-p.y, p.x) : p; float h = vWc.y-uGround; vec3 q = vec3((l.y-uO.w)/uCel.x, (l.x-uO.z)/uCel.x, uCel.z > 0. ? clamp((h-uCel.y)/uCel.z,0.,1.) : h < 1.9 ? (h-.22)/.42 : 4.+(h-1.9)/1.3); q = (q+.5)/uDim; vec4 a = texture(uA, q); vec3 b = texture(uB, q).rgb;
        vec3 wn = inverseTransformDirection(normal, viewMatrix); vec3 li = mix(a.rgb*.92, b, clamp(wn.y*.5+.5,0.,1.)); gInd = li*li*uEnc*uIndGain; gSun = a.a; }
        ` + THREE.ShaderChunk.lights_fragment_begin.replace('getDirectionalLightInfo( directionalLight, directLight );', 'getDirectionalLightInfo( directionalLight, directLight ); directLight.color *= gSun;'))
      .replace('#include <lights_fragment_maps>', THREE.ShaderChunk.lights_fragment_maps.replace('irradiance += getIBLIrradiance( geometryNormal );', 'irradiance += gInd * PI;') + `
        { float oc = clamp(dot(gInd, vec3(.33)), 0., 1.);
        #ifdef CAR
          radiance = min(radiance*mix(clamp(oc*1.3,0.,1.), 1., .2)*.3, vec3(.5)); reflectedLight.directSpecular *= .2;
        #else
          radiance *= oc*.6;
        #endif
        }`);
  };
}

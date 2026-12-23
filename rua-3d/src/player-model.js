import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
// Loads the character. `patch(material, shiny)` lets the game add its light volume.
export async function loadPlayer(renderer, base = './', patch = () => {}) {
  const [g, speeds] = await Promise.all([new GLTFLoader().loadAsync(base + 'personagem.glb'), fetch(base + 'personagem.json').then(r => r.json())]);
  const tl = new THREE.TextureLoader(), an = Math.min(4, renderer.capabilities.getMaxAnisotropy());
  const tex = async (f, srgb) => { const t = await tl.loadAsync(base + 'tex/' + f); t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = an; return t; };
  const [skin, jd, jn, dd, dn] = await Promise.all([tex('skin.jpg', true), tex('jersey_d.jpg', true), tex('jersey_n.jpg'), tex('denim_d.jpg', true), tex('denim_n.jpg')]);
  const M = { skin: { map: skin, roughness: .58 }, cloth: { map: jd, normalMap: jn, roughness: .88, side: THREE.DoubleSide }, denim: { map: dd, normalMap: dn, roughness: .9, side: THREE.DoubleSide } };
  const root = g.scene;
  root.traverse(o => { if (!o.isMesh) return; const m = new THREE.MeshStandardMaterial({ vertexColors: true, ...M[o.material.name] }); if (m.normalMap) m.normalScale.setScalar(.8); m.shadowSide = THREE.DoubleSide; patch(m); o.material = m; o.castShadow = true; o.frustumCulled = false; });
  return { led: speeds.led, lfw: speeds.lfw, root, clips: Object.fromEntries(g.animations.map(a => [a.name, a])), speeds };
}

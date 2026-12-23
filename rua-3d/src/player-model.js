import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
// Loads the character. `patch(material)` lets the game add its light volume.
export async function loadPlayer(renderer, base = './', patch = () => {}) {
  const [g, speeds] = await Promise.all([new GLTFLoader().loadAsync(base + 'personagem.glb'), fetch(base + 'personagem.json').then(r => r.json())]);
  const tl = new THREE.TextureLoader(), an = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  const tex = async (f, srgb) => { const t = await tl.loadAsync(base + 'tex/' + f); t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = an; return t; };
  const [skin, sn, jd, jn, eye, hair, shoe] = await Promise.all([tex('skin.jpg', true), tex('skin_n.jpg'), tex('jersey_d.jpg', true), tex('jersey_n.jpg'), tex('olho.jpg', true), tex('cabelo.webp', true), tex('tenis.jpg', true)]);
  const M = { skin: { map: skin, normalMap: sn, roughness: .56 }, cloth: { map: jd, normalMap: jn, roughness: .86, side: THREE.DoubleSide }, olho: { map: eye, roughness: .12 }, cabelo: { map: hair, roughness: .62, side: THREE.DoubleSide, alphaTest: .4 }, tenis: { map: shoe, roughness: .7 } };
  const root = g.scene, face = [];
  root.traverse(o => { if (!o.isMesh) return; const n = o.material.name, m = new THREE.MeshStandardMaterial({ vertexColors: true, ...M[n] }); if (n === 'cloth') m.normalScale.setScalar(.7); m.shadowSide = THREE.DoubleSide; if (n === 'skin' || n === 'cabelo') face.push(o); patch(m); o.material = m; o.castShadow = n !== 'olho'; o.frustumCulled = false; });
  // blinking
  let tb = 2, b = 0; const blink = dt => { tb -= dt; if (tb < 0) { b += dt; if (b > .22) { b = 0; tb = 1.5 + Math.random() * 4; } } const w = b ? Math.sin(Math.min(1, b / .22) * Math.PI) : 0; for (const o of face) if (o.morphTargetInfluences) o.morphTargetInfluences[0] = w; };
  // the phone he takes to his ear
  const phone = new THREE.Mesh(new THREE.BoxGeometry(.074, .152, .009), new THREE.MeshStandardMaterial({ color: '#0b0c0e', roughness: .25 })); patch(phone.material); phone.visible = false; phone.castShadow = true;
  const hand = root.getObjectByName('finaR'); hand.add(phone);
  return { led: speeds.led, lfw: speeds.lfw, root, blink, phone, clips: Object.fromEntries(g.animations.map(a => [a.name, a])), speeds };
}

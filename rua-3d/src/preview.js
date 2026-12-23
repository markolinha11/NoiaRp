import * as THREE from 'three';
import { loadStreet } from './scene.js';
const q = new URLSearchParams(location.search), n = (k, d) => q.has(k) ? +q.get(k) : d;
const r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
r.setPixelRatio(n('dpr', 1)); r.setSize(innerWidth, innerHeight); r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = n('exp', .62); document.body.append(r.domElement);
const { scene, cfg } = await loadStreet(r);
const V = s => { const [x, y, z] = s.split(',').map(Number); return new THREE.Vector3(x, z, -y); };
window.shot = (p, t, fov) => { const c = new THREE.PerspectiveCamera(fov, innerWidth / innerHeight, .1, 900); c.position.copy(V(p)); c.lookAt(V(t)); r.info.reset(); r.render(scene, c); return { ...r.info.render, tex: r.info.memory.textures, cfg }; };
window.ready = true;

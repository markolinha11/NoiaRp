import * as THREE from 'three';
import { loadPlayer } from './player-model.js';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
const r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(innerWidth, innerHeight); r.toneMapping = THREE.ACESFilmicToneMapping; document.body.append(r.domElement);
const s = new THREE.Scene(); s.background = new THREE.Color('#8b95a0'); s.add(new THREE.HemisphereLight('#cfe0ff', '#8a7a68', 2.2)); const d = new THREE.DirectionalLight('#ffe0b8', 3); d.position.set(-2, 3, 3); s.add(d);
const p = await loadPlayer(r); const gr = new THREE.GridHelper(20, 40, '#555', '#777'); s.add(gr);
const L = [['idle', 1, 0], ['idle', 1, 180], ['idle', 1, 90], ['walk', 0, 90], ['walk', .25, 90], ['walk', .55, 30], ['walk', .8, 200], ['run', 0, 90], ['run', .18, 90], ['run', .37, 40], ['run', .55, 180], ['air', 0, 60]];
L.forEach(([n, t, a], i) => { const c = clone(p.root); c.position.x = (i - 5.5) * 1.05; c.rotation.y = a * Math.PI / 180; const m = new THREE.AnimationMixer(c); m.clipAction(p.clips[n]).play(); m.setTime(t); s.add(c); });
window.shot = (a, t, f) => { const c = new THREE.PerspectiveCamera(f, innerWidth / innerHeight, .05, 100); c.position.set(...a.split(',').map(Number)); c.lookAt(...t.split(',').map(Number)); r.render(s, c); return {}; }; window.ready = true;

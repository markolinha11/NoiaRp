import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { loadCity, loadAir, newAir, setAir, patchDynamic } from './scene.js';
import { loadCars, stepCar, coast, settle, drawCar } from './car.js';
import { loadPlayer } from './player-model.js';
import { World, loadGround } from './world.js';
import { plant } from './natureza.js';

const $ = i => document.getElementById(i), clamp = (v, a, b) => Math.max(a, Math.min(b, v)), damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
const touch = matchMedia('(pointer: coarse)').matches; document.body.classList.toggle('touch', touch);
const test = globalThis.__TEST__;

const r = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance', preserveDrawingBuffer: !!test });
r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = .62; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; $('tela').append(r.domElement);
let scale = Math.min(devicePixelRatio, touch ? 1.5 : 1.5); const cam = new THREE.PerspectiveCamera(55, 1, .08, 900);
const resize = () => { const w = innerWidth, h = innerHeight; r.setPixelRatio(scale); r.setSize(w, h); cam.aspect = w / h; cam.fov = w < h ? 68 : 52; cam.updateProjectionMatrix(); };
addEventListener('resize', resize); resize();

const man = new THREE.LoadingManager(); man.onProgress = (u, a, b) => { $('barra').style.width = Math.round(100 * a / Math.max(b, 34)) + '%'; };
async function boot(saved) {
  const lowMem = r.capabilities.maxTextureSize < 4096 || (navigator.deviceMemory || 8) <= 4;
  const [city, info, chao, mapa] = await Promise.all([loadCity(r, './', { manager: man, lowMem }), fetch('./cidade.json').then(x => x.json()), loadGround('./'), new THREE.ImageLoader().loadAsync('./tex/radar.webp')]);
  const { scene, uniforms: U, light, sunDir } = city, world = new World(info, chao), secs = {}, vols = {}, airP = newAir(), airB = newAir();
  const HS = { A: [-26, 26, -30, 130], B: [26, 78, -30, 130], S: [-46, 98, -64, -30], N: [-20, 50, 142, 174], Q: [286, 323, -62, 6], H: [50, 135, -330, -233] }, GH = info.sectors.H.giro, inH = (x, y) => { const a = x - GH[0], b = y - GH[1], u = GH[2] * a + GH[3] * b, v = GH[2] * b - GH[3] * a; return u > -25 && u < 7 && v > -7 && v < 44; }, PLANE = { o: [0, 0], rot: 0 };
  const zone = (x, y) => { for (const k in HS) { const q = HS[k]; if (vols[k] && x > q[0] && x < q[1] && y > q[2] && y < q[3] && (k !== 'H' || inH(x, y))) return k; } return 'M'; }, light3d = (air, x, y) => { const k = zone(x, y); setAir(air, vols[k], k === 'M' ? PLANE : info.sectors[k].street); };
  const sector = async k => { const [g, v] = await Promise.all([city.loadSector(k), HS[k] ? loadAir('./', k) : null]); if (v) vols[k] = v; g.visible = false; scene.add(g); secs[k] = g; return g; };
  const [gt] = await Promise.all([city.loadSector('T'), loadAir('./', 'MV').then(v => { vols.M = v; }), sector('M1')]); secs.M1.visible = true; const green = plant(gt, info, world, scene, vols.M);
  await sector('A'); secs.A.visible = true;
  // the character's house: a door that opens by itself and a marker above it
  const home = (() => { const [[x0, y0, z0], [, y1], h] = info.home.porta, air = newAir(), m = new THREE.MeshStandardMaterial({ color: new THREE.Color(.075, .032, .016), roughness: .55 }), g = new THREE.Group(), w = y1 - y0; patchDynamic(m, air, U); const add = (a, b, c, x, y, z) => { const q = new THREE.Mesh(new THREE.BoxGeometry(a, b, c), m); q.position.set(x, y, z); q.castShadow = true; g.add(q); };
    add(.04, h - .02, w - .02, 0, h / 2, -w / 2); for (const [a, b] of [[.35, .75], [1.05, .75], [1.65, .28]]) add(.06, b * .8, w - .3, 0, a + b * .2, -w / 2); g.position.set(x0, world.hill(y0) + z0, -y0); scene.add(g);
    const mk = new THREE.Mesh(new THREE.OctahedronGeometry(.17), new THREE.MeshBasicMaterial({ color: '#39d35a' })); mk.scale.y = 1.35; mk.position.set(x0 - .55, world.hill(y0) + 2.95, -(y0 + y1) / 2); scene.add(mk); light3d(air, x0 - .3, y0 + .4); air.uGround.value = world.hill(y0); return { g, mk, a: 0, x: x0, y: (y0 + y1) / 2, on: false }; })();
  const pl = await loadPlayer(r, './', m => patchDynamic(m, airP, U)); scene.add(pl.root);
  // the only real-time shadow is cast by what moves
  light.castShadow = true; light.shadow.mapSize.set(2048, 2048); const SH = 17; Object.assign(light.shadow.camera, { left: -SH, right: SH, top: SH, bottom: -SH, near: 1, far: 110 }); light.shadow.bias = -.0006; light.shadow.normalBias = .03; light.shadow.radius = 1.5; scene.add(light.target);
  pl.root.traverse(o => { if (o.isMesh) o.receiveShadow = true; });
  const mix = new THREE.AnimationMixer(pl.root), act = {}; for (const k in pl.clips) { act[k] = mix.clipAction(pl.clips[k]); act[k].play(); act[k].setEffectiveWeight(k === 'idle' ? 1 : 0); if (k !== 'idle') act[k].timeScale = 0; }
  const ball = (await new GLTFLoader().loadAsync('./bola.glb')).scene; { const t = await new THREE.TextureLoader().loadAsync('./tex/bola.jpg'); t.colorSpace = THREE.SRGBColorSpace; t.flipY = false; const m = new THREE.MeshStandardMaterial({ map: t, roughness: .7 }); patchDynamic(m, airB, U); ball.traverse(o => { if (o.isMesh) { o.material = m; o.castShadow = true; } }); scene.add(ball); }
  const blob = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), g = x.createRadialGradient(32, 32, 2, 32, 32, 31); g.addColorStop(0, 'rgba(0,0,0,.62)'); g.addColorStop(.5, 'rgba(0,0,0,.28)'); g.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); const m = new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4, toneMapped: false }); return (s, l = s) => { const q = new THREE.Mesh(new THREE.PlaneGeometry(s, l).rotateX(-Math.PI / 2), m); q.rotation.order = 'YXZ'; q.renderOrder = 5; scene.add(q); return q; }; })(), blobP = blob(.95), blobB = blob(.34);
  const boxBlob = (() => { const c = document.createElement('canvas'); c.width = 64; c.height = 128; const x = c.getContext('2d'); x.filter = 'blur(7px)'; x.fillStyle = 'rgba(0,0,0,.9)'; x.fillRect(13, 14, 38, 100); const m = new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 }), g = new THREE.PlaneGeometry(2.55, 4.95).rotateX(-Math.PI / 2); return () => { const q = new THREE.Mesh(g, m); q.rotation.order = 'YXZ'; q.renderOrder = 5; scene.add(q); return q; }; })();
  const cars = await loadCars('./', Object.values(info.sectors).flatMap(q => q.cars), U, scene, boxBlob); world.dyn = cars; for (const c of cars) { settle(c, world, 1); light3d(c.air, c.x, c.y); c.air.uGround.value = world.hill(c.y); drawCar(c); } let D = null, near = null;

  // ---- state
  const P = { x: .9, y: -3.6, z: 0, vz: 0, dir: Math.PI, spd: 0, air: 0, cl: null, wait: 0, ox: 0, oy: 0, oz: 0, push: 0, phase: 0, gy: 0, ...(saved?.P || {}) }, B = { x: 1.75, y: 6.4, z: .12, vx: 0, vy: 0, vz: 0 }, C = { yaw: Math.PI, pitch: .10, dist: 3.3, idle: 9, ...(saved?.C || {}) };
  P.gy = P.z = world.ground(P.x, P.y); B.z = world.ground(B.x, B.y) + .11;
  const I = { mx: 0, my: 0, jump: false, kick: false, run: false, gas: 0, brake: 0, use: false, horn: false }, keys = {}; let playing = !!saved?.on;
  self.claude?.hot?.snapshot(() => ({ P: { x: P.x, y: P.y, dir: P.dir }, C: { yaw: C.yaw, pitch: C.pitch }, on: playing }));

  // ---- sound (synthesised)
  let ac, nb; const sound = () => { if (ac) return ac.resume(); try { ac = new AudioContext(); nb = ac.createBuffer(1, ac.sampleRate, ac.sampleRate); const d = nb.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    const w = ac.createBufferSource(), f = ac.createBiquadFilter(), g = ac.createGain(); w.buffer = nb; w.loop = true; f.type = 'lowpass'; f.frequency.value = 260; g.gain.value = .02; w.connect(f).connect(g).connect(ac.destination); w.start(); setInterval(bird, 2600); } catch { ac = null; } };
  const hit = (f0, dur, vol, q = 1) => { if (!ac || document.hidden) return; const t = ac.currentTime, s = ac.createBufferSource(), f = ac.createBiquadFilter(), g = ac.createGain(); s.buffer = nb; f.type = 'bandpass'; f.frequency.value = f0; f.Q.value = q; g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(.0001, t + dur); s.connect(f).connect(g).connect(ac.destination); s.start(t, Math.random() * .8, dur); };
  const bird = () => { if (!ac || document.hidden || Math.random() < .4) return; const n = 2 + Math.random() * 4 | 0, b = 2600 + Math.random() * 1500; for (let i = 0; i < n; i++) { const t = ac.currentTime + i * .14, o = ac.createOscillator(), g = ac.createGain(); o.frequency.setValueAtTime(b, t); o.frequency.exponentialRampToValueAtTime(b * (1.2 + Math.random() * .3), t + .07); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(.012, t + .02); g.gain.linearRampToValueAtTime(0, t + .1); o.connect(g).connect(ac.destination); o.start(t); o.stop(t + .12); } };

  let eng; const engine = c => { if (!ac) return; if (!eng) { const g = ac.createGain(), f = ac.createBiquadFilter(), a = ac.createOscillator(), b = ac.createOscillator(), n = ac.createBufferSource(), ng = ac.createGain(), sq = ac.createGain(), sf = ac.createBiquadFilter(), sn = ac.createBufferSource(); g.gain.value = 0; f.type = 'lowpass'; a.type = 'sawtooth'; b.type = 'square'; ng.gain.value = .5; n.buffer = sn.buffer = nb; n.loop = sn.loop = true; a.connect(f); b.connect(f); n.connect(ng).connect(f); f.connect(g).connect(ac.destination); sf.type = 'bandpass'; sf.frequency.value = 900; sf.Q.value = 6; sq.gain.value = 0; sn.connect(sf).connect(sq).connect(ac.destination); a.start(); b.start(); n.start(); sn.start(); eng = { g, f, a, b, sq }; }
    const t = ac.currentTime, on = c && !document.hidden, v = c ? Math.abs(c.vf) : 0, gear = v < 5 ? 0 : v < 10 ? 1 : v < 15.5 ? 2 : 3, lo = [0, 4, 8, 12.5][gear], hi = [5.5, 10.5, 16, 24][gear], rpm = c ? 26 + 62 * clamp((v - lo * .45) / (hi - lo * .45), 0, 1) + 9 * c.load : 26; eng.a.frequency.setTargetAtTime(rpm, t, .07); eng.b.frequency.setTargetAtTime(rpm * 2.01, t, .07); eng.f.frequency.setTargetAtTime(180 + rpm * 5 + (c ? c.load * 350 : 0), t, .08); eng.g.gain.setTargetAtTime(on ? .035 + .035 * c.load : 0, t, .1); eng.sq.gain.setTargetAtTime(on && c.slip > 1.6 ? Math.min(.09, c.slip * .02) : 0, t, .05); };
  const horn = () => { if (!ac || !D) return; const t = ac.currentTime, g = ac.createGain(); g.gain.setValueAtTime(.07, t); g.gain.setValueAtTime(.07, t + .32); g.gain.linearRampToValueAtTime(0, t + .37); g.connect(ac.destination); for (const f of [410, 508]) { const o = ac.createOscillator(); o.type = 'square'; o.frequency.value = f; o.connect(g); o.start(t); o.stop(t + .4); } };

  // ---- input
  const start = () => { if (playing) return; playing = true; document.body.classList.add('jogando'); sound(); if (touch) { document.documentElement.requestFullscreen?.().then(() => screen.orientation?.lock?.('landscape').catch(() => {})).catch(() => {}); } };
  $('jogar').addEventListener('click', start); if (playing) document.body.classList.add('jogando');
  addEventListener('keydown', e => { keys[e.code] = 1; if (e.code === 'Space') { I.jump = true; e.preventDefault(); } if (e.code === 'KeyE') I.kick = true; if (e.code === 'KeyC') I.crouch = true; if (e.code === 'KeyQ') menu(); if (/^Digit\d$/.test(e.code)) emote(EM[(+e.code[5] + 9) % 10][0]); if (e.code === 'KeyF' || e.code === 'Enter' && playing) I.use = true; if (e.code === 'KeyH') horn(); if (e.code === 'Enter') start(); if (e.code.startsWith('Arrow')) e.preventDefault(); }); addEventListener('keyup', e => { keys[e.code] = 0; }); addEventListener('blur', () => { for (const k in keys) keys[k] = 0; });
  // things he can do: [clip, label, repeats until he moves]
  const EM = [['acenar', 'Acenar'], ['dancar', 'Dançar', 1], ['salsa', 'Salsa', 1], ['break', 'Break', 1], ['mortal', 'Mortal'], ['boxe', 'Boxe', 1], ['polichinelo', 'Polichinelo', 1], ['alongar', 'Alongar'], ['celular', 'Celular'], ['sentar', 'Sentar', 1]];
  const menu = on => document.body.classList.toggle('acoes', on ?? !document.body.classList.contains('acoes'));
  const emote = n => { menu(false); if (!playing || D || P.cl || P.air || P.spd > 1.2) return; P.cr = 0; P.act = { n, t: 0, loop: EM.find(e => e[0] === n)[2] }; };
  $('acoes').addEventListener('pointerdown', e => { e.preventDefault(); menu(); }); $('agachar').addEventListener('pointerdown', e => { e.preventDefault(); I.crouch = true; });
  for (const [n, t] of EM) { const b = document.createElement('button'); b.textContent = t; b.addEventListener('click', () => emote(n)); $('lista').append(b); }
  const ptr = new Map(), st = $('stick'), kn = $('knob');
  $('tela').addEventListener('pointerdown', e => { if (!playing) return; e.preventDefault(); const left = e.pointerType !== 'mouse' && e.clientX < innerWidth * .45 && ![...ptr.values()].some(p => p.k); $('tela').setPointerCapture(e.pointerId); ptr.set(e.pointerId, { k: left, x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY }); if (left) { st.style.left = e.clientX + 'px'; st.style.top = e.clientY + 'px'; st.classList.add('on'); } });
  $('tela').addEventListener('pointermove', e => { const p = ptr.get(e.pointerId); if (!p) return; if (p.k) { const R = 52; let dx = e.clientX - p.x0, dy = e.clientY - p.y0, d = Math.hypot(dx, dy); if (d > R) { dx *= R / d; dy *= R / d; } kn.style.transform = `translate(${dx}px,${dy}px)`; I.mx = dx / R; I.my = -dy / R; } else { const k = e.pointerType === 'mouse' ? .0045 : .0062; C.yaw -= (e.clientX - p.x) * k; C.pitch = clamp(C.pitch + (e.clientY - p.y) * k * .8, -.35, 1.1); C.idle = 0; } p.x = e.clientX; p.y = e.clientY; });
  const up = e => { const p = ptr.get(e.pointerId); if (p?.k) { I.mx = I.my = 0; kn.style.transform = ''; st.classList.remove('on'); st.style.left = st.style.top = ''; } ptr.delete(e.pointerId); }; for (const n of ['pointerup', 'pointercancel']) $('tela').addEventListener(n, up);
  $('tela').addEventListener('wheel', e => { C.dist = clamp(C.dist + e.deltaY * .003, 1.8, 6); e.preventDefault(); }, { passive: false }); addEventListener('contextmenu', e => e.preventDefault());
  $('pular').addEventListener('pointerdown', e => { e.preventDefault(); I.jump = true; }); $('chutar').addEventListener('pointerdown', e => { e.preventDefault(); I.kick = true; });
  $('entrar').addEventListener('pointerdown', e => { e.preventDefault(); I.use = true; }); $('sair').addEventListener('pointerdown', e => { e.preventDefault(); I.use = true; }); $('buzina').addEventListener('pointerdown', e => { e.preventDefault(); horn(); });
  for (const [id, k] of [['acelerar', 'gas'], ['frear', 'brake']]) { const b = $(id); b.addEventListener('pointerdown', e => { e.preventDefault(); try { b.setPointerCapture(e.pointerId); } catch {} I[k] = 1; b.classList.add('on'); }); for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) b.addEventListener(n, () => { I[k] = 0; b.classList.remove('on'); }); }

  // ---- simulation
  const walkS = pl.speeds.walk, runS = pl.speeds.run, W = { idle: 1, walk: 0, run: 0, air: 0, hang: 0, shimmy: 0, climb: 0, ...Object.fromEntries(Object.keys(act).filter(k => !['idle', 'walk', 'run', 'air', 'hang', 'shimmy', 'climb'].includes(k)).map(k => [k, 0])) }; act.hang.timeScale = act.agachado.timeScale = 1;
  const crS = pl.speeds.agacha;
  const fade = (T, k, dt) => { for (const n in W) { W[n] = damp(W[n], T[n] || 0, k, dt); act[n].setEffectiveWeight(W[n]); act[n].enabled = W[n] > .001; } }, place = dt => { pl.blink(dt); pl.phone.visible = W.celular > .5 && act.celular.time > .9 && act.celular.time < 3.3; const e = Math.exp(-13 * dt); P.ox *= e; P.oy *= e; P.oz *= e; mix.update(dt); pl.root.position.set(P.x + P.ox, P.z + P.oz, -(P.y + P.oy)); pl.root.rotation.y = P.dir; };
  // hold an edge: the body is placed from the edge, and the visible jump is smoothed
  function grab(l, mode) {
    const h = l.top + world.hill(l.ey), x = P.x, y = P.y, z = P.z, t0 = h - P.z; P.cl = { ...l, mode, t: 0, age: 0, h }; P.dir = Math.atan2(-l.nx, l.ny); P.x = l.ex + l.nx * pl.lfw; P.y = l.ey + l.ny * pl.lfw; P.z = h - pl.led; P.ox = x - P.x; P.oy = y - P.y; P.oz = z - P.z; P.spd = P.vz = 0; P.air = 0; P.push = 0;
    if (mode === 'climb') P.cl.t = t0 > 1.6 ? .3 : t0 > 1.3 ? .3 + (1.6 - t0) * .6 : t0 > .9 ? .48 + (1.3 - t0) * .62 : .73 + (.9 - t0) * .7; hit(420, .09, .16);
  }
  function climbStep(dt, wx, wy) {   // wx, wy: where the person pushes, in street coordinates
    const c = P.cl, into = -(wx * c.nx + wy * c.ny), lx = c.ny, ly = -c.nx, side = wx * lx + wy * ly; c.age += dt;   // l: left hand side
    if (c.mode === 'hang') {
      P.push = into > .6 ? P.push + dt : 0; let sh = 0;
      if ((I.jump || P.push > .4) && c.age > .22) { c.mode = 'climb'; c.t = 0; hit(300, .12, .12); }
      else if (I.kick || into < -.75 && c.age > .35) { P.cl = null; P.air = .01; P.vz = 0; P.wait = .45; P.x += c.nx * .06; P.y += c.ny * .06; I.kick = I.jump = false; return; }
      else if (Math.abs(side) > .4 && c.age > .25) { const s = Math.sign(side), v = .4 * s * dt, l = world.ledge(P.x + lx * (v + .2 * s), P.y + ly * (v + .2 * s), -c.nx, -c.ny, P.z, pl.led - .12, pl.led + .12, .5); if (l && l.nx === c.nx && l.ny === c.ny) { sh = s; P.x += lx * v; P.y += ly * v; const old = c.t % .8; c.t = (c.t + dt * s + 8) % .8; if (Math.floor(old / .4) !== Math.floor(c.t / .4)) hit(500, .05, .05); const h = world.top(l.q, l.ex, l.ey) + world.hill(P.y); P.z = h - pl.led; c.h = h; } act.shimmy.time = c.t; }
      fade(sh ? { shimmy: 1 } : { hang: 1 }, 13, dt);
    } else {
      c.t += dt * 1.12; act.climb.time = Math.min(c.t, pl.clips.climb.duration - .001); fade({ climb: 1 }, 16, dt);
      if (c.t >= pl.clips.climb.duration - .02) { P.x -= c.nx * (pl.lfw + .12); P.y -= c.ny * (pl.lfw + .12); P.z = c.h; P.gy = P.z; P.cl = null; P.ox = P.oy = P.oz = 0; for (const n in W) { W[n] = n === 'idle' ? 1 : 0; act[n].enabled = !!W[n]; act[n].setEffectiveWeight(W[n]); } act.idle.time = 0; P.wait = .15; hit(260, .08, .1); }
    }
    I.kick = false; if (c.mode !== 'hang' || c.age > .22) I.jump = false; P.gy = P.cl ? world.floor(P.x + c.nx * .1, P.y + c.ny * .1, P.z) : P.z; place(dt);
  }
  function use() {
    if (D) {   // get out on the driver's side, or the other one if there is no room
      if (Math.abs(D.vf) > 4) return; const f = Math.sin(D.dir), g = -Math.cos(D.dir); let ok = null;
      for (const s of [-1, 1]) { const q = { x: D.x + g * 1.24 * s, y: D.y - f * 1.24 * s }, x = q.x, y = q.y; world.resolve(q, .28); world.resolve(q, .28); if (Math.hypot(q.x - x, q.y - y) < .35) { ok = q; break; } }
      if (!ok) { ok = { x: D.x - f * 2.5, y: D.y - g * 2.5 }; world.resolve(ok, .28); }
      P.x = ok.x; P.y = ok.y; P.z = world.ground(ok.x, ok.y); P.dir = D.dir; P.spd = P.air = P.vz = P.ox = P.oy = P.oz = 0; D.vx *= .3; D.vy *= .3; D.pushed = 1; D.steer = 0; D = null; engine(null); pl.root.visible = true;
    } else if (near && !P.air && !P.cl) { D = near; D.pushed = 0; D.load = 0; pl.root.visible = false; C.idle = 9; }
    else return; hit(140, .16, .5); document.body.classList.toggle('dirigindo', !!D); $('entrar').classList.remove('on'); I.gas = I.brake = 0;
  }
  function drive(dt) {
    const k = (a, b) => keys[a] || keys[b] ? 1 : 0, sx = Math.abs(I.mx) > .06 ? I.mx : 0, inp = playing ? { gas: Math.max(I.gas, k('KeyW', 'ArrowUp')), brake: Math.max(I.brake, k('KeyS', 'ArrowDown')), steer: clamp(sx * 1.15 + k('KeyD', 'ArrowRight') - k('KeyA', 'ArrowLeft'), -1, 1), hand: keys.Space } : { gas: 0, brake: 0, steer: 0 };
    stepCar(D, inp, world, dt); D.load = damp(D.load || 0, D.vf < -.2 ? inp.brake : inp.gas, 8, dt); engine(D); if (D.bump > 1.2) hit(120, .22, Math.min(.7, D.bump * .09), .7);
    P.x = D.x; P.y = D.y; P.z = P.gy = D.z; P.dir = D.dir; P.spd = 0; C.idle += dt; if (C.idle > 1.2 && D.vf > 1.5) C.yaw = wrap(C.yaw + wrap(D.dir - C.yaw) * Math.min(1, dt * 2.6)), C.pitch = damp(C.pitch, .16, 1.5, dt); I.jump = I.kick = I.crouch = false;
  }
  function step(dt) {
    if (I.use && playing) { P.act = null; P.cr = 0; menu(false); use(); } I.use = false; for (const c of cars) if (c !== D) coast(c, world, dt);
    if (D) { drive(dt); ballStep(dt, 0, 0, 0); return; }
    let mx = I.mx, my = I.my, run = Math.hypot(mx, my) > .88; const kx = (keys.KeyD || keys.ArrowRight ? 1 : 0) - (keys.KeyA || keys.ArrowLeft ? 1 : 0), ky = (keys.KeyW || keys.ArrowUp ? 1 : 0) - (keys.KeyS || keys.ArrowDown ? 1 : 0); if (kx || ky) { const d = Math.hypot(kx, ky); mx = kx / d; my = ky / d; run = !!(keys.ShiftLeft || keys.ShiftRight); }
    if (!playing) mx = my = 0; const mag = Math.min(1, Math.hypot(mx, my)), moving = mag > .12;
    if (P.cl) { P.act = null; P.cr = 0; P.land = 0; I.crouch = false; const a = C.yaw + Math.atan2(-mx, my), m = moving ? mag : 0; climbStep(dt, Math.sin(a) * m, -Math.cos(a) * m); near = null; $('entrar').classList.remove('on'); ballStep(dt, 0, 0, 0); return; }
    P.wait = Math.max(0, P.wait - dt);
    if (I.crouch && playing && !P.air) { P.cr = P.cr ? 0 : 1; P.act = null; } I.crouch = false; if (P.act && P.act.n !== 'chute' && (moving || I.jump || I.kick || P.air) || P.act && P.air) P.act = null;
    P.still = moving || P.act || P.air || P.cr || !playing || I.jump || I.kick ? 0 : (P.still || 0) + dt; if (P.still > 14) { P.act = { n: (P.fid = !P.fid) ? 'alongar' : 'celular', t: 0 }; P.still = 0; }
    if (I.kick && playing && !P.air && P.act?.n !== 'chute') { P.act = { n: 'chute', t: 0 }; P.cr = 0; } I.kick = false;
    if (P.cr !== P.crl) { P.crl = P.cr; document.body.classList.toggle('agachado', !!P.cr); }
    const kicking = P.act?.n === 'chute';
    // camera forward on the ground, in street coordinates
    const want = moving ? kicking ? .5 : P.cr ? crS * (.6 + .6 * mag) : (run ? runS * 1.08 : Math.max(.8, walkS * Math.min(1, mag / .8))) : 0; P.spd = damp(P.spd, want, want > P.spd ? 7 : 10, dt); if (P.spd < .03) P.spd = 0;
    if (moving) { const a = C.yaw + Math.atan2(-mx, my), d = wrap(a - P.dir); P.dir = wrap(P.dir + clamp(d, -1, 1) * Math.min(1, dt * (P.air ? 3 : 9))); }
    const fx = Math.sin(P.dir), fy = -Math.cos(P.dir); P.x += fx * P.spd * dt; P.y += fy * P.spd * dt; const n = world.walk(P, .26); if (n && moving) P.spd *= 1 - Math.min(.9, dt * 8 * Math.max(0, -(n[0] * fx + n[1] * fy)));
    const g = world.floor(P.x, P.y, P.z); if (I.jump && !P.air && playing) { P.cr = 0; const l = world.ledge(P.x, P.y, fx, fy, P.z, .42, 1.62, .8); if (l) { grab(l, 'climb'); I.jump = false; place(dt); return; } P.vz = 5; P.air = 1e-4; P.sj = P.spd < 2; hit(500, .08, .05); } I.jump = false;
    if (P.air && !P.wait && P.vz < 2.6 && P.air > .06) { const l = world.ledge(P.x, P.y, fx, fy, P.z, .5, 2.5); if (l && (moving || l.top + world.hill(l.ey) - P.z > 1.5)) { grab(l, l.top + world.hill(l.ey) - P.gy > 1.95 ? 'hang' : 'climb'); place(dt); return; } }
    if (P.vz > 0) { const c = world.ceiling(P.x, P.y, P.z); if (c < 1.86) P.vz = 0; } if (!P.air && g < P.z - .42) { P.air = .01; P.vz = 0; }
    if (P.air) { P.air += dt; P.vz -= 11.5 * dt; P.z += P.vz * dt; if (P.z <= g && P.vz < 0) { P.z = g; P.air = 0; P.vz = 0; P.land = P.spd < 1 ? .5 : 0; hit(260, .12, Math.min(.5, .1 - P.v0 * .05)); } P.v0 = P.vz; } else P.z = Math.abs(g - P.z) < .4 ? damp(P.z, g, 16, dt) : g;
    P.gy = g;
    // animation: walk and run share one phase so feet stay in step
    const s = P.spd, a = P.air ? 1 : 0, wr = P.cr ? 0 : clamp((s - walkS * 1.15) / (runS * .8 - walkS * 1.15), 0, 1), mv = clamp(s / .7, 0, 1), sj = a && P.sj ? 1 : 0; let T = P.cr && !a ? { agachado: 1 - mv, agacha: mv } : { idle: (1 - mv) * (1 - a), walk: mv * (1 - wr) * (1 - a), run: mv * wr * (1 - a), air: a - sj, pulo: sj }, kf = a ? 14 : 11;
    if (sj) act.pulo.time = clamp((5 - P.vz) / 10, 0, .999) * pl.clips.pulo.duration;
    if (P.land > 0 && !a) { if (moving || P.act) P.land = 0; else { act.queda.time = (.5 - P.land) / .5 * pl.clips.queda.duration * .999; P.land -= dt; T = { queda: 1 }; kf = 18; } }
    if (P.act) { const A = P.act, c = pl.clips[A.n], t0 = A.t; A.t += dt * (kicking ? 1.35 : A.n === 'sentar' ? 1.5 : 1); if (kicking && t0 < .35 && A.t >= .35) I.boot = true;
      if (A.t >= c.duration - .02) { if (A.n === 'sentar') { A.n = 'sentado'; A.t = 0; } else if (A.loop) A.t = 0; else P.act = null; }
      if (P.act) { act[A.n].time = Math.min(A.t, pl.clips[A.n].duration - .001); T = { [A.n]: 1 }; kf = A.n === 'sentado' ? 30 : kicking ? 18 : 12; } }
    if (W.sentado > .02 && !P.act) kf = 5;
    fade(T, kf, dt);
    const dw = pl.clips.walk.duration, dr = pl.clips.run.duration, da = pl.clips.agacha.duration, rate = P.cr ? s / crS / da : (1 - wr) * s / walkS / dw + wr * s / runS / dr, old = P.phase; if (!P.air) P.phase = (P.phase + rate * dt) % 1; act.walk.time = P.phase * dw; act.run.time = P.phase * dr; act.agacha.time = P.phase * da;
    if (!P.air && s > .5 && (old < .12 && P.phase >= .12 || old < .62 && P.phase >= .62)) hit(run ? 330 : 420, .07, run ? .13 : .055, .8);
    place(dt);
    ballStep(dt, fx, fy, s);
    near = null; let bd = 2.3; for (const c of cars) { if (Math.abs(c.z - P.z) > 1) continue; const u = Math.sin(c.dir), v = -Math.cos(c.dir), dx = P.x - c.x, dy = P.y - c.y, a = clamp(dx * u + dy * v, -1.2, 1.2), d = Math.hypot(dx - u * a, dy - v * a); if (d < bd) { bd = d; near = c; } } $('entrar').classList.toggle('on', !!near);
    C.idle += dt; if (moving && C.idle > 1.6 && touch) { const d = wrap(P.dir - C.yaw); if (Math.abs(d) < 2.4) C.yaw = wrap(C.yaw + d * Math.min(1, dt * .9)); }
  }
  function ballStep(dt, fx, fy, s) {
    { const dx = B.x - P.x, dy = B.y - P.y, d = Math.hypot(dx, dy), low = B.z - P.z < 1.1; if (D) ; else if (I.boot && playing && d < 1.5 && low) { const k = 10.5; B.vx = fx * k; B.vy = fy * k; B.vz = 3.2; hit(170, .14, .45); } else if (d < .42 && low && !P.cl && d > .001) { const v = Math.max(1.2, s * 1.35); B.vx = dx / d * v * .5 + fx * v * .7; B.vy = dy / d * v * .5 + fy * v * .7; B.x = P.x + dx / d * .43; B.y = P.y + dy / d * .43; if (s > 1) hit(180, .08, .10); } I.boot = false;
      B.vz -= 9.8 * dt; B.x += B.vx * dt; B.y += B.vy * dt; B.z += B.vz * dt; const gb = world.ground(B.x, B.y) + .11; if (B.z < gb) { if (gb - B.z > .06 && B.vz > -1 && Math.hypot(B.vx, B.vy) < 2) { B.x -= B.vx * dt; B.y -= B.vy * dt; B.vx *= -.4; B.vy *= -.4; } B.z = gb; if (B.vz < -1.2) { hit(190, .09, Math.min(.25, -B.vz * .04)); B.vz *= -.55; } else B.vz = 0; const f = Math.exp(-.75 * dt); B.vx *= f; B.vy *= f; if (Math.hypot(B.vx, B.vy) < .06) B.vx = B.vy = 0; }
      const nb_ = world.resolve(B, .11, B.z - world.ground(B.x, B.y)); if (nb_) { const v = B.vx * nb_[0] + B.vy * nb_[1]; if (nb_[2]) { const c = nb_[2], w = (c.vx - B.vx) * nb_[0] + (c.vy - B.vy) * nb_[1]; if (w > 0) { B.vx += w * 1.5 * nb_[0]; B.vy += w * 1.5 * nb_[1]; B.vz += w * .28; hit(180, .12, Math.min(.4, w * .05)); } } else if (v < 0) { B.vx -= 1.6 * v * nb_[0]; B.vy -= 1.6 * v * nb_[1]; if (v < -2) hit(210, .1, .2); } }
      const v = Math.hypot(B.vx, B.vy); if (v > .02) ball.applyQuaternion(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(-B.vy / v, 0, -B.vx / v), v * dt / .11)); ball.position.set(B.x, B.z, -B.y); }
  }
  const FR = new THREE.Frustum(), PM = new THREE.Matrix4(), BB = new THREE.Box3(), tgt = new THREE.Vector3(), look = new THREE.Vector3();
  function camera(dt) {
    C.h = damp(C.h ?? 1.42, D ? 1.18 : 1.42, 4, dt); const roof = !D && world.ceiling(P.x, P.y, P.z) < 3.6; C.want = damp(C.want ?? C.dist, D ? C.dist + 1.9 + Math.abs(D.vf) * .05 : roof ? Math.min(C.dist, 2.5) : P.cl ? C.dist + .5 : C.dist, 4, dt); const h = C.h, cp = Math.cos(C.pitch), sx = Math.sin(C.yaw), sy = -Math.cos(C.yaw), rx = sy, ry = -sx;   // right-hand vector on the ground
    look.y = Math.abs(look.y - P.z) > 3 ? P.z : damp(look.y, P.z, 9, dt); C.side = damp(C.side ?? -1, D ? 0 : playing ? .32 : innerWidth > innerHeight ? -.95 : 0, 3, dt); const so = C.side * Math.min(1, world.cast(P.x, P.y, look.y + h, rx * Math.sign(C.side), ry * Math.sign(C.side), 0, Math.abs(C.side)) / Math.max(.01, Math.abs(C.side))), tx = P.x + rx * so, ty = P.y + ry * so;
    let d = C.want * (innerWidth < innerHeight ? 1.25 : 1); d = Math.max(.55, world.cast(tx, ty, look.y + h, -sx * cp, -sy * cp, Math.sin(C.pitch), d));
    C.d = C.d ? (d < C.d ? damp(C.d, d, 30, dt) : damp(C.d, d, 5, dt)) : d; const x = tx - sx * cp * C.d, y = ty - sy * cp * C.d; let z = look.y + h + Math.sin(C.pitch) * C.d; z = Math.max(z, world.ground(x, y) + .2);
    cam.position.set(x, z, -y); tgt.set(tx, look.y + h + .02, -ty); cam.lookAt(tgt);
    // streets hidden behind the houses, or far away, are not drawn
    cam.updateMatrixWorld(); FR.setFromProjectionMatrix(PM.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse.copy(cam.matrixWorld).invert())); const mid = y > -27 && y < 127, low = z - world.hill(y) < 2.35;
    for (const k in secs) { const g = secs[k], q = HS[k]; if (g.ok === false) continue; let v = true; if (q) { BB.min.set(q[0], -8, -q[3]); BB.max.set(q[1], 14, -q[2]); v = FR.intersectsBox(BB) && !(mid && low && (k === 'A' && Math.abs(x - 52) < 6.4 || k === 'B' && Math.abs(x) < 6.4)); } g.visible = v; if (v) for (const m of g.children) if (m.userData.far) { const b = m.geometry.boundingSphere, c = b.center; m.visible = Math.max(0, Math.hypot(c.x - cam.position.x, c.z - cam.position.z) - (m.userData.rad || 18)) < m.userData.far; } }
    pl.root.visible = !D && C.d > .62; green.update(cam, x, y, C.yaw, 2 * Math.atan(Math.tan(cam.fov * Math.PI / 360) * Math.max(1, cam.aspect)));
    for (const c of cars) { const v = c === D || Math.hypot(c.x - x, c.y - y) < 170; c.root.visible = c.blob.visible = v; if (v) { if (c === D || c.pushed) light3d(c.air, c.x, c.y); c.air.uGround.value = world.hill(c.y); drawCar(c); } }
    { const d = Math.hypot(P.x - home.x, P.y - home.y), o = !D && d < 1.9 && Math.abs(P.z - world.hill(P.y)) < 1; if (o !== home.on) { home.on = o; hit(o ? 700 : 240, o ? .05 : .12, .14, 2); } home.a = damp(home.a, o ? 1 : 0, 6, dt); home.g.rotation.y = -1.65 * home.a; home.mk.visible = d > 2.6; home.mk.rotation.y += dt * 1.6; }
  }
  const rc = $('radar').getContext('2d');
  function radar() { const n = 132, k = C.rz = damp(C.rz ?? 2.4, D ? 1.3 : 2.4, 3, .016); rc.setTransform(1, 0, 0, 1, 0, 0); rc.clearRect(0, 0, n, n); rc.save(); rc.beginPath(); rc.arc(66, 66, 62, 0, 7); rc.clip(); rc.fillStyle = '#6f7d58'; rc.fillRect(0, 0, n, n); rc.translate(66, 66); rc.rotate(C.yaw - Math.PI); rc.scale(k, -k); rc.translate(-P.x, -P.y);
    { const m = info.mapa, q = 66 / k + 2, u = (P.x - m.x - q) * 2, v = (m.h * m.res - (P.y - m.y) - q) * 2; rc.save(); rc.translate(P.x, P.y); rc.scale(1, -1); rc.drawImage(mapa, u, v, q * 4, q * 4, -q, -q, 2 * q, 2 * q); rc.restore(); }
    rc.fillStyle = '#e9e6dd'; for (const c of cars) { if (c === D || Math.hypot(c.x - P.x, c.y - P.y) > 70) continue; rc.save(); rc.translate(c.x, c.y); rc.rotate(c.dir); rc.fillRect(-.9, -2, 1.8, 4); rc.restore(); } rc.fillStyle = '#ffcf3a'; rc.beginPath(); rc.arc(B.x, B.y, .85, 0, 7); rc.fill(); { const dx = home.x + 3 - P.x, dy = home.y - P.y, d = Math.hypot(dx, dy), m = Math.min(1, 25.5 / k * 2.1 / Math.max(d, .1)), s = 13 / k; rc.fillStyle = '#39d35a'; rc.strokeStyle = '#12300f'; rc.lineWidth = 2 / k; rc.fillRect(P.x + dx * m - s / 2, P.y + dy * m - s / 2, s, s); rc.strokeRect(P.x + dx * m - s / 2, P.y + dy * m - s / 2, s, s); } rc.restore();
    rc.save(); rc.translate(66, 66); rc.rotate(C.yaw - P.dir); rc.fillStyle = '#fff'; rc.strokeStyle = '#1a1a1a'; rc.lineWidth = 2; rc.beginPath(); rc.moveTo(0, -9); rc.lineTo(6.5, 7); rc.lineTo(0, 3); rc.lineTo(-6.5, 7); rc.closePath(); rc.stroke(); rc.fill(); rc.restore(); }
  // the whole neighbourhood, opened by touching the radar
  const big = $('mapa'), bigMap = () => { const on = document.body.classList.toggle('vermapa'); if (!on) return; const m = info.mapa, W = m.w * m.res, H = m.h * m.res, c = big.querySelector('canvas'), x = c.getContext('2d'); c.width = W * 2; c.height = H * 2; x.drawImage(mapa, 0, 0, W * 2, H * 2); const dot = (px, py, f, s) => { x.fillStyle = f; x.strokeStyle = '#14100d'; x.lineWidth = 6; x.beginPath(); x.arc((px - m.x) * 2, (m.h * m.res - (py - m.y)) * 2, s, 0, 7); x.stroke(); x.fill(); }; dot(home.x + 3, home.y, '#39d35a', 20); dot(P.x, P.y, '#fff', 20); big.scrollLeft = big.scrollTop = 0; const q = c.getBoundingClientRect(); big.scrollLeft = (P.x - m.x) / W * q.width - innerWidth / 2; big.scrollTop = (H - (P.y - m.y)) / H * q.height - innerHeight / 2; };
  $('radar').addEventListener('click', bigMap); $('fecha').addEventListener('click', bigMap); addEventListener('keydown', e => { if (e.code === 'KeyM' && playing) bigMap(); });
  const fromSun = new THREE.Matrix4().lookAt(sunDir, new THREE.Vector3(), new THREE.Vector3(0, 1, 0)), toSun = fromSun.clone().invert();
  const hipB = pl.root.getObjectByName('hips');
  const fit = () => { airP.uGround.value = world.hill(P.y); airB.uGround.value = world.hill(B.y); light3d(airP, P.x, P.y); light3d(airB, B.x, B.y); { const f = 11, t = light.target.position.set(P.x + Math.sin(C.yaw) * f, P.z, -P.y + Math.cos(C.yaw) * f), q = 2 * SH / 2048; t.applyMatrix4(toSun); t.x = Math.round(t.x / q) * q; t.y = Math.round(t.y / q) * q; t.applyMatrix4(fromSun); } light.position.copy(light.target.position).addScaledVector(sunDir, 55); blobP.visible = !D; light.target.updateMatrixWorld();
    { const h = hipB.position, c = Math.cos(P.dir), n = Math.sin(P.dir); blobP.position.set(P.x + h.x * c + h.z * n, P.gy + .012, -P.y - h.x * n + h.z * c); } blobP.scale.setScalar(clamp(1 - (P.z - P.gy) * .6, .3, 1)); blobB.position.set(B.x, world.ground(B.x, B.y) + .012, -B.y); blobB.scale.setScalar(clamp(1.2 - (B.z - world.ground(B.x, B.y)) * .7, .1, 1)); };
  // ---- the other streets arrive while the person already plays
  let left = 9; const rest = async () => { for (const k of ['S', 'N', 'B', 'M2', 'M0', 'Q', 'M3', 'M4', 'H']) for (let i = 0; i < 4; i++) { try { const g = await sector(k); g.ok = false; for (const t of g.userData.textures) { r.initTexture(t); await new Promise(q => setTimeout(q, 60)); } await r.compileAsync(g, cam, scene).catch(() => {}); g.ok = true; for (const c of cars) light3d(c.air, c.x, c.y); left--; break; } catch (e) { console.warn(k, e); await new Promise(q => setTimeout(q, 3000)); } } };
  // ---- loop with automatic resolution
  let last = 0, acc = 0, fr = 0, ft = 0, slow = 0;
  function frame(t) { const raw = Math.min(.25, (t - last) / 1000 || .016); last = t; acc = Math.min(acc + raw, .1); const h = 1 / 60; if (raw < .012) { step(raw); acc = 0; } else while (acc >= h * .999) { step(h); acc -= h; } if (!playing) C.yaw = Math.PI + Math.sin(t * .00012) * .22; camera(raw); fit(); { const h = P.cl && P.cl.mode === 'hang' ? 1 : 0; if (h !== C.lab) { C.lab = h; $('pular').textContent = h ? 'Subir' : 'Pular'; $('chutar').textContent = h ? 'Soltar' : 'Chutar'; } } if (D) { const v = Math.round(Math.abs(D.vf) * 3.6) + ' km/h'; if ($('vel').textContent !== v) $('vel').textContent = v; } U.uTime.value = t / 1000; r.render(scene, cam); radar();
    fr++; ft += raw; if (ft > 1) { const f = fr / ft; $('fps').textContent = Math.round(f) + ' fps' + (left ? ' · carregando bairro' : ''); fr = ft = 0; if (playing && !document.hidden) { slow = f < 40 ? slow + 1 : f > 57 ? slow - .34 : 0; if (slow >= 3 && scale > .6) { scale = Math.max(.6, scale * .82); slow = 0; resize(); } } } }
  if (test) Object.assign(globalThis, { G: { P, B, C, I, keys, cars, step, get D() { return D; }, get left() { return left; }, secs, W, act, emote, camera, fit, start, world, r, render: () => { camera(10); fit(); r.render(scene, cam); radar(); return r.info.render; } } });
  await r.compileAsync(scene, cam).catch(() => {}); step(.016); camera(1); fit(); r.render(scene, cam); document.body.classList.add('pronto'); $('barra').style.width = '100%';
  r.domElement.addEventListener('webglcontextlost', e => { e.preventDefault(); $('erro').textContent = 'O celular ficou sem memória de vídeo. Feche outros aplicativos e abra o jogo de novo.'; document.body.classList.add('falhou'); });
  if (!test) { r.setAnimationLoop(frame); rest(); } else { await rest(); globalThis.ready = true; }
}
const go = s => boot(s).catch(e => { console.error(e); $('erro').textContent = 'Não consegui carregar a rua. Confira a internet e abra o jogo de novo.'; document.body.classList.add('falhou'); });
self.claude?.hot?.ready ? self.claude.hot.ready(go) : go(self.claude?.hot?.data);

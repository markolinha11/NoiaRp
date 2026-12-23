import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { loadCity, loadAir, newAir, setAir, patchDynamic } from './scene.js';
import { loadCars, stepCar, coast, settle, drawCar } from './car.js';
import { loadPlayer } from './player-model.js';
import { World } from './world.js';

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
  const [city, info] = await Promise.all([loadCity(r, './', { manager: man, lowMem }), fetch('./cidade.json').then(x => x.json())]);
  const { scene, uniforms: U, light, sunDir } = city, world = new World(info), secs = {}, vols = {}, airP = newAir(), airB = newAir();
  const zone = (x, y) => { const k = x < 8 ? 'A' : x > world.BX - 8 ? 'B' : y < 50 ? 'S' : 'N'; return vols[k] ? k : 'A'; }, light3d = (air, x, y) => { const k = zone(x, y); setAir(air, vols[k], info.sectors[k].street); };
  const sector = async k => { const [g, v] = await Promise.all([city.loadSector(k), loadAir('./', k)]); vols[k] = v; g.visible = false; scene.add(g); secs[k] = g; return g; };
  await sector('A'); secs.A.visible = true;
  const pl = await loadPlayer(r, './', m => patchDynamic(m, airP, U)); scene.add(pl.root);
  // the only real-time shadow is cast by what moves
  light.castShadow = true; light.shadow.mapSize.set(2048, 2048); const SH = 17; Object.assign(light.shadow.camera, { left: -SH, right: SH, top: SH, bottom: -SH, near: 1, far: 110 }); light.shadow.bias = -.0006; light.shadow.normalBias = .03; light.shadow.radius = 1.5; scene.add(light.target);
  pl.root.traverse(o => { if (o.isMesh) o.receiveShadow = true; });
  const mix = new THREE.AnimationMixer(pl.root), act = {}; for (const k in pl.clips) { act[k] = mix.clipAction(pl.clips[k]); act[k].play(); act[k].setEffectiveWeight(k === 'idle' ? 1 : 0); if (k !== 'idle') act[k].timeScale = 0; }
  const ball = (await new GLTFLoader().loadAsync('./bola.glb')).scene; { const t = await new THREE.TextureLoader().loadAsync('./tex/bola.jpg'); t.colorSpace = THREE.SRGBColorSpace; t.flipY = false; const m = new THREE.MeshStandardMaterial({ map: t, roughness: .7 }); patchDynamic(m, airB, U); ball.traverse(o => { if (o.isMesh) { o.material = m; o.castShadow = true; } }); scene.add(ball); }
  const blob = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), g = x.createRadialGradient(32, 32, 2, 32, 32, 31); g.addColorStop(0, 'rgba(0,0,0,.62)'); g.addColorStop(.5, 'rgba(0,0,0,.28)'); g.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); const m = new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4, toneMapped: false }); return (s, l = s) => { const q = new THREE.Mesh(new THREE.PlaneGeometry(s, l).rotateX(-Math.PI / 2), m); q.rotation.order = 'YXZ'; q.renderOrder = 5; scene.add(q); return q; }; })(), blobP = blob(.95), blobB = blob(.34);
  const boxBlob = (() => { const c = document.createElement('canvas'); c.width = 64; c.height = 128; const x = c.getContext('2d'); x.filter = 'blur(7px)'; x.fillStyle = 'rgba(0,0,0,.9)'; x.fillRect(13, 14, 38, 100); const m = new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 }), g = new THREE.PlaneGeometry(2.55, 4.95).rotateX(-Math.PI / 2); return () => { const q = new THREE.Mesh(g, m); q.rotation.order = 'YXZ'; q.renderOrder = 5; scene.add(q); return q; }; })();
  const cars = await loadCars('./', Object.values(info.sectors).flatMap(q => q.cars), U, scene, boxBlob); world.dyn = cars; for (const c of cars) { settle(c, world, 1); light3d(c.air, c.x, c.y); c.air.uGround.value = c.z; drawCar(c); } let D = null, near = null;

  // ---- state
  const P = { x: .9, y: -3.6, z: 0, vz: 0, dir: Math.PI, spd: 0, air: 0, phase: 0, gy: 0, ...(saved?.P || {}) }, B = { x: 1.75, y: 6.4, z: .12, vx: 0, vy: 0, vz: 0 }, C = { yaw: Math.PI, pitch: .10, dist: 3.3, idle: 9, ...(saved?.C || {}) };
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
  addEventListener('keydown', e => { keys[e.code] = 1; if (e.code === 'Space') { I.jump = true; e.preventDefault(); } if (e.code === 'KeyE') I.kick = true; if (e.code === 'KeyF' || e.code === 'Enter' && playing) I.use = true; if (e.code === 'KeyH') horn(); if (e.code === 'Enter') start(); if (e.code.startsWith('Arrow')) e.preventDefault(); }); addEventListener('keyup', e => { keys[e.code] = 0; }); addEventListener('blur', () => { for (const k in keys) keys[k] = 0; });
  const ptr = new Map(), st = $('stick'), kn = $('knob');
  $('tela').addEventListener('pointerdown', e => { if (!playing) return; e.preventDefault(); const left = e.pointerType !== 'mouse' && e.clientX < innerWidth * .45 && ![...ptr.values()].some(p => p.k); $('tela').setPointerCapture(e.pointerId); ptr.set(e.pointerId, { k: left, x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY }); if (left) { st.style.left = e.clientX + 'px'; st.style.top = e.clientY + 'px'; st.classList.add('on'); } });
  $('tela').addEventListener('pointermove', e => { const p = ptr.get(e.pointerId); if (!p) return; if (p.k) { const R = 52; let dx = e.clientX - p.x0, dy = e.clientY - p.y0, d = Math.hypot(dx, dy); if (d > R) { dx *= R / d; dy *= R / d; } kn.style.transform = `translate(${dx}px,${dy}px)`; I.mx = dx / R; I.my = -dy / R; } else { const k = e.pointerType === 'mouse' ? .0045 : .0062; C.yaw -= (e.clientX - p.x) * k; C.pitch = clamp(C.pitch + (e.clientY - p.y) * k * .8, -.35, 1.1); C.idle = 0; } p.x = e.clientX; p.y = e.clientY; });
  const up = e => { const p = ptr.get(e.pointerId); if (p?.k) { I.mx = I.my = 0; kn.style.transform = ''; st.classList.remove('on'); st.style.left = st.style.top = ''; } ptr.delete(e.pointerId); }; for (const n of ['pointerup', 'pointercancel']) $('tela').addEventListener(n, up);
  $('tela').addEventListener('wheel', e => { C.dist = clamp(C.dist + e.deltaY * .003, 1.8, 6); e.preventDefault(); }, { passive: false }); addEventListener('contextmenu', e => e.preventDefault());
  $('pular').addEventListener('pointerdown', e => { e.preventDefault(); I.jump = true; }); $('chutar').addEventListener('pointerdown', e => { e.preventDefault(); I.kick = true; });
  $('entrar').addEventListener('pointerdown', e => { e.preventDefault(); I.use = true; }); $('sair').addEventListener('pointerdown', e => { e.preventDefault(); I.use = true; }); $('buzina').addEventListener('pointerdown', e => { e.preventDefault(); horn(); });
  for (const [id, k] of [['acelerar', 'gas'], ['frear', 'brake']]) { const b = $(id); b.addEventListener('pointerdown', e => { e.preventDefault(); try { b.setPointerCapture(e.pointerId); } catch {} I[k] = 1; b.classList.add('on'); }); for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) b.addEventListener(n, () => { I[k] = 0; b.classList.remove('on'); }); }

  // ---- simulation
  const walkS = pl.speeds.walk, runS = pl.speeds.run, W = { idle: 1, walk: 0, run: 0, air: 0 };
  function use() {
    if (D) {   // get out on the driver's side, or the other one if there is no room
      if (Math.abs(D.vf) > 4) return; const f = Math.sin(D.dir), g = -Math.cos(D.dir); let ok = null;
      for (const s of [-1, 1]) { const q = { x: D.x + g * 1.24 * s, y: D.y - f * 1.24 * s }, x = q.x, y = q.y; world.resolve(q, .28); world.resolve(q, .28); if (Math.hypot(q.x - x, q.y - y) < .35) { ok = q; break; } }
      if (!ok) { ok = { x: D.x - f * 2.5, y: D.y - g * 2.5 }; world.resolve(ok, .28); }
      P.x = ok.x; P.y = ok.y; P.z = world.ground(ok.x, ok.y); P.dir = D.dir; P.spd = P.air = P.vz = 0; D.vx *= .3; D.vy *= .3; D.pushed = 1; D.steer = 0; D = null; engine(null); pl.root.visible = true;
    } else if (near && !P.air) { D = near; D.pushed = 0; D.load = 0; pl.root.visible = false; C.idle = 9; }
    else return; hit(140, .16, .5); document.body.classList.toggle('dirigindo', !!D); $('entrar').classList.remove('on'); I.gas = I.brake = 0;
  }
  function drive(dt) {
    const k = (a, b) => keys[a] || keys[b] ? 1 : 0, sx = Math.abs(I.mx) > .06 ? I.mx : 0, inp = playing ? { gas: Math.max(I.gas, k('KeyW', 'ArrowUp')), brake: Math.max(I.brake, k('KeyS', 'ArrowDown')), steer: clamp(sx * 1.15 + k('KeyD', 'ArrowRight') - k('KeyA', 'ArrowLeft'), -1, 1), hand: keys.Space } : { gas: 0, brake: 0, steer: 0 };
    stepCar(D, inp, world, dt); D.load = damp(D.load || 0, D.vf < -.2 ? inp.brake : inp.gas, 8, dt); engine(D); if (D.bump > 1.2) hit(120, .22, Math.min(.7, D.bump * .09), .7);
    P.x = D.x; P.y = D.y; P.z = P.gy = D.z; P.dir = D.dir; P.spd = 0; C.idle += dt; if (C.idle > 1.2 && D.vf > 1.5) C.yaw = wrap(C.yaw + wrap(D.dir - C.yaw) * Math.min(1, dt * 2.6)), C.pitch = damp(C.pitch, .16, 1.5, dt); I.jump = I.kick = false;
  }
  function step(dt) {
    if (I.use && playing) use(); I.use = false; for (const c of cars) if (c !== D) coast(c, world, dt);
    if (D) { drive(dt); ballStep(dt, 0, 0, 0); return; }
    let mx = I.mx, my = I.my, run = Math.hypot(mx, my) > .88; const kx = (keys.KeyD || keys.ArrowRight ? 1 : 0) - (keys.KeyA || keys.ArrowLeft ? 1 : 0), ky = (keys.KeyW || keys.ArrowUp ? 1 : 0) - (keys.KeyS || keys.ArrowDown ? 1 : 0); if (kx || ky) { const d = Math.hypot(kx, ky); mx = kx / d; my = ky / d; run = !!(keys.ShiftLeft || keys.ShiftRight); }
    if (!playing) mx = my = 0; const mag = Math.min(1, Math.hypot(mx, my)), moving = mag > .12;
    // camera forward on the ground, in street coordinates
    const want = moving ? (run ? runS * 1.08 : Math.max(.8, walkS * Math.min(1, mag / .8))) : 0; P.spd = damp(P.spd, want, want > P.spd ? 7 : 10, dt); if (P.spd < .03) P.spd = 0;
    if (moving) { const a = C.yaw + Math.atan2(-mx, my), d = wrap(a - P.dir); P.dir = wrap(P.dir + clamp(d, -1, 1) * Math.min(1, dt * (P.air ? 3 : 9))); }
    const fx = Math.sin(P.dir), fy = -Math.cos(P.dir); P.x += fx * P.spd * dt; P.y += fy * P.spd * dt; const ox = P.x, oy = P.y, n = world.resolve(P, .28); if (n && moving) P.spd *= 1 - Math.min(.9, dt * 8 * Math.max(0, -(n[0] * fx + n[1] * fy)));
    const g = world.ground(P.x, P.y); if (I.jump && !P.air && playing) { P.vz = 4.1; P.air = 1e-4; hit(500, .08, .05); } I.jump = false;
    if (P.air) { P.air += dt; P.vz -= 11.5 * dt; P.z += P.vz * dt; if (P.z <= g && P.vz < 0) { P.z = g; P.air = 0; P.vz = 0; hit(260, .12, .16); } } else P.z = Math.abs(g - P.z) < .4 ? damp(P.z, g, 16, dt) : g;
    P.gy = g;
    // animation: walk and run share one phase so feet stay in step
    const s = P.spd, a = P.air ? 1 : 0, wr = clamp((s - walkS * 1.15) / (runS * .8 - walkS * 1.15), 0, 1), mv = clamp(s / .7, 0, 1), T = { idle: (1 - mv) * (1 - a), walk: mv * (1 - wr) * (1 - a), run: mv * wr * (1 - a), air: a };
    for (const k in T) { W[k] = damp(W[k], T[k], k === 'air' || a ? 14 : 11, dt); act[k].setEffectiveWeight(W[k]); }
    const dw = pl.clips.walk.duration, dr = pl.clips.run.duration, rate = (1 - wr) * s / walkS / dw + wr * s / runS / dr, old = P.phase; if (!P.air) P.phase = (P.phase + rate * dt) % 1; act.walk.time = P.phase * dw; act.run.time = P.phase * dr;
    if (!P.air && s > .5 && (old < .12 && P.phase >= .12 || old < .62 && P.phase >= .62)) hit(run ? 330 : 420, .07, run ? .13 : .055, .8);
    mix.update(dt); pl.root.position.set(P.x, P.z, -P.y); pl.root.rotation.y = P.dir;
    ballStep(dt, fx, fy, s);
    near = null; let bd = 2.3; for (const c of cars) { const u = Math.sin(c.dir), v = -Math.cos(c.dir), dx = P.x - c.x, dy = P.y - c.y, a = clamp(dx * u + dy * v, -1.2, 1.2), d = Math.hypot(dx - u * a, dy - v * a); if (d < bd) { bd = d; near = c; } } $('entrar').classList.toggle('on', !!near);
    C.idle += dt; if (moving && C.idle > 1.6 && touch) { const d = wrap(P.dir - C.yaw); if (Math.abs(d) < 2.4) C.yaw = wrap(C.yaw + d * Math.min(1, dt * .9)); }
  }
  function ballStep(dt, fx, fy, s) {
    { const dx = B.x - P.x, dy = B.y - P.y, d = Math.hypot(dx, dy), low = B.z - P.z < 1.1; if (D) ; else if (I.kick && playing && d < 1.35 && low) { const k = 10.5; B.vx = fx * k; B.vy = fy * k; B.vz = 3.2; hit(170, .14, .45); } else if (d < .42 && low && d > .001) { const v = Math.max(1.2, s * 1.35); B.vx = dx / d * v * .5 + fx * v * .7; B.vy = dy / d * v * .5 + fy * v * .7; B.x = P.x + dx / d * .43; B.y = P.y + dy / d * .43; if (s > 1) hit(180, .08, .10); } I.kick = false;
      B.vz -= 9.8 * dt; B.x += B.vx * dt; B.y += B.vy * dt; B.z += B.vz * dt; const gb = world.ground(B.x, B.y) + .11; if (B.z < gb) { if (gb - B.z > .06 && B.vz > -1 && Math.hypot(B.vx, B.vy) < 2) { B.x -= B.vx * dt; B.y -= B.vy * dt; B.vx *= -.4; B.vy *= -.4; } B.z = gb; if (B.vz < -1.2) { hit(190, .09, Math.min(.25, -B.vz * .04)); B.vz *= -.55; } else B.vz = 0; const f = Math.exp(-.75 * dt); B.vx *= f; B.vy *= f; if (Math.hypot(B.vx, B.vy) < .06) B.vx = B.vy = 0; }
      const nb_ = world.resolve(B, .11, B.z - world.ground(B.x, B.y)); if (nb_) { const v = B.vx * nb_[0] + B.vy * nb_[1]; if (nb_[2]) { const c = nb_[2], w = (c.vx - B.vx) * nb_[0] + (c.vy - B.vy) * nb_[1]; if (w > 0) { B.vx += w * 1.5 * nb_[0]; B.vy += w * 1.5 * nb_[1]; B.vz += w * .28; hit(180, .12, Math.min(.4, w * .05)); } } else if (v < 0) { B.vx -= 1.6 * v * nb_[0]; B.vy -= 1.6 * v * nb_[1]; if (v < -2) hit(210, .1, .2); } }
      const v = Math.hypot(B.vx, B.vy); if (v > .02) ball.applyQuaternion(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(-B.vy / v, 0, -B.vx / v), v * dt / .11)); ball.position.set(B.x, B.z, -B.y); }
  }
  const tgt = new THREE.Vector3(), look = new THREE.Vector3();
  function camera(dt) {
    C.h = damp(C.h ?? 1.42, D ? 1.18 : 1.42, 4, dt); C.want = damp(C.want ?? C.dist, D ? C.dist + 1.9 + Math.abs(D.vf) * .05 : C.dist, 4, dt); const h = C.h, cp = Math.cos(C.pitch), sx = Math.sin(C.yaw), sy = -Math.cos(C.yaw), rx = sy, ry = -sx;   // right-hand vector on the ground
    look.y = Math.abs(look.y - P.z) > 3 ? P.z : damp(look.y, P.z, 9, dt); C.side = damp(C.side ?? -1, D ? 0 : playing ? .32 : innerWidth > innerHeight ? -.95 : 0, 3, dt); const so = C.side * Math.min(1, world.reach(P.x, P.y, rx * Math.sign(C.side), ry * Math.sign(C.side), Math.abs(C.side), .16) / Math.max(.01, Math.abs(C.side))), tx = P.x + rx * so, ty = P.y + ry * so;
    let d = C.want * (innerWidth < innerHeight ? 1.25 : 1); d = Math.max(.75, world.reach(tx, ty, -sx, -sy, d * cp, .16) / cp);
    C.d = C.d ? (d < C.d ? damp(C.d, d, 18, dt) : damp(C.d, d, 5, dt)) : d; const x = tx - sx * cp * C.d, y = ty - sy * cp * C.d; let z = look.y + h + Math.sin(C.pitch) * C.d; z = Math.max(z, world.ground(x, y) + .22);
    cam.position.set(x, z, -y); tgt.set(tx, look.y + h + .02, -ty); cam.lookAt(tgt);
    // streets hidden behind the houses are not drawn
    const mid = y > -27 && y < 127, A = Math.abs(x) < 6.3, Bz = Math.abs(x - world.BX) < 6.3, see = { A: !(Bz && mid), B: !((A || x < 16) && mid), S: x < 8 || x > world.BX - 8 || y < 50, N: x < 8 || x > world.BX - 8 || y > 50 }; for (const k in secs) if (secs[k].ok !== false) secs[k].visible = see[k];
    for (const c of cars) { const k = zone(c.x, c.y), v = c === D || (secs[k].visible && (c.x < 8 ? see.A : c.x > world.BX - 8 ? see.B : c.y < 50 ? see.S : see.N) && Math.hypot(c.x - x, c.y - y) < 110); c.root.visible = c.blob.visible = v; if (v) { if (c === D || c.pushed) light3d(c.air, c.x, c.y); c.air.uGround.value = c.z; drawCar(c); } }
  }
  const rc = $('radar').getContext('2d');
  function radar() { const n = 132, k = C.rz = damp(C.rz ?? 3.6, D ? 2.1 : 3.6, 3, .016); rc.setTransform(1, 0, 0, 1, 0, 0); rc.clearRect(0, 0, n, n); rc.save(); rc.beginPath(); rc.arc(66, 66, 62, 0, 7); rc.clip(); rc.fillStyle = '#6f7d58'; rc.fillRect(0, 0, n, n); rc.translate(66, 66); rc.rotate(C.yaw - Math.PI); rc.scale(k, -k); rc.translate(-P.x, -P.y);
    const X = world.BX, y0 = world.SY, y1 = world.NY, st = (w, c) => { rc.fillStyle = c; for (const x of [0, X]) rc.fillRect(x - w, y0 - w, 2 * w, y1 - y0 + 2 * w); for (const y of [y0, y1]) rc.fillRect(-w, y - w, X + 2 * w, 2 * w); };
    rc.fillStyle = '#a99f8c'; rc.fillRect(-24, y0 - 24, X + 48, y1 - y0 + 48); rc.fillStyle = '#8d6248'; rc.fillRect(6.3, 20, 9.7, 10); st(6.3, '#cfcabf'); st(3.75, '#4b4b4d');
    rc.fillStyle = '#e9e6dd'; for (const c of cars) { if (c === D || Math.hypot(c.x - P.x, c.y - P.y) > 40) continue; rc.save(); rc.translate(c.x, c.y); rc.rotate(c.dir); rc.fillRect(-.9, -2, 1.8, 4); rc.restore(); } rc.fillStyle = '#ffcf3a'; rc.beginPath(); rc.arc(B.x, B.y, .85, 0, 7); rc.fill(); rc.restore();
    rc.save(); rc.translate(66, 66); rc.rotate(C.yaw - P.dir); rc.fillStyle = '#fff'; rc.strokeStyle = '#1a1a1a'; rc.lineWidth = 2; rc.beginPath(); rc.moveTo(0, -9); rc.lineTo(6.5, 7); rc.lineTo(0, 3); rc.lineTo(-6.5, 7); rc.closePath(); rc.stroke(); rc.fill(); rc.restore(); }
  const fromSun = new THREE.Matrix4().lookAt(sunDir, new THREE.Vector3(), new THREE.Vector3(0, 1, 0)), toSun = fromSun.clone().invert();
  const fit = () => { airP.uGround.value = P.gy - .06; airB.uGround.value = world.ground(B.x, B.y) - .06; light3d(airP, P.x, P.y); light3d(airB, B.x, B.y); { const f = 11, t = light.target.position.set(P.x + Math.sin(C.yaw) * f, P.z, -P.y + Math.cos(C.yaw) * f), q = 2 * SH / 2048; t.applyMatrix4(toSun); t.x = Math.round(t.x / q) * q; t.y = Math.round(t.y / q) * q; t.applyMatrix4(fromSun); } light.position.copy(light.target.position).addScaledVector(sunDir, 55); blobP.visible = !D; light.target.updateMatrixWorld();
    blobP.position.set(P.x, P.gy + .012, -P.y); blobP.scale.setScalar(clamp(1 - (P.z - P.gy) * .6, .3, 1)); blobB.position.set(B.x, world.ground(B.x, B.y) + .012, -B.y); blobB.scale.setScalar(clamp(1.2 - (B.z - world.ground(B.x, B.y)) * .7, .1, 1)); };
  // ---- the other streets arrive while the person already plays
  let left = 3; const rest = async () => { for (const k of ['S', 'N', 'B']) for (let i = 0; i < 4; i++) { try { const g = await sector(k); g.ok = false; for (const t of g.userData.textures) { r.initTexture(t); await new Promise(q => setTimeout(q, 60)); } await r.compileAsync(g, cam, scene).catch(() => {}); g.ok = true; world.setLoaded(k); for (const c of cars) light3d(c.air, c.x, c.y); left--; break; } catch (e) { console.warn(k, e); await new Promise(q => setTimeout(q, 3000)); } } };
  // ---- loop with automatic resolution
  let last = 0, acc = 0, fr = 0, ft = 0, slow = 0;
  function frame(t) { const raw = Math.min(.25, (t - last) / 1000 || .016); last = t; acc = Math.min(acc + raw, .1); const h = 1 / 60; if (raw < .012) { step(raw); acc = 0; } else while (acc >= h * .999) { step(h); acc -= h; } if (!playing) C.yaw = Math.PI + Math.sin(t * .00012) * .22; camera(raw); fit(); if (D) { const v = Math.round(Math.abs(D.vf) * 3.6) + ' km/h'; if ($('vel').textContent !== v) $('vel').textContent = v; } U.uTime.value = t / 1000; r.render(scene, cam); radar();
    fr++; ft += raw; if (ft > 1) { const f = fr / ft; $('fps').textContent = Math.round(f) + ' fps' + (left ? ' · carregando bairro' : ''); fr = ft = 0; if (playing && !document.hidden) { slow = f < 40 ? slow + 1 : f > 57 ? slow - .34 : 0; if (slow >= 3 && scale > .6) { scale = Math.max(.6, scale * .82); slow = 0; resize(); } } } }
  if (test) Object.assign(globalThis, { G: { P, B, C, I, keys, cars, step, get D() { return D; }, get left() { return left; }, secs, camera, fit, start, world, r, render: () => { camera(10); fit(); r.render(scene, cam); radar(); return r.info.render; } } });
  await r.compileAsync(scene, cam).catch(() => {}); step(.016); camera(1); fit(); r.render(scene, cam); document.body.classList.add('pronto'); $('barra').style.width = '100%';
  r.domElement.addEventListener('webglcontextlost', e => { e.preventDefault(); $('erro').textContent = 'O celular ficou sem memória de vídeo. Feche outros aplicativos e abra o jogo de novo.'; document.body.classList.add('falhou'); });
  if (!test) { r.setAnimationLoop(frame); rest(); } else { await rest(); globalThis.ready = true; }
}
const go = s => boot(s).catch(e => { console.error(e); $('erro').textContent = 'Não consegui carregar a rua. Confira a internet e abra o jogo de novo.'; document.body.classList.add('falhou'); });
self.claude?.hot?.ready ? self.claude.hot.ready(go) : go(self.claude?.hot?.data);

import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { newAir, patchDynamic } from './scene.js';
const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), WB = 2.37, TR = .72;
export async function loadCars(base, list, U, scene, blob) {
  const g = (await new GLTFLoader().loadAsync(base + 'carro.glb')).scene, body = g.getObjectByName('corpo').geometry, wheel = g.getObjectByName('roda').geometry;
  return list.map(([x, y, a, col]) => {
    const air = newAir(), m = new THREE.MeshStandardMaterial({ vertexColors: true }); patchDynamic(m, air, U, new THREE.Color().setRGB(...col));
    const root = new THREE.Group(), shell = new THREE.Mesh(body, m), wheels = []; root.rotation.order = 'YXZ'; shell.rotation.order = 'YXZ'; shell.castShadow = true; root.add(shell);
    for (const [wx, wz] of [[1, 1], [-1, 1], [1, -1], [-1, -1]]) { const w = new THREE.Mesh(wheel, m), s = new THREE.Group(); s.position.set(wx * TR, .285, wz > 0 ? 1.2 : -1.17); s.rotation.order = 'YXZ'; if (wx < 0) w.rotation.y = Math.PI; w.castShadow = true; const spin = new THREE.Group(); spin.add(w); s.add(spin); root.add(s); wheels.push({ s, spin, front: wz > 0 }); }
    scene.add(root); const c = { x, y, dir: a + Math.PI, vx: 0, vy: 0, vf: 0, steer: 0, z: null, pitch: 0, roll: 0, bp: 0, br: 0, spin: 0, slip: 0, bump: 0, root, shell, wheels, air, blob: blob() };
    return c;
  });
}
// arcade physics: engine and brakes along the car, tyres kill most of the sideways slide
export function stepCar(c, inp, world, dt) {
  const fx = Math.sin(c.dir), fy = -Math.cos(c.dir), rx = -fy * -1, ry = fx * -1;   // rx, ry: right hand side
  let vf = c.vx * fx + c.vy * fy, vr = c.vx * rx + c.vy * ry; const v0 = vf, sp = Math.abs(vf);
  const top = 21; if (inp.gas > 0) vf += (vf < 0 ? 11 : 5.6 * (1 - Math.max(0, vf) / top)) * inp.gas * dt;
  if (inp.brake > 0) { if (vf > .3) vf = Math.max(0, vf - 11 * inp.brake * dt); else vf = Math.max(-5.5, vf - 4 * inp.brake * dt); }
  if (inp.hand) vf -= Math.sign(vf) * Math.min(Math.abs(vf), 5 * dt);
  const roll = inp.gas || inp.brake ? .15 : 1.1; vf -= Math.sign(vf) * Math.min(Math.abs(vf), (roll + .012 * vf * vf * .2) * dt);
  const lim = .58 / (1 + sp * .085), want = inp.steer * lim; c.steer += clamp(want - c.steer, -2.6 * dt, 2.6 * dt);
  c.dir -= vf / WB * Math.tan(c.steer) * dt * (inp.hand ? 1.35 : 1);
  const grip = inp.hand ? 1.6 : 7.5; vr *= Math.exp(-grip * dt); c.slip = Math.abs(vr);
  // the speed keeps its direction for a moment while the car turns, which gives a slight drift
  c.vx = fx * vf + rx * vr; c.vy = fy * vf + ry * vr; c.vf = vf; c.x += c.vx * dt; c.y += c.vy * dt; c.bump = 0; c.hitCar = null;
  const f2 = Math.sin(c.dir), g2 = -Math.cos(c.dir);
  for (let k = 0; k < 2; k++) for (const o of [1.18, 0, -1.18]) {
    const p = { x: c.x + f2 * o, y: c.y + g2 * o }, qx = p.x, qy = p.y, n = world.resolve(p, .8, 0, c); if (!n) continue; const dx = p.x - qx, dy = p.y - qy; c.x += dx; c.y += dy;
    c.dir += clamp((f2 * o * dy - g2 * o * dx) * .55, -.05, .05); const vn = c.vx * n[0] + c.vy * n[1];
    if (vn < 0) { c.bump = Math.max(c.bump, -vn); if (n[2]) { n[2].vx += n[0] * vn * .45; n[2].vy += n[1] * vn * .45; n[2].pushed = 1; } c.vx -= vn * 1.2 * n[0]; c.vy -= vn * 1.2 * n[1]; const fr = Math.exp(-1.6 * dt); c.vx *= fr; c.vy *= fr; }
  }
  const acc = (c.vx * f2 + c.vy * g2 - v0) / dt; c.bp += (clamp(-acc * .0055, -.05, .05) - c.bp) * Math.min(1, dt * 6); c.br += (clamp(vf * vf / WB * Math.tan(c.steer) * .0075, -.06, .06) - c.br) * Math.min(1, dt * 6);
  c.spin += vf / .285 * dt; settle(c, world, dt);
}
export function settle(c, world, dt) {   // the car lies on its four wheels
  const f = Math.sin(c.dir), g = -Math.cos(c.dir), rx = g, ry = -f, h = (a, b) => world.ground(c.x + f * a + rx * b, c.y + g * a + ry * b);
  const a = h(1.2, -TR), b = h(1.2, TR), d = h(-1.17, -TR), e = h(-1.17, TR), z = (a + b + d + e) / 4, pi = Math.atan2((a + b - d - e) / 2, WB), ro = Math.atan2((a + d - b - e) / 2, 2 * TR), k = c.z === null ? 1 : 1 - Math.exp(-14 * dt);
  c.z = c.z === null ? z : c.z + (z - c.z) * k; c.pitch += (pi - c.pitch) * k; c.roll += (ro - c.roll) * k;
}
// parked cars that were pushed slide a little and stop
export function coast(c, world, dt) { if (!c.pushed) return; const f = Math.exp(-3.2 * dt); c.vx *= f; c.vy *= f; c.x += c.vx * dt; c.y += c.vy * dt; for (const o of [1.18, 0, -1.18]) { const p = { x: c.x + Math.sin(c.dir) * o, y: c.y - Math.cos(c.dir) * o }, x = p.x, y = p.y; if (world.resolve(p, .8, 0, c)) { c.x += p.x - x; c.y += p.y - y; } } settle(c, world, dt); if (Math.hypot(c.vx, c.vy) < .04) c.pushed = 0; }
export function drawCar(c) {
  c.root.position.set(c.x, c.z, -c.y); c.root.rotation.set(-c.pitch, c.dir, c.roll); c.shell.rotation.set(c.bp, 0, -c.br);
  for (const w of c.wheels) { w.spin.rotation.x = c.spin; if (w.front) w.s.rotation.y = -c.steer; }
  c.blob.position.set(c.x, c.z + .014, -c.y); c.blob.rotation.set(-c.pitch, c.dir, c.roll);
}

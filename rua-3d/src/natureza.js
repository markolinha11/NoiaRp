import * as THREE from 'three';
// Trees and light poles repeated over the neighbourhood (near and far versions), and grass blades around the camera.
export function plant(g, info, world, scene, vol) {
  const { trees, poles, TP } = info.mapa, sets = {}, M = new THREE.Matrix4(), W = vol.dim[0], D = vol.dim[1], [ra, rb] = vol.raw;
  // far away, eight kinds of tree share three shapes
  const FAR = [2, 2, 2, 3, 3, 5, 5, 7], N = {}, NF = {}; for (const [x, y, p] of trees) { N[p] = (N[p] || 0) + 1; NF[FAR[p]] = (NF[FAR[p]] || 0) + 1; } for (const [, , a] of poles) N[TP + a] = (N[TP + a] || 0) + 1;
  for (const m of [...g.children]) {
    if (m.name[0] !== 'V') continue; const P = m.geometry.attributes.position, ix = m.geometry.index.array, by = {};
    for (let i = 0; i < ix.length; i += 3) { const x = P.getX(ix[i]), z = P.getZ(ix[i]), k = Math.round(x / 20), far = z < -15 ? 1 : 0; (by[k * 2 + far] ??= []).push(ix[i], ix[i + 1], ix[i + 2]); }
    for (const key in by) {
      const k = key >> 1, far = key & 1, old = by[key]; if (far && !NF[k]) continue; const id = new Map(), idx = old.map(v => { let n = id.get(v); if (n === undefined) id.set(v, n = id.size); return n; }), q = new THREE.BufferGeometry(); q.setIndex(idx);
      for (const an in m.geometry.attributes) { const a = m.geometry.attributes[an], s = a.itemSize, src = a.isInterleavedBufferAttribute ? null : a.array, o = new (src ? src.constructor : Float32Array)(id.size * s); for (const [v, n] of id) for (let c = 0; c < s; c++) o[n * s + c] = src ? src[v * s + c] : (a.normalized ? a.getComponent(v, c) : a.getComponent(v, c)); q.setAttribute(an, new THREE.BufferAttribute(o, s, src ? a.normalized : false)); }
      q.translate(-k * 20, 0, far ? 30 : 0); const I = new THREE.InstancedMesh(q, m.material, (far ? NF[k] : N[k]) || 1); I.count = 0; I.frustumCulled = false; I.matrixAutoUpdate = false; scene.add(I); (sets[k * 2 + far] ??= []).push(I);
    }
  }
  const T = [...trees.map(([x, y, p, s, z]) => [x, y, p, s, world.hill(y) + z]), ...poles.map(([x, y, a]) => [x, y, TP + a, 1, world.hill(y)])];
  // grass: two crossed cards, one instance per tuft
  const blade = (() => { const src = g.children.find(m => m.name === 'V_leaf'), q = new THREE.BufferGeometry(), p = [], u = [], n = [], c = [], ix = []; for (const a of [.3, 1.9]) { const s = Math.sin(a) * .5, k = Math.cos(a) * .5, b = p.length / 3; p.push(-k, 0, -s, k, 0, s, k, 1, s, -k, 1, -s); u.push(.006, .008, .244, .008, .244, .49, .006, .49); for (let i = 0; i < 4; i++) { n.push(0, 1, 0); c.push(.6, .7, .5); } ix.push(b, b + 1, b + 2, b, b + 2, b + 3); }
    q.setIndex(ix); q.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); q.setAttribute('uv', new THREE.Float32BufferAttribute(u, 2)); q.setAttribute('normal', new THREE.Float32BufferAttribute(n, 3)); q.setAttribute('color', new THREE.Float32BufferAttribute(c, 3)); const MAX = 1500, L = new THREE.InstancedBufferAttribute(new Uint8Array(MAX * 4), 4, true); q.setAttribute('_light', L); const m = new THREE.InstancedMesh(q, src.material, MAX); m.count = 0; m.frustumCulled = false; m.matrixAutoUpdate = false; scene.add(m); return { m, L, MAX }; })();
  const rnd = (i, j, k) => { let h = Math.imul(i, 374761393) + Math.imul(j, 668265263) + Math.imul(k, 1274126177); h = Math.imul(h ^ h >>> 13, 1274126177); return ((h ^ h >>> 16) >>> 0) / 4294967296; };
  let lx = 1e9, ly = 0, lw = 9, gx = 1e9, gy = 0;
  const light = (x, y) => { const i = Math.max(0, Math.min(D - 1, Math.round(x - vol.g0[0]))), j = Math.max(0, Math.min(W - 1, Math.round(y - vol.g0[1]))); return (i * W + j) * 4; };
  return { sets, blade, update(cam, x, y, yaw, fov) {
    if (Math.hypot(x - lx, y - ly) > 2.5 || Math.abs(Math.atan2(Math.sin(yaw - lw), Math.cos(yaw - lw))) > .12) {
      lx = x; ly = y; lw = yaw; for (const k in sets) for (const m of sets[k]) m.count = 0; const fx = Math.sin(yaw), fy = -Math.cos(yaw), cs = Math.cos(Math.min(1.5, fov / 2 + .2));
      for (const [tx, ty, p, s, z] of T) { const dx = tx - x, dy = ty - y, d = Math.hypot(dx, dy); if (d > (p >= TP ? 190 : 400) || d > 14 && dx * fx + dy * fy < d * cs - 5) continue; const far = p < TP && d > (p > 4 ? 60 : 34) ? 1 : 0, l = sets[(far ? FAR[p] : p) * 2 + far]; if (!l) continue; const e = p >= TP ? 1 : s * Math.min(1, (404 - d) / 60); M.makeScale(e, e, e).setPosition(tx, z, -ty); for (const m of l) m.setMatrixAt(m.count++, M); }
      for (const k in sets) for (const m of sets[k]) if (m.count) { m.instanceMatrix.clearUpdateRanges(); m.instanceMatrix.addUpdateRange(0, m.count * 16); m.instanceMatrix.needsUpdate = true; m.visible = true; } else m.visible = false;
    }
    if (Math.hypot(x - gx, y - gy) > 1.2) {
      gx = x; gy = y; const st = .55, R = 11, m = blade.m, L = blade.L.array; let n = 0; const i0 = Math.floor((x - R) / st), i1 = Math.ceil((x + R) / st), j0 = Math.floor((y - R) / st), j1 = Math.ceil((y + R) / st);
      for (let i = i0; i <= i1 && n < blade.MAX; i++) for (let j = j0; j <= j1 && n < blade.MAX; j++) { const tx = (i + rnd(i, j, 1)) * st, ty = (j + rnd(i, j, 2)) * st, d = Math.hypot(tx - x, ty - y); if (d > R) continue; const k = world.kind(tx, ty); if (k !== 2 && k !== 5 && !(k === 3 && rnd(i, j, 4) < .12)) continue; const r = rnd(i, j, 3), e = Math.min(1, (R - d) / 3), h = (k === 2 ? .05 + .08 * r : .1 + .5 * r * r * r) * e; if (k === 5 && r < .25) continue; const w = h * (k === 2 ? 2.6 : 1.5);
        M.makeScale(w, h, w).setPosition(tx, world.ground(tx, ty) - .01, -ty); m.setMatrixAt(n, M); const o = light(tx, ty); L[n * 4] = rb[o]; L[n * 4 + 1] = rb[o + 1]; L[n * 4 + 2] = rb[o + 2]; L[n * 4 + 3] = ra[o + 3]; n++; }
      m.count = n; m.instanceMatrix.needsUpdate = true; blade.L.needsUpdate = true;
    }
  } };
}

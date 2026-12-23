// Neighbourhood rules: ground height, walls and obstacles. Street coordinates: x across, y along the main street (three.js z = -y).
const none = [];
// ground drawing: red = signed distance to the nearest kerb, green = distance to the fence, blue = kind of ground
export async function loadGround(base) { const im = new Image(); im.src = base + 'tex/chao.png'; await im.decode(); const c = document.createElement('canvas'); c.width = im.width; c.height = im.height; const x = c.getContext('2d', { willReadFrequently: true, colorSpace: 'srgb' }); x.drawImage(im, 0, 0); return x.getImageData(0, 0, c.width, c.height).data; }
export class World {
  constructor(c, px) {
    Object.assign(this, { m: c.mapa, h: c.hill, sec: c.sectors, dyn: [], px }); this.boxes = []; this.ring = new Map();
    for (const k in c.sectors) { this.boxes.push(...c.sectors[k].boxes); for (const q of c.sectors[k].circles) for (let i = Math.floor((q[0] - 1.6) / 8); i <= Math.floor((q[0] + 1.6) / 8); i++) for (let j = Math.floor((q[1] - 1.6) / 8); j <= Math.floor((q[1] + 1.6) / 8); j++) { const h = i * 1000 + j; (this.ring.get(h) || this.ring.set(h, []).get(h)).push(q); } }
    // walls, slabs and roofs: [x0,x1,y0,y1,bottom,top, (roof: axis, ridge, slope)], heights above the street
    this.cells = new Map(); this.turned = []; for (const k in c.sectors) { const s = c.sectors[k], cells = s.giro ? new Map() : this.cells; if (s.giro) this.turned.push(new Turned(this, s, cells)); for (const q of s.solids) for (let i = Math.floor((q[0] - .8) / 4); i <= Math.floor((q[1] + .8) / 4); i++) for (let j = Math.floor((q[2] - .8) / 4); j <= Math.floor((q[3] + .8) / 4); j++) { const h = i * 1000 + j; (cells.get(h) || cells.set(h, []).get(h)).push(q); } }
  }
  hill(y) { const [y0, st, h] = this.h, i = Math.max(0, Math.min(h.length - 2, Math.floor((y - y0) / st))), t = (y - y0) / st - i; return h[i] + (h[i + 1] - h[i]) * t; }
  map(x, y, ch) { const m = this.m, u = Math.max(0, Math.min(m.w - 1.01, (x - m.x) / m.res - .5)), v = Math.max(0, Math.min(m.h - 1.01, m.h - (y - m.y) / m.res - .5)), i = u | 0, j = v | 0, a = u - i, b = v - j, p = this.px, o = (j * m.w + i) * 4 + ch, w = m.w * 4; return ((p[o] * (1 - a) + p[o + 4] * a) * (1 - b) + (p[o + w] * (1 - a) + p[o + w + 4] * a) * b - 128) / 32; }
  kind(x, y) { const m = this.m, i = Math.max(0, Math.min(m.w - 1, Math.floor((x - m.x) / m.res))), j = Math.max(0, Math.min(m.h - 1, m.h - 1 - Math.floor((y - m.y) / m.res))); return Math.round(this.px[(j * m.w + i) * 4 + 2] / 40); }   // 0 road 1 paving 2 lawn 3 dirt 4 sand 5 wild grass
  home(x, y) { for (const q of this.m.casas) if (x > q[0] && x < q[1] && y > q[2] && y < q[3]) return true; return false; }
  ground(x, y) {
    const b = this.hill(y), k = y >= -30 && y <= 130 ? (Math.abs(x) <= 6.3 ? 'A' : Math.abs(x - 52) <= 6.3 ? 'B' : 0) : 0;
    if (k) {
      const st = this.sec[k].street, lx = x - st.o[0], a = Math.abs(lx);
      if (a < 3.3) { const e = Math.min(y - st.ends[0], st.ends[1] - y); return b + .045 * (1 - a / 3.3) * Math.max(0, Math.min(1, e / st.seg)); }
      if (a < 3.75) { const s = Math.sign(lx); for (const [q, y0, y1] of st.ramps) if (q === s && y > y0 && y < y1) return b + .155 * (a - 3.3) / .45; return b; }
      return b + .155;
    }
    if (this.home(x, y)) return b + .12;
    const s = this.map(x, y, 0), [lx, ly, lr] = this.m.lagoa, r = Math.hypot(x - lx, y - ly); let d = 0; if (r < lr - 4) { const t = Math.min(1, (lr - 4 - r) / 11); d = -1.9 * t * t * (3 - 2 * t); }
    return b + d + .155 * Math.max(0, Math.min(1, s / .1 + 1));
  }
  // houses on a slanted street live in their own straight frame
  turn(x, y) { for (const t of this.turned) if (t.has(x, y)) return t; return null; }
  near(x, y) { return this.cells.get(Math.floor(x / 4) * 1000 + Math.floor(y / 4)) || none; }
  top(q, x, y) { return q.length > 6 ? q[5] - Math.abs((q[6] ? y : x) - q[7]) * q[8] : q[5]; }
  // what the feet stand on: street, floor, wall top, slab or roof
  floor(x, y, z, r = .12) {
    const T = this.turn(x, y); if (T) return T.floor(...T.to(x, y), z, r);
    const b = this.hill(y, x), zr = z - b + .38; let g = this.ground(x, y) - b;
    for (const q of this.near(x, y)) if (x > q[0] - r && x < q[1] + r && y > q[2] - r && y < q[3] + r) { const t = this.top(q, Math.max(q[0], Math.min(q[1], x)), Math.max(q[2], Math.min(q[3], y))); if (t <= zr && t > g) g = t; }
    return b + g;
  }
  ceiling(x, y, z) { const T = this.turn(x, y); if (T) return T.ceiling(...T.to(x, y), z); const zr = z - this.hill(y, x); let c = 99; for (const q of this.near(x, y)) if (x > q[0] - .15 && x < q[1] + .15 && y > q[2] - .15 && y < q[3] + .15 && q[4] > zr + .9 && q[4] < c) c = q[4]; return c - zr; }
  // person against walls at the height of the body
  walk(p, r) {
    let n = this.resolve(p, r, p.z - this.ground(p.x, p.y), null, true); const T = this.turn(p.x, p.y);
    if (T) { const q = T.pt(p), m = T.press(q, r, null); if (m) { T.back(q, p); n = T.dir(m); } } else n = this.press(p, r, n);
    return this.limit(p, r) || n;
  }
  press(p, r, n) {
    const zr = p.z - this.hill(p.y, p.x);
    for (let k = 0; k < 3; k++) { let any = false; for (const q of this.near(p.x, p.y)) {
      const cx = Math.max(q[0], Math.min(q[1], p.x)), cy = Math.max(q[2], Math.min(q[3], p.y)), dx = p.x - cx, dy = p.y - cy, d = Math.hypot(dx, dy); if (d >= r || q[4] > zr + 1.74 || this.top(q, cx, cy) < zr + .38) continue; any = true;
      if (d > 1e-5) { p.x = cx + dx / d * r; p.y = cy + dy / d * r; n = [dx / d, dy / d]; }
      else { const e = [p.x - q[0], q[1] - p.x, p.y - q[2], q[3] - p.y], i = e.indexOf(Math.min(...e)); if (i === 0) p.x = q[0] - r; else if (i === 1) p.x = q[1] + r; else if (i === 2) p.y = q[2] - r; else p.y = q[3] + r; n = [[-1, 0], [1, 0], [0, -1], [0, 1]][i]; }
    } if (!any) break; }
    return n;
  }
  solidAt(x, y, zr, m = 0) { const T = this.turn(x, y); if (T) return T.solidAt(...T.to(x, y), zr, m); for (const q of this.near(x, y)) if (x > q[0] - m && x < q[1] + m && y > q[2] - m && y < q[3] + m && zr > q[4] - m && zr < this.top(q, x, y) + m) return q; return null; }
  // an edge in front of the person whose top is between lo and hi above the feet, with room to stand on it
  ledge(x, y, fx, fy, z, lo, hi, far = .66) {
    const T = this.turn(x, y); if (T) { const l = T.ledge(...T.to(x, y), ...T.un(fx, fy), z, lo, hi, far); if (!l) return null; const [ex, ey] = T.from(l.ex, l.ey), [nx, ny] = T.dir([l.nx, l.ny]); return { q: [ex, ex, ey, ey, l.q[4], l.top], nx, ny, ex, ey, top: l.top }; }
    const zr = z - this.hill(y, x); let best = null;
    for (let d = .2; d <= far; d += .115) { const px = x + fx * d, py = y + fy * d; for (const q of this.near(px, py)) {
      if (px < q[0] || px > q[1] || py < q[2] || py > q[3]) continue; const S = [[x - q[0], -1, 0], [q[1] - x, 1, 0], [y - q[2], 0, -1], [q[3] - y, 0, 1]]; let e = null; for (const s of S) if (s[0] <= .12 && -(s[1] * fx + s[2] * fy) > .55 && (!e || s[1] * fx + s[2] * fy < e[1] * fx + e[2] * fy)) e = s; if (!e) continue;
      const nx = e[1], ny = e[2]; let ex = nx ? (nx < 0 ? q[0] : q[1]) : x, ey = ny ? (ny < 0 ? q[2] : q[3]) : y; if (nx && q[3] - q[2] > .6) ey = Math.max(q[2] + .27, Math.min(q[3] - .27, ey)); if (ny && q[1] - q[0] > .6) ex = Math.max(q[0] + .27, Math.min(q[1] - .27, ex));
      const t = this.top(q, ex, ey), h = t - zr; if (h < lo || h > hi || best && best.top >= t) continue; const sx = ex - nx * .12, sy = ey - ny * .12; let free = true; for (const a of [.18, .4, .65, .9, 1.15, 1.4, 1.65]) if (this.solidAt(sx, sy, t + a) || a > 1 && this.solidAt(ex + nx * .2, ey + ny * .2, t + a - 1.2)) { free = false; break; }
      if (free) best = { q, nx, ny, ex, ey, top: t };
    } } return best;
  }
  // camera ray: stops before walls, floors and ceilings
  cast(x, y, z, dx, dy, dz, max, m = .17) { let t = 0; const st = .11; while (t < max) { const n = Math.min(max, t + st), px = x + dx * n, py = y + dy * n; if (this.solidAt(px, py, z + dz * n - this.hill(py, px), Math.min(m, .03 + n * .3))) return t; t = n; } return max; }
  block(p, r, h, hit) {
    const z0 = this.ground(p.x, p.y) - this.hill(p.y, p.x) + h, lo = r > .5 ? .34 : .12, hi = r > .5 ? 1.25 : r > .2 ? 1.6 : .3;
    for (let k = 0; k < 2; k++) for (const q of this.near(p.x, p.y)) {
      const cx = Math.max(q[0], Math.min(q[1], p.x)), cy = Math.max(q[2], Math.min(q[3], p.y)), dx = p.x - cx, dy = p.y - cy, d = Math.hypot(dx, dy); if (d >= r || q[4] > z0 + hi || this.top(q, cx, cy) < z0 + lo) continue;
      if (d > 1e-5) { p.x = cx + dx / d * r; p.y = cy + dy / d * r; hit(dx / d, dy / d); } else { const e = [p.x - q[0], q[1] - p.x, p.y - q[2], q[3] - p.y], i = e.indexOf(Math.min(...e)); if (i === 0) p.x = q[0] - r; else if (i === 1) p.x = q[1] + r; else if (i === 2) p.y = q[2] - r; else p.y = q[3] + r; hit(...[[-1, 0], [1, 0], [0, -1], [0, 1]][i]); }
    }
  }
  // the fence around the neighbourhood
  limit(p, r) { const d = this.map(p.x, p.y, 1); if (d >= r) return null; const e = .6, gx = this.map(p.x + e, p.y, 1) - this.map(p.x - e, p.y, 1), gy = this.map(p.x, p.y + e, 1) - this.map(p.x, p.y - e, 1), l = Math.hypot(gx, gy) || 1; p.x += gx / l * (r - d); p.y += gy / l * (r - d); return [gx / l, gy / l]; }
  // pushes a circle of radius r out of everything; returns the normal of the last contact (and the car it touched)
  resolve(p, r, h = 0, skip = null, body = false) {
    let n = null; const hit = (x, y, o) => { n = [x, y, o]; };
    if (h < 3) for (const [x, y, q] of this.ring.get(Math.floor(p.x / 8) * 1000 + Math.floor(p.y / 8)) || none) { const dx = p.x - x, dy = p.y - y, R = r + q; if (Math.abs(dx) > R || Math.abs(dy) > R) continue; const d = Math.hypot(dx, dy); if (d < R && d > 1e-5) { p.x = x + dx / d * R; p.y = y + dy / d * R; hit(dx / d, dy / d); } }
    const box = ([x, y, hx, hy, a], o) => {
      const dx = p.x - x, dy = p.y - y, m = hx + hy + r; if (Math.abs(dx) > m || Math.abs(dy) > m) return;
      const c = Math.cos(a), s = Math.sin(a), u = c * dx + s * dy, v = -s * dx + c * dy; if (Math.abs(u) > hx + r || Math.abs(v) > hy + r) return;
      const cu = Math.max(-hx, Math.min(hx, u)), cv = Math.max(-hy, Math.min(hy, v)); let du = u - cu, dv = v - cv, d = Math.hypot(du, dv), U = u, W = v;
      if (d > r) return; if (d < 1e-5) { const eu = hx + r - Math.abs(u), ev = hy + r - Math.abs(v); if (eu < ev) { du = Math.sign(u) || 1; dv = 0; U = du * (hx + r); } else { du = 0; dv = Math.sign(v) || 1; W = dv * (hy + r); } d = 1; } else { U = cu + du / d * r; W = cv + dv / d * r; }
      p.x = x + c * U - s * W; p.y = y + s * U + c * W; hit((c * du - s * dv) / d, (s * du + c * dv) / d, o);
    };
    if (h < 1.35) { for (const b of this.boxes) box(b); for (const c of this.dyn) if (c !== skip) box([c.x, c.y, .82, 1.98, c.dir], c); }
    if (!body) {   // cars and the ball against walls
      const T = this.turn(p.x, p.y); if (T) { const q = T.pt(p); let any = false; T.block(q, r, h, (a, b) => { any = true; hit(...T.dir([a, b])); }); if (any) T.back(q, p); } else this.block(p, r, h, hit);
      const l = this.limit(p, r); if (l) hit(...l);
    }
    return n;
  }
}
class Turned extends World {
  constructor(w, s, cells) {
    super({ mapa: w.m, hill: w.h, sectors: {} }, w.px); this.w = w; this.cells = cells; const b = [1e9, -1e9, 1e9, -1e9]; for (const q of s.solids) { b[0] = Math.min(b[0], q[0]); b[1] = Math.max(b[1], q[1]); b[2] = Math.min(b[2], q[2]); b[3] = Math.max(b[3], q[3]); }
    this.b = [b[0] - 1.6, b[1] + 1.6, b[2] - 1.6, b[3] + 1.6]; this.g = s.giro;
  }
  to(x, y) { const [ox, oy, c, s] = this.g, a = x - ox, b = y - oy; return [c * a + s * b, -s * a + c * b]; }
  from(x, y) { const [ox, oy, c, s] = this.g; return [ox + c * x - s * y, oy + s * x + c * y]; }
  un(x, y) { const [, , c, s] = this.g; return [c * x + s * y, -s * x + c * y]; }
  dir(n) { const [, , c, s] = this.g; return [c * n[0] - s * n[1], s * n[0] + c * n[1]]; }
  has(x, y) { const [u, v] = this.to(x, y), b = this.b; return u > b[0] && u < b[1] && v > b[2] && v < b[3]; }
  pt(p) { const [x, y] = this.to(p.x, p.y); return { x, y, z: p.z }; }
  back(q, p) { [p.x, p.y] = this.from(q.x, q.y); }
  hill(y, x) { return this.w.hill(this.from(x, y)[1]); }
  ground(x, y) { return this.w.ground(...this.from(x, y)); }
  turn() { return null; }
}

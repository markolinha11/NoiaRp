// Neighbourhood rules: ground height, walls and obstacles. Street coordinates: x across, y along the main street (three.js z = -y).
const none = [], inside = (r, x, y, m) => x >= r[0] + m && x <= r[1] - m && y >= r[2] + m && y <= r[3] - m;
export class World {
  constructor(c) {
    Object.assign(this, { BX: c.BX, SY: c.SY, NY: c.NY, h: c.hill, sec: c.sectors, on: {}, dyn: [] }); this.circles = []; this.boxes = [];
    for (const k in c.sectors) { this.circles.push(...c.sectors[k].circles); this.boxes.push(...c.sectors[k].boxes); }
    // walls, slabs and roofs: [x0,x1,y0,y1,bottom,top, (roof: axis, ridge, slope)], heights above the street
    this.cells = new Map(); for (const k in c.sectors) for (const q of c.sectors[k].solids) for (let i = Math.floor((q[0] - .8) / 4); i <= Math.floor((q[1] + .8) / 4); i++) for (let j = Math.floor((q[2] - .8) / 4); j <= Math.floor((q[3] + .8) / 4); j++) { const h = i * 1000 + j; (this.cells.get(h) || this.cells.set(h, []).get(h)).push(q); }
    this.setLoaded('A');
  }
  setLoaded(k) {   // streets open as their sector arrives
    this.on[k] = 1; const { on, BX, SY, NY } = this, w = 6.26, y0 = on.S ? SY - w : -29.7, y1 = on.N ? NY + w : 129.7, x1 = on.B ? BX + w : BX - 9;
    this.rects = [[-w, w, y0, y1], [0, 15, 23.55, 29.9], [6.46, 15, 20.1, 29.9]];
    if (on.S) this.rects.push([-w, x1, SY - w, SY + w]); if (on.N) this.rects.push([-w, x1, NY - w, NY + w]); if (on.B) this.rects.push([BX - w, BX + w, y0, y1]);
  }
  hill(y) { const [y0, st, h] = this.h, i = Math.max(0, Math.min(h.length - 2, Math.floor((y - y0) / st))), t = (y - y0) / st - i; return h[i] + (h[i + 1] - h[i]) * t; }
  ground(x, y) {
    const b = this.hill(y), { BX, SY, NY } = this, inA = Math.abs(x) <= 6.3, inB = Math.abs(x - BX) <= 6.3, inS = Math.abs(y - SY) <= 6.3, inN = Math.abs(y - NY) <= 6.3;
    if ((inA || inB) && (inS || inN)) {   // corner: road with a rounded inner sidewalk
      const u = inA ? x : BX - x, v = inS ? y - SY : NY - y; if (u < -3.75 || v < -3.75) return b + .155;
      return u > 3.75 && v > 3.75 && Math.hypot(u - 6.3, v - 6.3) < 2.55 ? b + .155 : b;
    }
    if (!(inA || inB || inS || inN)) return b + .12;
    const st = this.sec[inA ? 'A' : inB ? 'B' : inS ? 'S' : 'N'].street, dx = x - st.o[0], dy = y - st.o[1], lx = st.rot ? -dy : dx, ly = st.rot ? dx : dy, a = Math.abs(lx);
    if (a < 3.3) { const e = Math.min(ly - st.ends[0], st.ends[1] - ly); return b + .045 * (1 - a / 3.3) * Math.max(0, Math.min(1, e / st.seg)); }
    if (a < 3.75) { const s = Math.sign(lx); for (const [q, y0, y1] of st.ramps) if (q === s && ly > y0 && ly < y1) return b + .155 * (a - 3.3) / .45; return b; }
    return b + .155;
  }
  near(x, y) { return this.cells.get(Math.floor(x / 4) * 1000 + Math.floor(y / 4)) || none; }
  top(q, x, y) { return q.length > 6 ? q[5] - Math.abs((q[6] ? y : x) - q[7]) * q[8] : q[5]; }
  // what the feet stand on: street, floor, wall top, slab or roof
  floor(x, y, z, r = .12) {
    const b = this.hill(y), zr = z - b + .38; let g = this.ground(x, y) - b;
    for (const q of this.near(x, y)) if (x > q[0] - r && x < q[1] + r && y > q[2] - r && y < q[3] + r) { const t = this.top(q, Math.max(q[0], Math.min(q[1], x)), Math.max(q[2], Math.min(q[3], y))); if (t <= zr && t > g) g = t; }
    return b + g;
  }
  ceiling(x, y, z) { const zr = z - this.hill(y); let c = 99; for (const q of this.near(x, y)) if (x > q[0] - .15 && x < q[1] + .15 && y > q[2] - .15 && y < q[3] + .15 && q[4] > zr + .9 && q[4] < c) c = q[4]; return c - zr; }
  // person against walls at the height of the body
  walk(p, r) {
    let n = this.resolve(p, r, p.z - this.ground(p.x, p.y), null, true); const zr = p.z - this.hill(p.y);
    for (let k = 0; k < 3; k++) { let any = false; for (const q of this.near(p.x, p.y)) {
      const cx = Math.max(q[0], Math.min(q[1], p.x)), cy = Math.max(q[2], Math.min(q[3], p.y)), dx = p.x - cx, dy = p.y - cy, d = Math.hypot(dx, dy); if (d >= r || q[4] > zr + 1.74 || this.top(q, cx, cy) < zr + .38) continue; any = true;
      if (d > 1e-5) { p.x = cx + dx / d * r; p.y = cy + dy / d * r; n = [dx / d, dy / d]; }
      else { const e = [p.x - q[0], q[1] - p.x, p.y - q[2], q[3] - p.y], i = e.indexOf(Math.min(...e)); if (i === 0) p.x = q[0] - r; else if (i === 1) p.x = q[1] + r; else if (i === 2) p.y = q[2] - r; else p.y = q[3] + r; n = [[-1, 0], [1, 0], [0, -1], [0, 1]][i]; }
    } if (!any) break; }
    const { BX, SY, NY, on } = this, D = 22.4, w = 6.3, R = [[-D, on.B ? BX + D : 22, on.S ? SY - w : -29.7, on.N ? NY + w : 129.7]]; if (on.S) R.push([-w, on.B ? BX + w : 22, SY - D, 0]); if (on.N) R.push([-w, on.B ? BX + w : 22, 100, NY + D]);
    if (!R.some(q => inside(q, p.x, p.y, r))) { let best = 1e9, bx, by; for (const q of R) { const x = Math.max(q[0] + r, Math.min(q[1] - r, p.x)), y = Math.max(q[2] + r, Math.min(q[3] - r, p.y)), d = Math.hypot(x - p.x, y - p.y); if (d < best) { best = d; bx = x; by = y; } } n = [(bx - p.x) / best, (by - p.y) / best]; p.x = bx; p.y = by; }
    return n;
  }
  solidAt(x, y, zr, m = 0) { for (const q of this.near(x, y)) if (x > q[0] - m && x < q[1] + m && y > q[2] - m && y < q[3] + m && zr > q[4] - m && zr < this.top(q, x, y) + m) return q; return null; }
  // an edge in front of the person whose top is between lo and hi above the feet, with room to stand on it
  ledge(x, y, fx, fy, z, lo, hi, far = .66) {
    const zr = z - this.hill(y); let best = null;
    for (let d = .2; d <= far; d += .115) { const px = x + fx * d, py = y + fy * d; for (const q of this.near(px, py)) {
      if (px < q[0] || px > q[1] || py < q[2] || py > q[3]) continue; const S = [[x - q[0], -1, 0], [q[1] - x, 1, 0], [y - q[2], 0, -1], [q[3] - y, 0, 1]]; let e = null; for (const s of S) if (s[0] <= .12 && -(s[1] * fx + s[2] * fy) > .55 && (!e || s[1] * fx + s[2] * fy < e[1] * fx + e[2] * fy)) e = s; if (!e) continue;
      const nx = e[1], ny = e[2]; let ex = nx ? (nx < 0 ? q[0] : q[1]) : x, ey = ny ? (ny < 0 ? q[2] : q[3]) : y; if (nx && q[3] - q[2] > .6) ey = Math.max(q[2] + .27, Math.min(q[3] - .27, ey)); if (ny && q[1] - q[0] > .6) ex = Math.max(q[0] + .27, Math.min(q[1] - .27, ex));
      const t = this.top(q, ex, ey), h = t - zr; if (h < lo || h > hi || best && best.top >= t) continue; const sx = ex - nx * .12, sy = ey - ny * .12; let free = true; for (const a of [.18, .4, .65, .9, 1.15, 1.4, 1.65]) if (this.solidAt(sx, sy, t + a) || a > 1 && this.solidAt(ex + nx * .2, ey + ny * .2, t + a - 1.2)) { free = false; break; }
      if (free) best = { q, nx, ny, ex, ey, top: t };
    } } return best;
  }
  // camera ray: stops before walls, floors and ceilings
  cast(x, y, z, dx, dy, dz, max, m = .17) { let t = 0; const st = .11; while (t < max) { const n = Math.min(max, t + st), px = x + dx * n, py = y + dy * n; if (this.solidAt(px, py, z + dz * n - this.hill(py), Math.min(m, .03 + n * .3))) return t; t = n; } return max; }
  open(x, y, m) { for (const r of this.rects) if (inside(r, x, y, m)) return true; return false; }
  // pushes a circle of radius r out of everything; returns the normal of the last contact (and the car it touched)
  resolve(p, r, h = 0, skip = null, body = false) {
    let n = null; const hit = (x, y, o) => { n = [x, y, o]; };
    if (h < 3) for (const [x, y, q] of this.circles) { const dx = p.x - x, dy = p.y - y, R = r + q; if (Math.abs(dx) > R || Math.abs(dy) > R) continue; const d = Math.hypot(dx, dy); if (d < R && d > 1e-5) { p.x = x + dx / d * R; p.y = y + dy / d * R; hit(dx / d, dy / d); } }
    const box = ([x, y, hx, hy, a], o) => {
      const dx = p.x - x, dy = p.y - y, m = hx + hy + r; if (Math.abs(dx) > m || Math.abs(dy) > m) return;
      const c = Math.cos(a), s = Math.sin(a), u = c * dx + s * dy, v = -s * dx + c * dy; if (Math.abs(u) > hx + r || Math.abs(v) > hy + r) return;
      const cu = Math.max(-hx, Math.min(hx, u)), cv = Math.max(-hy, Math.min(hy, v)); let du = u - cu, dv = v - cv, d = Math.hypot(du, dv), U = u, W = v;
      if (d > r) return; if (d < 1e-5) { const eu = hx + r - Math.abs(u), ev = hy + r - Math.abs(v); if (eu < ev) { du = Math.sign(u) || 1; dv = 0; U = du * (hx + r); } else { du = 0; dv = Math.sign(v) || 1; W = dv * (hy + r); } d = 1; } else { U = cu + du / d * r; W = cv + dv / d * r; }
      p.x = x + c * U - s * W; p.y = y + s * U + c * W; hit((c * du - s * dv) / d, (s * du + c * dv) / d, o);
    };
    if (h < 1.35) { for (const b of this.boxes) box(b); for (const c of this.dyn) if (c !== skip) box([c.x, c.y, .82, 1.98, c.dir], c); }
    if (!body && !this.open(p.x, p.y, r)) {   // walls: go to the nearest allowed point
      let best = 1e9, bx, by; for (const q of this.rects) { const x = Math.max(q[0] + r, Math.min(q[1] - r, p.x)), y = Math.max(q[2] + r, Math.min(q[3] - r, p.y)), d = Math.hypot(x - p.x, y - p.y); if (d < best) { best = d; bx = x; by = y; } }
      hit((bx - p.x) / best, (by - p.y) / best); p.x = bx; p.y = by;
    }
    return n;
  }
  // how far a ray can go before it meets a wall
  reach(x, y, dx, dy, max, m) { let t = 0; const st = .15; while (t + st <= max && this.open(x + dx * (t + st), y + dy * (t + st), m)) t += st; return t + st > max ? max : t; }
}

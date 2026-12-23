// Neighbourhood rules: ground height, walls and obstacles. Street coordinates: x across, y along the main street (three.js z = -y).
const inside = (r, x, y, m) => x >= r[0] + m && x <= r[1] - m && y >= r[2] + m && y <= r[3] - m;
export class World {
  constructor(c) {
    Object.assign(this, { BX: c.BX, SY: c.SY, NY: c.NY, h: c.hill, sec: c.sectors, on: {}, dyn: [] }); this.circles = []; this.boxes = [];
    for (const k in c.sectors) { this.circles.push(...c.sectors[k].circles); this.boxes.push(...c.sectors[k].boxes); }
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
  open(x, y, m) { for (const r of this.rects) if (inside(r, x, y, m)) return true; return false; }
  // pushes a circle of radius r out of everything; returns the normal of the last contact (and the car it touched)
  resolve(p, r, h = 0, skip = null) {
    let n = null; const hit = (x, y, o) => { n = [x, y, o]; };
    for (const [x, y, q] of this.circles) { const dx = p.x - x, dy = p.y - y, R = r + q; if (Math.abs(dx) > R || Math.abs(dy) > R) continue; const d = Math.hypot(dx, dy); if (d < R && d > 1e-5) { p.x = x + dx / d * R; p.y = y + dy / d * R; hit(dx / d, dy / d); } }
    const box = ([x, y, hx, hy, a], o) => {
      const dx = p.x - x, dy = p.y - y, m = hx + hy + r; if (Math.abs(dx) > m || Math.abs(dy) > m) return;
      const c = Math.cos(a), s = Math.sin(a), u = c * dx + s * dy, v = -s * dx + c * dy; if (Math.abs(u) > hx + r || Math.abs(v) > hy + r) return;
      const cu = Math.max(-hx, Math.min(hx, u)), cv = Math.max(-hy, Math.min(hy, v)); let du = u - cu, dv = v - cv, d = Math.hypot(du, dv), U = u, W = v;
      if (d > r) return; if (d < 1e-5) { const eu = hx + r - Math.abs(u), ev = hy + r - Math.abs(v); if (eu < ev) { du = Math.sign(u) || 1; dv = 0; U = du * (hx + r); } else { du = 0; dv = Math.sign(v) || 1; W = dv * (hy + r); } d = 1; } else { U = cu + du / d * r; W = cv + dv / d * r; }
      p.x = x + c * U - s * W; p.y = y + s * U + c * W; hit((c * du - s * dv) / d, (s * du + c * dv) / d, o);
    };
    if (h < 1.35) { for (const b of this.boxes) box(b); for (const c of this.dyn) if (c !== skip) box([c.x, c.y, .82, 1.98, c.dir], c); }
    if (!this.open(p.x, p.y, r)) {   // walls: go to the nearest allowed point
      let best = 1e9, bx, by; for (const q of this.rects) { const x = Math.max(q[0] + r, Math.min(q[1] - r, p.x)), y = Math.max(q[2] + r, Math.min(q[3] - r, p.y)), d = Math.hypot(x - p.x, y - p.y); if (d < best) { best = d; bx = x; by = y; } }
      hit((bx - p.x) / best, (by - p.y) / best); p.x = bx; p.y = by;
    }
    return n;
  }
  // how far a ray can go before it meets a wall
  reach(x, y, dx, dy, max, m) { let t = 0; const st = .15; while (t + st <= max && this.open(x + dx * (t + st), y + dy * (t + st), m)) t += st; return t + st > max ? max : t; }
}

// Street rules: ground height, walls and obstacles. Street coordinates: x across, y along (three.js z = -y).
export class World {
  constructor(col) { this.hill_ = col.hill; this.boxes = col.boxes; this.ramps = col.ramps; this.circles = col.circles.filter(c => Math.abs(c[0]) < 16); }
  hill(y) { const [y0, st, h] = this.hill_; const i = Math.max(0, Math.min(h.length - 2, Math.floor((y - y0) / st))), t = (y - y0) / st - i; return h[i] + (h[i + 1] - h[i]) * t; }
  ground(x, y) {
    const a = Math.abs(x), b = this.hill(y); if (a < 3.25) return b + .045 * (1 - a / 3.3);
    if (a < 3.75) { const s = Math.sign(x); for (const [q, y0, y1] of this.ramps) if (q === s && y > y0 && y < y1) return b + .155 * (a - 3.25) / .5; return b; }
    return b + (a > 6.4 ? .12 : .155);
  }
  // pushes a circle of radius r out of everything; returns the normal of the last contact
  resolve(p, r, h = 0) {
    let n = null; const hit = (x, y) => { n = [x, y]; };
    for (const [x, y, q] of this.circles) { const dx = p.x - x, dy = p.y - y, R = r + q, d = Math.hypot(dx, dy); if (d < R && d > 1e-5) { p.x = x + dx / d * R; p.y = y + dy / d * R; hit(dx / d, dy / d); } }
    if (h < 1.35) for (const [x, y, hx, hy, a] of this.boxes) {
      const c = Math.cos(a), s = Math.sin(a), dx = p.x - x, dy = p.y - y, u = c * dx + s * dy, v = -s * dx + c * dy; if (Math.abs(u) > hx + r || Math.abs(v) > hy + r) continue;
      const cu = Math.max(-hx, Math.min(hx, u)), cv = Math.max(-hy, Math.min(hy, v)); let du = u - cu, dv = v - cv, d = Math.hypot(du, dv), U = u, W = v;
      if (d > r) continue; if (d < 1e-5) { const eu = hx + r - Math.abs(u), ev = hy + r - Math.abs(v); if (eu < ev) { du = Math.sign(u) || 1; dv = 0; U = du * (hx + r); } else { du = 0; dv = Math.sign(v) || 1; W = dv * (hy + r); } d = 1; } else { U = cu + du / d * r; W = cv + dv / d * r; }
      p.x = x + c * U - s * W; p.y = y + s * U + c * W; hit((c * du - s * dv) / d, (s * du + c * dv) / d);
    }
    const lim = 6.26 - r;
    if (p.x < -lim) { p.x = -lim; hit(1, 0); }
    if (p.x > lim) { // empty lot on the right is open past its broken wall
      const gate = p.y > 23.55 + r && p.y < 29.9 - r, inside = p.x > 6.5 && p.y > 20 && p.y < 30;
      if (inside) { if (p.y < 20.1 + r) { p.y = 20.1 + r; hit(0, 1); } if (p.y > 29.9 - r) { p.y = 29.9 - r; hit(0, -1); } if (p.x > 15) { p.x = 15; hit(-1, 0); } if (!gate && p.x < 6.46 + r) { p.x = 6.46 + r; hit(1, 0); } }
      else if (!gate) { p.x = lim; hit(-1, 0); }
    }
    if (p.y < -30 + r + .3) { p.y = -29.7 + r; hit(0, 1); } if (p.y > 129.9 - r) { p.y = 129.9 - r; hit(0, -1); }
    return n;
  }
}

// Draw a battlemap with Roll20's own drawing objects (the same "path" and "text" objects the
// Draw and Text tools make), instead of uploading an image. Used by the roll20-map-drawer
// skill (.claude/skills/roll20-map-drawer). Paste this file, then a map script from
// tools/roll20/drawn/, into the Roll20 editor with Claude in Chrome's javascript_tool
// (GM only; one call, top-level await works).
//
// Units are grid squares (70 px). x grows right, y grows down, (0,0) is the top-left corner.
// Later objects draw on top: ground first, then floors, terrain, walls, props, labels.
// label() goes on the GM layer, so players never see it; sign() goes on the map layer.
// Path format Roll20 wants: path = JSON [["M",x,y],["L",x,y],...] relative to the bbox's
// top-left, left/top = bbox CENTER in page px. barrierType 'none' keeps drawings from
// becoming dynamic-lighting walls.
(() => {
  const S = 70;
  const A = () => Campaign.activePage();   // re-read: page() switches the active page
  const sleep = ms => new Promise(r => setTimeout(r, ms));

  const poly = (pts, o = {}) => {
    pts = pts.map(p => [p[0] * S, p[1] * S]);
    const xs = pts.map(p => p[0]), ys = pts.map(p => p[1]);
    const x0 = Math.min(...xs), y0 = Math.min(...ys);
    const w = Math.max(...xs) - x0 || 1, h = Math.max(...ys) - y0 || 1;
    const path = pts.map((p, i) => [i ? 'L' : 'M', p[0] - x0, p[1] - y0]);
    if (o.close !== false) path.push(['L', pts[0][0] - x0, pts[0][1] - y0]);
    return A().thepaths.create({
      path: JSON.stringify(path), fill: o.fill || 'transparent', stroke: o.stroke || 'transparent',
      stroke_width: o.sw || 0, width: w, height: h, left: x0 + w / 2, top: y0 + h / 2,
      rotation: 0, scaleX: 1, scaleY: 1, layer: o.layer || 'map', barrierType: 'none',
    });
  };
  const ring = (cx, cy, r, n) => [...Array(n)].map((_, i) =>
    [cx + r * Math.cos(2 * Math.PI * i / n), cy + r * Math.sin(2 * Math.PI * i / n)]);
  const text = (t, x, y, o = {}) => A().thetexts.create({
    text: t, font_size: o.size || 24, color: o.color || '#ffffff', font_family: 'Arial',
    left: x * S, top: y * S, layer: o.layer || 'gmlayer' });

  // Shared palette, so every drawn map in the campaign reads as one set.
  const C = {
    ground: '#3d3527', path: '#5a4c36', grass: '#2f3b26', void: '#0a0a12', water: '#1d3b55',
    plank: '#5e4a33', plankLine: '#4a3a27', wood: '#7a5a33', woodDark: '#3b2a15', wall: '#6e4b25',
    flag: '#34373e', flagTile: '#3b3f47', flagLine: '#2a2c31', stone: '#5c6068', stoneDark: '#24262b',
    rock: '#555a5e', foliage: '#1f3324', cloth: '#3a3d4a', banner: '#4b2f6b', metal: '#8a8f99',
    iron: '#3a3c40', gold: '#b8862b', rope: '#c8b28a', fire: '#e0702a', ember: '#ffb347',
    moon: '#c7d3ff', moonRim: '#7f8fff', glass: '#9fc4d8', blood: '#6b1a1a', smoke: '#2a2a2e',
  };

  window.__d = {
    S, C, poly, text,
    // Make (or reuse, by exact name) a page and switch the GM view to it. Paths and texts
    // only load for the active page, so every draw call must come after this.
    page: async (name, o = {}) => {
      let p = Campaign.pages.models.find(m => m.get('name') === name);
      if (!p) {
        p = Campaign.pages.create(Object.assign({ name, width: 33, height: 23, showgrid: true,
          background_color: '#2b2f3a' }, o));
        await sleep(1500);
      }
      Campaign.switchPageById(p.id);
      await sleep(2500);
      return p;
    },
    rect: (x, y, w, h, o) => poly([[x, y], [x + w, y], [x + w, y + h], [x, y + h]], o),
    circ: (cx, cy, r, o, n = 24) => poly(ring(cx, cy, r, n), o),
    // ring segment between radii r1 and r2 from angle t1 to t2 (radians, 0 = east, clockwise)
    arc: (cx, cy, r1, r2, t1, t2, o, n = 24) => {
      const p = [];
      for (let i = 0; i <= n; i++) { const t = t1 + (t2 - t1) * i / n; p.push([cx + r2 * Math.cos(t), cy + r2 * Math.sin(t)]); }
      for (let i = n; i >= 0; i--) { const t = t1 + (t2 - t1) * i / n; p.push([cx + r1 * Math.cos(t), cy + r1 * Math.sin(t)]); }
      return poly(p, o);
    },
    // thin lines only: stroke_width over ~10 renders thin, so use wall() for anything thick
    line: (pts, o) => poly(pts, Object.assign({ close: false }, o)),
    // a thick straight wall from (x1,y1) to (x2,y2), any angle, drawn as a filled quad
    wall: (x1, y1, x2, y2, t = 0.4, o = {}) => {
      const L = Math.hypot(x2 - x1, y2 - y1) || 1, nx = -(y2 - y1) / L * t / 2, ny = (x2 - x1) / L * t / 2;
      return poly([[x1 + nx, y1 + ny], [x2 + nx, y2 + ny], [x2 - nx, y2 - ny], [x1 - nx, y1 - ny]],
        Object.assign({ fill: C.wall, stroke: C.woodDark, sw: 3 }, o));
    },
    label: (t, x, y, size) => text(t, x, y, { size }),
    sign: (t, x, y, size) => text(t, x, y, { size, layer: 'map' }),
    // seeded random numbers, so a redraw comes out identical: const r = __d.rng(7); r(2, 5)
    rng: seed => { let s = seed >>> 0; return (lo = 0, hi = 1) => {
      s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return lo + (((t ^ (t >>> 14)) >>> 0) / 4294967296) * (hi - lo); }; },
    // wipe this page's drawings and texts (map art only; tokens and the background stay)
    clear: () => { const a = A(); a.thepaths.models.slice().forEach(m => m.destroy()); a.thetexts.models.slice().forEach(m => m.destroy()); },
    count: () => [A().get('name'), A().thepaths.length, A().thetexts.length],
  };
  return 'helpers ready';
})();

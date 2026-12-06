// The Holdout — Node B: The Picket. 33x23. Run after tools/roll20/draw_helpers.js.
// West approach path, a jagged ravine (cols ~12-16) crossed by a rope bridge, then a palisade
// fort (x 18-31, y 4-19) with a west gate, gatehouse, watchtower + brazier, gong, moonwell,
// supply cart, tents. Rocks and scrub on the west side.
// First drawn 2026-12-06 with an earlier pixel-unit version of the helpers; ported here to
// grid units with the same layout (the random rocks differ, now seeded).
await __d.page('The Holdout - Node B: The Picket (drawn)');
__d.clear();
{
const { rect, circ, line, wall, label, C } = __d, r = __d.rng(22);

rect(0, 0, 33, 23, { fill: C.ground });
// west approach path
__d.poly([[0, 10.3], [11, 10.6], [11, 12.4], [0, 12.8]], { fill: C.path });
// ravine: jagged band between x ~12 and ~16
const L = [], R = [];
for (let i = 0; i <= 23; i++) { L.push([r(11.6, 12.4), i]); R.push([r(15.6, 16.4), i]); }
__d.poly(L.concat(R.reverse()), { fill: C.void, stroke: '#24242e', sw: 6 });
// rope bridge across the ravine
rect(11.2, 10.8, 5.6, 1.4, { fill: C.wood, stroke: C.woodDark, sw: 4 });
for (let x = 11.6; x < 16.8; x += 0.5) line([[x, 10.8], [x, 12.2]], { stroke: '#4a3519', sw: 3 });
line([[11.2, 10.75], [16.8, 10.75]], { stroke: C.rope, sw: 4 });
line([[11.2, 12.25], [16.8, 12.25]], { stroke: C.rope, sw: 4 });
// yard inside the palisade
rect(18.2, 4.2, 12.6, 14.6, { fill: '#4a3f2e' });
// gatehouse posts
rect(17.4, 9.2, 1.6, 0.8, { fill: '#5b3d1c', stroke: '#2b1c0b', sw: 4 });
rect(17.4, 13, 1.6, 0.8, { fill: '#5b3d1c', stroke: '#2b1c0b', sw: 4 });
// watchtower platform NE + moonfire brazier
circ(28, 7, 1.6, { fill: '#6b4a26', stroke: '#2b1c0b', sw: 6 }, 8);
circ(28, 7, 0.5, { fill: '#cfd8ff', stroke: '#8fa0ff', sw: 4 });
// gong, moonwell, supply cart, tents
circ(20, 9, 0.45, { fill: C.gold, stroke: '#5a3d10', sw: 4 });
circ(25, 14, 1.1, { fill: C.moon, stroke: C.moonRim, sw: 8 });
rect(22, 15.6, 1.4, 0.9, { fill: C.wood, stroke: C.woodDark, sw: 3 });
rect(26, 16, 3, 2, { fill: C.cloth, stroke: '#20222a', sw: 4 });
rect(19.5, 5, 3, 2, { fill: C.cloth, stroke: '#20222a', sw: 4 });
// rocks and scrub west of the ravine, clear of the path
for (let i = 0; i < 9; i++) { const x = r(1, 10), y = r(1, 22); if (Math.abs(y - 11.5) < 1.6) continue; circ(x, y, r(0.4, 0.9), { fill: C.rock, stroke: '#2e3134', sw: 3 }, 7); }
for (let i = 0; i < 8; i++) { const x = r(0.5, 10.5), y = r(0.5, 22.5); if (Math.abs(y - 11.5) < 1.6) continue; circ(x, y, r(0.6, 1.1), { fill: C.foliage, stroke: '#13201a', sw: 3 }, 11); }
// palisade walls on top, gate gap on the west wall (y 10-13)
const P = (x, y, w, h) => rect(x, y, w, h, { fill: C.wall, stroke: '#2b1c0b', sw: 3 });
P(17.8, 3.8, 13.4, 0.4); P(17.8, 18.8, 13.4, 0.4); P(30.8, 3.8, 0.4, 15.4); P(17.8, 3.8, 0.4, 6.2); P(17.8, 13, 0.4, 6.2);

label('Rope bridge (ropes AC 11, 10 HP)', 14, 10.3, 28);
label('Ravine: 30 ft drop', 14, 3, 28);
label('Gong', 20, 8.2, 28);
label('Watchtower + moonfire brazier', 28, 5, 28);
label('Moonwell', 25, 12.6, 28);
label('Supply cart', 22.7, 17, 28);
label('Gate', 18.2, 11.6, 28);
}
__d.count();

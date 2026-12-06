// The Holdout — Node F: The Booth and the Moon Throne. 33x23. Run after draw_helpers.js.
// A round dais at the center with the Moon Throne, the Last Bell overhead and its rope,
// four trapdoors and a lever; a ring of spotlights; four sandbag counterweights; two
// moonwells flanking; the Booth (glass-fronted control room) on the north edge with a
// stage ladder; audience seating to the south, entrance south (from the Moon Tower).
await __d.page('The Holdout - Node F: The Booth (drawn)');
__d.clear();
{
const { rect, circ, arc, line, wall, label, C } = __d, r = __d.rng(61), PI = Math.PI;
const cx = 16.5, cy = 11;

// floor: dark flagstones
rect(0, 0, 33, 23, { fill: C.flag });
for (let i = 0; i < 90; i++) rect(r(0, 32), r(0, 22), r(0.8, 1.6), r(0.6, 1.2), { fill: C.flagTile, stroke: C.flagLine, sw: 2 });

// audience seating: three curved rows south of the dais, aisle down the middle
for (const [r1, r2] of [[8.4, 9], [9.6, 10.2], [10.8, 11.4]]) {
  arc(cx, cy, r1, r2, PI * 0.2, PI * 0.47, { fill: C.wood, stroke: C.woodDark, sw: 2 }, 12);
  arc(cx, cy, r1, r2, PI * 0.53, PI * 0.8, { fill: C.wood, stroke: C.woodDark, sw: 2 }, 12);
}

// side curtains (wings)
rect(0.6, 2, 1.2, 19, { fill: C.banner, stroke: '#1d1030', sw: 3 });
rect(31.2, 2, 1.2, 19, { fill: C.banner, stroke: '#1d1030', sw: 3 });

// moonwells flanking the stage
circ(5, cy, 1.2, { fill: C.moon, stroke: C.moonRim, sw: 8 });
circ(28, cy, 1.2, { fill: C.moon, stroke: C.moonRim, sw: 8 });

// spotlights: ring of 7 (none due north, where the Booth is), beam wedge pointing in
for (let k = 0; k < 7; k++) {
  const a = -PI / 2 + (2 * PI) * (k + 1) / 8;
  const sx = cx + 7.4 * Math.cos(a), sy = cy + 7.4 * Math.sin(a);
  arc(cx, cy, 5.8, 6.8, a - 0.09, a + 0.09, { fill: '#e8e2b8' }, 4);
  rect(sx - 0.4, sy - 0.4, 0.8, 0.8, { fill: C.metal, stroke: C.iron, sw: 3 });
}

// sandbag counterweights on ropes
for (const [sx, sy] of [[7.4, 6.8], [25.6, 6.8], [7.4, 15.2], [25.6, 15.2]]) {
  line([[sx, sy - 1.2], [sx, sy]], { stroke: C.rope, sw: 3 });
  circ(sx, sy, 0.5, { fill: '#8a7650', stroke: C.woodDark, sw: 3 }, 10);
}

// the dais: stone rim, plank stage
circ(cx, cy, 5.6, { fill: C.stoneDark, stroke: '#111111', sw: 4 }, 40);
circ(cx, cy, 5.2, { fill: C.plank }, 40);
for (let y = cy - 5; y < cy + 5.2; y += 0.7) {
  const hw = Math.sqrt(Math.max(0, 5.2 * 5.2 - (y - cy) * (y - cy))) - 0.1;
  line([[cx - hw, y], [cx + hw, y]], { stroke: C.plankLine, sw: 2 });
}
// trapdoors (2x2) and the lever by the throne
for (const [tx, ty] of [[12.2, 10], [18.8, 10], [13.8, 13.2], [17.2, 13.2]]) {
  rect(tx, ty, 2, 2, { fill: C.woodDark, stroke: C.gold, sw: 3 });
  line([[tx, ty], [tx + 2, ty + 2]], { stroke: C.wood, sw: 2 });
  line([[tx + 2, ty], [tx, ty + 2]], { stroke: C.wood, sw: 2 });
}
rect(14.7, 8.5, 0.3, 0.9, { fill: C.metal, stroke: C.iron, sw: 2 });
// the Moon Throne
rect(15.5, 7.6, 2, 0.6, { fill: '#cfd4e0', stroke: C.metal, sw: 3 });
rect(15.7, 8.2, 1.6, 1.3, { fill: '#aab2c4', stroke: C.metal, sw: 3 });
circ(cx, 7.6, 0.35, { fill: C.moon, stroke: C.moonRim, sw: 3 }, 12);
// the Last Bell overhead (dotted ring = overhead), rope down to the pull point
circ(cx, cy + 0.6, 1, { fill: '#9a6a2a', stroke: '#5a3d10', sw: 4 }, 20);
for (let k = 0; k < 12; k++) circ(cx + 1.6 * Math.cos(2 * PI * k / 12), cy + 0.6 + 1.6 * Math.sin(2 * PI * k / 12), 0.08, { fill: C.gold }, 6);
line([[cx + 1, cy + 0.8], [cx + 2.6, cy + 1.8]], { stroke: C.rope, sw: 4 });
circ(cx + 2.6, cy + 1.8, 0.22, { fill: C.rope, stroke: C.woodDark, sw: 2 }, 8);

// the Booth: control room on the north edge behind glass, console inside, stage ladder
rect(11, 0.4, 11, 3, { fill: '#1a1c22' });
rect(13, 1, 7, 1, { fill: C.iron, stroke: C.metal, sw: 2 });
for (let k = 0; k < 10; k++) circ(13.4 + k * 0.7, 1.5, 0.14, { fill: ['#e05050', '#50e070', '#e0d050'][k % 3] }, 6);
rect(11, 3.4, 11, 0.35, { fill: C.glass, stroke: '#5a7a8a', sw: 2 });
line([[22.4, 3.6], [22.4, 6.6]], { stroke: C.wood, sw: 4 });
line([[23, 3.6], [23, 6.6]], { stroke: C.wood, sw: 4 });
for (let y = 3.9; y < 6.6; y += 0.5) line([[22.4, y], [23, y]], { stroke: C.wood, sw: 3 });

// walls: stone shell, Booth walls, entrance gap south
const W = (x1, y1, x2, y2) => wall(x1, y1, x2, y2, 0.4, { fill: C.stone, stroke: C.stoneDark });
W(0.2, 0.2, 32.8, 0.2); W(0.2, 0.2, 0.2, 22.8); W(32.8, 0.2, 32.8, 22.8);
W(0.2, 22.8, 15.4, 22.8); W(17.6, 22.8, 32.8, 22.8);
W(11, 0.2, 11, 3.6); W(22, 0.2, 22, 3.6);

// GM labels
label('THE BOOTH: climb 20 ft (DC 10 Ath) or ladder; 3 checks DC 10 Arcana / Tinker / Investigation', cx, 2.6, 18);
label('Stage ladder', 24.4, 5.2, 18);
label('Head Chef starts at the Moon Throne', cx, 6.9, 18);
label('Lever: drops a marked trapdoor (Dex 12, 10-ft pit)', 12.6, 8.6, 16);
label('Last Bell rope: 3 pulls, DC 10 Ath each', cx + 3.4, cy + 2.6, 16);
label('Spotlights: swing (DC 10 Ath), Con 12 or blinded', cx, 18.6, 18);
label('Sandbag: cut line, 4d6 bludg on 5-ft sq (Dex 13)', 7.4, 4.9, 16);
label('Sandbag', 25.6, 4.9, 16); label('Sandbag', 7.4, 16.3, 16); label('Sandbag', 25.6, 16.3, 16);
label('Moonwell: capping one halves later waves', 5, cy + 1.8, 16);
label('Moonwell', 28, cy + 1.8, 16);
label('Entrance (from the Moon Tower)', cx, 21.9, 18);
}
__d.count();

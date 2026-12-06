// The Holdout — Node C: The Larder. 33x23. Run after tools/roll20/draw_helpers.js.
// Mess hall (west) with long tables and a meat-hook rail; kitchen (east) behind the pass with
// three cauldrons, the dinner bell and the menu board; smokehouse NE; pantry with moonwell SE;
// shackled "ingredients" on the hall's north wall. Front door west, back door east.
await __d.page('The Holdout - Node C: The Larder (drawn)');
__d.clear();
{
const { rect, circ, line, wall, label, C } = __d, r = __d.rng(31);

// ground outside, then floors: hall planks, kitchen flagstones, pantry planks
rect(0, 0, 33, 23, { fill: C.ground });
rect(0, 10.6, 1, 1.8, { fill: C.path });
rect(32, 9.6, 1, 1.8, { fill: C.path });
rect(1, 1, 20.5, 21, { fill: C.plank });
for (let y = 1.75; y < 22; y += 0.75) line([[1, y], [21.5, y]], { stroke: C.plankLine, sw: 2 });
rect(21.5, 1, 10.5, 14, { fill: C.flag });
for (let i = 0; i < 40; i++) rect(r(21.6, 31), r(1.1, 14), r(0.7, 1.3), r(0.5, 1), { fill: C.flagTile, stroke: C.flagLine, sw: 2 });
rect(21.5, 15, 10.5, 7, { fill: C.plank });

// long tables with benches, aisle at x 10-11.5 under the hook rail, door lane y 10.8-13.2
for (const ty of [4.4, 8.8, 14.2, 18.6]) for (const [tx, tw] of [[3, 6.6], [11.8, 7.4]]) {
  rect(tx, ty, tw, 1.2, { fill: C.wood, stroke: C.woodDark, sw: 3 });
  rect(tx + 0.2, ty - 0.55, tw - 0.4, 0.4, { fill: C.woodDark });
  rect(tx + 0.2, ty + 1.35, tw - 0.4, 0.4, { fill: C.woodDark });
  for (let k = 0; k < 3; k++) circ(tx + 1 + r(0, tw - 2), ty + 0.6, 0.18, { fill: C.metal }, 8);   // plates
}

// shackle lines on the north wall of the hall: 5 lines, chains + rings
for (let i = 0; i < 5; i++) {
  const x = 3 + i * 3.6;
  line([[x, 1.2], [x + 2.2, 1.2]], { stroke: C.iron, sw: 6 });
  for (let k = 0; k < 4; k++) circ(x + 0.2 + k * 0.6, 1.75, 0.18, { fill: C.iron, stroke: C.metal, sw: 2 }, 8);
}

// the pass: counter between hall and kitchen, gaps at both ends and the middle
const counter = { fill: C.wood, stroke: C.woodDark, sw: 3 };
rect(21, 3, 1, 4.2, counter); rect(21, 9.2, 1, 3.6, counter);
// dinner bell over the pass, menu board + ledger beside it
circ(21.5, 8.2, 0.45, { fill: C.gold, stroke: C.woodDark, sw: 3 }, 12);
rect(21.1, 1.2, 0.8, 1.6, { fill: '#1b1b1b', stroke: C.wood, sw: 3 });
rect(20.2, 1.4, 0.7, 0.9, { fill: '#d9cfb0', stroke: C.woodDark, sw: 2 });

// three cauldrons over fire pits, facing the hall (cones point west)
for (const [cx, cy] of [[24.2, 4], [24.2, 8.2], [24.2, 12.2]]) {
  circ(cx, cy, 1.3, { fill: C.fire, stroke: C.ember, sw: 4 }, 16);
  circ(cx, cy, 0.95, { fill: C.iron, stroke: '#111111', sw: 4 }, 20);
  circ(cx, cy, 0.7, { fill: '#7a6a3a' }, 16);   // broth
}
// prep tables and butcher block
rect(27, 8, 3.5, 1, counter); rect(27, 11.5, 3.5, 1, counter);
rect(28.2, 9.6, 1.2, 1.2, { fill: C.woodDark, stroke: C.blood, sw: 4 });

// smokehouse NE: small dark room, door on its west side
rect(27, 1, 5, 5, { fill: C.smoke });
for (let i = 0; i < 6; i++) circ(r(27.6, 31.4), r(1.6, 5.4), r(0.3, 0.6), { fill: '#3a3a40' }, 10);
for (let x = 27.8; x < 31.5; x += 0.9) line([[x, 1.3], [x, 2.3]], { stroke: C.rope, sw: 2 });   // hanging cuts

// pantry SE: shelves, sacks, the moonwell
for (const sy of [15.6, 21]) rect(22.4, sy, 8.8, 0.6, { fill: C.wood, stroke: C.woodDark, sw: 2 });
for (let i = 0; i < 6; i++) circ(r(22.6, 25.5), r(16.8, 20.2), r(0.35, 0.55), { fill: '#8a7650', stroke: C.woodDark, sw: 2 }, 9);
circ(28, 18.5, 1.2, { fill: C.moon, stroke: C.moonRim, sw: 8 });

// walls (on top of floors): outer shell with front door (west) and back door (east)
const W = (x1, y1, x2, y2) => wall(x1, y1, x2, y2, 0.4);
W(0.8, 1, 32.2, 1); W(0.8, 22, 32.2, 22);
W(1, 1, 1, 10.6); W(1, 12.4, 1, 22);
W(32, 1, 32, 9.6); W(32, 11.4, 32, 22);
// smokehouse walls, door gap y 3-4 on the west side
W(27, 1, 27, 3); W(27, 4, 27, 6); W(27, 6, 32, 6);
// pantry wall, doors at x 23-24.2 (from the kitchen) and from the hall at y 17-18.4
W(21.5, 15, 23, 15); W(24.2, 15, 32, 15);
W(21.5, 12.8, 21.5, 17); W(21.5, 18.4, 21.5, 22);

// meat-hook rail overhead: drawn last so it sits over the tables
line([[10.75, 1.6], [10.75, 21.4]], { stroke: C.metal, sw: 4 });
for (let y = 2.5; y < 21; y += 2) circ(10.75, y, 0.2, { fill: C.metal, stroke: C.iron, sw: 2 }, 8);

// GM labels
label('Front door (from the Picket)', 3.6, 11.9, 20);
label('Back door: Round 3 Hunters', 30, 10.5, 20);
label('Meat-hook rail: ride 20 ft (DC 5 Acro) / swing hook (DC 10 Ath, 1d8, push 10 ft)', 10.75, 13.2, 18);
label('Shackled ingredients: DC 10 per line, freed fae = half cover 2 rds', 11, 2.6, 18);
label('Dinner bell: pulls hostile elves to ringer (Wis 12)', 19, 7.6, 18);
label('Menu board + ledger (clue 4)', 18.4, 2.9, 18);
label('Cauldrons: tip DC 10 Ath, 15-ft cone 2d6 fire, Dex 12', 26.6, 6.2, 18);
label('Sorrel stirs here', 24.2, 13.9, 18);
label('Smokehouse: bar the door; Con 12 or blinded', 29.5, 5.4, 18);
label('Pantry moonwell: Rounds 2 and 4', 28, 20.1, 18);
}
__d.count();

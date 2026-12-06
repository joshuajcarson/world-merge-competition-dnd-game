// The Holdout — Node E: The Moon Tower. 33x23. Run after tools/roll20/draw_helpers.js.
// Flagstone courtyard inside curtain walls (two breaches), the tower top at the center with a
// crumbling parapet and the moon-lens, a spiral ramp around it (entrance at the bottom), the
// counterweight lift east, the tower moonwell SW, rubble and banners.
// First drawn 2026-12-06; ported to the shared helpers with the same layout (rubble now seeded).
await __d.page('The Holdout - Node E: The Moon Tower (drawn)');
__d.clear();
{
const { rect, circ, arc, line, label, C } = __d, r = __d.rng(55), PI = Math.PI;
const cx = 17, cy = 11;

// courtyard flagstones
rect(0, 0, 33, 23, { fill: C.flag });
for (let i = 0; i < 60; i++) rect(r(0, 32), r(0, 22), r(0.8, 1.6), r(0.6, 1.2), { fill: C.flagTile, stroke: C.flagLine, sw: 2 });
// curtain walls with breaches (south x 14-18, west y 9-13)
const wl = { fill: C.stone, stroke: C.stoneDark, sw: 4 };
rect(0, 0, 33, 0.8, wl); rect(0, 22.2, 14, 0.8, wl); rect(18, 22.2, 15, 0.8, wl);
rect(0, 0, 0.8, 9, wl); rect(0, 13, 0.8, 10, wl); rect(32.2, 0, 0.8, 23, wl);
// spiral ramp around the tower (gap at the bottom = entrance)
arc(cx, cy, 5.2, 7, PI * 0.6, PI * 2.4, { fill: '#6b707a', stroke: C.flagLine, sw: 4 });
for (let k = 0; k < 26; k++) { const t = PI * 0.6 + (PI * 1.8) * k / 26; line([[cx + 5.2 * Math.cos(t), cy + 5.2 * Math.sin(t)], [cx + 7 * Math.cos(t), cy + 7 * Math.sin(t)]], { stroke: '#4c5058', sw: 2 }); }
// tower top
circ(cx, cy, 5.2, { fill: '#4b4f58', stroke: '#1d1f23', sw: 6 }, 28);
// crumbling parapet: ring segments with two gaps
for (let k = 0; k < 12; k++) { if (k === 3 || k === 8) continue; arc(cx, cy, 4.6, 5.2, 2 * PI * k / 12 + 0.05, 2 * PI * (k + 1) / 12 - 0.05, { fill: '#7a7f89', stroke: C.flagLine, sw: 2 }, 6); }
// moon-lens mirror on its pivot
circ(cx, cy, 1.6, { fill: '#d6defa', stroke: '#8d9bd6', sw: 8 }, 28);
circ(cx, cy, 0.3, { fill: '#5a5f6a' }, 28);
// lift platform + counterweight, east
rect(cx + 7.4, cy - 1, 2, 2, { fill: C.wood, stroke: C.woodDark, sw: 4 });
rect(cx + 9.8, cy - 0.4, 0.8, 0.8, { fill: C.iron, stroke: '#111111', sw: 3 });
line([[cx + 9.4, cy], [cx + 9.8, cy]], { stroke: C.rope, sw: 4 });
// moonwell at the base, rubble clear of the tower, banners
circ(5, 18, 1.1, { fill: C.moon, stroke: C.moonRim, sw: 8 }, 28);
for (let i = 0; i < 10; i++) { const x = r(1.5, 31), y = r(1.5, 21); if (Math.hypot(x - cx, y - cy) < 8.5) continue; circ(x, y, r(0.3, 0.7), { fill: '#6a6e75', stroke: '#2e3134', sw: 2 }, 6); }
rect(2, 2, 1.2, 0.4, { fill: C.banner, stroke: '#1d1030', sw: 2 });
rect(29, 2, 1.2, 0.4, { fill: C.banner, stroke: '#1d1030', sw: 2 });

label('Moon-lens (DC 10 Arcana/Tinker to light; 60-ft line 3d8 radiant)', cx, cy - 2.4, 22);
label('Spiral ramp (entrance at bottom)', cx, cy + 7.8, 26);
label('Lift (rope AC 12, 10 HP; 40-ft drop)', cx + 9, cy - 1.6, 22);
label('Moonwell', 5, 16.4, 26);
label('Parapet gaps: shove = 20-40 ft fall', cx, cy - 6, 22);
label('Breach', 16, 22.6, 26);
label('Breach', 0.9, 11, 26);
}
__d.count();

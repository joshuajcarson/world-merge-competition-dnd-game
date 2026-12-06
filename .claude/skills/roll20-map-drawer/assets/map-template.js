// <Encounter> — Node X: <Name>. 33x23. Run after tools/roll20/draw_helpers.js.
// Plan: one line per area and where it sits (entrance edge, objective, hazards, spawn points).
await __d.page('<Encounter> - Node X: <Name> (drawn)');   // 22x15 legacy: , { width: 22, height: 15 }
__d.clear();
{
const { rect, circ, arc, line, wall, label, C } = __d, r = __d.rng(1);

// 1. ground, floors, paths
rect(0, 0, 33, 23, { fill: C.ground });

// 2. texture (seeded)
for (let i = 0; i < 40; i++) circ(r(0, 33), r(0, 23), r(0.3, 0.8), { fill: C.rock, stroke: C.stoneDark, sw: 2 }, 7);

// 3. furniture and terrain
// 4. hazards and objectives (fire, drops, moonwells / spawn points)
// 5. walls, gaps for doors
// 6. overhead things (rails, ropes, bells)

// 7. GM labels with the mechanic
label('Entrance', 1.5, 11.5, 22);
}
__d.count();

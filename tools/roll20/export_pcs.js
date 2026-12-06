// Browser-side PC exporter: dumps each player character's 5.5 sheet store to tools/roll20/pcs/<slug>.json
// through serve.py (which must be running). In the Roll20 editor, as GM, with Claude in Chrome's javascript_tool:
//   (0, eval)(await (await fetch('http://127.0.0.1:8765/export_pcs.js')).text())
//   await __exportPcs()                 // every character someone controls whose name is in PCS
// Then run `python tools/sim/pcs.py` to turn the dumps into the simulator's tools/sim/pcs/*.json.
(() => {
  // Roll20 name -> repo slug. Old campaigns' PCs share the game, so list the current party explicitly.
  const PCS = {
    'Phil Bernard (He Is Risen Indeed)': 'phil-bernard',
    'Mitch Saddlerash': 'mitch-saddlerash',
    'Gesus Christ 2 (He is Risen)': 'sesug-tsirch',   // "Gesus Christ" is a broken old sheet
    'Jack Mercer': 'jack-mercer',
  };
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  window.__exportPcs = async () => {
    const done = [];
    for (const [name, slug] of Object.entries(PCS)) {
      const c = Campaign.characters.models.find(x => x.get('name').trim() === name);   // Roll20 names can carry stray spaces
      if (!c) { done.push(name + ': NOT FOUND'); continue; }
      const store = () => c.attribs.models.find(a => a.get('name') === 'store');
      if (!store()) { c.attribs.fetch(c.attribs); for (let i = 0; i < 20 && !store(); i++) await sleep(250); }
      const body = JSON.stringify({ name, exported: new Date().toISOString(), store: store().get('current') });
      const r = await fetch(`http://127.0.0.1:8765/pcs/${slug}.json`, { method: 'POST', body });
      done.push(`${name}: ${r.status} ${body.length}b`);
    }
    return done.join('\n');
  };
})();

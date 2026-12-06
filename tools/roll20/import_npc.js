// Browser-side NPC importer for this game's "D&D 5E & 5.5E" sheet (dnd2024byroll20).
// Load it in the Roll20 editor with Claude in Chrome's javascript_tool (GM), served by serve.py:
//   (0, eval)(await (await fetch('http://127.0.0.1:8765/import_npc.js')).text())
// then:
//   await __importNpc(json)            // json = one file from tools/roll20/npcs/ (build_npcs.py)
//   await __importNpc(json, {dryRun: true})   // build and summarise, write nothing
// Input is the ByteBard97/roll20-5e-npc-json-importer format (JSON_STRUCTURE.md), so the same
// files would also feed that Mod importer on the classic 2014 sheet.
//
// How the sheet stores an NPC (found 2026-12-06): five attributes, and everything that matters
// is one JSON object in `store` (store.integrants.integrants = abilities, AC, HP, speeds,
// features, actions, attacks, damage, proficiencies...). `c.attribs.fetch()` loads them without
// opening the sheet. The importer clones a finished NPC's five attributes (TEMPLATE), strips its
// content, then writes this statblock's. The sheet accepts a store written this way: on first
// open it re-saves it (new updateId) with everything intact.
//
// Rules from this campaign's Roll20 notes: any "DC X <Ability> save" action becomes an Attack
// with type "Attack Save" (the sheet rolls it); a second damage type (dmg2) is a second Damage
// entry under the attack.
//
// Images: a script can't put a file in an <input type=file>; only Claude in Chrome's file_upload
// can, and it needs a find() ref. The helpers at the bottom do everything around that, per NPC:
//   click the sheet header's pencil (find "pencil button in <name> sheet header")
//   await __tagEdit(name, 'UP', 2)    -> find "UP0 file input" -> file_upload the portrait
//   await __tagEdit(name, 'TK', 1)    -> find "TK0 file input" -> file_upload the token
//   await __saveEdit(name, squares, ac, hp, nextName)   // saves, sets bars, opens the next sheet
(() => {
  const TEMPLATE = 'Gemified Thrall';
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const byName = n => Campaign.characters.models.find(c => c.get('name') === n);
  const attr = (c, n) => c.attribs.models.find(a => a.get('name') === n);
  const ABIL = { str: 'Strength', dex: 'Dexterity', con: 'Constitution', int: 'Intelligence', wis: 'Wisdom', cha: 'Charisma' };
  const XP = { '0': 10, '1/8': 25, '1/4': 50, '1/2': 100, '1': 200, '2': 450, '3': 700, '4': 1100, '5': 1800, '6': 2300,
    '7': 2900, '8': 3900, '9': 5000, '10': 5900, '11': 7200, '12': 8400, '13': 10000, '14': 11500, '15': 13000 };
  const rid = n => { const a = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-'; let o = ''; for (let i = 0; i < n; i++) o += a[Math.floor(Math.random() * a.length)]; return o; };
  const base = () => ({ _enabled: true, _id: crypto.randomUUID(), builderDisplayName: '', childIDs: '[]', createdTime: Date.now(), label: '', name: '', parentID: '', shortID: rid(9), source: '' });
  const cap = s => s.replace(/\b\w/g, m => m.toUpperCase()).replace(/\bOf\b/g, 'of');

  async function loadAttribs(c) {
    if (!attr(c, 'store')) { c.attribs.fetch(c.attribs); for (let i = 0; i < 20 && !attr(c, 'store'); i++) await sleep(250); }
    return c.attribs.length;
  }
  const parseDice = (s, ty) => { const m = String(s).replace(/\s/g, '').match(/^(\d+)d(\d+)([+-]\d+)?$/); if (!m) throw new Error('bad dice ' + s); return { c: +m[1], die: 'd' + m[2], b: +(m[3] || 0), ty }; };
  const feet = s => +((String(s).match(/(\d+)/) || [])[1] || 0);

  // "DC 12 Dexterity save" (+ optional "16 (3d10) radiant damage") -> Attack Save spec
  function saveSpec(desc) {
    const m = desc.match(/DC (\d+) (Strength|Dexterity|Constitution|Intelligence|Wisdom|Charisma) sav/i);
    if (!m) return null;
    const dmg = [...desc.matchAll(/\d+ \((\d+d\d+(?: ?[+-] ?\d+)?)\) (\w+) damage/g)].map(d => parseDice(d[1], cap(d[2])));
    return { ability: cap(m[2].toLowerCase()), dc: +m[1], dmg };
  }

  window.__importNpc = async (j, o = {}) => {
    const T = byName(o.template || TEMPLATE);
    if (!T) throw new Error('template character not found: ' + (o.template || TEMPLATE));
    await loadAttribs(T);
    const S = JSON.parse(JSON.stringify(attr(T, 'store').get('current'))), I = S.integrants.integrants;
    // strip the template's own content and its proficiencies; keep the unarmed strike
    const vs = Object.values(I);
    const atk = new Set(vs.filter(i => i.type === 'Attack' && i._id !== 'unarmed-strike').map(i => i._id));
    vs.forEach(i => { if (['Features', 'Action', 'Language', 'Proficiency'].includes(i.type) || atk.has(i._id) || atk.has(i.parentID) || (i.type === 'Defense' && !i.parentID)) delete I[i._id]; });
    const add = x => { I[x._id] = x; return x; };
    const find = (type, f = () => true) => Object.values(I).find(i => i.type === type && f(i));

    // core numbers
    const have = {};
    Object.values(I).filter(i => i.type === 'Ability Score' && i.source === 'Custom').forEach(i => { have[i.ability] = i; });
    Object.entries(j.abilities).forEach(([k, v]) => {
      const name = ABIL[k]; let i = have[name];
      if (!i) { i = JSON.parse(JSON.stringify(Object.values(have)[0])); i._id = crypto.randomUUID(); i.ability = name; add(i); }
      i.valueFormula.flatValue = v;
    });
    const walk = find('Speed', i => i.source === 'Custom');
    const speeds = String(j.speed).split(',').map(s => s.trim());
    walk.valueFormula.flatValue = feet(speeds[0]);
    speeds.slice(1).forEach(s => { const x = JSON.parse(JSON.stringify(walk)); x._id = crypto.randomUUID(); x.speed = cap(s.split(' ')[0]); x.valueFormula.flatValue = feet(s); add(x); }); // shortcut: extra speed key format untested
    const ac = typeof j.ac === 'object' ? j.ac : { value: j.ac };
    find('Armor Class', i => i.source === 'Custom').valueFormula.flatValue = ac.value;
    find('Hit Points', i => i.source === 'Custom').valueFormula.flatValue = j.hp.average;
    Object.assign(S.npc, { acNotes: ac.notes || '', challengeRating: String(j.cr), customXP: XP[String(j.cr)] || 0, rollHP: j.hp.formula || '' });
    Object.assign(S.about.characteristics, { size: j.size, alignment: j.alignment });
    S.character.creatureType = j.type;

    // senses, languages, resistances
    const dv = (String(j.senses || '').match(/darkvision (\d+)/i) || [])[1];
    const sense = find('Sense', i => i.name === 'Darkvision');
    if (sense) sense.valueFormula.flatValue = dv ? +dv : 0;
    String(j.languages || '').split(',').map(s => s.trim()).filter(s => s && s !== '--').forEach(n => add(Object.assign(base(), { name: n, type: 'Language' })));
    const list = v => (Array.isArray(v) ? v : String(v || '').split(/,|;/)).map(s => s.trim()).filter(Boolean);
    list(j.damage_resistances).forEach(d => add(Object.assign(base(), { damage: cap(d), defense: 'Resistance', name: 'Resistance to ' + cap(d), type: 'Defense' })));
    list(j.damage_immunities).forEach(d => add(Object.assign(base(), { damage: cap(d), defense: 'Immunity', name: 'Immunity to ' + cap(d), type: 'Defense' }))); // shortcut: 'Immunity' value untested

    // traits
    const ord = [];
    (j.traits || []).forEach(t => ord.push(add(Object.assign(base(), { description: t.desc, name: t.name, source: 'Species', type: 'Features' }))._id));
    S.features.speciesTraitsDisplayOrder = JSON.stringify(ord);

    // actions, bonus actions, reactions
    const made = { attacks: [], saves: [], actions: [] };
    const addAttack = (a, actionType) => {
      const sv = !a.attack && saveSpec(a.desc || '');
      if (!a.attack && !sv) { add(Object.assign(base(), { actionType, description: a.desc, excludeFamilialResources: false, name: a.name, type: 'Action' })); made.actions.push(a.name); return; }
      let dmg, at;
      if (sv) {
        dmg = sv.dmg;
        at = add(Object.assign(base(), { actionType, attack: { type: 'Attack Save' }, autoHit: false, save: { bonus: 0, saveAbility: sv.ability, saveFlat: sv.dc }, description: a.desc, name: a.name, range: '', type: 'Attack' }));
        made.saves.push(`${a.name} (${sv.ability} DC ${sv.dc})`);
      } else {
        const x = a.attack, melee = /melee/i.test(x.type) && !/ranged/i.test(x.type);
        dmg = [parseDice(x.dmg1, cap(x.type1))]; if (x.dmg2) dmg.push(parseDice(x.dmg2, cap(x.type2)));
        at = add(Object.assign(base(), { actionType, attack: { bonusFlat: parseInt(x.tohit, 10), type: melee ? 'Melee' : 'Ranged' }, description: a.desc || '', name: a.name, range: x.distance || '', type: 'Attack' }));
        if (melee && feet(x.distance) > 5) Object.assign(at, { _reach: true, _reachText: String(feet(x.distance)), range: String(feet(x.distance)) });
        made.attacks.push(`${a.name} (${dmg.length} dmg)`);
      }
      at.childIDs = JSON.stringify(dmg.map(g => add(Object.assign(base(), { _bonus: g.b, _diceCount: g.c, ability: 'none', critDiceSize: '', damageType: g.ty, diceSize: g.die, name: a.name + ' Damage', overrideCrit: false, parentID: at._id, type: 'Damage' }))._id));
    };
    (j.actions || []).forEach(a => addAttack(a, 'Action'));
    (j.bonus_actions || []).forEach(a => addAttack(a, 'Bonus Action'));
    (j.reactions || []).forEach(a => addAttack(a, 'Reaction'));

    // save and skill proficiencies
    const prof = (category, proficiency) => add(Object.assign(base(), { category, increaseIfAlreadyAt: false, notes: '', proficiency, proficiencyLevel: 'Proficient', rollAbility: 'Query Attribute', source: 'Custom', type: 'Proficiency' }));
    Object.keys(j.saves || {}).forEach(k => prof('Saving Throw', ABIL[k]));
    Object.keys(j.skills || {}).forEach(k => prof('Skill', cap(k.replace(/_/g, ' '))));

    const summary = { name: j.name, integrants: Object.keys(I).length, ...made };
    if (o.dryRun) return summary;

    // write: reuse a character of the same name (update in place) or create one
    let c = byName(j.name);
    if (!c) { c = Campaign.characters.create({ name: j.name }); await sleep(1500); }
    await loadAttribs(c);
    for (const a of T.attribs.models) {
      const n = a.get('name'), mine = attr(c, n);
      let cur = n === 'store' ? S : n === 'appState' ? 'npc' : n === 'updateId' ? rid(21) : a.get('current');
      if (cur && typeof cur === 'object' && n !== 'store') cur = JSON.parse(JSON.stringify(cur));
      if (mine) mine.save({ current: cur }); else c.attribs.create({ name: n, current: cur, max: a.get('max') || '' });
    }
    if (j.bio) c.updateBlobs({ bio: `<p>${j.bio}</p>` });
    await sleep(800);
    return Object.assign(summary, { id: c.id, attrs: c.attribs.length });
  };

  // Default-token bars after the token image is uploaded (README: c.save() doesn't persist it).
  window.__tokenBars = (name, squares, ac, hp, showHP = true) => {
    const c = byName(name), raw = c._blobcache && c._blobcache.defaulttoken;
    if (!raw) return name + ': no default token yet (upload the token first)';
    const t = JSON.parse(raw);
    Object.assign(t, { width: 70 * squares, height: 70 * squares, showname: true, bar2_link: 'ac', bar3_link: 'hp',
      bar2_value: ac, bar3_value: hp, bar3_max: hp, showplayers_bar2: true, showplayers_bar3: showHP, playersedit_bar2: true, playersedit_bar3: showHP });
    c.updateBlobs({ defaulttoken: JSON.stringify(t) });
    return name + ': bars set';
  };
  // --- edit-dialog helpers for the avatar/token uploads (see the header) ---
  const editor = name => [...document.querySelectorAll('.charactereditor')].find(e => {
    const d = e.closest('.ui-dialog');
    return d && d.style.display !== 'none' && (d.querySelector('.ui-dialog-title')?.textContent || '').includes(name);
  });
  // Label the open edit dialog's file inputs <prefix>0, <prefix>1... once it shows `want` of
  // them (2 when empty, 1 after the portrait lands), so find() can tell them apart.
  window.__tagEdit = async (name, prefix, want) => {
    let n = 0;
    for (let i = 0; i < 20; i++) {
      const ed = editor(name);
      if (ed) {
        document.querySelectorAll('input[type=file][aria-label^="UP"], input[type=file][aria-label^="TK"]').forEach(x => x.removeAttribute('aria-label'));
        const f = [...ed.querySelectorAll('input[type=file]')];
        f.forEach((x, k) => x.setAttribute('aria-label', prefix + k));
        if ((n = f.length) === want) return n;
      }
      await sleep(1000);
    }
    return 'timeout: ' + n + ' file inputs';
  };
  // After the token upload: wait for it to land, Save Changes, set the bars, close the sheets,
  // and open the next character's sheet so its pencil can be found.
  window.__saveEdit = async (name, squares, ac, hp, next) => {
    let ed;
    for (let i = 0; i < 20 && (!(ed = editor(name)) || ed.querySelector('input[type=file]')); i++) await sleep(1000);
    if (!ed || ed.querySelector('input[type=file]')) return name + ': upload not finished';
    [...ed.closest('.ui-dialog').querySelectorAll('button')].find(b => /Save Changes/.test(b.textContent)).click();
    await sleep(2500);
    const r = __tokenBars(name, squares, ac, hp);
    document.querySelectorAll('.asv__close').forEach(b => b.offsetParent && b.click());
    if (next) { byName(next).view.showDialog(); await sleep(2500); }
    return r;
  };
  return 'importer ready';
})();

// Check a drawn-map script without Roll20: runs draw_helpers.js and the map script against a
// mock Campaign, fails on a runtime error or a malformed path, and prints [page, paths, texts].
//   node tools/roll20/check_drawn.js tools/roll20/drawn/the-holdout__node-c.js
// (or no argument: every script in tools/roll20/drawn/)
const path = require('path');
const dir = __dirname;
const fs=require('fs');
const coll=()=>{const models=[];return {models,get length(){return models.length},create(o){const m={a:o,get:k=>o[k],destroy(){models.splice(models.indexOf(m),1)}};models.push(m);return m}}};
const page={a:{name:''},get:k=>page.a[k],thepaths:coll(),thetexts:coll()};
global.window=global; global.Campaign={pages:{models:[],create(o){page.a=o;const p={id:'x',get:k=>o[k]};this.models.push(p);return p}},switchPageById(){},activePage:()=>page};
global.setTimeout=(f)=>f();
const AF=Object.getPrototypeOf(async function(){}).constructor;
const helpers = fs.readFileSync(path.join(dir, 'draw_helpers.js'), 'utf8');
const files = process.argv.length > 2 ? process.argv.slice(2)
  : fs.readdirSync(path.join(dir, 'drawn')).filter(f => f.endsWith('.js')).map(f => path.join(dir, 'drawn', f));
(async () => {
  for (const f of files) {
    page.thepaths.models.length = 0; page.thetexts.models.length = 0;
    eval(helpers);
    const out = await new AF(fs.readFileSync(f, 'utf8').replace(/__d\.count\(\);\s*$/, 'return __d.count();'))();
    for (const m of page.thepaths.models) {
      const o = m.a, p = JSON.parse(o.path);
      if (!(o.width > 0 && o.height > 0) || p.some(q => q[1] < -0.01 || q[2] < -0.01 || q[1] > o.width + 0.01 || q[2] > o.height + 0.01))
        throw new Error(`${path.basename(f)}: path outside its bbox`);
    }
    console.log(path.basename(f), JSON.stringify(out));
  }
})().catch(e => { console.log('FAIL', e.message); process.exit(1); });

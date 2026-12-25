// Compare chaque exercice aux corrigés des trois cahiers, puis éprouve les variantes. Usage : node tests/cahier.js
const C = require('../appli/cahier.js'), A = require('./attendus.json'), B = require('./attendus11.json');
let echecs = 0, vus = 0; const ko = (...m) => { echecs++; console.log('ECHEC', ...m); };
for (const e of C.TOUS) {
  const x = C.poser(e.cle), liv = A[e.num] ? A[e.num].split(' ').map(s => C.note(s).pos) : B[e.num];
  if (!liv) { if (e.num !== '10.9') ko('sans corrigé', e.num); } else { vus++; const t = a => x.ordre ? String(a) : String([...a].sort((p, q) => p - q)); if (t(x.rep) !== t(liv)) ko(e.num, x.rep, liv); }
  if (!C.juger(x, x.rep) || C.juger(x, x.rep.map(v => (v + 1) % 12))) ko('jugement', e.num);
  for (let i = 0; i < 40; i++) { const v = C.poser(e.cle, true); if (/undefined|NaN/.test(v.q + v.exp) || !C.juger(v, v.rep) || !Object.values(v.joue).flat(2).every(n => n.midi >= 53 && n.midi <= 79)) { ko('variante', e.num, v.q); break; } }
}
console.log(`${C.TOUS.length} exercices, ${vus} comparés aux corrigés. Échecs : ${echecs}`); process.exit(echecs ? 1 : 0);

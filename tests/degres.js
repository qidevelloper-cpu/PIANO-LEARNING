// Degrés en chiffres romains. Usage : node tests/degres.js
const M = require('../appli/musique.js'); let n = 0, ko = 0; const ok = (a, t, m, v, de) => { n++; const d = M.degreDe(a, t, m); if (d?.r !== v || (de !== undefined && d.de !== de)) { ko++; console.log('ECHEC', a, t, m, 'attendu', v, 'reçu', JSON.stringify(d)); } };
for (const [a, v] of Object.entries({ Sol: 'I', Lam: 'ii', Sim: 'iii', Do: 'IV', Re: 'V', Ré7: 'V7', Mim: 'vi', 'Fa#dim': 'vii°', 'F#m7b5': 'viiø7', Dmaj7: 'V' + 'maj7', Cmaj7: 'IVmaj7', 'Do/Mi': 'IV', Résus4: 'Vsus', Fa: '♭VII', Dom: 'iv', Do7: 'IV7' })) ok(a, 'Sol', false, v);
ok('La7', 'Sol', false, 'V7/V', 'Ré'); ok('La', 'Sol', false, 'V/V', 'Ré'); ok('Si7', 'Sol', false, 'V7/vi', 'Mim'); ok('Mi7', 'Sol', false, 'V7/ii', 'Lam'); ok('Sol7', 'Sol', false, 'V7/IV', 'Do'); ok('Do#°7', 'Sol', false, 'vii°7/V', 'Ré'); ok('Ré#°7', 'Sol', false, 'vii°7/vi', 'Mim');
for (const [a, v] of Object.entries({ Lam: 'i', Rém: 'iv', Mi7: 'V7', Mim: 'v', Do: '♭III', Fa: '♭VI', Sol: '♭VII', Sol7: '♭VII7', 'Sol#°': 'vii°', 'Si°': 'ii°' })) ok(a, 'La', true, v); ok('La7', 'La', true, 'V7/iv', 'Rém');
// Dans chaque ton, les 7 accords de la gamme. Transposer un chant ne change pas ses degrés.
for (const t of M.TONS) { ['I', 'ii', 'iii', 'IV', 'V', 'vi', 'vii°'].forEach((v, d) => ok(M.triade(t, d).nom, t.nom, false, v)); for (const a of ['Do', 'La7', 'Fa#m7b5', 'Mim7', 'Si♭']) { n++; const b = M.transposer(a, t.pc, M.enBemols(t.pc)); if (M.degreDe(b, t.nom).r !== M.degreDe(a, 'Do').r) { ko++; console.log('ECHEC transposé', a, b, t.nom); } } }
n++; if (M.degreDe('xx', 'Sol') !== null || M.degreDe('Do', '') !== null) { ko++; console.log('ECHEC vide'); }
console.log(`${n} degrés contrôlés. Échecs : ${ko}`); process.exit(ko ? 1 : 0);

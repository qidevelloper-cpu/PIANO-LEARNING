// Vérifie chaque note et chaque doigté de Hanon 1 à 10 avec la partition de 1900 (gravure Mutopia, attendus-hanon.json).
const X = require('../appli/doigts.js'), A = require('./attendus-hanon.json'); let echecs = 0, notes = 0, doigts = 0;
const ok = (nom, v, vu = '') => { if (!v) echecs++; console.log(v ? 'ok ' : 'ECHEC', nom, v ? '' : vu); };
for (let n = 1; n <= X.NOMBRE; n++) {
  const l = X.mesures(n).flatMap(m => m.n), faux = [];
  for (const [main, c, dec] of [['RH', 'D', 0], ['LH', 'G', 7]]) { if (A[n][main].length !== l.length) faux.push(`${main} longueur`); A[n][main].forEach(([p, f], i) => { notes++; if (l[i].p - dec !== p) faux.push(`${main} note ${i}`); if (f) { doigts++; if (l[i][c] !== f) faux.push(`${main} doigt ${i} : ${l[i][c]} au lieu de ${f}`); } }); }
  ok(`Hanon ${n}`, !faux.length, faux.slice(0, 5));
  // Les 5 doigts dessinés sont toujours dans l'ordre, et le doigt qui joue est sur sa touche.
  const mal = X.mesures(n).flatMap((m, a) => m.n.flatMap((x, i) => ['D', 'G'].map(c => { const p = X.main(m.n, i, c), s = c === 'D' ? 1 : -1; return p[x[c]] === x.p && [1, 2, 3, 4].every(f => (p[f + 1] - p[f]) * s > .3) ? '' : `${a}/${i}/${c} ${JSON.stringify(p)}`; }))).filter(Boolean); ok(`mains dessinées ${n}`, !mal.length, mal.slice(0, 3));
}
ok('Do du départ', X.midi(21) === 48 && X.midi(14) === 36); console.log(`${notes} notes et ${doigts} doigtés comparés. Échecs : ${echecs}`); process.exit(echecs ? 1 : 0);

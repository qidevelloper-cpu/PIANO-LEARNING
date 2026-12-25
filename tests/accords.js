// Compare le dictionnaire aux dessins du livre « 300 accords de piano », relevés touche par touche. Usage : node tests/accords.js
const A = require('../appli/accords.js'), L = require('./attendus300.json'), M = require('../appli/musique.js');
const Q = { d: 'd', 'maj7#5': 'maj75', m7b5: 'm7b5', dim7: 'd7', '7#5': '7s5', 'm#5': 'ms5' }; let ko = 0, n = 0;
const ech = (...m) => { ko++; console.log('ECHEC', ...m); };
for (const [k, d] of Object.entries(L)) { const [pc, g] = k.split('|'), q = Q[g] || g, p = A.position(A.faire(+pc, q), 0).map(x => x.midi), v = d.map(x => x % 12).join(), w = p.map(x => x % 12).join(); n++; if (v !== w) ech(k, v, w); if (!A.juger(A.cle(pc, q, 0), d.map(x => x + 48))) ech('jugement', k); }
const P = require('./attendus180.json'); for (const [k, d] of Object.entries(P)) { const [pc, q] = k.split('|'); n++; if (!A.juger(A.cle(pc, q, 0), d.map(x => x + 48))) ech('dessin PlayPopSongs', k); if (d.slice(1).map((x, i) => x - d[i]).join() !== A.pas(q).join()) ech('formule', k); }
if (A.haut(0, '9').nom !== 'Mim7♭5' || A.haut(0, 'maj9').nom !== 'Mim7' || A.haut(0, 'm9').nom !== 'Mi♭maj7' || !/°7$/.test(A.haut(0, '7b9').nom)) ech('main droite');
for (const c of A.TOUTES) { const { pc, q, k } = A.deCle(c), a = A.faire(pc, q), p = A.position(a, k); if (p.some((x, i) => x.midi < 53 || x.midi > 79 || (i && x.midi <= p[i - 1].midi)) || p[0].midi % 12 !== a.notes[k].pc) ech('position', c); if (!A.juger(c, p.map(x => x.midi)) || A.juger(c, p.map((x, i) => x.midi + (i ? 0 : 12)))) ech('renversement', c); if (a.notes.some(x => Math.abs(x.a) > 1)) ech('nom', c); }
const t = (s, w) => { const x = A.lire(s), v = x && `${x.pc} ${x.q} ${x.basse ?? '-'} ${x.exact}`; if (v !== w) ech('lecture', s, v, w); };
t('Do', '0 M - true'); t('Sol7', '7 7 - true'); t('F#m7(b5)', '6 m7b5 - true'); t('Sib', '10 M - true'); t('Do/Mi', '0 M 4 true'); t('Lam7/Sol', '9 m7 7 true'); t('CΔ', '0 maj7 - true'); t('Cmaj7', '0 maj7 - true'); t('Ré9', '2 9 - true'); t('CM7', '0 maj7 - true'); t('Sol7/9', '7 9 - true'); t('Lam9', '9 m9 - true'); t('FM9', '5 maj9 - true'); t('Do13', '0 7 - false'); t('Gsus7', '7 7sus - true'); t('Mi♭sus4', '3 sus - true'); t('C6/9', '0 69 - true'); t('Fadd9', '5 add2 - true'); t('G+', '7 aug - true'); t('Bdim', '11 d - true');
if (!A.jumeaux(0, '6').some(x => x.nom === 'Lam7')) ech('jumeaux');
for (const q of A.GENRES) for (const s of A.ecritures(A.faire(0, q))) { const x = A.lire(s); if (!x || x.q !== q) ech('écriture relue', s, q, x); }
if (A.GENRES.length !== Object.keys(A.G).length || A.GENRES.some(q => !A.G[q] || !M.QUALITES[q])) ech('liste des genres');
console.log(`${n} accords comparés aux dessins, ${A.TOUTES.length} positions vérifiées. Échecs : ${ko}`); process.exit(ko ? 1 : 0);

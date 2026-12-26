// Vérifie les 61 objectifs : une jauge pour chacun, 0 % au départ, 100 % quand tout est fait, jamais plus. Usage : node tests/objectifs.js
const O = require('../appli/objectifs.js'), P = require('../appli/programme.js'), D = require('../appli/donnees.js'), M = require('../appli/musique.js'), Me = require('../appli/methode.js');
let echecs = 0; const ok = (n, v, d = '') => { if (!v) { echecs++; console.log('ÉCHEC', n, d); } };
const vide = { dico: {}, cahier: {}, gestes: {}, chants: [], acquis: {}, essais: {}, culte: [], jour: '2026-12-26' };
let nb = 0, sansBouton = [];
const parties = [{ n: 'a', e: 7 }, { n: 'b', e: 7 }];
P.semestres.forEach((s, i) => {
  ok('même nombre', s.buts.length === O.LISTE[i].length, `${i} ${s.buts.length} ${O.LISTE[i].length}`);
  s.buts.forEach((b, k) => {
    nb++; const id = `s${i}-${k}`, o = O.lire(id), z = O.mesure(id, vide);
    ok('départ à 0 ' + id, z.pc === 0 && z.n === 0 && z.sur > 0, JSON.stringify([z.n, z.sur, z.pc]));
    if (!o.lance && !z.liste.some(x => x.go || x.vide)) sansBouton.push(id + ' ' + b[1]);
    // Tout réussir, avec les mêmes formes que l'appli enregistre.
    const e = JSON.parse(JSON.stringify(vide)); e.culte = ['chant-0', 'chant-1'];
    e.chants = Array.from({ length: 45 }, (_, n) => ({ id: 'chant-' + n, titre: 'Chant ' + n, type: 'Culte', statut: 'Su', revoir: '2027-01-01', sa: true, parties }));
    if (o.morceau) e.chants.push({ id: 'chant-m', titre: o.morceau.titre, type: 'Classique', statut: 'En cours', parties });
    for (const x of z.liste) { if (x.cle && o.lance === 'dico') e.dico[x.cle] = { j: 9 }; if (x.cle && o.lance === 'cahier') e.cahier[x.cle] = { j: 9 }; if (x.cle && o.lance === 'notes') e.essais[x.cle] = { n: 9 }; if (x.coche?.[0] === 'acquis') e.acquis[x.coche[1]] = true; if (x.coche?.[0] === 'etape') e.essais[x.coche[1]] = { n: 1 }; }
    for (const g of Me.GESTES) for (const m of 'DG') e.gestes[Me.cleGeste(g.id, m)] = { b: 200 };
    if (o.jeu) e.essais['oreille-' + o.jeu] = { n: 10 };
    const p = O.mesure(id, e); ok('arrivée à 100 ' + id, p.pc === 100 && p.n === p.sur, JSON.stringify([b[1], p.n, p.sur, p.pc]));
    const cles = [...z.liste.map(x => x.cle), ...z.liste.map(x => x.coche?.[1])].filter(Boolean); ok('clés uniques ' + id, new Set(cles).size === cles.length);
    if (o.morceau) ok('morceau du programme ' + id, P.semestres[i].classique.toLowerCase().startsWith(o.morceau.titre.split(',')[0].toLowerCase()), o.morceau.titre);
    for (const x of z.liste) if (x.go?.[0] === 'osuite') { const g = JSON.parse(x.go[1]); ok('suite connue', M.PROGRESSIONS.some(q => q.id === g.id) && M.TONS[g.ton], x.go[1]); } else if (x.go?.[0] === 'ogamme') { const [t, g] = x.go[1].split(' '); ok('gamme connue', M.TONS[+t] && M.GAMMES[g], x.go[1]); }
    // Ce qui est enregistré survit au contrôle des données.
    const ex = Object.fromEntries(z.liste.filter(x => x.cle && o.lance === 'notes').map(x => [x.cle, { n: 1 }]).concat(z.liste.filter(x => x.coche?.[0] === 'etape').map(x => [x.coche[1], { n: 1 }]))), pr = D.propre('objectifs', { maj: 1, ex }); ok('données gardées ' + id, pr && Object.keys(pr.ex).length === Object.keys(ex).length);
  });
});
// Nombres annoncés dans le texte de l'objectif = nombres mesurés.
for (let i = 0; i < 6; i++) O.ids(i).forEach(id => { const o = O.lire(id), n = O.mesure(id, vide), m = /(\d+) (positions :|exercices|premiers exercices)/.exec(o.nom); if (m) ok('nombre annoncé ' + id, +m[1] === n.sur / (o.lance === 'dico' ? O.REUSSITES : 1), `${o.nom} : ${n.sur}`); });
// Oreille : la jauge ne recule pas et demande bien 8 sur 10.
let x; for (const j of [1, 1, 1, 0, 1, 1, 1, 0, 1]) x = O.suiteRep(x, j); ok('7 justes sur 9', x.n === 7); x = O.suiteRep(x, 1); ok('8 sur 10', x.n === 8 && x.d.length === 10); for (let i = 0; i < 10; i++) x = O.suiteRep(x, 0); ok('ne recule pas', x.n === 8 && x.d === '0000000000');
for (const j of ['mm', 'sept', 'degre', 'basse']) for (let i = 0; i < 300; i++) { const q = O.questionOreille(j); ok('réponse parmi les choix', q.options.some(o => o[0] === q.rep) && new Set(q.options.map(o => o[1])).size === q.options.length); if (j === 'basse') ok('basse juste', q.options.find(o => o[0] === q.rep)[1] === q.acc.notes[0].nom); }
for (let d = 0; d < 9; d++) for (let i = 0; i < 100; i++) { const q = O.questionOreille('melodie', d); ok('longueur', q.melodie.length === Math.min(8, Math.max(3, d + 1)) && q.melodie.every(m => m >= 60 && m <= 72)); }
// Portée : repères connus.
for (const [c, m, p] of [['sol', 64, 0], ['sol', 67, 2], ['sol', 71, 4], ['sol', 77, 8], ['sol', 60, -2], ['fa', 43, 0], ['fa', 53, 6], ['fa', 57, 8], ['fa', 60, 10], ['fa', 41, -1]]) ok('portée ' + c + m, O.place(c, m) === p, O.place(c, m));
console.log(`${nb} objectifs. Sans bouton d'exercice (à faire hors de l'appli) : ${sansBouton.length}. Échecs : ${echecs}`); if (process.argv.includes('--liste')) console.log(sansBouton.join('\n')); process.exit(+!!echecs);

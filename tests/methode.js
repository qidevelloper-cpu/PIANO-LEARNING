const M = require('../appli/methode.js'), D = require('../appli/donnees.js'), Mu = require('../appli/musique.js');
let e = 0; const ok = (n, v, vu = '') => { if (!v) { e++; console.log('ECHEC', n, vu); } };
const noire = m => [1, 3, 6, 8, 10].includes(m % 12);
// Doigtés : 24 gammes, 2 mains. Le pouce évite les noires, le passage reste jouable.
let n = 0;
for (const g of ['majeure', 'mineureH']) for (let pc = 0; pc < 12; pc++) for (const m of ['D', 'G']) {
  const d = M.doigts(pc, g, m), t = Mu.TONS.find(x => x.pc === pc), G = Mu.gamme(t, g); n++;
  ok(`longueur ${g} ${pc}`, d.length === 8 && G.length === 8);
  d.forEach((x, i) => { ok(`pouce sur noire ${t.nom} ${g} ${m}`, x !== 1 || !noire(G[i].midi), i); if (i) { const s = m === 'D' ? x - d[i - 1] : d[i - 1] - x; ok(`doigts qui se suivent ${t.nom} ${g} ${m} ${i}`, s === 1 || (m === 'D' ? x === 1 : d[i - 1] === 1), d.join('')); } });
}
ok('24 gammes à 2 mains', n === 48); ok('pas de doigté inventé', M.doigts(0, 'blues', 'D') === null);
// Découpe
let p = M.decouper("Couplet 1 :\n[Do]À toi la [Sol]gloire\nsans accord\n[Fa]ô ressusci[Do]té\nRefrain\n[Do]À toi la [Sol]victoire\n[Do] [Sol]");
ok('lignes semblables réunies', p.length === 2 && p[0].x === 3 && p[0].n === 'Couplet 1 : À toi la gloire', JSON.stringify(p)); ok('part du chant', M.part(p, x => x.x === 3) === 75);
ok('sans accord', M.decouper('rien').length === 0); p = M.parMesures(30); ok('mesures', p.length === 8 && p[7].n === 'Mesures 29 à 30' && M.parMesures(9)[2].n === 'Mesure 9');
ok('40 passages au plus', M.parMesures(400).length === 40);
p = M.parMesures(16); p[2].d = true; ok('difficile en premier', M.prochain(p, 'a') === 2); p[2].v = 'a'; p[1].e = 2; ok('puis le commencé', M.prochain(p, 'a') === 1); p.forEach(x => { x.e = 7; }); ok('tout su', M.prochain(p, 'a') === -1);
// Feuille copiée d'un site
p = M.crochets('Intro 1\nDo Re Sol Mim\n\nCouplet 1\n     Sol       Re\nMon chant est ici\nDo          Sol\nCourt\nla vie');
ok('accords au-dessus des paroles', p === 'Intro 1\n[Do] [Re] [Sol] [Mim]\n\nCouplet 1\nMon c[Sol]hant est i[Re]ci\n[Do]Court       [Sol]\nla vie', p); ok('crochets déjà là', M.crochets('[Do]a\nSol') === '[Do]a\nSol'); ok('paroles seules', M.crochets('À toi la gloire') === 'À toi la gloire');
// Séances
for (let k = 0; k <= 7; k++) { const s = M.seance(k, 80), t = s.reduce((a, x) => a + x.s, 0); ok('durée ' + k, t >= 110 && t <= 360, t); ok('fin lente ' + k, s.at(-1).bpm === 40 && /lente/.test(s.at(-1).t)); ok('mains ' + k, s.every(x => ['D', 'G', 'DG', 'T'].includes(x.m) && x.t && x.d)); }
ok('tempo bas borné', M.seance(3, 20).every(x => !x.bpm || x.bpm >= 20)); ok('7 marches', M.MARCHES.length === 7);
ok('routine', [20, 5, 1, 0, -1].map(j => M.routine(j).t).every((t, i, a) => a.indexOf(t) === i) && M.routine(0).tempos.length === 3);
// Gestes : chaque frappe tient dans la main, un doigt par touche, clavier de 61 touches.
for (const g of M.GESTES) for (const m of ['D', 'G']) { const mo = g.mo[m]; ok('geste ' + g.id, mo.length >= 2 && mo.length % g.sous === 0 || g.id === 'croise', mo.length);
  for (const f of mo) { ok('écart ' + g.id, Math.max(...f.map(x => x[0])) - Math.min(...f.map(x => x[0])) <= 12); ok('doigts différents ' + g.id, new Set(f.map(x => x[1])).size === f.length); const s = [...f].sort((a, b) => a[0] - b[0]).map(x => x[1]); ok('ordre des doigts ' + g.id + m, s.every((x, i) => !i || (m === 'D' ? x > s[i - 1] : x < s[i - 1])), s); ok('61 touches', f.every(x => x[0] >= 36 && x[0] <= 96)); } }
ok('geste suivant', M.gesteDuJour({}, 0).id === 'accord' && M.gesteDuJour({ 'accord-d': { b: 60 }, 'accord-g': { b: 60 } }, 0).id === 'quinte');
ok('pages du livre', M.REGLES.every(r => r.length === 4 && r[3] > 13 && r[3] < 123) && M.GESTES.every(g => g.p > 13 && g.p < 123));
// Données
let c = D.propre('chant-a', { titre: 'x', tempo: 999, parties: [{ n: '<b>', x: 1e9, d: 1, e: 99, v: 'z' }, 3, { n: '' }], filage: { d: 'x', a: 3 } });
ok('chant nettoyé', c.tempo === 300 && c.parties.length === 1 && c.parties[0].e === 7 && c.parties[0].x === 99 && c.parties[0].v === '' && c.filage === null, JSON.stringify(c));
c = D.propre('chant-a', { titre: 'ancien' }); ok('ancien chant lu', c.tempo === 0 && c.parties.length === 0);
c = D.propre('culte', { date: '2027-01-03', ids: ['chant-a', '<b>', 4] }); ok('culte nettoyé', c.ids.length === 1 && c.date === '2027-01-03');
c = D.propre('gestes', { ex: { 'accord-d': { b: 999, v: '2027-01-01' }, 'x y': { b: 1 } } }); ok('gestes nettoyés', c.ex['accord-d'].b === 200 && Object.keys(c.ex).length === 1);
console.log('Méthode :', n, 'doigtés,', M.GESTES.length, 'gestes. Échecs :', e); process.exit(e ? 1 : 0);

// Oreille de l'appli, testée sur des sons de piano fabriqués (aucun vrai piano). Usage : node tests/ecoute.js [--detail]
const E = require('../appli/ecoute.js'), A = require('../appli/accords.js'), M = require('../appli/musique.js');
let g = 7; const alea = () => (g = (g * 16807) % 2147483647) / 2147483647, FS = 48000, N = E.TAILLE;
const RE = new Float64Array(N), IM = new Float64Array(N);
function fft() { for (let i = 1, j = 0; i < N; i++) { let b = N >> 1; for (; j & b; b >>= 1) j ^= b; j ^= b; if (i < j) { [RE[i], RE[j]] = [RE[j], RE[i]]; [IM[i], IM[j]] = [IM[j], IM[i]]; } } for (let l = 2; l <= N; l <<= 1) { const a = -2 * Math.PI / l, wr = Math.cos(a), wi = Math.sin(a); for (let i = 0; i < N; i += l) { let r = 1, q = 0; for (let k = 0; k < l / 2; k++) { const x = i + k, y = x + l / 2, tr = RE[y] * r - IM[y] * q, ti = RE[y] * q + IM[y] * r; RE[y] = RE[x] - tr; IM[y] = IM[x] - ti; RE[x] += tr; IM[x] += ti; const z = r * wr - q * wi; q = r * wi + q * wr; r = z; } } } }
// Piano fabriqué : harmoniques un peu trop hautes, chute plus rapide dans l'aigu, marteau, bruit, justesse et force variables.
function son(midis, { bruit = .004, t0 = .12, juste = 0, brillant = 1 } = {}) {
  RE.fill(0); IM.fill(0);
  for (const m of midis) { const f0 = 440 * 2 ** ((m - 69 + juste + (alea() - .5) * .06) / 12), B = .0002 * 2 ** ((m - 50) / 14), v = .7 + alea() * .5, tau = 2.2 * 2 ** ((60 - m) / 24);
    for (let k = 1; k <= 14; k++) { const f = f0 * k * Math.sqrt(1 + B * k * k); if (f > 9000) break; const a = v * (m < 50 && k === 1 ? .45 : 1) * k ** (-1.15 / brillant) * (.55 + alea() * .9), ph = alea() * 6.283, w = 6.283185 * f / FS, d = Math.exp(-(1 + .25 * k) / tau / FS); let e = a * Math.exp(-t0 * (1 + .25 * k) / tau); for (let i = 0; i < N; i++) { RE[i] += e * Math.sin(w * i + ph); e *= d; } } }
  for (let i = 0; i < N; i++) RE[i] = (RE[i] * .08 + (alea() - .5) * 2 * bruit) * (.42 - .5 * Math.cos(2 * Math.PI * i / N) + .08 * Math.cos(4 * Math.PI * i / N));
  fft(); const db = new Float32Array(N / 2); for (let i = 0; i < N / 2; i++) db[i] = 20 * Math.log10(Math.hypot(RE[i], IM[i]) / N + 1e-12); return db;
}
const detail = process.argv.includes('--detail'); let echecs = 0; const ok = (n, v, d = '') => { if (!v) { echecs++; console.log('ÉCHEC', n, d); } };
const pcs = l => [...new Set(l.map(m => m % 12))], taux = (nom, but, l) => { const r = l.filter(x => x[0]).length / l.length; console.log(`${nom} : ${(100 * r).toFixed(1)} % sur ${l.length}`); if (detail) l.filter(x => !x[0]).slice(0, 12).forEach(x => console.log('   ', x[1])); ok(nom, r >= but, r); };
const juste = [], faux = [], details = [], quatre = [], voisins = [], cond = [{}, { bruit: .012, juste: .12 }, { t0: .5, brillant: .75 }, { juste: -.15, brillant: 1.25 }];
for (const q of ['M', 'm']) for (let pc = 0; pc < 12; pc++) for (let k = 0; k < 3; k++) for (const gauche of [false, true]) {
  const a = A.faire(pc, q), p = A.position(a, k).map(n => n.midi), att = a.notes.map(n => n.pc), jeu = gauche ? [36 + pc, ...p] : p, c = cond[Math.floor(alea() * 4)];
  const n = E.analyser(son(jeu, c), FS).notes, r = E.comparer(n, att); juste.push([r.juste, `${a.nom} k${k} ${gauche} ${JSON.stringify(c)} manque ${r.manque} trop ${r.trop} ${n.map(x => x.midi + ':' + x.f.toFixed(2))}`]);
  // Même accord avec une touche décalée d'un demi-ton ou d'un ton.
  const i = Math.floor(alea() * 3), dec = [1, -1, 2, -2][Math.floor(alea() * 4)], mal = jeu.slice(), j = gauche ? i + 1 : i; mal[j] += dec; if (pcs(mal).every(x => att.includes(x))) continue; const rf = E.comparer(E.analyser(son(mal, c), FS).notes, att); faux.push([!rf.juste, `${a.nom} joué ${mal}`]);
  const e = E.erreur(rf); if (e && !rf.juste && !gauche) details.push([e.jouee === mal[j] % 12 && e.voulue === p[i] % 12, `${a.nom} ${mal} -> ${JSON.stringify(e)}`]);
  // Un autre accord de la même famille de chants ne doit pas passer.
  const autre = A.faire((pc + [5, 7, 9, 4][Math.floor(alea() * 4)]) % 12, alea() < .5 ? 'M' : 'm'); voisins.push([!E.comparer(E.analyser(son(A.position(autre, k).map(x => x.midi), c), FS).notes, att).juste, `${autre.nom} pris pour ${a.nom}`]);
}
for (const q of ['7', 'm7', 'maj7', 'sus', 'd7']) for (let pc = 0; pc < 12; pc++) for (let k = 0; k < A.nbPos(q); k++) { const a = A.faire(pc, q), r = E.comparer(E.analyser(son(A.position(a, k).map(n => n.midi)), FS).notes, a.notes.map(n => n.pc)); quatre.push([r.juste, `${a.nom} k${k} manque ${r.manque} trop ${r.trop}`]); }
taux('Accord juste reconnu', .93, juste); taux('Fausse touche repérée', .97, faux); taux('Autre accord refusé', .99, voisins); taux('Détail de la faute exact', .95, details); taux('Accords de 4 notes reconnus', .85, quatre);
// Main gauche seule, dans le grave : la bonne touche est reconnue, la voisine non.
{ const graves = [], voisine = []; for (let m = 36; m < 48; m++) for (const c of cond) for (const l of [[m], [m, m + 7], [m, m + 12]]) { const pc = m % 12, att = pcs(l), o = { libre: [(pc + 7) % 12, (pc + 4) % 12] }; let r, p = E.progres(att, o), f = null; for (let t = 0; t < 8; t++) { r = p(E.analyser(son(l, { ...c, t0: .1 + t * .09 }), FS).notes); f ??= r.faux; } graves.push([r.juste && f === null, `${l} manque ${r.manque} faux ${f}`]);
  p = E.progres(att, o); for (let t = 0; t < 8; t++) r = p(E.analyser(son(l.map(x => x + 1), { ...c, t0: .1 + t * .09 }), FS).notes); voisine.push([!r.juste, `${l}`]); } taux('Main gauche grave reconnue', .9, graves); taux('Touche voisine refusée à gauche', .97, voisine); }
{ let p = E.progres([0, 7], { midi: true }); ok('progrès au câble', !p([{ midi: 36 }]).juste && p([{ midi: 37 }]).faux === 1 && p([{ midi: 37 }]).faux === null && p([{ midi: 43 }]).juste); }
// Do au téléphone : le grave est affaibli, le Ré de la touche Sol ressort. Il ne doit pas compter comme une faute, un vrai Ré oui.
{ const p = l => { const n = []; n.pics = l.map(([m, v]) => ({ m, v })); return n; }, mis = (l, notes) => { const x = p(l); notes.forEach(([midi, f]) => x.push({ midi, f })); return x; }, sol = [[55, .2], [60, .6], [64, .7], [67, .8], [72, 1], [74.02, .5], [76, .3], [79, .3], [83, .2]];
  ok('Ré fantôme', E.comparer(mis(sol, [[72, 1], [67, .8], [64, .7], [74, .5]]), [0, 4, 7]).juste); ok('vrai Ré', !E.comparer(mis([...sol, [62, .9]], [[72, 1], [62, .9], [67, .8], [64, .7]]), [0, 4, 7]).juste); }
{ const l = []; for (const juste of [-.4, -.25, .25, .4]) for (let pc = 0; pc < 12; pc++) { const a = A.faire(pc, 'M'), x = E.analyser(son(A.position(a, 0).map(n => n.midi), { juste }), FS); l.push([E.comparer(x.notes, a.notes.map(n => n.pc)).juste, a.nom + juste]); } taux('Piano désaccordé de 25 à 40 centièmes', .93, l); }
ok('silence', E.analyser(son([], { bruit: .00002 }), FS).notes.length === 0);
// Juge : patience, puis verdict
const n = l => l.map(m => ({ midi: m, f: 1 })); let j = E.juge([0, 4, 7]); ok('un instant ne suffit pas', j(n([60, 64, 67])).etat === 'attente'); ok('deux instants', j(n([60, 64, 67])).etat === 'juste');
j = E.juge([2, 6, 9]); let r; for (let i = 0; i < 6; i++) r = j(n([62, 65, 69])); ok('faux après 6 instants', r.etat === 'faux' && E.erreur(r).jouee === 5 && E.erreur(r).voulue === 6);
j = E.juge([0, 4, 7], { midi: true }); ok('câble : accord pas fini', [n([60]), n([60]), n([60]), n([60])].map(j).every(x => x.etat === 'attente')); ok('câble : juste', j(n([60, 64, 67])).etat === 'juste');
j = E.juge([2, 6, 9], { cumul: true, midi: true }); [[38], [45], [50]].forEach(x => j(n(x))); ok('arpège pas fini', j(n([50])).etat === 'attente'); ok('arpège complet', j(n([54])).etat === 'juste');
ok('sans détail si deux fautes', E.erreur({ manque: [0, 4], trop: [1] }) === null); ok('basse libre', E.comparer(n([42, 67, 71, 74]), [7, 11, 2], [6]).juste);
console.log(`Échecs : ${echecs}`); process.exit(+!!echecs);

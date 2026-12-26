// Accords des gammes : contrôle indépendant, avec les réponses connues et le dictionnaire.
const M = require('../appli/musique.js'), A = require('../appli/accords.js'); let e = 0, n = 0;
const ok = (t, v, x = '') => { if (!v) { e++; console.log('ECHEC', t, x); } };
const T = nom => M.TONS.find(t => t.nom === nom), noms = (t, g, q) => M.accordsGamme(T(t), g, q).map(a => a.nom).join(' '), ch = (g, q) => M.accordsGamme(T('Do'), g, q).map(a => a.chiffre).join(' ');
ok('sol majeur', noms('Sol', 'majeure') === 'Sol Lam Sim Do Ré Mim Fa♯°', noms('Sol', 'majeure'));
ok('sol majeur, 4 notes', noms('Sol', 'majeure', true) === 'Solmaj7 Lam7 Sim7 Domaj7 Ré7 Mim7 Fa♯m7♭5', noms('Sol', 'majeure', true));
ok('la mineur naturel', noms('La', 'mineureN') === 'Lam Si° Do Rém Mim Fa Sol', noms('La', 'mineureN'));
ok('la mineur harmonique', noms('La', 'mineureH') === 'Lam Si° Do aug Rém Mi Fa Sol♯°', noms('La', 'mineureH'));
ok('la mineur harmonique, 4 notes', noms('La', 'mineureH', true) === 'Lam(maj7) Sim7♭5 Domaj7♯5 Rém7 Mi7 Famaj7 Sol♯°7', noms('La', 'mineureH', true));
ok('do mineur mélodique', noms('Do', 'mineureM') === 'Dom Rém Mi♭ aug Fa Sol La° Si°', noms('Do', 'mineureM')); ok('ré dorien', noms('Ré', 'dorien') === 'Rém Mim Fa Sol Lam Si° Do', noms('Ré', 'dorien'));
ok('do pentatonique', noms('Do', 'pentaM').startsWith('Do ') && noms('Do', 'pentaM').includes('Lam'), noms('Do', 'pentaM')); ok('tons entiers', M.accordsGamme(T('Do'), 'tons').every(a => a.q === 'aug') && M.accordsGamme(T('Do'), 'tons').length === 6);
ok('chiffres', ch('majeure') === 'I ii iii IV V vi vii°' && ch('mineureN') === 'i ii° ♭III iv v ♭VI ♭VII' && ch('mineureH') === 'i ii° ♭III+ iv V ♭VI vii°', ch('mineureN') + ' | ' + ch('mineureH'));
ok('blues', M.accompagner(T('Do'), 'blues').map(a => a.nom).join(' ') === 'Do7 Fa7 Sol7'); ok('penta mineure', M.accompagner(T('La'), 'pentam')[0].nom === 'Lam');
for (const t of M.TONS) for (const g in M.GAMMES) for (const q of [false, true]) {
  const dans = new Set(M.GAMMES[g].i.map(x => (t.pc + x) % 12)), L = M.accordsGamme(t, g, q); n += L.length;
  ok('nombre', M.GAMMES[g].i.length !== 7 || L.length === 7, g); ok('au moins un accord', L.length, g + q); ok('sans doublon', new Set(L.map(a => a.nom)).size === L.length, t.nom + g + q);
  for (const a of [...L, ...M.accompagner(t, g, q)]) { ok('nom et notes', a.notes[0].pc === a.pc && !/undefined|♯♯|♭♭/.test(a.nom + a.notes.map(x => x.nom)), a.nom); ok('dans le dictionnaire', !!A.G?.[a.q] || !A.G, a.q);
    for (let k = 0; k < a.notes.length; k++) ok('tient sur le clavier dessiné', M.position(a, k).every(x => x.midi >= 53 && x.midi <= 79), a.nom); }
  for (const a of L) ok('notes de la gamme', a.notes.every(x => dans.has(x.pc)), t.nom + ' ' + g + ' ' + a.nom);
}
console.log(n, 'accords dans', 12 * Object.keys(M.GAMMES).length, 'gammes. Échecs :', e); process.exit(e ? 1 : 0);

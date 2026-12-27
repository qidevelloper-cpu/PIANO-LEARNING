// Chaque idée a son explication complète. Usage : node tests/explications.js
const X = require('../appli/explications.js'), T = require('../appli/techniques.js'), fs = require('fs'); let n = 0, ko = 0; const ok = (nom, v, vu = '') => { n++; if (!v) { ko++; console.log('ECHEC', nom, vu); } };
const src = f => fs.readFileSync(__dirname + '/../appli/' + f, 'utf8'), titres = [...src('ecrans-morceau.js').matchAll(/ajoute\(\d, '([^']+)'/g), ...src('idees.js').matchAll(/ajoute\([^;]*?, '([^']{4,30})', [`']/g)].map(m => m[1]);
for (const z of T.LISTE) ok('technique ' + z.id, X.technique(z.id, z.nom)); ok('titres trouvés', new Set(titres).size > 12, titres); for (const t of new Set(titres)) ok('passage ' + t, X.passage(t));
for (const [k, l] of [...Object.entries(X.TECHNIQUES), ...Object.entries(X.PASSAGES)]) { ok(k + ' 5 champs', l.length === 5 && l.every(x => x.length > 1)); for (const m of l[3].split(' ')) ok(`${k} mot ${m}`, X.MOTS[m]); ok(`${k} cours ${l[4]}`, X.COURS[l[4]]); } for (const [k, l] of Object.entries(X.MOTS)) ok('mot ' + k, l.length === 5 && X.COURS[l[4]]);
console.log(`${n} explications contrôlées. Échecs : ${ko}`); process.exit(ko ? 1 : 0);

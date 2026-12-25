// Écrit appli/mes-donnees.js. Usage : node tools/chants_publics.js DOSSIER_CHANTS [--sans-paroles] [--sortie FICHIER]
// Avec les paroles par défaut (dépôt privé). --sans-paroles garde seulement les accords, pour un dépôt public.
const fs = require('fs'), path = require('path'), M = require('../appli/methode.js'), D = require('../appli/donnees.js');
const docs = {}, dossier = process.argv[2], sansParoles = process.argv.includes('--sans-paroles'), i = process.argv.indexOf('--sortie'), sortie = i > 0 ? process.argv[i + 1] : path.join(__dirname, '../appli/mes-donnees.js');
for (const f of fs.readdirSync(dossier).filter(x => /^chant-.*\.json$/.test(x)).sort()) {
  const c = JSON.parse(fs.readFileSync(path.join(dossier, f), 'utf8'));

  const notes = !sansParoles ? c.notes : c.notes.split('\n').map(l => { const a = [...l.matchAll(/\[([^\]]+)\]/g)].map(m => m[0]); if (a.length) { return a.join(" "); } if (/^(Couplet|Refrain|Pont|Intro)/.test(l)) { return l; } return ''; }).join('\n');
  // maj 1 : la version avec paroles, si elle existe sur l'appareil, gagne toujours.
  docs[f.replace('.json', '')] = D.propre(f.replace('.json', ''), { ...c, maj: 1, notes, parties: M.decouper(notes) });
}
fs.writeFileSync(sortie, `// Chants de départ${sansParoles ? ', sans les paroles' : ', avec les paroles'}. Fait par tools/chants_publics.js.\nwindow.MES_DONNEES = ` + JSON.stringify({ appli: 'touche-piano-v1', docs }, null, 1) + ';\n');
console.log(Object.keys(docs).length, 'chants');

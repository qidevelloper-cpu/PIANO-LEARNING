// Écrit appli/mes-donnees.js pour le dépôt public : accords et passages, sans les paroles. Usage : node tools/chants_publics.js DOSSIER_PRIVE
const fs = require('fs'), path = require('path'), M = require('../appli/methode.js'), D = require('../appli/donnees.js');
const docs = {}, dossier = process.argv[2];
for (const f of fs.readdirSync(dossier).filter(x => /^chant-.*\.json$/.test(x)).sort()) {
  const c = JSON.parse(fs.readFileSync(path.join(dossier, f), 'utf8'));

  const notes = c.notes.split('\n').map(l => { const a = [...l.matchAll(/\[([^\]]+)\]/g)].map(m => m[0]); if (a.length) { return a.join(" "); } if (/^(Couplet|Refrain|Pont|Intro)/.test(l)) { return l; } return ''; }).join('\n');
  // maj 1 : la version avec paroles, si elle existe sur l'appareil, gagne toujours.
  docs[f.replace('.json', '')] = D.propre(f.replace('.json', ''), { ...c, maj: 1, notes, parties: M.decouper(notes) });
}
fs.writeFileSync(path.join(__dirname, '../appli/mes-donnees.js'), "// Chants de départ : accords et passages, sans les paroles. Fait par tools/chants_publics.js.\nwindow.MES_DONNEES = " + JSON.stringify({ appli: 'touche-piano-v1', docs }, null, 1) + ';\n');
console.log(Object.keys(docs).length, 'chants');

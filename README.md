# Piano learning

**Créé par Daniel Noufe**

Appli personnelle pour apprendre le piano en 3 ans : accompagner les chants du culte, avec du classique, du jazz, du reggae et les pentatoniques.

## Installer sur Windows
La première fois, dans PowerShell :
```
git clone https://github.com/qidevelloper-cpu/PIANO-LEARNING.git "$HOME\PIANO-LEARNING"
& "$HOME\PIANO-LEARNING\Installer-Piano-learning.cmd"
```
Ensuite, pour mettre à jour : double-clic sur `Installer-Piano-learning.cmd` dans le dossier `PIANO-LEARNING`. Il récupère la dernière version, puis réinstalle. Tes données restent.

Sans installer : ouvrir `appli/index.html`. Les données restent sur chaque appareil : Parcours, « Garder en fichier » chaque semaine.

## Sur le téléphone
Lien : https://qidevelloper-cpu.github.io/PIANO-LEARNING-APP/ (dépôt public PIANO-LEARNING-APP, sans paroles ni livres).
Après chaque changement : `sh tools/publier_app.sh DOSSIER_DE_PIANO-LEARNING-APP`, puis commit et push dans ce dépôt public.
Pour les paroles et les cours sur le téléphone : télécharger `prive/Mes-donnees-privees.txt`, puis Parcours, Restaurer.

## Fichiers de `appli/`
| Fichier | Rôle |
|---|---|
| `index.html` | Page et styles |
| `app.js` | Écrans et actions |
| `donnees.js` | Chants, révisions, journal, sauvegarde |
| `musique.js` | Tons, accords, gammes, transposition |
| `accords.js` | 384 accords, 1452 positions |
| `cahier.js` | 211 exercices sur le cercle des quintes |
| `methode.js` | Passages, séances guidées, culte, gestes, doigtés |
| `metronome.js` | Métronome et sons |
| `programme.js` | 6 semestres |
| `mes-donnees.js` | Chants de départ avec paroles. Fait par `node tools/chants_publics.js prive/chants` |
| `sw.js`, `manifest.webmanifest` | Installation et mode sans internet |

## Tester
```
node tests/methode.js
node tests/cahier.js
node tests/accords.js
pip install playwright
python3 tests/test.py
```
`test.py` utilise Google Chrome dans `/usr/bin/google-chrome`. 0 échec attendu.

Après chaque changement dans `appli/` : `python3 tools/version.py`. Sinon, les appareils installés gardent l'ancienne version.

## Dossier `prive/` (dépôt privé)
| Dossier | Contenu |
|---|---|
| `prive/chants/` | Chants avec paroles et accords, au format de l'appli |
| `prive/sources/` | Feuilles d'accords d'origine, image de départ du design |
| `prive/livres/` | Livres PDF utilisés pour l'appli |
| `prive/cours/cours.md` | Cours réécrits d'après les livres. `node tools/chants_publics.js prive/chants` les met dans l'appli |
| `prive/Mes-donnees-privees.txt` | Chants avec paroles et cours, à restaurer dans l'appli publique : Parcours, puis Restaurer |

`tools/historique/` garde les scripts lancés une seule fois.

## Règles
- Ce dépôt est privé. S'il redevient public, retirer d'abord `prive/` de tout l'historique.
- Pas de clé ni de mot de passe dans ce dépôt.
- Une ancienne sauvegarde doit toujours s'ouvrir : tout champ passe par `propre()` dans `donnees.js`.
- Mettre à jour le même artifact, car les données y sont liées.
- Tâches : `docs/CAHIER-DE-CHARGE.xlsx`, tenu avec `tools/cahier.py`.

## Sources
Exercices et conseils réécrits d'après Philip Jackson (« Outils visuels pour les musiciens »), Benoît Tournan (« 300 accords de piano »), PlayPopSongs et Chuan C. Chang (« Fondamentaux de la pratique du piano »).

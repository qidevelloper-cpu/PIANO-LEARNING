# Piano learning

**Créé par Daniel Noufe**

Appli personnelle pour apprendre le piano en 3 ans : accompagner les chants du culte, avec du classique, du jazz, du reggae et les pentatoniques.

## Ouvrir l'appli
- Téléphone ou ordinateur : https://qidevelloper-cpu.github.io/PIANO-LEARNING/ puis « Installer » dans le menu du navigateur.
- Sur Windows : `installer/Installer-Piano-learning.cmd`, placé à côté du dossier `appli/`. Il copie l'appli et crée un raccourci.
- Sur tout ordinateur : ouvrir `appli/index.html`. L'appli marche sans internet.
- Les données restent sur chaque appareil. Pour les passer d'un appareil à l'autre : Parcours, puis « Garder en fichier » et « Restaurer ».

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
| `mes-donnees.js` | Chants de départ : accords et passages, sans les paroles |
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
| `prive/Mes-3-chants-avec-paroles.txt` | À restaurer dans l'appli : Parcours, puis Restaurer |
| `prive/Piano-learning-Windows.zip` | Installation Windows du 25/12/2026 |

`tools/historique/` garde les scripts lancés une seule fois.

## Règles
- Ce dépôt est privé. S'il redevient public, retirer d'abord `prive/` de tout l'historique.
- Pas de clé ni de mot de passe dans ce dépôt.
- Une ancienne sauvegarde doit toujours s'ouvrir : tout champ passe par `propre()` dans `donnees.js`.
- Mettre à jour le même artifact, car les données y sont liées.
- Tâches : `docs/CAHIER-DE-CHARGE.xlsx`, tenu avec `tools/cahier.py`.

## Sources
Exercices et conseils réécrits d'après Philip Jackson (« Outils visuels pour les musiciens »), Benoît Tournan (« 300 accords de piano »), PlayPopSongs et Chuan C. Chang (« Fondamentaux de la pratique du piano »).

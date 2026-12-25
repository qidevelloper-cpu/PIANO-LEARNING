# Touche, mon piano

**Créé par Daniel Noufe**

Appli personnelle pour apprendre le piano en 3 ans : accompagner les chants du culte, avec du classique, du jazz, du reggae et les pentatoniques.

## Ouvrir l'appli
- En ligne, privé : https://claude.ai/artifact/FBH78p5c8EaNdA8ByeSh7D
- Sur l'ordinateur : `python3 -m http.server -d appli`, puis http://localhost:8000. Les données restent alors dans ce navigateur.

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

## Tester
```
node tests/methode.js
node tests/cahier.js
node tests/accords.js
pip install playwright
python3 tests/test.py
```
`test.py` utilise Google Chrome dans `/usr/bin/google-chrome`. 0 échec attendu.

## Règles
- Pas de paroles de chants, de livres PDF, de clé ni de mot de passe dans ce dépôt.
- Une ancienne sauvegarde doit toujours s'ouvrir : tout champ passe par `propre()` dans `donnees.js`.
- Mettre à jour le même artifact, car les données y sont liées.
- Tâches : `docs/CAHIER-DE-CHARGE.xlsx`, tenu avec `tools/cahier.py`.

## Sources
Exercices et conseils réécrits d'après Philip Jackson (« Outils visuels pour les musiciens »), Benoît Tournan (« 300 accords de piano »), PlayPopSongs et Chuan C. Chang (« Fondamentaux de la pratique du piano »).

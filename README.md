# Piano learning

**Créé par Daniel Noufe**

Appli personnelle pour apprendre le piano en 3 ans : accompagner les chants du culte, avec du classique, du jazz, du reggae et les pentatoniques.

## Installer sur Windows
La première fois, dans PowerShell :
```
git clone https://github.com/qidevelloper-cpu/PIANO-LEARNING.git "$HOME\PIANO-LEARNING"
& "$HOME\PIANO-LEARNING\Installer-Piano-learning.cmd"
```
Ensuite, l'appli se met à jour toute seule : à chaque ouverture par le raccourci, elle cherche la dernière version dans ce dépôt privé. La nouvelle version s'affiche à l'ouverture suivante. Tes données restent. Sans internet, l'appli s'ouvre normalement.

`installer/Ouvrir-Piano-learning.cmd` ouvre l'appli et la met à jour. `installer/copier.cmd` copie les fichiers. Dans `Installer-Piano-learning.cmd`, ne jamais changer les lignes avant `:copie`.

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
| `idees.js` | Accords de passage, arpèges, phrases pentatoniques, partition d'un passage |
| `ecoute.js` | Reconnaît les notes : micro ou câble USB / MIDI. Le son n'est ni gardé ni envoyé |
| `jeu.js` | Joue une partition à l'heure exacte |
| `ecrans-chant.js` | Écrans d'un chant : progression, accords de passage, écoute du piano |
| `analyse.js` | Son d'une vidéo : changements de musique et accords entendus |
| `explications.js` | Chaque technique et chaque mot : une image simple, puis les vrais mots |
| `ecrans-aide.js` | Accueil, recherche, explications, passages difficiles, mode simple |
| `ecrans-fiche.js`, `faire-pdf.js` | Fiche d'accords d'une vidéo, chant de la liste, PDF |
| `techniques.js` | 49 techniques en 5 niveaux : ce que joue chaque main, les doigts, le rythme |
| `ecrans-idees.js` | Idées par niveau et entraînement en 6 étapes |
| `ecrans-morceau.js` | Idées pour un chant : section, accords, niveaux numérotés, essai à sa place ; et tout le chant |
| `feuille.js` | Transforme le texte d'un PDF en paroles, accords et parties |
| `ecrans-pdf.js` | Ajout d'un chant depuis un PDF |
| `video.js` | Découpe d'une vidéo : parties égales, chapitres, silences, révisions |
| `ecrans-video.js` | Écrans d'une vidéo YouTube ou du téléphone |
| `pdf/` | Lecteur pdf.js 4.10.38 (Mozilla, licence Apache 2.0), chargé au premier PDF |
| `objectifs.js` | Jauges des 61 objectifs, notes à lire, oreille |
| `voix.js` | Lecture à voix haute avec la voix du téléphone |
| `metronome.js` | Métronome et sons |
| `programme.js` | 6 semestres |
| `mes-donnees.js` | Chants de départ avec paroles. Fait par `node tools/chants_publics.js prive/chants` |
| `ecrans-objectifs.js` | Mes objectifs : missions, tâches, sous-tâches, dates et cours |
| `minuteur.js` | Petite horloge, réglage du temps et alarme |
| `doigts.js`, `ecrans-doigts.js` | Hanon 1 à 10, pas à pas (notes et doigtés comparés à l'édition de 1900) |
| `barre.js` | Barre de lecture qui se plie |
| `sw.js`, `manifest.webmanifest` | Installation et mode sans internet |

## Tester
```
node tests/methode.js
node tests/cahier.js
node tests/accords.js
node tests/gammes.js
node tests/objectifs.js
node tests/ton-voix.js
node tests/idees.js
node tests/ecoute.js
node tests/video.js
node tests/degres.js
node tests/techniques.js
pip install playwright
python3 tests/test.py
python3 tests/chant.py
python3 tests/pdf.py
python3 tests/films.py
python3 tests/touches.py
python3 tests/maj.py
python3 tests/buts.py
python3 tests/minuteur.py
python3 tests/doigts.py
node tests/doigts.js
python3 tests/aide.py
node tests/explications.js
python3 tests/idees_ecrans.py
python3 tests/morceau.py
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

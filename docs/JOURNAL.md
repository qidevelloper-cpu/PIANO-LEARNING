# Journal de Piano learning

À lire en premier pour reprendre le travail depuis un autre compte. Le détail des tâches est dans `docs/CAHIER-DE-CHARGE.xlsx`. Ce journal a été écrit le 30/12/2026 d'après l'historique Git, le README et le cahier de charge. Les tests n'ont pas été relancés ce jour-là.

## État au 30/12/2026
- Version en ligne : **1.7** (29/12/2026), commit `9a3e2b0` ici et `2a92e9f` dans `PIANO-LEARNING-APP`.
- Cahier de charge : 107 tâches faites, 18 à vérifier, 6 en cours, 14 à faire.
- **Pause des nouveautés jusqu'au 26 janvier 2027** : voir `docs/REGLE-DES-30-JOURS.md`. Une panne se corrige, une idée se note. Seul Daniel peut lever la règle.

## En cours
- Hanon 11 à 50, séparation des mains, Schmitt, Czerny, Brahms (Hanon 1 à 10 en ligne).
- Programmes des semestres 2 à 6, semaine par semaine.
- Leçon : reste la partition et le suivi des morceaux classiques.
- Examens de semestre guidés.
- But de Daniel : jouer « Quand Il descend » à deux mains, du début à la fin.

## À faire
- Remettre ce dépôt en privé. Seulement avec l'accord de Daniel : c'est lui qui le fait.
- Deux applis sur le même téléphone : la mise à jour de l'une efface la copie hors ligne de l'autre.
- Couper `app.js` en plusieurs fichiers.
- Après la pause : étudier la séparation de la voix et des instruments.

## Daniel doit essayer
- La reconnaissance des touches d'une vidéo (version 1.7) sur son téléphone.
- L'écoute au micro avec son vrai piano, les sons et la voix sur le téléphone.
- L'installation et la mise à jour automatique sur Windows.

## Ce qui a été fait
| Date | Ajout |
|---|---|
| 25/12 | Première version, nouveau nom, mode sans internet, installation Windows et téléphone, cours des livres, journal de piano |
| 26/12 | Accords de la gamme, renversements, jauges des 61 objectifs, voix, ton d'un chant |
| 27/12 | Écoute au micro ou par câble, chant depuis un PDF, vidéo découpée, 49 techniques, idées dans le chant ; versions 1 à 1.3 |
| 28/12 | Mes objectifs (1.4), minuteur (1.5), Hanon 1 à 10 et barre qui se plie (1.6) |
| 29/12 | Touches d'une vidéo, dans les 12 gammes (1.7) |

## Pièges
- Après un changement dans `appli/` : `python3 tools/version.py`, sinon les appareils gardent l'ancienne version.
- Trois endroits à tenir pareils : ce dépôt, `PIANO-LEARNING-APP` (par `tools/publier_app.sh`) et l'artifact Claude.
- Une ancienne sauvegarde doit toujours s'ouvrir : tout champ passe par `propre()` dans `donnees.js`.
- Ne pas changer les lignes avant `:copie` dans `Installer-Piano-learning.cmd`.
- Le README dit que ce dépôt est privé. Le 30/12/2026, il est public.

## À chaque travail
Ajouter ici la date, ce qui a changé, les tests, ce qui est en ligne et la prochaine étape, dans le même commit que le code.

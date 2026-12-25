#!/bin/sh
# Copie l'appli, sans paroles ni livres, vers le dépôt public PIANO-LEARNING-APP qui sert le lien d'installation.
# Usage : sh tools/publier_app.sh DOSSIER_DU_DEPOT_PUBLIC
set -e
D="$1"; R="$(cd "$(dirname "$0")/.." && pwd)"
[ -d "$D/.git" ] || { echo "Donne le dossier du dépôt public PIANO-LEARNING-APP."; exit 1; }
rm -rf "$D/appli"; cp -r "$R/appli" "$D/appli"
# Version publique des chants : accords et passages seulement.
node "$R/tools/chants_publics.js" "$R/prive/chants" --sans-paroles --sortie "$D/appli/mes-donnees.js"
python3 "$R/tools/version.py" --dossier "$D/appli"
cp "$R/index.html" "$D/index.html"; touch "$D/.nojekyll"
cat > "$D/README.md" <<'T'
# Piano learning

**Créé par Daniel Noufe**

Lien d'installation : https://qidevelloper-cpu.github.io/PIANO-LEARNING-APP/

Copie publique de l'appli, faite automatiquement. Le projet complet est dans un dépôt privé.
Tous droits réservés.
T
if grep -rqiE "abandonnes|amour nous environne oh|aveugles voient" "$D/appli"; then echo "Paroles trouvées : copie arrêtée."; exit 1; fi
echo "Copie prête dans $D"

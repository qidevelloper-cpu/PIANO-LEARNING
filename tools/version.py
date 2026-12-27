"""Écrit la version du mode hors ligne d'après le contenu des fichiers. Usage : python3 tools/version.py [--verifier] [--dossier DOSSIER_APPLI]"""
import hashlib, json, re, sys
from pathlib import Path
A = Path(sys.argv[sys.argv.index('--dossier') + 1]) if '--dossier' in sys.argv else Path(__file__).resolve().parent.parent / 'appli'; SW = A / 'sw.js'

def lister(texte): return re.findall(r"'([\w./-]+\.\w+)'", texte.split('FICHIERS')[1].split(']')[0])

def version(fichiers):
    h = hashlib.sha256()
    for f in fichiers: h.update(f.encode()); h.update((A / f).read_bytes())
    return 'piano-' + h.hexdigest()[:10]

t = SW.read_text(encoding='utf-8'); l = lister(t); v = version(l); e = json.dumps({f: hashlib.sha256((A / f).read_bytes()).hexdigest()[:8] for f in l}).replace('"', "'")
if '--verifier' in sys.argv:
    juste = f"VERSION = '{v}'" in t and f'EMPREINTES = {e};' in t; print('version à jour' if juste else 'version périmée : lance python3 tools/version.py'); sys.exit(not juste)
SW.write_text(re.sub(r"EMPREINTES = \{[^}]*\}", f"EMPREINTES = {e}", re.sub(r"VERSION = '[^']*'", f"VERSION = '{v}'", t)), encoding='utf-8'); print(v)

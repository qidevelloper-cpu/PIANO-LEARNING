"""La mise à jour arrive sur un appareil déjà installé. Usage : python3 tests/maj.py"""
import functools, http.server, shutil, subprocess, sys, tempfile, threading
from pathlib import Path
from playwright.sync_api import sync_playwright
R = Path(__file__).resolve().parent.parent; T = Path(tempfile.mkdtemp()); echecs = 0; vus = []
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): vus.append(self.path)
def ok(nom, v, vu=''):
    global echecs; echecs += not v; print('ok ' if v else 'ECHEC', nom, '' if v else vu)
for x in ('A', 'B'): shutil.copytree(R / 'appli', T / x)
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=str(T))); threading.Thread(target=srv.serve_forever, daemon=True).start(); U = f'http://127.0.0.1:{srv.server_port}/'
def version(n, d='A'):
    f = T / d / 'app.js'; s = f.read_text(); i = s.index("const NUMERO = '"); f.write_text(s[:i] + f"const NUMERO = '{n}'" + s[s.index(';', i):]); subprocess.run([sys.executable, str(R / 'tools/version.py'), '--dossier', str(T / d)], check=True, stdout=subprocess.DEVNULL)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome'); c = b.new_context(viewport={'width': 320, 'height': 800}); g = c.new_page(); err = []; g.on('pageerror', lambda e: err.append(str(e))); ev = g.evaluate; pret = lambda: (ev("navigator.serviceWorker.ready.then(()=>1)"), g.wait_for_function("navigator.serviceWorker.controller")); lit = lambda: (g.evaluate("location.hash='#parcours'"), g.wait_for_timeout(200), g.inner_text('main'))[2]
    # Appareil resté sur l'ancien mode hors ligne (avant la version 1.1)
    if len(sys.argv) > 1: shutil.copytree(sys.argv[1], T / 'A', dirs_exist_ok=True)
    g.goto(U + 'A/'); ev("navigator.serviceWorker.ready.then(()=>1)"); g.reload(); g.wait_for_timeout(500); ancien = len(sys.argv) > 1
    if ancien: shutil.copytree(R / 'appli', T / 'A', dirs_exist_ok=True)
    version('X2'); g.reload(); g.wait_for_timeout(2500)
    if not ancien: ok('bandeau proposé', g.locator('#maj').is_visible()); z = g.locator('#maj').bounding_box(); ok('bandeau dans l’écran', z['x'] >= 0 and z['x'] + z['width'] <= 320, z); g.screenshot(path=R / 'captures/maj.png'); g.click('[data-a=majouvrir]'); g.wait_for_timeout(500)
    else: g.close(); g = c.new_page(); g.on('pageerror', lambda e: err.append(str(e))); ev = g.evaluate; g.goto(U + 'A/'); g.wait_for_timeout(400)
    ok('nouvelle version à la réouverture', 'version X2' in lit(), lit()[-300:]); ok('plus de bandeau', not g.locator('#maj').is_visible())
    vus.clear(); version('X3'); g.click('[data-a=majchercher]'); g.wait_for_selector('#maj', state='visible', timeout=8000); ok('bouton chercher', True); ok('seuls les fichiers changés', {x.split('?')[0] for x in vus} == {'/A/sw.js', '/A/app.js'}, vus); g.click('[data-a=majouvrir]'); g.wait_for_timeout(500); ok('version X3', 'version X3' in lit()); g.click('[data-a=majchercher]'); g.wait_for_timeout(400); ok('déjà à jour', 'dernière version' in g.inner_text('#bulle'))
    # Deux installations sur le même site
    h = c.new_page(); h.goto(U + 'B/'); h.evaluate("navigator.serviceWorker.ready.then(()=>1)"); h.wait_for_timeout(1500); h.reload(); h.wait_for_timeout(300); c.set_offline(True); g.reload(); h.reload(); g.wait_for_timeout(400); ok('les deux marchent sans internet', 'version X3' in lit() and 'Que veux-tu faire' in h.inner_text('main').replace('\n', ' ')); ok('aucune erreur', not err, err); b.close()
print('Échecs :', echecs); sys.exit(bool(echecs))

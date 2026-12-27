"""Tests du chant avec ses idées, place par place. Usage : python3 tests/morceau.py"""
import functools, http.server, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright
R = Path(__file__).resolve().parent.parent; cap = R / 'captures'; cap.mkdir(exist_ok=True); echecs = 0
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=str(R / 'appli'))); threading.Thread(target=srv.serve_forever, daemon=True).start(); U = f'http://127.0.0.1:{srv.server_port}/'
def ok(nom, v, vu=''):
    global echecs; echecs += not v; print('ok ' if v else 'ECHEC', nom, '' if v else vu)
CHANT = {'titre': 'Tu es fidèle (essai)', 'type': 'Culte', 'statut': 'En cours', 'ton': 'Sol', 'tempo': 150, 'cree': '2026-12-01', 'notes': 'Intro\n[Do] [Re] [Sol] [Mim]\nCouplet\n[Do]un [Re]deux [Mim]trois [Mim]quatre\nRefrain\n[Do]a [Re]b [Mim]c [Mim]d\nPont\n[Sol]a [Re]b [Do]c [Sol]d [Mim]e [Re]f'}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required']); err = []
    c = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2); c.route('**/mes-donnees.js', lambda r: r.fulfill(content_type='text/javascript', body=''))
    g = c.new_page(); g.on('pageerror', lambda e: err.append(str(e))); g.goto(U); ev = g.evaluate; w = lambda n=130: g.wait_for_timeout(n); m = lambda: g.inner_text('main'); va = lambda x: (ev(f"location.hash='#{x}'"), w()); idees = lambda: ev("Donnees.lire('chant-t').idees"); joue = lambda: ev('Jeu.joue'); jo = lambda: g.locator('.m-joue').get_attribute('data-pl') if g.locator('.m-joue').count() else ''
    ev("c=>Donnees.ecrire('chant-t',{...c,parties:Methode.decouper(c.notes)})", CHANT); ev("(()=>{const n=Metro.note;window.N=[];Metro.note=(...a)=>{N.push(a[0]);n(...a)}})()"); va('chants/atelier/chant-t'); g.click('[data-a=idouvrir]'); w()
    ok('tout le chant à l’écran', g.locator('.m-a').count() == 14 and g.locator('.m-e').count() == 11 and '2 fois' in m() and '#chants/passages/chant-t' in g.url, (g.locator('.m-a').count(), g.locator('.m-e').count())); g.screenshot(path=cap / 'morceau-chant.png')
    # La musique avance d'une ligne à l'autre
    g.click('[data-a=mjouer]'); vus = []
    for _ in range(75):
        x = jo(); (x and (not vus or vus[-1] != x)) and vus.append(x); w(100)
    ok('elle avance dans le chant', vus[:7] == ['a0.0', 'a0.1', 'a0.2', 'a0.3', 'a1.0', 'a1.1', 'a1.2'][:min(7, len(vus))] and len(vus) >= 4, vus); g.click('[data-a=mjouer]'); w(); ok('arrêt', not joue())
    # Entre deux accords
    g.click('[data-pl="e0.0"]'); w(); ok('idée conseillée entre Do et Ré', 'Entre Do' in m() and 'Conseillé' in m() and 'Do♯°7' in m() and '/e0.0' in g.url, m()[:300]); ok('5 niveaux remplis', all(g.click(f'[data-a=mniv][data-v="{k}"]') is None and g.locator('.m-id').count() > 0 for k in range(5))); g.click('[data-a=mniv][data-v="3"]')
    g.click('[data-a=messai] >> nth=0'); w(400); ok('l’idée s’entend à sa place', joue() and 'Tu entends' in m() and 'Do♯' in g.inner_text('[data-pl="e0.0"]')); g.wait_for_function("document.querySelector('.m-joue')?.dataset.pl==='e0.0'", timeout=9000); ok('la place s’allume', True); g.screenshot(path=cap / 'morceau-entre.png', full_page=True)
    ev('window.N=[]'); g.click('[data-a=mautre][data-v="1"]'); w(200); ok('idée suivante sans arrêter', joue()); g.click('[data-a=mavec][data-v="0"]'); w(200); ok('sans idée, sans arrêter', joue()); g.click('[data-a=mavec][data-v="1"]'); g.click('[data-a=mniv][data-v="3"]'); g.click('[data-a=mmettre] >> nth=0'); w(); ok('mise dans le chant', idees()['pa'] and idees()['pa'][0]['a'] == 'Do♯°7' and joue(), idees())
    g.click('[data-a=mfermer]'); w(); ok('retour au chant', g.locator('.m-e.plein').count() == 1 and not joue()); g.click('[data-pl="e0.1"]'); w(); g.click('[data-a=mniv][data-v="3"]'); g.locator('.m-id', has_text='ii V').locator('[data-a=mmettre]').click(); ok('deux accords ajoutés', ' ' in idees()['pa'][1]['a'], idees()['pa'])
    # Sur un accord : la descente rapide, seulement là
    va('chants/passages/chant-t/a0.2'); g.click('[data-a=mniv][data-v="4"]'); g.locator('.m-id', has_text='Descente rapide').locator('[data-a=messai]').click(); w(200); g.click('[data-a=mportee][data-v=ligne]'); ev('window.N=[]'); w(7800); h = ev('Math.max(...N)'); ok('descente rapide entendue dans la ligne', h >= 84, h); g.screenshot(path=cap / 'morceau-accord.png', full_page=True); ev('window.N=[]'); g.click('[data-a=mavec][data-v="0"]'); w(600); ev('window.N=[]'); w(6600); ok('sans idée : plus de descente', ev('Math.max(...N)') < 84 and joue(), ev('Math.max(...N)')); g.click('[data-a=mjouer]')
    g.locator('.m-id', has_text='Descente rapide').locator('[data-a=mmettre]').click(); w(); ok('seulement sur cet accord', idees()['pl'] == [{'s': 'Do Ré Sol Mim', 'i': 2, 'k': 'cascade'}], idees()['pl']); g.click('[data-a=mligne]'); w(); ok('sur toute la ligne', idees()['te'][0]['k'] == 'cascade' and not idees()['pl']); g.locator('.m-id', has_text='Descente rapide').locator('[data-a=mmettre]').click(); w(); ok('retirée d’un seul accord', len(idees()['pl']) == 3 and not idees()['te'], idees())
    # Travailler en 4 paliers
    va('chants/passages/chant-t/a0.0'); g.click('[data-a=mtravail]'); w(); ok('4 paliers', g.locator('[data-a=mpalier]').count() == 4 and 'Palier 1 sur 4' in m()); g.click('[data-a=mjouer]'); w(300); ok('tour 1 sur 5', 'Tour 1 sur 5' in g.inner_text('#m-lecteur')); g.screenshot(path=cap / 'morceau-travail.png', full_page=True); g.wait_for_selector('[data-a=mavis]', timeout=30000); g.click('[data-a=mavis][data-v="1"]'); w(); ok('palier suivant', 'Palier 2 sur 4' in m()); g.click('[data-a=mpalier][data-v="3"]'); w(); g.click('[data-a=mfinir]'); w(); g.go_back(); w(); ok('écran toujours là', 'Tu es fidèle' in m() or 'Façon de jouer' in m())
    g.reload(); w(); va('chants/atelier/chant-t'); ok('gardé, dans la fiche', 'à ta façon' in m()); g.click('[data-jeu=prog]'); w(200); ok('la fiche joue les idées', joue()); g.click('nav [data-v=jour]'); w(); ok('silence en quittant', not joue() and not ev("document.body.classList.contains('mus')"))
    va('chants/idees/chant-t/cascade'); g.click('[data-a=tchant]'); w(); ok('d’une technique au chant', 'Descente rapide' in m() and 'Façon de jouer' in m())
    # Petits et moyens téléphones, accords longs
    ev("Donnees.ecrire('chant-l',{titre:'Un long titre pour voir si tout tient sur la ligne',ton:'Fa♯',notes:'[Do#m7]a [Fa#maj7/La#]b [Ré#m7b5]c [Sol#7sus4]d [La#°7]e',idees:{pl:[{s:'Do♯m7 Fa♯maj7/La♯ Ré♯m7b5 Sol♯7sus4 La♯°7',i:0,k:'trille'}]}})"); mal = []
    boite = "[document.documentElement.scrollWidth-innerWidth,[...document.querySelectorAll('main button')].filter(x=>x.offsetParent&&(x.getBoundingClientRect().height<43.5||x.getBoundingClientRect().width<36)).map(x=>x.outerHTML.slice(0,70)),[...document.querySelectorAll('main .b,main .m-a,main .m-e,main .m-niv button,main .seg button,.m-bt button')].filter(x=>x.scrollWidth>x.clientWidth+1).map(x=>x.innerText),[...document.querySelectorAll('main *')].filter(x=>!x.children.length&&x.textContent.trim()&&x.offsetParent&&!x.closest('svg')&&parseFloat(getComputedStyle(x).fontSize)<14).map(x=>x.textContent.slice(0,20))]"
    for l in (320, 390):
        g.set_viewport_size({'width': l, 'height': 800})
        for ch in ('chant-t', 'chant-l'):
            for x in ('', '/a0.0', '/e0.0', '/e0.2', '/a0.1'):
                va(f'chants/passages/{ch}{x}')
                for k in (range(5) if x else [0]):
                    x and g.click(f'[data-a=mniv][data-v="{k}"]'); z = ev(boite); (z[0] > 0 or z[1] or z[2] or z[3]) and mal.append((l, ch, x, k, z))
    ok('rien ne déborde', not mal, (len(mal), mal[:3])); ok('aucune erreur dans la page', not err, err[:4]); b.close()
print('Échecs :', echecs); sys.exit(bool(echecs))

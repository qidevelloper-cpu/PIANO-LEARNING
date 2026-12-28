"""Mes doigts : Hanon pas à pas, écoute au câble, barre qui se plie. Usage : python3 tests/doigts.py"""
import functools, http.server, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright
R = Path(__file__).resolve().parent.parent; cap = R / 'captures'; cap.mkdir(exist_ok=True); echecs = 0
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=str(R / 'appli'))); threading.Thread(target=srv.serve_forever, daemon=True).start(); U = f'http://127.0.0.1:{srv.server_port}/'
def ok(nom, v, vu=''):
    global echecs; echecs += not v; print('ok ' if v else 'ECHEC', nom, '' if v else vu)
MIDI = "window.IN={id:'a',name:'Piano test',state:'connected'};navigator.requestMIDIAccess=async()=>({inputs:new Map([['a',IN]])});window.touche=(...l)=>{for(const m of l)IN.onmidimessage({data:[0x90,m,80]})};window.lache=(...l)=>{for(const m of l)IN.onmidimessage({data:[0x80,m,0]})}"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required']); err = []; c = b.new_context(viewport={'width': 390, 'height': 780}, device_scale_factor=2); g = c.new_page(); g.on('pageerror', lambda e: err.append(str(e))); g.add_init_script(MIDI); g.goto(U); ev = g.evaluate
    w = lambda n=150: g.wait_for_timeout(n); m = lambda: g.inner_text('main'); ph = lambda n: g.screenshot(path=cap / f'doigts-{n}.png', full_page=True); va = lambda x: (ev(f"location.hash='#{x}'"), w(250)); X = lambda n=1: ev(f'Donnees.doigts()[{n}]'); clic = lambda a, v=None: g.click(f'[data-a={a}]' + (f'[data-v="{v}"]' if v is not None else ''))
    g.click('.a-carte:has-text("Mes doigts")'); w(); ok('liste des 10', g.locator('.h-ex').count() == 10 and '#jour/doigts' in g.url); ph('liste'); clic('houvrir', 1); w(); ok('expliqué la première fois', 'C’est quoi, Hanon' in m() and g.locator('svg.h-dessin').count() == 1); ph('quoi'); clic('hcompris'); w(); ok('poser la main', 'Pose ta main droite' in m() and '#jour/doigts/1' in g.url); ph('poser'); clic('hpose'); w()
    lire = lambda: g.inner_text('.h-gros'); ok('une note, un doigt', lire() == '1' and 'pouce, sur Do' in m(), m()[:200]); vus = []
    for _ in range(8): vus.append(lire()); clic('hsuivante')
    ok('doigts dans l’ordre', ''.join(vus) == '12345432', vus); w(); ok('retiens le dessin', 'Retiens le dessin' in m() and g.locator('.x-lecteur').is_visible()); ph('dessin')
    # Barre : à volonté, puis toute seule
    clic('barre', 1); ok('pliée à volonté', not g.locator('.x-lecteur').is_visible() and g.locator('#mini-barre button').count() == 4); g.screenshot(path=cap / 'doigts-pliee.png'); g.click('#mini-barre .o'); ok('ouverte à volonté', g.locator('.x-lecteur').is_visible())
    clic('hjouer'); w(1500); ok('le dessin suit la musique', ev('Jeu.joue') and 'Dessin 1' in m()); ok('pas pliée tout de suite', g.locator('.x-lecteur').is_visible()); w(3600); ok('pliée toute seule', not g.locator('.x-lecteur').is_visible() and g.locator('#mini-barre').is_visible()); g.click('[data-a=barreboucle]'); w(); ok('boucle depuis les icônes', g.get_attribute('[data-a=barreboucle]', 'aria-pressed') == 'false'); g.click('[data-a=barrelire]'); w(500); ok('arrêt depuis les icônes, barre rouverte', not ev('Jeu.joue') and g.locator('.x-lecteur').is_visible()); u = ev("(a=>a[0].bottom<=a[1].top+1)(['.plier','.x-lecteur .m-tete2 button:last-child'].map(s=>document.querySelector(s).getBoundingClientRect()))"); ok('la flèche ne couvre pas le +', u); clic('hboucle')
    clic('hbien'); w(); ok('étape main gauche', X()['e'] == 2 and 'Pose ta main gauche' in m(), X()); clic('hpose'); w(); vus = []
    for _ in range(8): vus.append(lire()); clic('hsuivante')
    ok('doigts de la gauche', ''.join(vus) == '54321234', vus); clic('hbien'); w(); ok('deux mains montrées', 'Pose les deux mains' in m() and g.locator('.h-dessin circle').count() == 10); ph('deux-poser'); clic('hpose'); w(); clic('hsuivante'); w(); ok('un doigt par main', g.locator('.h-gros').all_inner_texts() == ['4', '2'], m()[:200]); ph('deux-jouer')
    # Le câble : il faut la note aux deux mains
    clic('hecoute', 'midi'); w(300); ok('câble branché', 'Je t’écoute' in m()); ev('touche(52)'); w(300); ok('une seule main ne suffit pas', 'Note 2 sur 8' in m()); ev('touche(40)'); w(300); ok('les deux mains : on avance', 'Note 3 sur 8' in m(), m()[-300:]); w(300); ok('une seule fois', 'Note 3 sur 8' in m()); ev('lache(52,40)'); w(200); ev('touche(55,43)'); w(300); ok('fausse note : on attend', 'Note 3 sur 8' in m()); ev('lache(55,43)'); w(150); ev('touche(53,41)'); w(300); ok('bonne note', 'Note 4 sur 8' in m())
    # C'est dur
    clic('hdur'); w(); g.screenshot(path=cap / 'doigts-dur.png'); clic('hremede', 'note'); w(); ok('deux notes seulement', 'Note 1 sur 2' in m()); clic('hsuivante'); clic('hsuivante'); w(); ok('puis trois', 'Note 1 sur 3' in m()); clic('hdur'); clic('hremede', 'faibles'); w(); ok('jeu des doigts 4 et 5', lire() == '4' and 'sur Fa' in m(), m()[:300]); clic('hsuivante'); ok('doigt 5 sur Sol', lire() == '5' and 'sur Sol' in m())
    # Vitesse : trois fois propre
    clic('hetape', 4); w(); ok('vitesse de départ', 'Tu es à 20' in m() and g.inner_text('#h-bpm') == '20'); [clic('hbien') for _ in range(3)]; w(); ok('trois fois propre : 30', X()['v'] == 30 and X()['b'] == 0 and X()['e'] < 5, X()); [clic('hbien') for _ in range(12)]; w(); ok('à 60 : acquis', X()['e'] == 5 and X()['v'] == 72, X()); ph('vite'); clic('hmarche'); ok('redescendre', X()['v'] == 60)
    clic('hjouer'); w(1600); ok('4 notes par clic', ev('Jeu.joue')); g.click('nav [data-v=metronome]'); w(300); ok('écran quitté : tout s’arrête', not ev('Jeu.joue') and not ev('Ecoute.etat.actif') and g.locator('#mini-barre').is_hidden()); g.go_back(); w(300); ok('retour au même exercice', 'Hanon nº 1' in m()); av = X(); g.reload(); w(300); ok('gardé', X() == av and 'Hanon nº 1' in m()); ok('données abîmées corrigées', ev("(x=>x[1].v===20&&x[1].e===5&&!('a' in x))(Donnees.propre('doigts',{ex:{1:{e:99,v:7},a:{e:1}}}).ex)"))
    clic('hliste'); w(); ok('liste à jour', '1 sur 10' in m().replace('\n', ' ') and 'Commencer : Hanon nº 2' in m(), m()[:300]); va('jour/doigts/7'); ok('adresse directe', 'Hanon nº 7' in m()); va('jour/doigts/99'); ok('numéro inconnu', 'Mes doigts' in m())
    mal = []; Z = "s=>{const z=document.querySelector(s);return [document.documentElement.scrollWidth-innerWidth,[...z.querySelectorAll('button')].filter(x=>x.offsetParent&&(x.getBoundingClientRect().height<43.5||x.scrollWidth>x.clientWidth+1)).map(x=>x.textContent)]}"
    for l in (320, 390):
        g.set_viewport_size({'width': l, 'height': 700})
        for n in (1, 2, 6, 10):
            va(f'jour/doigts/{n}')
            for e in range(5): clic('hetape', e); w(60); z = ev(Z, 'body'); (z[0] > 0 or z[1]) and mal.append((l, n, e, z)); e in (2, 3) and (clic('hpose'), w(60), (lambda z: (z[0] > 0 or z[1]) and mal.append((l, n, e, 'note', z)))(ev(Z, 'body')))
        va('jour/doigts/2'); clic('hetape', 3); ph(f'deux-mains-{l}')
    ok('rien ne déborde', not mal, mal[:4]); ok('aucune erreur dans la page', not err, err[:3]); b.close()
print('Échecs :', echecs); sys.exit(bool(echecs))

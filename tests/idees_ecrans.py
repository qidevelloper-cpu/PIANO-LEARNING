"""Tests des degrés, des idées par niveau et de l'entraînement. Usage : python3 tests/idees_ecrans.py"""
import functools, http.server, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright
R = Path(__file__).resolve().parent.parent; cap = R / 'captures'; cap.mkdir(exist_ok=True); echecs = 0
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=str(R / 'appli'))); threading.Thread(target=srv.serve_forever, daemon=True).start(); U = f'http://127.0.0.1:{srv.server_port}/'
def ok(nom, v, vu=''):
    global echecs; echecs += not v; print('ok ' if v else 'ECHEC', nom, '' if v else vu)
MIDI = (R / 'tests/chant.py').read_text().split('MIDI = """')[1].split('"""')[0]
CHANT = {'titre': 'Chant test', 'type': 'Culte', 'statut': 'En cours', 'ton': 'Sol', 'tempo': 160, 'temps': 4, 'cree': '2026-12-01', 'notes': 'Intro\n[Do] [Re] [Sol] [Mim]\nCouplet\n[Do]un [La7]deux [Re]trois [Sol]quatre'}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required']); err = []
    c = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2); c.route('**/mes-donnees.js', lambda r: r.fulfill(content_type='text/javascript', body='')); c.add_init_script(MIDI)
    g = c.new_page(); g.on('pageerror', lambda e: err.append(str(e))); g.goto(U); ev = g.evaluate; w = lambda n=130: g.wait_for_timeout(n); m = lambda: g.inner_text('main'); va = lambda x: (ev(f"location.hash='#{x}'"), w()); dg = lambda s: g.locator(s + ' .dg').all_inner_texts()
    ev("c=>Donnees.ecrire('chant-t',{...c,parties:Methode.decouper(c.notes)})", CHANT); ev("window.SONS=[];const j0=Jeu.lancer;0")
    # Degrés
    va('chants/atelier/chant-t'); ok('degrés du passage', dg('.suite')[:4] == ['IV', 'V', 'I', 'vi'] and dg('.puces')[:4] == ['IV', 'V', 'I', 'vi'], dg('.suite')); g.screenshot(path=cap / 'degres-chant.png', full_page=True)
    va('chants'); g.locator('.ouvrir').first.click(); w(); t = dg('.grille'); ok('degrés dans les paroles', t == ['IV', 'V', 'I', 'vi', 'IV', 'V7/V', 'V', 'I'], t); g.locator('.grille').scroll_into_view_if_needed(); g.screenshot(path=cap / 'degres-paroles.png'); g.click('#boite [data-a=demi][data-v="1"]'); w(); ok('autre ton, mêmes degrés', dg('.grille') == t and 'Do♯' in g.inner_text('.grille') or 'Ré♭' in g.inner_text('.grille'), g.inner_text('.grille')); g.keyboard.press('Escape')
    va('cercle/dico/fiche'); ok('fiche : ses degrés', 'Son degré' in m() and 'IV' in m()); ev("Donnees.ecrire('chant-s',{titre:'Sans ton',notes:'[Lam]a [Rém]b [Mi7]c [Lam]d'})"); va('chants/idees/chant-s'); ok('ton trouvé, mineur', 'La mineur' in m(), m()[:120])
    # Niveaux
    va('chants/idees/chant-t'); ok('5 niveaux', g.locator('.t-niv').count() == 5 and '1. Simple' in m() and '5. Professionnel' in m()); g.screenshot(path=cap / 'idees-niveaux.png', full_page=True); g.click('[data-a=tniveau][data-v="0"]'); w(); ok('8 idées simples', g.locator('[data-a=tvoir]').count() == 8 and '/n1' in g.url); g.screenshot(path=cap / 'idees-liste.png', full_page=True); g.go_back(); w(); ok('retour aux niveaux', g.locator('.t-niv').count() == 5)
    # Une idée : les deux mains, l'écoute
    va('chants/idees/chant-t/calme'); s = m(); ok('deux mains', 'Main gauche' in s and 'Main droite' in s and dg('.puces') == ['IV', 'V', 'I', 'vi'], s[:300]); ok('tableau', g.locator('.t-tab span').all_inner_texts()[1:] == ['Droite', 'Do Mi Sol', 'tenu', 'tenu', 'tenu', 'Gauche', 'Do', 'Sol', 'Do', 'Sol'], g.locator('.t-tab span').all_inner_texts()); ok('doigts sur les touches', g.locator('.cn text').all_text_contents()[:6].count('5') == 1)
    g.click('[data-a=tjouer][data-v=G]'); w(700); ok('gauche seule', ev('Jeu.joue') and 'Main droite' not in g.inner_text('#t-vue') and g.locator('.t-tab .ici').count() == 1, g.inner_text('#t-vue')[:200]); g.click('[data-a=tjouer][data-v=G]'); w(); ok('arrêt', not ev('Jeu.joue'))
    g.click('[data-a=tvit][data-v="0"]'); g.click('[data-a=tjouer][data-v=tout]'); w(2100); a = g.locator('.puces [aria-pressed=true]').inner_text(); ok('passage : l’accord change', a.startswith('Ré'), a); g.screenshot(path=cap / 'idee-joue.png', full_page=True); g.click('nav [data-v=jour]'); w(); ok('silence en quittant', not ev('Jeu.joue'))
    va('chants/idees/chant-t/calme'); g.click('[data-a=tgarder]'); w(); ok('gardée', ev("Donnees.lire('chant-t').idees.te[0].k") == 'calme'); va('chants/atelier/chant-t'); ok('dans la fiche', 'Mes idées gardées' in m() and 'Arpège calme' in m()); g.click('[data-jeu=prog]'); w(300); ok('le chant joue avec l’idée', ev('Jeu.joue')); g.click('[data-jeu=prog]'); g.click('[data-a=ptout][data-v="1"]'); g.click('[data-jeu=prog]'); w(300); ok('tout le chant aussi', ev('Jeu.joue')); g.click('[data-jeu=prog]'); g.click('[data-a=idvoir]'); w(); ok('rouvrir l’idée', 'Arpège calme' in m() and 'Gardé ✓' in m())
    # Entraînement avec l'appli
    g.click('[data-a=tentrainer]'); w(); ok('6 étapes', g.locator('.lb [data-a=tetape]').count() == 6 and '/calme-t' in g.url); g.screenshot(path=cap / 'idee-etapes.png', full_page=True); g.click('.b.large[data-a=tetape]'); w(); ok('étape 1', 'Étape 1 sur 6' in m() and 'Seul' not in m().split('Étape 1')[1][:80]); [g.click('[data-a=tbpm][data-v="4"]') for _ in range(22)]; g.click('[data-a=tlancer]'); w(400); ok('elle joue', ev('Jeu.joue')); g.wait_for_selector('[data-a=tavis]', timeout=30000); g.click('[data-a=tavis][data-v=bien]'); w(); ok('étape 2, main gauche', 'Étape 2 sur 6' in m() and 'Main droite' not in g.inner_text('#t-vue').replace('Droite', '') and ev('Donnees.techniques().calme.n') == 1); g.click('[data-a=tlancer]'); w(2500); g.screenshot(path=cap / 'idee-avec.png', full_page=True); g.click('[data-a=tlancer]')
    # Seul, au câble
    g.click('[data-a=tmode][data-v=seul]'); w(); ok('choix de l’écoute', 'Avec le micro' in m()); g.click('[data-a=tsource][data-v=midi]'); w(); ok('il écoute', 'Je t’écoute' in m(), m()[:200])
    def touche(l, s=110): ev('l=>joue("a",l)', l); w(s); ev('l=>lache("a",l)', l); w(110)
    touche([36]); ok('une touche ne suffit pas', g.locator('.puces .ici').inner_text().startswith('Do')); ev('joue("a",[42])'); w(); ok('faute dite', 'Tu as joué Fa♯' in m() and 'Il faut : Sol' in m(), m()); g.screenshot(path=cap / 'idee-seul.png', full_page=True); ev('lache("a",[42])'); w(); touche([43]); ok('accord suivant', g.locator('.puces .ici').inner_text().startswith('Ré'), g.locator('.puces .ici').inner_text())
    for x in ([38], [45], [43], [38], [40], [47], [36], [43], [38], [45], [43], [38], [40], [47]): touche(x)
    w(); ok('main gauche réussie, étape 3', 'Étape 3 sur 6' in m() and ev('Donnees.techniques().calme.n') == 2, m()[:200])
    for _ in range(3): touche([61]); g.click('[data-a=tsauter]'); w()
    g.click('[data-a=tquitter]'); w(); ok('écoute coupée', ev('Ecoute.etat.type') == ''); g.reload(); w(); ok('place gardée', 'Continuer : main droite seule' in m(), m()[-300:])
    ev("Donnees.noterTechnique('calme',{...Donnees.techniques().calme,n:5})"); va('chants/idees/chant-t'); va('chants/idees/chant-t/calme-t'); g.click('.b.large[data-a=tetape]'); w(); ok('étape 6 : 8 accords enchaînés', g.locator('.puces button').count() == 8, g.locator('.puces button').count()); [g.click('[data-a=tbpm][data-v="4"]') for _ in range(10)]; ev("(()=>{const l=Jeu.lancer;Jeu.lancer=(p,b,s,f)=>{Jeu.lancer=l;s(p.pas.length-1);f()}})()"); g.click('[data-a=tlancer]'); w(); g.click('[data-a=tavis][data-v=bien]'); w(); ok('bilan', 'Idée réussie' in m() and 'séance' in m() and ev('Donnees.techniques().calme.n') == 6, m()[:300]); g.screenshot(path=cap / 'idee-bilan.png', full_page=True)
    ev("Donnees.noterTechnique('calme',{...Donnees.techniques().calme,revoir:'2020-01-01'})"); va('jour'); ok('dans la séance', 'Idées à revoir' in m()); g.click('[data-a=trevoir]'); w(); ok('reprise', 'Étape 5 sur 6' in m())
    va('chants/passages/chant-t'); ok('accords de passage, deux mains', 'Main gauche' in m() and 'Main droite' in m() and 'Do IV'.replace(' ', '') in m().replace(' ', '').replace('\n', '')); g.click('[data-a=iessai] >> nth=1'); w(); ok('essai joué', ev('Jeu.joue')); g.screenshot(path=cap / 'idees-paires.png', full_page=True); g.click('[data-a=idouvrir]'); w(); ok('retour aux idées', g.locator('.t-niv').count() == 5)
    s = ev("""()=>{Donnees.importer(JSON.stringify({appli:'touche-piano-v1',docs:{'chant-z':{maj:9e15,titre:'z',notes:'[Do]a [<b>x]b',ton:'<b>',idees:{te:[{s:'Do',k:'<img>'},{s:'Do',k:'inconnu'},null]}},techniques:{maj:9e15,ex:{'<b>':{n:3},trille:{n:99,c:'x',revoir:'z',s:5}}}}}));return [Donnees.lire('chant-z').idees.te,Donnees.techniques()]}"""); ok('données sales', s[0] == [{'s': 'Do', 'k': 'inconnu'}] and s[1] == {'trille': {'n': 6, 'fois': 0, 'revoir': '', 'c': '', 's': ''}}, s); va('chants/atelier/chant-z'); ok('idée inconnue sans plantage', 'z' in m()); g.click('[data-a=pjouer]'); w(200); g.click('[data-jeu=prog]') if ev('Jeu.joue') else None
    # Toutes les idées, petit et moyen téléphone
    mal = []; boite = "[document.documentElement.scrollWidth-innerWidth,[...document.querySelectorAll('main button,main select')].filter(x=>x.offsetParent&&x.getBoundingClientRect().height<43.5).map(x=>x.outerHTML.slice(0,70)),[...document.querySelectorAll('main .b,main .puces>*,main .t-tab span,main .seg button,main .t-trois button,main .suite-l span')].filter(x=>x.scrollWidth>x.clientWidth+1).map(x=>x.textContent.slice(0,30)),[...document.querySelectorAll('main *')].filter(x=>!x.children.length&&x.textContent.trim()&&x.offsetParent&&!x.closest('svg')&&parseFloat(getComputedStyle(x).fontSize)<14).map(x=>x.textContent.slice(0,20))]"
    def voir(n):
        z = ev(boite); (z[0] > 0 or z[1] or z[2] or z[3]) and mal.append((n, z))
    ev("Donnees.ecrire('chant-l',{titre:'Long titre pour voir si ça tient bien sur une ligne',ton:'Fa♯',tempo:72,temps:4,notes:'[Do#m7]a [Fa#maj7]b [Ré#m7b5]c [Sol#7sus4]d [La#°7]e'})")
    ids = ev('Techniques.LISTE.map(x=>x.id)')
    for l in (320, 390):
        g.set_viewport_size({'width': l, 'height': 800})
        for ch in ('chant-t', 'chant-l'):
            va(f'chants/idees/{ch}'); voir((l, ch, 'niveaux'))
            for k in range(1, 6): va(f'chants/idees/{ch}/n{k}'); voir((l, ch, k))
            for i in ids:
                ev(f"location.hash='#chants/idees/{ch}/{i}'"); w(25); voir((l, ch, i))
                if l == 320: g.click('[data-a=taccord] >> nth=-1'); voir((l, ch, i, 'fin'))
            va(f'chants/idees/{ch}/trille-t'); voir((l, ch, 'étapes')); g.click('[data-a=tetape] >> nth=3'); w(); voir((l, ch, 'étape')); va(f'chants/passages/{ch}'); voir((l, ch, 'paires')); va(f'chants/atelier/{ch}'); voir((l, ch, 'atelier'))
    ok('rien ne déborde', not mal, (len(mal), mal[::max(1, len(mal) // 6)])); ok('aucune erreur dans la page', not err, err[:5]); b.close()
print('Échecs :', echecs); sys.exit(bool(echecs))

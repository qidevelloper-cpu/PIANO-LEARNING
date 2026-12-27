"""Tests d'un chant : progression, idées, écoute au micro et au câble. Usage : python3 tests/chant.py"""
import functools, http.server, math, struct, sys, tempfile, threading, wave
from pathlib import Path
from playwright.sync_api import sync_playwright
R = Path(__file__).resolve().parent.parent; cap = R / 'captures'; cap.mkdir(exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=str(R / 'appli'))); threading.Thread(target=srv.serve_forever, daemon=True).start()
U = f'http://127.0.0.1:{srv.server_port}/'; echecs = 0
def ok(nom, v, vu=''):
    global echecs; echecs += not v; print('ok ' if v else 'ECHEC', nom, '' if v else vu)
# Faux piano pour le micro : Do, Fa, Lam, 2,4 s chacun, en boucle.
F = 44100; son = tempfile.NamedTemporaryFile(suffix='.wav', delete=False).name
def accord(notes, s=2.4):
    n = int(F * s); l = [0.0] * n
    for m in notes:
        f = 440 * 2 ** ((m - 69) / 12)
        for k in range(1, 7):
            w = 2 * math.pi * f * k / F; a = .09 / k ** 1.2
            for i in range(n): l[i] += a * math.sin(w * i) * math.exp(-i / F * (.7 + .25 * k)) * min(1, i / 300) * min(1, (n - i) / 2000)
    return l
with wave.open(son, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(F); w.writeframes(b''.join(struct.pack('<h', int(max(-1, min(1, x)) * 32000)) for a in ([48, 60, 64, 67], [41, 60, 65, 69], [45, 60, 64, 69]) for x in accord(a)))
CHANT = {'titre': 'Chant test', 'type': 'Chant du culte', 'statut': 'En cours', 'ton': 'Do', 'tempo': 120, 'cree': '2026-12-01', 'notes': 'Couplet\n[Do]un [Fa]deux [Lam]trois\nRefrain\n[Do]a [Sol]b [Rém]c [Do]d'}
MIDI = """(()=>{const mk=(id,name)=>({id,name,state:'connected',onmidimessage:null});window.P={a:mk('a','Yamaha P-45'),b:mk('b','Casio CT')};const A={inputs:new Map([['a',P.a]]),onstatechange:null};window.ACC=A;
window.joue=(id,l)=>{for(const m of l)P[id].onmidimessage?.({data:[0x90,m,80]})};window.lache=(id,l)=>{for(const m of l)P[id].onmidimessage?.({data:[0x80,m,0]})};window.branche=(id,oui)=>{if(oui)A.inputs.set(id,P[id]);else A.inputs.delete(id);A.onstatechange?.()};navigator.requestMIDIAccess=async()=>A})()"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required', '--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream', f'--use-file-for-fake-audio-capture={son}'])
    err = []
    def page(l=390, init='', **k):
        c = b.new_context(viewport={'width': l, 'height': 844}, device_scale_factor=2, **k); c.route('**/mes-donnees.js', lambda r: r.fulfill(content_type='text/javascript', body='')); init and c.add_init_script(init)
        g = c.new_page(); g.on('pageerror', lambda e: err.append(str(e))); g.goto(U); g.evaluate("c=>Donnees.ecrire('chant-t',{...c,parties:Methode.decouper(c.notes)})", CHANT); return g
    g = page(); ev = g.evaluate; t = lambda n=120: g.wait_for_timeout(n); main = lambda: g.inner_text('main'); va = lambda x: (ev(f"location.hash='#{x}'"), t())
    ev("window.NOTES=[];const n0=Metro.note;0"); joue = lambda: ev('Jeu.joue'); lit = lambda x: ev(f"Donnees.lire('chant-t').{x}")
    # Progression
    va('chants/atelier/chant-t'); ok('trois cartes', all(x in main() for x in ('Écouter la progression', "L'appli t'écoute", 'Idées pour ce chant')))
    g.click('[data-jeu=prog]'); t(300); ok('le passage se joue', joue() and g.inner_text('[data-jeu=prog]') == 'Arrêter' and 'Do' in g.inner_text('#j-vue')); t(2100); ok('accord allumé', g.locator('.joue-ici').all_inner_texts() == ['Fa'], g.locator('.joue-ici').all_inner_texts())
    g.screenshot(path=cap / 'chant-progression.png', full_page=True); g.wait_for_function('!Jeu.joue', timeout=9000); ok('arrêt à la fin', g.inner_text('[data-jeu=prog]') == 'Écouter')
    g.click('[data-a=ptout][data-v="1"]'); g.click('[data-jeu=prog]'); t(200); ok('tout le chant se joue', joue()); g.click('nav [data-v=jour]'); t(); ok('silence en quittant', not joue()); va('chants/atelier/chant-t')
    g.click('[data-jeu=prog]'); ev('Metro.demarrer()'); t(); ok('le métronome coupe la progression', not joue()); ev('Metro.arreter()'); g.click('[data-a=ptempo][data-v="4"]'); g.select_option('#p-temps', '2'); ok('tempo et durée gardés', lit('tempo') == 124 and lit('temps') == 2); g.select_option('#p-temps', '4')
    va('chants'); g.click('.ouvrir'); t(); g.click('[data-jeu=boite]'); t(300); ok('accords joués dans les paroles', joue() and g.locator('.grille .joue-ici').inner_text().strip().startswith('Do')); g.screenshot(path=cap / 'chant-feuille.png')
    g.click('#boite [data-a=demi][data-v="1"]'); g.keyboard.press('Escape'); t(); ok('fermer arrête le son', not joue())
    # Idées
    va('chants/atelier/chant-t'); g.click('[data-a=idouvrir]'); t(); ok('page des idées', 'Do › Fa' in main() and '#chants/idees/chant-t' in g.url and g.locator('[data-a=igarde]').count() >= 2)
    noms = g.locator('.chemin').all_inner_texts(); ok('Do7 proposé vers Fa', any('Do7' in x for x in noms), noms)
    for m in ('sans', 'avec', 'chant'): g.click(f'[data-a=iessai][data-v="0 {m}"]'); t(150); ok('essai ' + m, joue() and g.locator('.joue-ici').all_inner_texts() == ['Do'], g.locator('.joue-ici').all_inner_texts())
    g.screenshot(path=cap / 'idees-passage.png', full_page=True); g.click('[data-a=igarde] >> nth=0'); t(); ok('idée gardée', len(lit('idees.pa')) == 1 and 'Gardé' in g.locator('[data-a=igarde]').first.inner_text()); a = lit('idees.pa[0].a')
    g.click('[data-jeu=avec]'); t(300); ok('compare avec', joue()); g.click('[data-jeu=avec]'); ok('compare arrête', not joue())
    g.click('[data-a=ionglet][data-v=arpege]'); t(); g.click('[data-a=iarp] >> nth=0'); t(200); ok('arpège joué', joue()); g.screenshot(path=cap / 'idees-arpeges.png', full_page=True); g.click('[data-a=igardearp][data-v=calme]'); g.click('[data-a=igardearp][data-v=monte]'); ok('arpèges gardés, un par main', lit('idees.g') == 'calme' and lit('idees.d') == 'monte')
    g.click('[data-a=ionglet][data-v=penta]'); t(); ok('5 notes de Do', 'Do, Ré, Mi, Sol, La' in main()); g.click('[data-a=iphrasec] >> nth=0'); t(200); ok('phrase dans le passage', joue()); g.click('[data-a=igardeph] >> nth=0'); g.screenshot(path=cap / 'idees-penta.png', full_page=True); ok('phrase gardée', len(lit('idees.ph')) == 1)
    g.reload(); t(); ok('idées gardées après rechargement', lit('idees.pa[0].a') == a and lit('idees.g') == 'calme'); g.click('[data-a=chretour]'); t(); ok('liste des idées', 'Mes idées gardées' in main() and a in main()); g.click('[data-a=pavec][data-v="0"]'); ok('version simple', g.locator('.puces .idee').count() == 0); g.click('[data-a=pavec][data-v="1"]'); ok('version avec idées', g.locator('.puces .idee').count() == 1); g.screenshot(path=cap / 'chant-idees-gardees.png', full_page=True)
    s = ev("""()=>{const t=JSON.stringify({appli:'touche-piano-v1',docs:{'chant-z':{maj:9e15,titre:'z',temps:'x',idees:{pa:[{s:'Do',i:0,a:'<img src=x>'},{s:'Do',i:-4,a:'Do7'},null],g:'monte',ph:[{s:'Do',f:'x'}]},ecoute:{j:'zz'}}}});Donnees.importer(t);return Donnees.lire('chant-z')}"""); ok('données sales filtrées', s['temps'] == 4 and s['idees'] == {'pa': [{'s': 'Do', 'i': 0, 'a': 'Do7'}], 'g': '', 'd': '', 'ph': []} and s['ecoute'] is None, s); ev("Donnees.supprimer('chant-z')")
    # Micro : le faux piano joue Do, Fa, Lam en boucle
    va('chants/atelier/chant-t'); g.click('[data-a=ecouvrir]'); t(); ok('choix du micro ou du câble', 'Avec le micro' in main() and 'câble USB' in main()); g.screenshot(path=cap / 'ecoute-choix.png', full_page=True)
    g.click('[data-a=lmicro]'); t(500); ok('essai de départ', 'Essai avec ton piano' in main() or 'Essai 2' in main(), main()[:80]); g.screenshot(path=cap / 'ecoute-essai.png', full_page=True); g.wait_for_function("document.querySelector('[data-a=lcommencer]')", timeout=30000); ok('3 accords reconnus au micro', ev('Donnees.reglages().essai'))
    g.screenshot(path=cap / 'ecoute-pret.png', full_page=True); g.click('[data-a=lcommencer]'); g.wait_for_function("document.querySelector('[data-a=lrejouer]')", timeout=45000); s = main(); ok('passage reconnu au micro', '3 sur 3' in s or '2 sur 3' in s, s[:300]); ok('dernière écoute gardée', lit('ecoute.n') == 3)
    g.click('[data-a=lrejouer]'); t(300); ev('window.FL=Ecoute.etat.type'); g.click('nav [data-v=jour]'); t(); ok('micro coupé en quittant', ev('Ecoute.etat.type') == '' and ev('FL') == 'micro')
    # Refus du micro
    r = page(init="navigator.mediaDevices.getUserMedia=async()=>{throw new DOMException('x','NotAllowedError')}"); r.evaluate("location.hash='#chants/ecoute/chant-t'"); r.click('[data-a=lmicro]'); r.wait_for_timeout(100); ok('refus expliqué', 'Le micro est refusé' in r.inner_text('[role=alert]'))
    r = page(init="delete Navigator.prototype.requestMIDIAccess"); r.evaluate("location.hash='#chants/ecoute/chant-t'"); r.click('[data-a=lmidi]'); r.wait_for_timeout(100); ok('câble absent : expliqué', 'Chrome sur Android' in r.inner_text('[role=alert]'))
    # Câble, avec deux pianos
    m = page(init=MIDI); me = m.evaluate; w = lambda n=130: m.wait_for_timeout(n); mm = lambda: m.inner_text('main')
    def frappe(l, id='a', s=450): me('([i,l])=>joue(i,l)', [id, l]); w(s); me('([i,l])=>lache(i,l)', [id, l]); w(250)
    me("branche('a',false)"); me("location.hash='#chants/ecoute/chant-t'"); m.click('[data-a=lmidi]'); w(); ok('aucun piano : aide', 'Aucun piano trouvé' in mm()); me("branche('a',true)"); w(); ok('piano branché ensuite : reconnu', 'Yamaha P-45' in mm() and m.locator('[data-a=lcommencer]').count() == 1, mm()[:200])
    me("branche('b',true)"); w(); ok('deux pianos au choix', m.locator('#l-piano option').count() == 3); m.select_option('#l-piano', 'b'); w(); ok('piano changé', 'Casio CT' in mm()); m.screenshot(path=cap / 'ecoute-pianos.png', full_page=True); m.click('[data-a=lcommencer]'); w()
    frappe([48, 60, 64, 67], 'a'); ok('l’autre piano est ignoré', '1 sur 3' in mm()); frappe([48, 60, 64, 67], 'b'); ok('le piano choisi est écouté', '2 sur 3' in mm(), mm()[:200])
    me("joue('b',[41,60,64,69])"); w(700); ok('touche en trop nommée', 'Une touche en trop : Mi' in mm(), mm()); me("lache('b',[41,60,64,69])"); w(200); me("joue('b',[60,64,69])"); w(700); s = mm(); ok('faute précise : Mi au lieu de Fa', 'Mi au lieu de Fa' in s, s); m.screenshot(path=cap / 'ecoute-faute.png', full_page=True); me("lache('b',[60,64,69])"); frappe([41, 60, 65, 69], 'b')
    me("branche('b',false)"); w(); ok('piano débranché : le reste continue avec l’autre', 'sur 3' in mm(), mm()[:200]); frappe([45, 60, 64, 69], 'a'); s = mm(); ok('bilan', '2 sur 3' in s and 'Mi au lieu de Fa' in s and 'Do vers Fa' in s, s[:400]); m.screenshot(path=cap / 'ecoute-bilan.png', full_page=True)
    m.click('[data-a=lpaire]'); w()
    for i in range(5): frappe([60, 64, 67], s=300); frappe([60, 65, 69], s=300)
    ok('deux accords, 5 fois', '10 sur 10' in mm(), mm()[:200]); m.click('[data-a=lautre]'); w(); m.click('[data-a=lmode][data-v=tempo]'); m.select_option('#l-passage', '0'); m.click('[data-a=lcommencer]'); w(300); ok('décompte', 'Prépare-toi' in mm()); w(1850)
    frappe([60, 64, 67], s=300); m.screenshot(path=cap / 'ecoute-tempo.png', full_page=True); w(2600); frappe([60, 65, 69], s=300); m.wait_for_function("document.querySelector('[data-a=lrejouer]')", timeout=9000); s = mm(); ok('au tempo : à temps, en retard, pas entendu', all(x in s for x in ('Juste, à temps', 'en retard', 'Pas entendu')), s); ok('rejouer plus lentement', 'Rejouer à 112' in s, s[-300:])
    m.click('[data-a=chretour]'); w(); m.click('[data-a=idouvrir]'); w(); m.click('[data-a=ionglet][data-v=arpege]'); m.click('[data-a=ecouvrir]'); w(); m.click('[data-a=lmidi]'); w(); m.click('[data-a=lmode][data-v=attend]'); m.click('[data-a=lcommencer]'); w()
    for x in (48, 55, 60, 64): frappe([x], s=120)
    ok('arpège reconnu note par note', '2 sur 3' in mm(), mm()[:300]); me("branche('a',false)"); w(); ok('tout débranché : expliqué', 'Aucun piano trouvé' in mm())
    # Chaque écran, petit et moyen téléphone
    mal = []; boite = "[document.documentElement.scrollWidth-innerWidth,[...document.querySelectorAll('main button,main select')].filter(x=>x.offsetParent&&x.getBoundingClientRect().height<43.5).map(x=>x.textContent.slice(0,20)),[...document.querySelectorAll('main .b,main .puces>*,main .suite-l span,main .seg button')].filter(x=>x.scrollWidth>x.clientWidth+1).map(x=>x.textContent.slice(0,30)),[...document.querySelectorAll('main *')].filter(x=>x.children.length===0&&x.textContent.trim()&&x.offsetParent&&!x.closest('svg')&&parseFloat(getComputedStyle(x).fontSize)<14).map(x=>x.textContent.slice(0,20))]"
    def voir(x, nom):
        d = x.evaluate(boite); (d[0] > 0 or d[1] or d[2] or d[3]) and mal.append((nom, d))
    for l in (320, 390):
        x = page(l, MIDI); x.evaluate("Donnees.ecrire('chant-t',{...Donnees.lire('chant-t'),titre:'Un titre de chant vraiment très long pour voir',notes:'[Do#m7/Sol#]a [Sib7sus4]b [Mibmaj7]c [Fa#m7b5]d [Lab]e [Do#m7]f',parties:[]})")
        for v in ('atelier', 'idees', 'ecoute'):
            x.evaluate(f"location.hash='#chants/{v}/chant-t'"); x.wait_for_timeout(100); voir(x, f'{l} {v}')
            if v == 'idees':
                for i in range(5): x.click(f'[data-a=ipaire][data-v="{i}"]'); voir(x, f'{l} paire {i}'); x.click('[data-a=igarde] >> nth=0')
                for o in ('arpege', 'penta'):
                    x.click(f'[data-a=ionglet][data-v={o}]'); voir(x, f'{l} {o}')
        x.click('[data-a=lmidi]'); x.wait_for_timeout(100); voir(x, f'{l} pret'); x.click('[data-a=lcommencer]'); x.wait_for_timeout(100); voir(x, f'{l} jeu'); x.evaluate("joue('a',[60,61])"); x.wait_for_timeout(700); voir(x, f'{l} faute')
        for _ in range(6): x.click('[data-a=lsauter]')
        voir(x, f'{l} bilan'); x.evaluate("location.hash='#chants/atelier/chant-t'"); x.wait_for_timeout(100); voir(x, f'{l} atelier gardé')
    ok('rien ne déborde', not mal, mal[:6]); ok('aucune erreur dans la page', not err, err); b.close()
print('Échecs :', echecs); sys.exit(bool(echecs))

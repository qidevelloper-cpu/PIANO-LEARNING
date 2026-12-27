"""Tests de l'ajout d'un chant depuis un PDF. Usage : python3 tests/pdf.py"""
import functools, http.server, sys, tempfile, threading
from pathlib import Path
from playwright.sync_api import sync_playwright
R = Path(__file__).resolve().parent.parent; cap = R / 'captures'; cap.mkdir(exist_ok=True); T = Path(tempfile.mkdtemp()); echecs = 0
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=str(R / 'appli'))); threading.Thread(target=srv.serve_forever, daemon=True).start(); U = f'http://127.0.0.1:{srv.server_port}/'
def ok(nom, v, vu=''):
    global echecs; echecs += not v; print('ok ' if v else 'ECHEC', nom, '' if v else vu)
# Feuilles d'essai aux paroles inventées. « c » place un accord au-dessus de la syllabe, comme les sites de chants.
c = lambda a: f'<span style="position:relative"><b style="position:absolute;left:0;top:-1.05em;color:red;white-space:nowrap">{a}</b></span>'
S = '<style>body{font:15px Arial;line-height:2.3}h1{font-size:24px;line-height:1.2}h3{font-size:15px}pre{font:14px "DejaVu Sans Mono",monospace;line-height:1.25}</style>'
COUP = f"<h3>Couplet 1</h3>{c('Do')}Le matin se lève sur la {c('Sol')}ville<br>{c('Lam')}Et mon coeur chante avec {c('Fa')}toi<br>Sans accord cette ligne reste<h3>Refrain</h3>{c('Fa')}Chante, chante en{c('Sol7')}core<br>{c('Do/Mi')}Chante, chante plus {c('Fa')}fort"
F = {'arial': S + '<h1>Le matin de la ville</h1><p>Ton : Do</p>' + COUP + '<footer style="font-size:9px">Imprimer cette page</footer>',
     'mono': S + '<h1>Song of the River (G)</h1><pre>[Verse 1]\nG        D         Em\nRiver of morning, carry\n    C\nme home\n\n[Chorus]\nC   G   | D | x2\nRiver, river, run</pre>',
     'crochets': S + '<h1>Petite lumière</h1><p>Couplet</p><p>[Ré]Petite lumière [La]brille ce soir<br>[Sim]Petite lumière [Sol]dans le noir</p>',
     'colonnes': S + f"<h1>Deux rives</h1><div style='display:flex;gap:60px;font-size:12px'><div style='width:260px'><h3>Couplet 1</h3>{c('Do')}Une rive au {c('Fa')}sud<br>{c('Sol')}Une rive au {c('Do')}nord<br>{c('Lam')}Le pont est {c('Fa')}là<br>{c('Sol')}Le pont est {c('Do')}fort</div><div style='width:260px'><h3>Couplet 2</h3>{c('Rém')}Un pas puis {c('Sol')}deux<br>{c('Do')}Le vent est {c('Lam')}doux<br>{c('Rém')}Un pas puis {c('Sol')}trois<br>{c('Do')}Il vient vers {c('Do')}nous<br>{c('Rém')}Un pas en{c('Sol')}fin</div></div>",
     'sans': S + '<h1>Lettre</h1><p>Bonjour à tous, ceci est une lettre.</p>', 'photo': '<div style="width:300px;height:300px;background:linear-gradient(red,blue)"></div>'}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required']); f = b.new_page()
    for n, x in F.items(): f.set_content('<meta charset=utf-8>' + x); f.pdf(path=T / f'{n}.pdf', format='A4', print_background=True)
    (T / 'faux.pdf').write_bytes(b'pas un pdf'); err = []
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2); ctx.route('**/mes-donnees.js*', lambda r: r.fulfill(content_type='text/javascript', body='')); g = ctx.new_page(); g.on('pageerror', lambda e: err.append(str(e))); g.goto(U); ev = g.evaluate; bo = lambda: g.inner_text('#boite')
    ok('pdf.js pas chargé au départ', not ev("performance.getEntriesByType('resource').some(r=>r.name.includes('/pdf/'))")); ev("location.hash='#chants'"); g.wait_for_timeout(150)
    def donne(*l):
        if g.locator('#boite[open]').count(): g.keyboard.press('Escape')
        with g.expect_file_chooser() as fc: g.click('main [data-a=pdfchoisir]')
        fc.value.set_files([str(x) if isinstance(x, Path) else str(T / f'{x}.pdf') for x in l]); g.wait_for_selector('#fpdf, #boite [role=alert]', timeout=20000)
    v = lambda s: g.input_value(s)
    donne('arial'); n = v('#p-notes'); ok('titre et ton', v('#p-titre') == 'Le matin de la ville' and v('#p-ton') == 'Do', (v('#p-titre'), v('#p-ton')))
    ok('accords sur la bonne syllabe', all(x in n for x in ('[Do]Le matin se lève sur la [Sol]ville', '[Lam]Et mon', 'avec [Fa]toi', 'Chante, chante en[Sol7]core', '[Do/Mi]Chante')), n); ok('ligne sans accord gardée, bas de page ôté', 'Sans accord cette ligne reste' in n and 'Imprimer' not in n, n); ok('2 passages', '2 passages' in bo(), bo()[:300])
    g.screenshot(path=cap / 'pdf-trouve.png'); g.click('#fpdf [type=submit]'); g.wait_for_timeout(200); ok('chant ouvert, prêt à écouter', 'Écouter les accords' in bo() and ev('Donnees.chants()[0].parties.length') == 2); g.click('[data-jeu=boite]'); g.wait_for_timeout(250); ok('les accords se jouent', ev('Jeu.joue')); g.keyboard.press('Escape')
    ok('rien d’envoyé dehors', ev("performance.getEntriesByType('resource').every(r=>r.name.startsWith(location.origin))"))
    donne('mono'); n = v('#p-notes'); ok('accords anglais, police fixe', v('#p-titre') == 'Song of the River' and '[G]River of [D]morning, [Em]carry' in n and 'me [C]home' in n and '|' not in n and 'x2' not in n, (v('#p-titre'), n))
    donne('crochets'); n = v('#p-notes'); ok('accords entre crochets', '[Ré]Petite lumière [La]brille' in n and '1 passage' in bo(), n)
    donne('colonnes'); n = v('#p-notes'); ok('deux colonnes', n.index('nord') < n.index('Un pas') and 'Une rive au [Fa]sud' in n and '[Rém]Un pas puis [Sol]deux' in n, n)
    for x, m in (('sans', 'pas d’accords'), ('photo', 'photo'), ('faux', 'pas un PDF')): donne(x); ok('message : ' + x, m in bo(), bo())
    # Même chant : les progrès restent
    ev("Donnees.noterPartie(Donnees.chants()[0].id,0,{e:4})"); donne('arial'); ok('chant déjà présent', 'est déjà dans ta liste' in bo()); g.screenshot(path=cap / 'pdf-deja.png'); g.click('#fpdf [type=submit]'); g.wait_for_timeout(150); ok('remplacé, progrès gardés', ev('Donnees.chants().length') == 1 and ev('Donnees.chants()[0].parties[0].e') == 4, ev('JSON.stringify(Donnees.chants()[0].parties)'))
    donne('mono', 'photo', 'crochets'); ok('plusieurs PDF', 'PDF 1 sur 3' in bo()); g.click('#fpdf summary'); g.fill('#p-notes', '[Do]un [Zz]deux'); g.locator('#p-notes').dispatch_event('change'); ok('aperçu refait', '1 passage' in bo()); g.fill('#p-notes', '[Do]un [Fa]deux'); g.click('#fpdf [type=submit]'); ok('le raté est dit', 'PDF non lu' in bo() and 'PDF 2 sur 3' in bo()); g.click('[data-a=pdfpasser]'); g.click('#fpdf [type=submit]'); g.wait_for_timeout(150); ok('3 chants en tout', ev('Donnees.chants().length') == 3)
    # Les 3 vrais PDF de Daniel, s'ils sont là
    vrais = sorted((R / 'prive/sources').glob('*.[pP][dD][fF]')) if (R / 'prive/sources').exists() else []
    if vrais:
        donne(*vrais)
        for t, nb in (('Quand Il descend', 1), ('Ton amour', 3), ('Tu es fidèle', 6)): ok('vrai PDF : ' + t, v('#p-titre').startswith(t) and v('#p-ton') == 'Sol' and f'{nb} passage' in bo(), (v('#p-titre'), bo()[:200])); t[0] == 'T' and t[1] == 'u' and g.screenshot(path=cap / 'pdf-vrai.png'); g.click('#fpdf [type=submit]')
        g.wait_for_timeout(150); ok('3 chants d’un coup', ev('Donnees.chants().length') == 6)
    g.set_viewport_size({'width': 320, 'height': 700}); g.keyboard.press('Escape'); donne('arial'); ok('petit téléphone', ev("(d=>d.scrollWidth<=d.clientWidth&&[...d.querySelectorAll('button,select')].every(x=>!x.offsetParent||x.getBoundingClientRect().height>43.5))(document.querySelector('#boite'))")); g.keyboard.press('Escape'); ok('liste : rien ne déborde', ev('document.documentElement.scrollWidth<=innerWidth')); g.screenshot(path=cap / 'pdf-liste.png')
    # Hors ligne, après un premier PDF
    g.wait_for_timeout(300); g.reload(); ev('navigator.serviceWorker?.ready.then(()=>1)'); g.reload(); g.wait_for_timeout(300); donne('arial'); g.keyboard.press('Escape'); ctx.set_offline(True); g.reload(); g.wait_for_timeout(300); donne('crochets'); ok('PDF lu hors ligne', v('#p-titre') == 'Petite lumière', bo()[:200])
    ok('aucune erreur dans la page', not err, err); b.close()
print('Échecs :', echecs); sys.exit(bool(echecs))

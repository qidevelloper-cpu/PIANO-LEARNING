"""Captures des écrans avec les vraies polices. Usage : python3 tests/captures.py DOSSIER_POLICES DOSSIER_SORTIE"""
import functools, http.server, threading, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
R = Path(__file__).resolve().parent.parent; P = Path(sys.argv[1]); S = Path(sys.argv[2]); S.mkdir(parents=True, exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=str(R / 'appli'))); threading.Thread(target=srv.serve_forever, daemon=True).start()
U = f'http://127.0.0.1:{srv.server_port}/'
CSS = "".join(f"@font-face{{font-family:'{n}';src:url({U}police/{f});{x}}}" for n, f, x in [('Archivo', 'archivo-latin-standard-normal.woff2', 'font-weight:100 900;font-stretch:62% 125%'), ('Caveat Brush', 'caveat-brush-latin-400-normal.woff2', '')])
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome'); g = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2).new_page()
    g.route('**/css2*', lambda r: r.fulfill(content_type='text/css', body=CSS)); g.route('**/police/*', lambda r: r.fulfill(path=next(P.rglob(r.request.url.split('/')[-1]))))
    g.goto(U)
    g.evaluate("""()=>{const j=Donnees.jour(),a=(t,x)=>{const id=Donnees.nouvelId('chant-');Donnees.ecrire(id,{titre:t,cree:j,...x});return id};
      a('À toi la gloire',{ton:'Do',lien:'https://example.org/a',statut:'En cours',revoir:j,vu:j,fois:2});a('Menuet en sol, Petzold',{type:'Classique',ton:'Sol',statut:'En cours',revoir:Donnees.plus(j,3)});a('Grand Dieu, nous te bénissons',{ton:'Fa',statut:'Su',revoir:Donnees.plus(j,9)});a('Blues en do',{type:'Jazz',ton:'Do',lien:'https://example.org/b'});a('Rythme reggae lent',{type:'Reggae',ton:'La',mineur:true});
      Donnees.cocher('ton0-0',true);Donnees.cocher('ton0-1',true);Donnees.cocher('ton1-0',true);Donnees.noter('theorie',10,true)}""")
    for v in ['jour', 'chants', 'cercle', 'metronome', 'parcours']:
        g.click(f'nav [data-v={v}]'); g.wait_for_timeout(300); g.screenshot(path=S / f'{v}.png')
    g.click('nav [data-v=cercle]'); g.evaluate("scrollTo(0,420)"); g.wait_for_timeout(100); g.screenshot(path=S / 'cercle2.png')
    g.click('nav [data-v=chants]'); g.locator('.ouvrir').first.click(); g.wait_for_timeout(200); g.screenshot(path=S / 'fiche.png'); g.keyboard.press('Escape')
    g.click('nav [data-v=jour]'); g.locator('[data-a=aller][data-v=theorie]').click()
    g.evaluate("""()=>{Cahier.TOUS.slice(0,34).forEach((e,i)=>{Donnees.noterExo(e.cle,true);if(i<22)Donnees.noterExo(e.cle,true)})}""")
    g.click('nav [data-v=cercle]'); g.screenshot(path=S / 'cahier.png', full_page=False)
    for k, nom in (('9-1', 'exo251'), ('10-22', 'exoblues'), ('11maj-10', 'exoorigine')):
        g.evaluate("k=>{document.querySelector('[data-a=famille][data-v=\"'+Cahier.PAR[k].f.id+'\"]').click()}", k); g.click(f'[data-a=exo][data-v="{k}"]')
        if nom == 'exo251': g.screenshot(path=S / 'question.png')
        for r in g.evaluate('k=>Cahier.poser(k).rep', k): g.locator(f'[data-a=point][data-v="{r}"]').click(position={'x': 26, 'y': 26}, force=True)
        g.click('[data-a=valider]'); g.evaluate('scrollTo(0,0)'); g.wait_for_timeout(150); g.screenshot(path=S / f'{nom}.png', full_page=True); g.click('[data-a=kretour]'); g.click('[data-a=kretour]')
    g.click('[data-a=onglet][data-v=dico]'); g.evaluate("()=>{Accords.TOUTES.slice(0,60).forEach((c,i)=>{Donnees.noterExo(c,true,undefined,'dico');if(i<48)Donnees.noterExo(c,true,undefined,'dico')})}")
    g.click('[data-a=dgenre][data-v="9"]'); g.click('[data-a=dnote][data-v="7"]'); g.click('[data-a=dpos][data-v="1"]'); g.evaluate('scrollTo(0,0)'); g.wait_for_timeout(100); g.screenshot(path=S / 'dico.png', full_page=True)
    g.click('[data-a=defiun]'); g.click('[data-a=touche][data-v="55"]', position={'x': 9, 'y': 110}, force=True); g.screenshot(path=S / 'defi.png')
    for m in (59, 62, 65, 69): g.locator(f'[data-a=touche][data-v="{m}"]').dispatch_event('click')
    g.click('[data-a=dvalider]'); g.evaluate('scrollTo(0,0)'); g.wait_for_timeout(100); g.screenshot(path=S / 'defi-ok.png', full_page=True); g.click('[data-a=dsuivant]'); g.screenshot(path=S / 'defi-droite.png'); [g.locator(f'[data-a=touche][data-v="{m}"]').dispatch_event('click') for m in (71, 74, 77, 81)]; g.click('[data-a=dvalider]'); g.evaluate('scrollTo(0,0)'); g.wait_for_timeout(100); g.screenshot(path=S / 'droite-ok.png', full_page=True); g.click('[data-a=dquitter]'); g.click('[data-a=onglet][data-v=cahier]')
    g.click('[data-a=dquitter]') if g.locator('[data-a=dquitter]').count() else None
    g.evaluate("""()=>{const c=Donnees.chants().find(x=>x.titre.includes('gloire'));Donnees.ecrire(c.id,{...c,tempo:80,parties:[['Couplet : À toi la gloire',2,0,7],['Ô Ressuscité',1,0,5],['Refrain : à toi la victoire',2,1,3],['Pour l’éternité',1,0,1],['Pont : brillant de lumière',1,0,0]].map(([n,x,d,e])=>({n,x,d,e,v:''}))});Donnees.ecrire('culte',{date:Donnees.plus(Donnees.jour(),3),ids:[c.id]});Donnees.noterGeste('accord-d',60);Donnees.noterGeste('accord-g',60)}""")
    g.click('nav [data-v=jour]'); g.screenshot(path=S / 'm-jour.png')
    g.click('nav [data-v=chants]'); g.locator('.ouvrir', has_text='gloire').click(); g.click('#boite [data-a=atelier]'); g.screenshot(path=S / 'm-atelier.png', full_page=True); g.click('[data-a=guider]'); g.screenshot(path=S / 'm-guide.png'); g.click('[data-a=quitterguide]'); g.click('[data-a=sous][data-v=liste]')
    for o in ['culte', 'gestes', 'methode']: g.click(f'[data-a=sous][data-v={o}]'); g.screenshot(path=S / f'm-{o}.png', full_page=o != 'methode')
    g.click('nav [data-v=cercle]'); g.click('[data-a=onglet][data-v=gammes]'); g.select_option('#s-gamme', 'majeure'); g.click('[data-a=doigts][data-v=D]'); g.locator('.cercle [data-a=ton][data-v="9"]').click(position={'x': 20, 'y': 20}, force=True); g.evaluate('scrollTo(0,330)'); g.screenshot(path=S / 'm-doigts.png'); g.click('[data-a=onglet][data-v=cahier]')
    g.set_viewport_size({'width': 320, 'height': 700}); g.click('[data-a=serie]'); print('320 px, débord :', g.evaluate('document.documentElement.scrollWidth-innerWidth')); g.screenshot(path=S / 'petit.png'); b.close()

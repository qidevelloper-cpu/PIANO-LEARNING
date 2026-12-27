"""Tests de l'appli piano : théorie, révision, sécurité, écrans. Usage : python3 tests/test.py"""
import functools, http.server, threading, sys, json
from pathlib import Path
from playwright.sync_api import sync_playwright
R = Path(__file__).resolve().parent.parent
cap = R / 'captures'; cap.mkdir(exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=str(R / 'appli')))
threading.Thread(target=srv.serve_forever, daemon=True).start()
echecs = 0
def ok(nom, v, vu=''):
    global echecs
    if not v: echecs += 1
    print('ok ' if v else 'ECHEC', nom, '' if v else vu)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    c = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2); g = c.new_page(); g.route('**/fonts.g*', lambda r: r.abort())
    # Les tests partent d'une liste vide, sauf ceux des données de départ.
    c.route('**/mes-donnees.js*', lambda r: r.fulfill(content_type='text/javascript', body=''))
    err = []; g.on('pageerror', lambda e: err.append(str(e)))
    U = f'http://127.0.0.1:{srv.server_port}/'; g.goto(U + '#jour/seance'); ev = g.evaluate
    # Théorie
    noms = ev("Musique.TONS.map(t=>t.nom).join(' ')"); ok('ordre du cercle', noms == 'Do Sol Ré La Mi Si Fa♯ Ré♭ La♭ Mi♭ Si♭ Fa', noms)
    ok('quintes justes', ev("Musique.TONS.every((t,i,a)=>(a[(i+1)%12].pc-t.pc+12)%12===7)"))
    ok('7 notes, 7 lettres', ev("Musique.TONS.every(t=>new Set([0,1,2,3,4,5,6].map(d=>Musique.degre(t,d).l)).size===7&&[0,1,2,3,4,5,6].every(d=>Math.abs(Musique.degre(t,d).a)<2))"))
    s = ev("Musique.suite(Musique.TONS[2],Musique.PROGRESSIONS[1]).map(a=>a.nom+':'+a.notes.map(n=>n.nom)).join(' ')"); ok('I V vi IV en ré', s == 'Ré:Ré,Fa♯,La La:La,Do♯,Mi Sim:Si,Ré,Fa♯ Sol:Sol,Si,Ré', s)
    s = ev("Musique.suite(Musique.TONS[9],Musique.PROGRESSIONS.find(p=>p.id==='jazz')).map(a=>a.nom).join(' ')"); ok('ii V I en mi bémol', s == 'Fam7 Si♭7 Mi♭maj7 Mi♭maj7', s)
    ok('positions montantes, sur le clavier', ev("Musique.TONS.every(t=>[0,1,2,3,4,5,6].every(d=>Object.keys(Musique.QUALITES).filter(q=>q!=='m46').every(q=>{const a=Musique.accord(t,d,q);return a.notes.every((_,k)=>{const p=Musique.position(a,k);return p[0].midi%12===a.notes[k].pc&&p.every((n,i)=>n.midi>=53&&n.midi<=79&&(!i||n.midi>p[i-1].midi))})})))"))
    ok('enchaînement doux toujours trouvé', ev("Musique.TONS.every(t=>Musique.PROGRESSIONS.every(p=>{let v=null;return Musique.suite(t,p,true).every(a=>{const x=v?Musique.plusProche(a,v):{p:Musique.position(a,0)};v=x&&x.p;return !!v})}))"))
    ok('gammes sur le clavier', ev("Musique.TONS.every(t=>Object.keys(Musique.GAMMES).every(g=>Musique.gamme(t,g).every((n,i,a)=>n.midi<=79&&(!i||n.midi>a[i-1].midi))))"))
    s = ev("Musique.gamme(Musique.TONS[0],'blues').map(n=>n.nom).join(' ')"); ok('blues de do', s == 'Do Mi♭ Fa Sol♭ Sol Si♭ Do', s)
    s = ev("[Musique.transposer('Do',2,false),Musique.transposer('Lam7/Sol',1,true),Musique.transposer('Sib',2,false),Musique.transposer('F#m',-1,false),Musique.transposer('Sol7',5,false)].join(' ')"); ok('transposition', s == 'Ré Si♭m7/La♭ Do Fam Do7', s)
    # Révision
    ok('dates', ev("Donnees.plus('2028-02-28',2)==='2028-03-01'&&Donnees.ecart('2026-12-30','2027-01-02')===3"))
    s = ev("""(()=>{Donnees.ecrire('chant-t',{titre:'T'});const r=['bien','bien','difficile','bien','oublie','bien'].map(a=>Donnees.reviser('chant-t',a,'2027-01-01').revoir.slice(8));Donnees.ecrire('chant-t',{...Donnees.lire('chant-t'),frequence:14});r.push(Donnees.reviser('chant-t','bien','2027-01-01').revoir.slice(8));return r.join(' ')})()"""); ok('révision espacée', s == '04 08 08 15 02 04 15', s)
    ev("Donnees.supprimer('chant-t')"); ok('suppression', ev("Donnees.chants().length") == 0)
    # Sécurité
    ok('liens dangereux refusés', ev("['javascript:alert(1)','data:text/html,x','','pas un lien'].every(x=>Donnees.lien(x)==='')&&Donnees.lien('https://youtu.be/abc')==='https://youtu.be/abc'"))
    sale = json.dumps({'appli': 'touche-piano-v1', 'docs': {'chant-x': {'maj': 9, 'titre': '<img src=x onerror=window.pirate=1>', 'notes': '[<img src=x onerror=window.pirate=1>]a', 'lien': 'javascript:alert(1)', 'type': '<b>', 'revoir': '<b>'}, '__proto__': {'maj': 1}, 'mauvais id': {'maj': 1}, 'rythme-a': {'maj': 1, 'nom': '<img src=x onerror=window.pirate=1>', 'metro': {'bpm': 'x', 'accents': 'zz', 'son': '<b>'}}}})
    ok('import filtré', ev("t=>Donnees.importer(t)", sale) == 2 and ev("Donnees.importer('{}')") == -1)
    for v in ['chants', 'metronome', 'jour']: g.click(f'nav [data-v={v}]')
    g.click('nav [data-v=chants]'); g.click('.ouvrir'); g.wait_for_timeout(200); g.keyboard.press('Escape'); g.click('nav [data-v=metronome]'); g.click('[data-a=mien]'); g.wait_for_timeout(100)
    ok('aucun code injecté', ev("window.pirate") is None); ok('réglage sale borné', ev("Metro.r.bpm") == 72 and ev("Metro.r.son") == 'bois')
    ev("localStorage.clear()"); g.goto('about:blank'); g.goto(U + '#jour/seance')
    # Parcours réel
    g.click('nav [data-v=chants]'); g.click('[data-a=nouveau]'); g.fill('#f-titre', 'À toi la gloire'); g.fill('#f-lien', 'pas');
    ev("document.querySelector('#fchant').noValidate=true"); g.click('#fchant [type=submit]'); ok('mauvais lien signalé', 'https' in g.inner_text('#f-err'))
    g.fill('#f-lien', 'https://www.youtube.com/watch?v=exemple'); g.select_option('#f-ton', 'Do'); g.fill('#f-notes', "[Do]À toi la gloire,\n[Sol]ô Ressuscité !\n[Do]À toi la victoire\n[Sol7]pour l'éterni[Do]té !"); g.click('#fchant [type=submit]')
    g.click('[data-a=coller]'); g.fill('#c-texte', '1. Menuet en sol https://youtu.be/menuet\n- Prélude en do\n10 000 raisons\nÀ retirer'); s = g.locator('#c-apercu').inner_text(); ok('liste collée lue', 'Menuet en sol' in s and '10 000 raisons' in s and '1.' not in s, s)
    g.locator('#c-apercu input').nth(3).uncheck(); g.screenshot(path=cap / 'coller.png'); g.click('#fcolle [type=submit]'); ok('4 titres', ev("Donnees.chants().length") == 4)
    g.locator('.chant', has_text='Menuet').locator('input').check(); ok('coché = su', ev("Donnees.chants().find(c=>c.titre.startsWith('Menuet')).statut") == 'Su'); g.wait_for_timeout(3400); g.screenshot(path=cap / 'chants.png')
    g.locator('.ouvrir', has_text='gloire').click(); g.click('[data-a=demi][data-v="1"]'); g.click('[data-a=demi][data-v="1"]'); s = g.inner_text('.grille'); ok('ton changé', 'Ré' in s and 'La7' in s, s); g.screenshot(path=cap / 'chant.png')
    g.click('[data-a=avis][data-v=bien]'); ok('prochaine révision', 'dans 3 jours' in g.inner_text('#bulle'))
    (g.wait_for_timeout(200), g.reload()); ok('données gardées après rechargement', ev("Donnees.chants().length") == 4)
    g.locator('.ouvrir', has_text='Prélude').click(); g.click('[data-a=supprimer]'); g.click('[data-a=annuler]'); ok('annuler la suppression', ev("Donnees.chants().length") == 4)
    # Cercle et métronome
    ev("Metro.regler({bpm:240,decompte:false})"); g.click('nav [data-v=cercle]'); g.wait_for_timeout(3300); g.screenshot(path=cap / 'cercle.png', full_page=True)
    ev("window.notes=[];window.mes=[];Metro.sur('mesure',e=>mes.push(e.t));0"); g.select_option('#s-change', 'quinte'); g.click('[data-a=jouer]'); g.wait_for_timeout(4700); s = g.inner_html('.cercle'); ok('ton suivant après le tour', 'aria-pressed="true" aria-label="Sol' in s); g.click('[data-a=jouer]')
    e = ev("mes.slice(1).map((t,i)=>t-mes[i])"); ok('mesures régulières au millième', len(e) > 3 and all(abs(x - 1) < .001 for x in e), e)
    ev("mes.length=0;Metro.regler({bpm:120,temps:2,sous:2,swing:66,accel:true,accelPas:20,accelMesures:1,accelBut:180});Metro.demarrer()"); g.wait_for_timeout(3300); ev("Metro.arreter()"); e = ev("mes.slice(1).map((t,i)=>t-mes[i])"); ok('accélération', abs(e[0] - 1) < .001 and abs(e[1] - 120 / 140) < .001 and ev("Metro.r.bpm") == 180, e)
    ev("Metro.regler({...Metro.DEFAUT});[0,500,1000,1500].forEach(t=>Metro.taper(10000+t))"); ok('tempo tapé', ev("Metro.r.bpm") == 120)
    ev("Metro.regler({...Metro.DEFAUT})"); g.click('[data-a=onglet][data-v=gammes]'); g.screenshot(path=cap / 'gammes.png', full_page=True); g.click('[data-a=onglet][data-v=oreille]'); g.click('[data-a=ecouter]'); g.click('[data-a=repondre][data-v=M]'); ok('oreille notée', '1. But' in g.inner_text('main')); g.screenshot(path=cap / 'oreille.png')
    g.click('nav [data-v=metronome]'); g.screenshot(path=cap / 'metronome.png', full_page=True); g.click('[data-a=metro]'); g.wait_for_timeout(700); ok('métronome démarre', g.inner_text('[data-a=metro]') == 'Arrêter'); g.click('[data-a=metro]')
    (g.click('nav [data-v=jour]'), g.click('[data-a=apage][data-v=seance]')); g.check('#bloc-chants'); ok('minutes notées', ev("Donnees.totalMinutes()") == 20); g.uncheck('#bloc-chants'); ok('minutes retirées', ev("Donnees.totalMinutes()") == 0); g.check('#bloc-theorie'); g.screenshot(path=cap / 'jour.png', full_page=True)
    g.click('nav [data-v=parcours]'); g.click('[data-a=semaine][data-v="1"]'); ok('semaine 2', 'Semaine 2' in g.inner_text('main')); g.screenshot(path=cap / 'parcours.png', full_page=True)
    # Cahier : une série réelle, une faute, la révision
    g.set_viewport_size({'width': 390, 'height': 844}); (g.click('nav [data-v=jour]'), g.click('[data-a=apage][data-v=seance]')); g.locator('[data-a=aller][data-v=theorie]').click(); ok('théorie ouvre le cahier', 'sur 211 exercices' in g.inner_text('main')); g.screenshot(path=cap / 'cahier.png', full_page=True)
    ev("window.Kx=()=>Object.keys(Donnees.exos()).length"); g.click('[data-a=serie]'); nb = int(g.inner_text('main').split(' sur ')[1].split()[0]); ok('première série de 4', nb == 4, nb)
    ok('validation bloquée au début', g.locator('[data-a=valider]').is_disabled())
    def repondre(juste):
        # Lit la question affichée et retrouve sa réponse par le moteur, puis touche le cercle.
        q = g.inner_text('main p'); rep = ev("q=>{if(q.startsWith('Des noms'))return q.split('ordre\u00a0: ')[1].slice(0,-1).split(', ').map(n=>Cahier.NOMS.indexOf(n));for(const e of Cahier.TOUS){const x=Cahier.poser(e.cle);if(x.q===q)return x.rep}for(let i=0;i<30000;i++){const e=Cahier.TOUS[i%211],x=Cahier.poser(e.cle,true);if(x.q===q)return x.rep}}", q)
        if not juste: rep = [(r + 1) % 12 for r in rep]
        for r in rep: g.locator(f'[data-a=point][data-v="{r}"]').click(position={'x': 26, 'y': 26}, force=True)
        g.click('[data-a=valider]')
    repondre(False); ok('faute reconnue', 'Pas encore' in g.inner_text('#suite') and 'À retenir' in g.inner_text('#suite')); g.wait_for_timeout(200); g.screenshot(path=cap / 'exo-faux.png', full_page=True); ok('à revoir demain', ev("Object.values(Donnees.exos())[0].r===Donnees.plus(Donnees.jour(),1)"))
    g.click('[data-a=kecoute]'); g.click('[data-a=suivant]'); ok('exercice raté remis en fin de série', 'sur 5' in g.inner_text('main'))
    for i in range(4): repondre(True); ok(f'réponse {i + 2} juste', 'Juste' in g.inner_text('#suite'), g.inner_text('main p')); (g.screenshot(path=cap / 'exo.png', full_page=True) if i == 0 else None); g.click('[data-a=suivant]')
    ok('série finie', '4 sur 5' in g.inner_text('#bulle'), g.inner_text('#bulle')); ok('4 exercices notés', ev("Kx()") == 4); (g.wait_for_timeout(200), g.reload()); ok('cahier gardé', ev("Object.keys(Donnees.exos()).length") == 4)
    ok('copie du cahier par sauvegarde', ev("(()=>{const s=JSON.parse(Donnees.exporter());return Object.keys(Donnees.propre('cahier',s.docs.cahier).ex).length===4&&Object.keys(Donnees.propre('cahier',{maj:1,ex:{'<b>':{n:1,r:'2027-01-01'},'1-1':{n:99,r:'x'}}}).ex).length===0})()"))
    # Trouver le ton
    g.click('nav [data-v=cercle]'); g.click('[data-a=onglet][data-v=ton]')
    for n_, q_ in [('7', ''), ('4', 'm'), ('0', ''), ('2', '7')]: g.select_option('#t-racine', n_); g.select_option('#t-q', q_); g.click('[data-a=tajout]')
    s = g.inner_text('main'); ok('ton de Sol trouvé', 'Ton : Sol majeur' in s and 'I, vi, IV, V7' in s, s[:300]); g.screenshot(path=cap / 'ton.png', full_page=True)
    s = ev("[['Do','Lam','Fa','Sol'],['Ré','La','Sim','Sol'],['Mim','Do','Sol','Ré'],['Sib','Mib','Fa7','Sib'],['G','D/F#','Em','C']].map(a=>Musique.tonProbable(a)[0].ton.nom).join(' ')"); ok('tons probables', s == 'Do Ré Sol Si♭ Sol', s)
    # Fiche : ton proposé, changement en plein chant, autres instruments
    g.click('nav [data-v=chants]'); g.click('[data-a=nouveau]'); g.fill('#f-titre', 'Sans ton'); g.fill('#f-notes', '[Sol]Un [Mim]deux [Do]trois [Ré7]quatre'); g.click('#fchant [type=submit]'); g.locator('.ouvrir', has_text='Sans ton').click(); ok('ton proposé', 'Ton probable : Sol majeur' in g.inner_text('#boite')); g.click('[data-a=garderton]')
    g.click('[data-a=demi][data-v="1"]'); g.click('[data-a=demi][data-v="1"]'); s = g.inner_text('#boite'); ok('passage vers La', 'joue Mi7 pendant une mesure, puis La' in s, s); g.select_option('#d-instr', 'Sib'); ok('trompette un ton plus haut', 'Si' in g.inner_text('.grille') and 'Fa♯7' in g.inner_text('.grille'), g.inner_text('.grille')); g.screenshot(path=cap / 'fiche.png'); g.keyboard.press('Escape')
    s = ev("Musique.suite(Musique.TONS[0],Musique.PROGRESSIONS.find(p=>p.id==='passage')).map(a=>a.nom).join(' ')+' | '+Musique.suite(Musique.TONS[0],Musique.PROGRESSIONS.find(p=>p.id==='triton')).map(a=>a.nom).join(' ')"); ok('basse qui monte et triton', s == 'Domaj7 Do♯°7 Rém7 Sol7 | Rém7 Ré♭7 Domaj7 Domaj7', s)
    # Accords : dictionnaire, série au clavier, lien avec un chant
    g.click('nav [data-v=cercle]'); g.click('[data-a=onglet][data-v=dico]'); fiche = lambda pg=g: (pg.evaluate("location.hash='#cercle/dico/fiche'"), pg.wait_for_timeout(80), pg.evaluate("document.querySelector('.plus').open=true")); fiche(); g.click('[data-a=dnote][data-v="7"]'); g.click('[data-a=dgenre][data-v="7"]'); g.click('[data-a=dpos][data-v="3"]'); s = g.inner_text('main'); ok('Sol7, 3e renversement', 'Fa, Sol, Si, Ré' in s and 'Septième : Fa' in s, s[200:700]); g.screenshot(path=cap / 'dico.png', full_page=True)
    fiche(); g.select_option('#d-genre', '6'); fiche(); ok('Sol6 a les notes de Mim7', 'Mêmes notes que Mim7' in g.inner_text('main')); g.select_option('#d-basse', '2'); ok('basse au choix', 'Sol6/Ré' in g.inner_text('main'))
    g.click('[data-a=onglet][data-v=dico]'); g.click('[data-a=defi]'); ok('première série : 2 accords, 6 positions', '1 sur 6' in g.inner_text('main'), g.inner_text('main')[:80])
    def pose(juste, octave=0):
        for m in ev("([j,o])=>{const x=X.x.p.map(n=>n.midi);return j?x.map(v=>v+o):x.map((v,i)=>i?v:v+1)}".replace('X.x', 'window.__x()'), [juste, octave]): g.locator(f'svg [data-a=touche][data-v="{m}"]').dispatch_event('click')
        g.click('[data-a=dvalider]')
    # X est privé : on retrouve la position par ce qui est écrit à l'écran.
    ev(r"""window.__x=()=>{const t=document.querySelector('main').innerText;for(const c of Accords.TOUTES){const {pc,q,k}=Accords.deCle(c),a=Accords.faire(pc,q);if(document.querySelector('main h1').innerText==='Compte les touches'){if(k||!t.includes('\n'+a.r.nom+' '+Accords.pas(q).map(v=>'+'+v).join(' ')+'\n'))continue}else if(!(t.includes('\n'+Accords.nomPos(q,k)+'\n')&&t.includes('\n'+a.nom+'\n')&&t.includes(Accords.ecritures(a)[0]+' sur les')))continue;{let p=Accords.position(a,k);if(!(a.notes.length===5&&!k)&&p[0].midi<60)p=p.map(n=>({...n,midi:n.midi+12}));return {p}}}};0""")
    g.screenshot(path=cap / 'defi.png'); pose(False); ok('mauvaise position reconnue', 'Pas encore' in g.inner_text('#suite')); g.screenshot(path=cap / 'defi-faux.png', full_page=True); g.click('[data-a=dsuivant]'); ok('position ratée remise en fin', 'sur 7' in g.inner_text('main'))
    for i in range(6): pose(True); ok(f'accord {i + 2} juste', 'Juste' in g.inner_text('#suite'), g.inner_text('main')[:200]); g.click('[data-a=dsuivant]')
    ok('série finie', '6 sur 7' in g.inner_text('#bulle')); ok('6 positions notées', ev("Object.keys(Donnees.exos('dico')).length") == 6); ok('cahier intact', ev("Object.keys(Donnees.exos()).length") == 4)
    ev("(()=>{for(const c of Accords.TOUTES.slice(0,40)){Donnees.noterExo(c,true,'2026-01-01','dico');Donnees.noterExo(c,true,'2026-01-01','dico')}})()"); g.click('[data-a=onglet][data-v=dico]'); types = set()
    for _ in range(4):
        g.click('[data-a=defi]')
        for _ in range(12):
            if g.locator('.choixac').count(): types.add('nommer'); g.screenshot(path=cap / 'nommer.png'); ok('4 noms différents', len(set(g.locator('.choixac button').all_inner_texts())) == 4); g.locator('.choixac button').first.click(); ok('correction du nom', g.locator('#suite').count() == 1); break
            pose(True); g.click('[data-a=dsuivant]')
            if not g.locator('[data-a=dquitter]').count(): break
        if g.locator('[data-a=dquitter]').count(): g.click('[data-a=dquitter]')
    # Neuvièmes : accord complet, puis main droite sans la basse
    g.click('[data-a=onglet][data-v=dico]'); fiche(); g.select_option('#d-genre', '9'); g.click('[data-a=dnote][data-v="0"]'); g.click('[data-a=dpos][data-v="1"]'); g.evaluate("document.querySelector('.plus').open=true"); s = g.inner_text('main'); ok('Do9 à deux mains', 'c\'est Mim7♭5' in s and 'Do +4 +3 +3 +4' in s and 'Main gauche : Do' in s, s[300:1100]); g.screenshot(path=cap / 'neuf.png', full_page=True)
    g.click('[data-a=defiun]'); pose(True); ok('5 notes posées', 'Juste' in g.inner_text('#suite')); g.screenshot(path=cap / 'defi5.png', full_page=True); g.click('[data-a=dsuivant]'); g.screenshot(path=cap / 'defi4.png'); pose(True); ok('main droite posée', 'Juste' in g.inner_text('#suite')); g.click('[data-a=dquitter]'); compte = False
    for _ in range(25):
        g.click('[data-a=onglet][data-v=dico]'); g.click('[data-a=defi]')
        while g.locator('[data-a=dquitter]').count():
            if g.locator('.choixac').count(): g.locator('.choixac button').first.click()
            else:
                if 'Compte les touches' in g.inner_text('h1'): compte = True; g.screenshot(path=cap / 'compter.png')
                pose(True); ok('juste', 'Juste' in g.inner_text('#suite'), g.inner_text('main')[:150]) if 'Juste' not in g.inner_text('#suite') else None
            if compte: break
            g.click('[data-a=dsuivant]')
        if g.locator('[data-a=dquitter]').count(): g.click('[data-a=dquitter]')
        if compte: break
        ev("(()=>{for(const c of Accords.TOUTES.slice(0,40))Donnees.noterExo(c,true,'2026-01-01','dico')})()")
    ok('exercice de comptage', compte)
    ok('accords à reconnaître proposés', 'nommer' in types)
    g.click('nav [data-v=chants]'); g.locator('.ouvrir', has_text='Sans ton').click(); g.click('.ac >> nth=1'); ok('accord touché dans le chant', 'Mim' in g.inner_text('main') and 'Retour à Sans ton' in g.inner_text('main')); g.click('[data-a=retourchant]'); g.click('[data-a=demi][data-v="1"]'); g.click('[data-a=travailler]'); s = g.inner_text('main'); ok('entraînement sur les accords du chant, ton changé', '1 sur 13' in s and 'La♭' in s, s[:200]); g.click('[data-a=dquitter]'); g.click('[data-a=retourchant]'); g.keyboard.press('Escape')
    # Méthode : atelier, séance guidée, culte, gestes, doigtés
    g.keyboard.press('Escape'); g.click('nav [data-v=chants]'); g.locator('.ouvrir', has_text='gloire').click(); g.click('#boite [data-a=atelier]'); ok('découpage proposé', '3 passages au lieu de 4' in g.inner_text('main'), g.inner_text('main'))
    g.click('[data-a=couper]'); g.fill('#w-tempo', '80'); g.press('#w-tempo', 'Tab'); ok('tempo gardé', ev("Donnees.chants().find(c=>c.titre.includes('gloire')).tempo") == 80); g.click('[data-a=passage][data-v="1"]'); g.check('#w-dur'); g.click('[data-a=passage][data-v="0"]'); ok('conseil : le difficile', 'passage 2 d' in g.inner_text('main')); g.click('.b[data-a=passage]')
    ev("Metro.regler({...Metro.DEFAUT,bpm:101,temps:3})"); g.click('[data-a=guider]'); s = g.inner_text('main'); ok('séance guidée', 'Étape 1 sur 6' in s and '1:00' in s, s); g.click('[data-a=wpause]'); g.wait_for_timeout(1300); ok('minuteur avance', g.inner_text('#w-temps') in ('0:59', '0:58'), g.inner_text('#w-temps')); g.screenshot(path=cap / 'guide.png')
    ev("window.vrai=Date.now;Date.now=()=>vrai()+60000;0"); g.wait_for_timeout(500); ev("Date.now=vrai;0"); ok('étape suivante seule', 'Étape 2 sur 6' in g.inner_text('main')); (g.click('nav [data-v=jour]'), g.click('[data-a=apage][data-v=seance]')); g.click('nav [data-v=chants]'); ok('pause en quittant', 'Reprendre' in g.inner_text('main') or 'Commencer' in g.inner_text('main'))
    for _ in range(4): g.click('[data-a=wsuite]')
    g.click('[data-a=wmetro]'); ok('clic lent', ev("Metro.r.bpm") == 40 and ev("Metro.etat.joue")); g.click('[data-a=wmetro]'); ok('réglages rendus', ev("Metro.r.bpm") == 101 and ev("Metro.r.temps") == 3); g.click('[data-a=wsuite]'); g.screenshot(path=cap / 'bilan.png'); g.click('[data-a=bilan][data-v=facile]')
    s = ev("Donnees.chants().find(c=>c.titre.includes('gloire')).parties[1]"); ok('marche gagnée', s['e'] == 1 and s['v'], s); g.click('[data-a=hasard]'); ok('départ au hasard', 'Pars directement' in g.inner_text('main')); g.click('[data-a=filer]'); g.click('[data-a=arrets][data-v="0"]'); ok('sans arrêt', 'aucun arrêt' in g.inner_text('main')); g.screenshot(path=cap / 'atelier.png', full_page=True)
    g.click('[data-a=recouper]'); g.click('[data-a=annuler]'); ok('découpage rendu', ev("Donnees.chants().find(c=>c.titre.includes('gloire')).parties.length") == 3); g.click('[data-a=sous][data-v=liste]')
    g.locator('.ouvrir', has_text='Menuet').click(); g.click('#boite [data-a=atelier]'); g.fill('#w-mes', '32'); g.click('#fmesures [type=submit]'); ok('32 mesures', g.locator('.ruban button').count() == 8); g.click('[data-a=sous][data-v=liste]')
    g.click('[data-a=sous][data-v=culte]'); g.fill('#c-date', ev("Donnees.plus(Donnees.jour(),3)")); g.press('#c-date', 'Tab'); g.wait_for_timeout(100); s = ev("Donnees.chants().filter(c=>c.parties.length).map(c=>c.id)")
    for i in s: g.select_option('#c-ajout', i)
    s = g.inner_text('main'); ok('culte dans 3 jours', 'Dans 3 jours' in s and 'rien de nouveau' in s and 'Moyen 60' in s and 'Lent 40' in s, s); g.screenshot(path=cap / 'culte.png', full_page=True); g.locator('[data-a=allure]').first.click(); ok('clic du chant', ev("Metro.etat.joue")); (g.click('nav [data-v=jour]'), g.click('[data-a=apage][data-v=seance]')); ok('clic coupé en partant', not ev("Metro.etat.joue") and ev("Metro.r.bpm") == 101); s = g.inner_text('main'); ok('culte sur la séance', 'Culte dans 3 jours, 2 chants' in s and 'Règle de la semaine' in s and '3 min de geste' in s, s); g.screenshot(path=cap / 'jour2.png', full_page=True)
    g.click('nav [data-v=chants]'); g.click('[data-a=sous][data-v=gestes]'); ok('premier geste', 'Accord répété' in g.inner_text('main .carte') and g.locator('.clavier').count() == 1); g.click('[data-a=gavis][data-v=rate]'); ok('aide si raté', 'Plus petit' in g.inner_text('main')); g.screenshot(path=cap / 'gestes.png', full_page=True); g.click('[data-a=gecoute]')
    for _ in range(12): g.click('[data-a=gavis][data-v=facile]');
    ok('geste acquis aux deux mains', ev("Methode.acquisGeste(Methode.GESTES[0],Donnees.gestes())"), ev("Donnees.gestes()")); g.click('[data-a=geste][data-v=saut]'); g.click('[data-a=gmain][data-v=G]'); g.wait_for_timeout(50); g.screenshot(path=cap / 'saut.png'); g.click('[data-a=sous][data-v=methode]'); ok('12 règles', g.locator('details').count() == 12); g.screenshot(path=cap / 'methode.png', full_page=True)
    g.click('nav [data-v=cercle]'); g.click('[data-a=onglet][data-v=gammes]'); g.select_option('#s-gamme', 'majeure'); g.click('[data-a=doigts][data-v=D]'); g.locator('.cercle [data-a=ton][data-v="9"]').click(position={'x': 20, 'y': 20}, force=True); s = g.inner_text('#jeu'); ok('doigtés de mi bémol', '3‑1‑2‑3‑4‑1‑2‑3' in s and '3‑2‑1‑4‑3‑2‑1‑3' in s, s); g.screenshot(path=cap / 'doigtes.png', full_page=True); g.select_option('#s-gamme', 'blues'); ok('blues sans doigté', g.locator('[data-a=doigts]').count() == 0)
    (g.wait_for_timeout(200), g.reload()); ok('méthode gardée', ev("Donnees.culte().ids.length===2&&Object.keys(Donnees.gestes()).length===2&&Donnees.chants().filter(c=>c.parties.length).length===2"))
    ev("Donnees.importer(JSON.stringify({appli:'touche-piano-v1',docs:{'chant-sale':{maj:9e14,titre:'Sale',notes:'[Do]a',parties:[{n:'<img src=x onerror=window.pirate=1>',x:1,e:0}]}}}))"); ev("(()=>{Donnees.ecrire('culte',{...Donnees.culte(),ids:[...Donnees.culte().ids,'chant-sale']})})()"); g.click('nav [data-v=chants]'); g.click('[data-a=sous][data-v=culte]'); g.locator('.lienc', has_text='Sale').click(); g.click('[data-a=hasard]'); g.click('[data-a=guider]'); g.wait_for_timeout(200); ok('passage sale sans danger', ev("window.pirate") is None and '<img' in ev("document.querySelector('main').innerText+Donnees.lire('chant-sale').parties[0].n")); g.click('[data-a=quitterguide]'); g.click('[data-a=sous][data-v=liste]')
    for w in (320, 390):
        g.set_viewport_size({'width': w, 'height': 800})
        for o in ['culte', 'gestes', 'methode', 'liste']: g.click(f'[data-a=sous][data-v={o}]'); d = ev('document.documentElement.scrollWidth-innerWidth'); ok(f'largeur {w} {o}', d <= 0, d)
        g.locator('.ouvrir', has_text='Menuet').click(); g.click('#boite [data-a=atelier]'); d = ev('document.documentElement.scrollWidth-innerWidth'); ok(f'largeur {w} atelier', d <= 0, d); g.click('[data-a=guider]'); d = ev('document.documentElement.scrollWidth-innerWidth'); ok(f'largeur {w} guide', d <= 0, d); g.click('[data-a=quitterguide]'); g.click('[data-a=sous][data-v=liste]')
    for w in (320, 390, 1280):
        g.set_viewport_size({'width': w, 'height': 800})
        for v in ['jour', 'chants', 'cercle', 'metronome', 'parcours']:
            if v == 'cercle':
                for o in ['dico', 'accords', 'gammes', 'ton', 'oreille', 'cahier']:
                    g.click('nav [data-v=cercle]'); g.click(f'[data-a=onglet][data-v={o}]'); d = ev('document.documentElement.scrollWidth-innerWidth'); d > 0 and ok(f'largeur {w} {o}', False, d)
                ev("document.querySelector('nav [data-v=jour]').click()"); g.click('[data-a=apage][data-v=seance]'); g.locator('[data-a=aller][data-v=theorie]').click()
            g.click(f'nav [data-v={v}]'); d = ev("document.documentElement.scrollWidth-innerWidth");
            if d > 0: ok(f'largeur {w} {v}', False, d)
    # Copie dans le compte : fausse base, fusion et envoi
    g2 = c.new_page(); g2.route('**/fonts.g*', lambda r: r.abort()); g2.on('pageerror', lambda e: err.append(str(e)))
    g2.add_init_script('''window.base={"chant-loin":{maj:5,titre:"Venu du compte"},"acquis":{maj:1,liste:{"ton9-0":true}}};window.claude={use:async n=>n==="user"?{id:async()=>"moi"}:{collection:p=>({onSnapshot:f=>setTimeout(()=>f({metadata:{fromCache:false},docs:Object.entries(base).map(([id,d])=>({id,data:()=>d}))}),50)}),doc:p=>({set:async d=>{base[p.replace("data/users/moi/","")]=d}})}}''')
    g2.goto(U + '#jour/seance'); g2.wait_for_timeout(400)
    ok('compte vers appareil', g2.evaluate("Donnees.chants().some(c=>c.titre==='Venu du compte')")); ok('appareil vers compte', g2.evaluate("Object.values(base).some(d=>d.titre==='À toi la gloire')&&!base.acquis.liste['ton0-0']")); ok('état compte', g2.evaluate("Donnees.etat") == 'compte')
    # Installation : service worker, sans internet, puis fichier ouvert directement
    c3 = b.new_context(viewport={'width': 390, 'height': 844}); g3 = c3.new_page(); g3.on('pageerror', lambda e: err.append(str(e))); g3.goto(U + '#jour/seance'); g3.evaluate("navigator.serviceWorker.ready.then(()=>1)"); g3.evaluate("Donnees.ecrire('chant-hl',{titre:'Hors ligne'})"); c3.set_offline(True); g3.reload(); ok('ouverte sans internet', g3.title() == 'Piano learning' and g3.evaluate("Donnees.chants().length") == 4 and g3.evaluate("document.fonts.load('20px Archivo').then(l=>l.length)") == 1)
    m = json.loads((R / 'appli/manifest.webmanifest').read_text(encoding='utf-8')); ok('manifeste', m['name'] == 'Piano learning' and all((R / 'appli' / i['src']).exists() for i in m['icons']))
    g3.click('nav [data-v=parcours]')
    with g3.expect_download() as d: g3.click('[data-a=fichier]')
    f = cap / 'sauvegarde.txt'; d.value.save_as(f)
    c4 = b.new_context(viewport={'width': 390, 'height': 844}); g4 = c4.new_page(); g4.on('pageerror', lambda e: err.append(str(e))); g4.goto((R / 'appli/index.html').as_uri()); g4.click('nav [data-v=parcours]'); g4.click('[data-a=importer]'); g4.set_input_files('#i-fichier', f); g4.wait_for_function("document.querySelector('#i-texte').value.length>20"); g4.click('#fimporter [type=submit]'); g4.wait_for_timeout(200); g4.reload()
    ok('fichier local : sauvegarde restaurée et gardée', g4.evaluate("Donnees.chants().some(c=>c.titre==='Hors ligne')") and 'installée' in g4.inner_text('main')); g4.click('nav [data-v=metronome]'); g4.evaluate("window.mes=[];Metro.sur('mesure',e=>mes.push(e.t));Metro.regler({bpm:240,decompte:false});0"); g4.click('[data-a=metro]'); g4.wait_for_timeout(2500); ok('fichier local : métronome', g4.evaluate("mes.length") >= 2)
    # Données de départ de l'installation : ajoutées une fois, une suppression reste
    c5 = b.new_context(); g5 = c5.new_page(); g5.route('**/mes-donnees.js*', lambda r: r.fulfill(content_type='text/javascript', body="window.MES_DONNEES={appli:'touche-piano-v1',docs:{'chant-a':{maj:5,titre:'Chant A'},'chant-b':{maj:5,titre:'Chant B'}}}")); g5.goto(U + '#jour/seance'); n5 = g5.evaluate("Donnees.chants().length"); g5.evaluate("Donnees.supprimer('chant-a')"); g5.reload(); ok('données de départ', n5 == 2 and g5.evaluate("Donnees.chants().map(c=>c.titre).join()") == 'Chant B')
    # Bouton Retour : fenêtre, atelier, liste ; accords du passage
    c6 = b.new_context(viewport={'width': 390, 'height': 844}); g6 = c6.new_page(); g6.on('pageerror', lambda e: err.append(str(e))); g6.goto(U + '#jour/seance'); h1 = lambda: g6.inner_text('h1').replace('\n', ' '); att = lambda: g6.wait_for_timeout(250)
    ok('3 chants de départ', g6.evaluate("Donnees.chants().length") == 3); g6.click('nav [data-v=chants]'); g6.click('.ouvrir >> nth=0'); ok('zone des accords à toucher', g6.evaluate("Math.min(...[...document.querySelectorAll('.ac')].map(x=>x.getBoundingClientRect().height))") >= 44); g6.go_back(); att(); ok('retour ferme la fenêtre', not g6.evaluate("document.querySelector('#boite').open") and h1() == 'À apprendre')
    g6.click('.ouvrir >> nth=0'); g6.click('#boite [data-a=atelier]'); att(); s = g6.inner_text('main .carte'); ok('accords du passage', all(x in s for x in ['Mim', 'Do', 'Sol', 'Ré']), s); g6.click('.suite [data-a=voiraccord] >> nth=0'); att(); g6.click('[data-a=retourchant]'); att(); ok('retour à l’atelier', 'Quand Il descend' in h1(), h1())
    g6.click('[data-a=guider]'); ok('accords pendant la séance', 'Mim' in g6.inner_text('main')); att(); g6.go_back(); att(); ok('retour de la séance', 'Travailler ce passage' in g6.inner_text('main')); g6.reload(); ok('atelier gardé après rechargement', 'Travailler ce passage' in g6.inner_text('main')); g6.click('[data-a=sous][data-v=liste]'); g6.click('[data-a=sous][data-v=methode]'); att(); g6.go_back(); att(); ok('retour à la liste', h1() == 'À apprendre', h1())
    g6.click('nav [data-v=parcours]'); g6.click('[data-a=importer]'); g6.click('[data-a=fermer]'); att(); ok('fermer garde l’écran', '3 ans pour' in h1(), h1()); (g6.click('nav [data-v=jour]'), g6.click('[data-a=apage][data-v=seance]')); att(); g6.go_back(); att(); g6.go_back(); att(); ok('retour à Parcours', '3 ans pour' in h1(), h1())
    # Cours, journal, exercices, séance choisie
    g7 = c6.new_page(); g7.on('pageerror', lambda e: err.append(str(e))); g7.goto(U + '#jour/seance'); att7 = lambda: g7.wait_for_timeout(250)
    g7.click('nav [data-v=cercle]'); g7.click('[data-a=onglet][data-v=cours]'); s = g7.inner_text('main'); ok('31 cours', 'sur 31 cours lus' in s, s[:200])
    g7.click('[data-a=lecon][data-v=c7]'); att7(); ok('cours : gras et encadré', g7.locator('.cours b').count() > 5 and g7.locator('.retenir').count() == 1 and 'page 69' in g7.inner_text('.cours'))
    g7.check('#lu-c7'); att7(); ok('cours lu', g7.evaluate("!!Donnees.acquis()['lu-c7']")); g7.go_back(); att7(); ok('retour à la liste des cours', 'cours lus' in g7.inner_text('main'), g7.inner_text('main')[:120]); g7.go_forward(); att7()
    g7.click('[data-a=coursexo] >> nth=0'); att7(); ok('exercices du chapitre', 'Accord diminué' in g7.inner_text('main') or 'diminué' in g7.inner_text('main').lower()); g7.click('[data-a=lecon] >> nth=0'); att7(); ok('retour au cours depuis le cahier', g7.locator('.cours').count() == 1)
    g7.screenshot(path=cap / 'cours.png', full_page=True)
    ev7 = g7.evaluate; ev7("Donnees.ecrire('cours',{livres:[{id:'x',t:'<img src=x onerror=window.pirate=1>',a:'a',lecons:[{id:'y',t:'<b>T</b>',p:1,x:'**<img src=x onerror=window.pirate=1>**\\n- <script>window.pirate=2</script>'}]}]})"); g7.click('[data-a=onglet][data-v=accords]'); g7.click('[data-a=onglet][data-v=cours]'); g7.click('[data-a=lecon][data-v=y]'); att7(); ok('cours sans code injecté', ev7("window.pirate") is None)
    ok('données vérifiées', ev7("Donnees.propre('act-a',{date:'x'})===null&&Donnees.propre('reglages',{blocs:Array.from({length:12},(_,i)=>({id:'b'+i,t:'B',min:999}))}).blocs.length===9&&Donnees.propre('reglages',{blocs:[{id:'a',t:'A',min:999}]}).blocs[0].min===240"))
    (g7.click('nav [data-v=jour]'), g7.click('[data-a=apage][data-v=seance]')); t0 = ev7("Donnees.totalMinutes()"); g7.click('[data-a=activite]'); g7.select_option('#a-type', 'Culte'); g7.fill('#a-min', '45'); g7.fill('#a-note', 'Joué au culte de 9 h'); g7.click('#factivite [type=submit]'); att7()
    ok('activité notée', ev7("Donnees.totalMinutes()") == t0 + 45 and 'Joué au culte' in g7.inner_text('main') and '45' in g7.inner_text('.jours .auj')); g7.screenshot(path=cap / 'journal.png', full_page=True)
    g7.click('.act >> nth=0'); g7.fill('#a-min', '50'); g7.click('#factivite [type=submit]'); att7(); ok('activité modifiée', ev7("Donnees.activites()[0].min") == 50); g7.click('.act >> nth=0'); g7.click('[data-a=actoter]'); att7(); g7.click('[data-a=annuler]'); att7(); ok('suppression annulée', len(ev7("Donnees.activites()")) == 1)
    g7.click('nav [data-v=chants]'); g7.click('[data-a=nouvelexo]'); ok('formulaire exercice', 'Ajouter un exercice' in g7.inner_text('#boite')); g7.fill('#f-titre', 'Gamme de Sol, 2 octaves'); g7.click('#fchant [type=submit]'); att7(); g7.click('[data-a=filtre][data-v=exo]'); s = g7.inner_text('#liste'); ok('mes exercices filtrés', 'Gamme de Sol' in s and 'fidèle' not in s, s)
    g7.click('nav [data-v=parcours]'); g7.fill('#sb-t-0', 'Gammes et accords'); g7.press('#sb-t-0', 'Tab'); att7(); g7.fill('#sb-m-0', '15'); g7.press('#sb-m-0', 'Tab'); att7(); g7.click('[data-a=sbajout]'); att7(); g7.fill('#sb-t-5', 'Improvisation'); g7.press('#sb-t-5', 'Tab'); att7(); g7.click('[data-a=sboter][data-v="4"]'); att7(); g7.screenshot(path=cap / 'maseance.png', full_page=True)
    (g7.click('nav [data-v=jour]'), g7.click('[data-a=apage][data-v=seance]')); s = g7.inner_text('main'); ok('séance choisie', 'Tes 70 minutes' in s and 'Gammes et accords' in s and 'Improvisation' in s and 'Oreille' not in s.split('Cette semaine')[0], s[:400]); g7.click('[data-a=aller][data-v^="p-"]'); ok('bloc à moi : minuteur', '10:00' in g7.inner_text('main') or '9:5' in g7.inner_text('main'))
    g7.click('nav [data-v=parcours]'); g7.click('[data-a=sbdefaut]'); (g7.click('nav [data-v=jour]'), g7.click('[data-a=apage][data-v=seance]')); ok('séance conseillée revenue', 'Ton heure' in g7.inner_text('h1'))
    # Accords de la gamme choisie
    g8 = c6.new_page(); g8.on('pageerror', lambda e: err.append(str(e))); g8.goto(U + '#jour/seance'); att8 = lambda: g8.wait_for_timeout(200)
    g8.click('nav [data-v=cercle]'); g8.click('[data-a=onglet][data-v=gammes]'); g8.select_option('#s-gamme', 'majeure'); g8.locator('.cercle [data-a=ton][data-v="1"]').press('Enter'); nomsg = lambda: g8.locator('.gca >> nth=0').locator('.ca b').all_inner_texts()
    ok('accords de sol majeur', nomsg() == ['Sol', 'Lam', 'Sim', 'Do', 'Ré', 'Mim', 'Fa♯°'], nomsg()); ok('un clavier par accord', g8.locator('.ca .cn').count() == 7 and g8.locator('.cd').count() == 0 and g8.locator('.ca >> nth=6').locator('text').all_text_contents() == ['Fa♯', 'La', 'Do']); g8.screenshot(path=cap / 'gammeaccords.png', full_page=True)
    g8.click('[data-a=gaccord][data-v=a6]'); att8(); ok('accord ouvert au toucher', 'Fa♯, La, Do' in g8.inner_text('.cd') and g8.locator('.cd').count() == 1); ok('3 positions sous l’accord', all(x in g8.inner_text('.cd') for x in ['Fa♯, La, Do', 'La, Do, Fa♯', 'Do, Fa♯, La']) and g8.locator('.cd .cn').count() == 3)
    notesca = lambda i: g8.locator('.ca').nth(i).locator('text').all_text_contents(); g8.click('[data-a=gk][data-v="1"]'); att8(); ok('tous au 1er renversement', notesca(0) == ['Si', 'Ré', 'Sol'] and notesca(3) == ['Mi', 'Sol', 'Do'], notesca(0)); g8.click('[data-a=gpos][data-v=a3-2]'); att8(); ok('un seul accord change', notesca(3) == ['Sol', 'Do', 'Mi'] and notesca(0) == ['Si', 'Ré', 'Sol'], notesca(3)); ok('aucun bouton général actif', g8.locator('[data-a=gk][aria-pressed=true]').count() == 0)
    g8.click('[data-a=gk][data-v="2"]'); att8(); ok('le bouton général reprend la main', notesca(0) == ['Ré', 'Sol', 'Si'] and notesca(3) == ['Sol', 'Do', 'Mi']); g8.click('[data-a=gsuite]'); att8(); ok('positions à la suite', g8.locator('.tr.joue').count() == 1 and g8.inner_text('#g-suite') == 'Arrêter'); g8.click('[data-a=gtout]'); att8(); ok('une seule lecture', g8.locator('.ca.joue').count() == 1 and g8.locator('.tr.joue').count() == 0 and g8.inner_text('#g-suite') != 'Arrêter'); g8.click('[data-a=gtout]'); g8.click('[data-a=gk][data-v="0"]')
    faux = g8.evaluate("""() => { const mal = [], clic = q => document.querySelector(q).click(); let n = 0; for (const o of [...document.querySelector('#s-gamme').options].map(o => o.value)) { const s = document.querySelector('#s-gamme'); s.value = o; s.dispatchEvent(new Event('change', { bubbles: true })); for (let t = 0; t < 12; t++) { document.querySelector(`.cercle [data-a=ton][data-v="${t}"]`).dispatchEvent(new MouseEvent('click', { bubbles: true })); for (const q of [0, 1]) { clic(`[data-a=g4][data-v="${q}"]`); for (let k = 0; k < 3 + q; k++) { if (!document.querySelector(`[data-a=gk][data-v="${k}"]`)) break; clic(`[data-a=gk][data-v="${k}"]`); for (const c of document.querySelectorAll('.ca')) { n++; const v = c.querySelector('svg'), L = v.viewBox.baseVal.width; if (v.querySelectorAll('text').length !== c.querySelectorAll('[data-a=gpos]').length || v.querySelectorAll('circle').length !== 1 || [...v.querySelectorAll('text')].some(x => +x.getAttribute('x') > L)) mal.push([o, t, q, k, c.innerText]); } } } } } return [n, mal.slice(0, 5), mal.length]; }"""); ok(f'{faux[0]} claviers complets, avec leur fondamentale', faux[2] == 0 and faux[0] > 5000, faux); g8.select_option('#s-gamme', 'majeure'); g8.locator('.cercle [data-a=ton][data-v="1"]').press('Enter'); g8.click('[data-a=g4][data-v="0"]'); g8.click('[data-a=gk][data-v="0"]')
    g8.click('[data-a=g4][data-v="1"]'); att8(); ok('4 notes', nomsg()[4] == 'Ré7', nomsg()); g8.click('[data-a=gtout]'); att8(); ok('écoute en suivant', g8.locator('.ca.joue').count() == 1 and g8.inner_text('.ecoute') == 'Arrêter'); g8.wait_for_timeout(1400); ok('écoute avance', g8.locator('.ca.joue b').inner_text() == 'Lam7'); g8.click('[data-a=gtout]'); att8(); ok('écoute arrêtée', g8.locator('.ca.joue').count() == 0 and g8.inner_text('.ecoute') == 'Écouter les 7 accords'); g8.select_option('#s-gamme', 'mineureH'); att8(); ok('les accords suivent la gamme', nomsg()[4] == 'Ré7' and nomsg()[0] == 'Solm(maj7)', nomsg())
    g8.click('[data-a=g4][data-v="0"]'); g8.select_option('#s-gamme', 'pentaM'); att8(); ok('pentatonique : accompagner', g8.locator('.gca').count() == 2 and 'Accords pour l' in g8.inner_text('main')); g8.click('[data-a=gaccord][data-v=b4]'); att8(); ok('accord d’accompagnement', 'Ré, Fa♯, La' in g8.inner_text('.cd'), g8.inner_text('.cd')); g8.click('[data-a=gdico]'); att8(); ok('fiche complète', 'Ré' in g8.inner_text('main') and g8.locator('.ca').count() == 0)
    g8.click('[data-a=onglet][data-v=gammes]'); g8.click('[data-a=gtout]'); g8.click('[data-a=jouer]'); att8(); ok('métronome coupe la lecture', g8.locator('.ca.joue').count() == 0 and g8.inner_text('.ecoute') != 'Arrêter'); g8.click('[data-a=gtout]'); att8(); ok('lecture coupe le métronome', 'Jouer avec' in g8.inner_text('[data-a=jouer]') and g8.locator('.ca.joue').count() == 1); (g8.click('nav [data-v=jour]'), g8.click('[data-a=apage][data-v=seance]')); g8.wait_for_timeout(1500); g8.click('nav [data-v=cercle]'); ok('lecture finie en quittant', g8.inner_text('.ecoute') != 'Arrêter')
    g8.click('[data-a=onglet][data-v=accords]'); ok('Suites : ses propres accords', 'Accords pour l' not in g8.inner_text('main') and g8.locator('.ca').count() == 4); g8.click('[data-a=onglet][data-v=gammes]')
    for w in (320, 390):
        g8.set_viewport_size({'width': w, 'height': 800})
        for x in ['majeure', 'mineureH', 'blues', 'tons', 'dimT', 'alteree']:
            for q in '01': g8.select_option('#s-gamme', x); g8.click(f'[data-a=g4][data-v="{q}"]'); d = g8.evaluate("[document.documentElement.scrollWidth-innerWidth,...[...document.querySelectorAll('.ca,.cd,.ecoute')].map(b=>b.scrollWidth-b.clientWidth)]"); ok(f'largeur accords {w} {x} {q}', max(d) <= 0, max(d))
    g8.screenshot(path=cap / 'gammeaccords4.png', full_page=True)
    # Objectifs : jauges, exercices et retour
    c9 = b.new_context(viewport={'width': 390, 'height': 844}); g9 = c9.new_page(); g9.on('pageerror', lambda e: err.append(str(e))); g9.goto(U + '#jour/seance'); att9 = lambda: g9.wait_for_timeout(120); pc = lambda i: g9.locator(f'#b-{i} [role=progressbar]').get_attribute('aria-valuenow')
    g9.click('nav [data-v=parcours]'); ok('11 jauges au semestre 1', g9.locator('details[open] .bt').count() == 11 and g9.locator('details.sem').count() == 6 and pc('s0-5') == '0')
    g9.click('#b-s0-5 [data-a=but]'); ok('page de l’objectif', '0 sur 30' in g9.inner_text('main') and '#parcours/s0-5' in g9.url)
    poser = """() => { const t = [document.querySelector('main h1').innerText, document.querySelector('main b[style*="34px"]').innerText], l = []; for (const pc of [0, 5, 7, 2, 9]) for (let k = 0; k < 3; k++) if (t.includes(Accords.faire(pc, 'M').nom) && t.includes(Accords.nomPos('M', k))) l.push([pc, k]); const [pc, k] = l[0]; const po = Accords.position(Accords.faire(pc, 'M'), k); for (const n of po) { const m = n.midi + (po[0].midi < 60 ? 12 : 0); document.querySelector(`[data-a=touche][data-v="${m}"]`).dispatchEvent(new MouseEvent('click', { bubbles: true })); } document.querySelector('[data-a=dvalider]').click(); return l.length; }"""
    g9.click('[data-a=butlancer]'); g9.evaluate(poser); att9(); ok('la jauge monte dans la correction', '1 sur 30' in g9.inner_text('.jb') and '3 %' in g9.inner_text('.jb'), g9.inner_text('main')[:300]); g9.click('[data-a=dquitter]'); ok('retour à l’objectif', '1 sur 30' in g9.inner_text('main'))
    for tour in range(6):
        if '30 sur 30' in g9.inner_text('main'): break
        g9.click('[data-a=butlancer]')
        while g9.locator('[data-a=dvalider]').count(): g9.evaluate(poser); g9.click('[data-a=dsuivant]')
    ok('objectif rempli jusqu’à 100 %', '100 %' in g9.inner_text('main') and '30 sur 30' in g9.inner_text('main') and 'Objectif atteint' in g9.inner_text('main'), g9.inner_text('main')[:200]); g9.screenshot(path=cap / 'objectif100.png', full_page=True); ok('la case reste à cocher', not g9.is_checked('#s0-5')); g9.check('#s0-5'); g9.click('[data-a=butfin]'); ok('jauge et case dans le parcours', pc('s0-5') == '100' and g9.is_checked('#s0-5') and '1 sur 11 cochés' in g9.inner_text('details[open]'))
    ok('les 72 positions en profitent', int(pc('s0-8')) > 15, pc('s0-8'))
    g9.click('#b-s0-4 [data-a=but]'); g9.click('[data-a=butlancer]'); LN = "(() => { const c = document.querySelector('.portee').getAttribute('aria-label').endsWith('sol') ? 'sol' : 'fa', y = +document.querySelector('.portee ellipse').getAttribute('cy'), d = (124 - y) / 8; return ['Do','Ré','Mi','Fa','Sol','La','Si'][(d + (c === 'sol' ? 2 : 4)) % 7]; })()"
    for i in range(10):
        n = g9.evaluate(LN); g9.click(f'[data-a=qnote][data-v={n if i else ("Ré" if n != "Ré" else "Mi")}]'); att9(); ok(f'note lue {i}', ('Juste' if i else 'Pas encore') in g9.inner_text('#suite')); g9.click('[data-a=qsuivant]')
    ok('9 notes justes', '9 sur 48' in g9.inner_text('main'), g9.inner_text('main')[:200]); g9.click('[data-a=butfin]')
    g9.click('#b-s0-6 [data-a=but]'); g9.click('[data-a=butlancer]'); ok('écouter avant de répondre', g9.is_disabled('[data-a=qrep] >> nth=0'))
    for i in range(10): g9.click('[data-a=qecouter]'); g9.click('[data-a=qrep] >> nth=0'); g9.click('[data-a=qsuivant]')
    n = g9.evaluate("Donnees.essais()['oreille-mm']"); ok('oreille enregistrée', len(n['d']) == 10 and n['n'] >= n['d'].count('1') and f"{min(8, n['n'])} sur 8" in g9.inner_text('main'), n); g9.click('[data-a=butfin]')
    g9.click('#b-s0-3 [data-a=but]'); g9.click('[data-a=ogamme] >> nth=1'); att9(); ok('gamme ouverte dans le bon ton', g9.input_value('#s-gamme') == 'pentaM' and 'Sol : ce que je sais' in g9.inner_text('main')); g9.click('.bandeau'); g9.check('[data-c=acquis][data-v=ton1-4]'); ok('gamme cochée', '1 sur 4' in g9.inner_text('main')); g9.click('[data-a=butfin]')
    g9.click('#b-s0-2 [data-a=but]'); g9.click('[data-a=omorceau]'); att9(); ok('morceau ajouté et coupé', 'Menuet en sol' in g9.inner_text('main') and '1. Mesures 1 à 4' in g9.inner_text('main')); g9.click('.bandeau'); ok('8 passages à apprendre', '0 sur 8' in g9.inner_text('main')); g9.click('[data-a=butfin]')
    g9.click('#b-s0-1 [data-a=but]'); g9.click('[data-a=oclic] >> nth=0'); att9(); ok('clic qui se coupe', g9.evaluate('Metro.r.silence && Metro.etat.joue')); g9.click('[data-a=butfin]'); att9(); ok('clic arrêté, réglages rendus', not g9.evaluate('Metro.etat.joue') and not g9.evaluate('Metro.r.silence'))
    g9.click('#b-s0-0 [data-a=but]'); g9.click('[data-a=atelier] >> nth=0'); g9.wait_for_timeout(200); g9.locator('[data-a=couper]').count() and g9.click('[data-a=couper]'); g9.click('[data-a=filer]'); g9.click('[data-a=arrets][data-v="0"]'); g9.click('[data-a=filer]'); g9.click('[data-a=arrets][data-v="2"]'); g9.click('.bandeau'); ok('chant sans arrêt gardé', '1 sur 5' in g9.inner_text('main')); g9.reload(); ok('objectif gardé après rechargement', '1 sur 5' in g9.inner_text('main')); g9.go_back(); g9.click('nav [data-v=parcours]')
    g9.click('#b-s0-7 [data-a=but]'); g9.click('[data-a=butlancer]'); ok('série du cahier', '1 sur 8' in g9.inner_text('main')); g9.click('[data-a=kretour]'); ok('retour du cahier', '#parcours/s0-7' in g9.url); g9.click('[data-a=butfin]')
    ok('ancienne sauvegarde : filage repris', g9.evaluate("Donnees.propre('chant-x',{titre:'a',filage:{d:'2026-12-01',a:0}}).sa") is True)
    ok('données abîmées écartées', g9.evaluate("JSON.stringify(Donnees.propre('objectifs',{ex:{'<b>':{n:1},'e-s0-1-0':{n:'x',d:'<i>'},'oreille-mm':{n:5,d:'101'}}}).ex)") == '{"e-s0-1-0":{"n":0},"oreille-mm":{"n":5,"d":"101"}}')
    for w in (320, 390):
        g9.set_viewport_size({'width': w, 'height': 800}); trop = []
        for i, nb in enumerate([11, 11, 10, 10, 10, 9]):
            for k in range(nb):
                g9.evaluate(f"location.hash='#parcours/s{i}-{k}'"); g9.wait_for_timeout(15); d = g9.evaluate("document.documentElement.scrollWidth-innerWidth"); t = g9.inner_text('h1'); petits = g9.evaluate("[...document.querySelectorAll('main button')].filter(x=>x.getBoundingClientRect().height<44).length")
                if d > 0 or petits or f's{i}-{k}' not in g9.url or 'undefined' in g9.inner_text('main') or 'NaN' in g9.inner_text('main'): trop.append((i, k, d, petits, t))
                if g9.locator('[data-a=butlancer]').count() and w == 320: g9.click('[data-a=butlancer]'); d = g9.evaluate("document.documentElement.scrollWidth-innerWidth"); trop += [(i, k, 'exercice', d)] if d > 0 else []
        ok(f'61 objectifs lisibles en {w}', not trop, trop[:6])
    g9.evaluate("location.hash='#parcours'"); att9(); g9.screenshot(path=cap / 'parcours-jauges.png', full_page=True)
    # Lecture à voix haute, avec une voix simulée : chaque phrase dure DUREE millisecondes
    VOIX = """(()=>{window.DITS=[];window.DUREE=1e8;window.FR=true;let c=null;const s={getVoices:()=>[{lang:window.FR?'fr-FR':'en-US',localService:true}],cancel(){if(c){clearTimeout(c.t);const u=c.u;c=null;setTimeout(()=>u.onerror({error:'canceled'}),0)}},speak(u){window.DITS.push(u.text);if(!window.FR)return setTimeout(()=>u.onerror({error:'voice-unavailable'}),5);setTimeout(()=>u.onstart(),1);c={u,t:setTimeout(()=>{c=null;u.onend()},window.DUREE)}}};Object.defineProperty(window,'speechSynthesis',{value:s});window.SpeechSynthesisUtterance=function(t){this.text=t}})()"""
    c10 = b.new_context(viewport={'width': 390, 'height': 844}); c10.add_init_script(VOIX); q = c10.new_page(); q.on('pageerror', lambda e: err.append(str(e))); att10 = lambda n=120: q.wait_for_timeout(n)
    va = lambda x: (q.goto(U + '#' + x), q.reload(), att10()); lu = lambda: q.evaluate("[...document.querySelectorAll('.lu-ici')].map(x=>x.textContent).join('')")
    va('cercle/cours/c5'); avant = q.inner_text('.cours'); q.click('.cours .hp'); att10(); ok('phrase surlignée', lu().startswith('Trois tons sont proches') and 'Phrase 1 sur' in q.inner_text('#lecteur'), lu()); ok('texte intact', q.inner_text('.cours') == avant)
    q.click('[data-a=vpas][data-v="1"]'); q.click('[data-a=vpas][data-v="1"]'); att10(); ok('phrase en gras et maigre', 'Relatif mineur' in lu() and 'tierce mineure plus bas' in lu(), lu()); q.click('[data-a=vpause]'); n = q.evaluate('DITS.length'); att10(300); ok('pause', q.evaluate('DITS.length') == n and 'Reprendre' in q.get_attribute('[data-a=vpause]', 'aria-label')); q.click('[data-a=vpause]'); att10(); ok('reprise à la même phrase', q.evaluate('DITS.at(-1)===DITS.at(-2)'))
    ok('voix à 2 fois la vitesse', q.evaluate('Voix.etat.vitesse') == 2 and q.locator('.vit[aria-pressed=true]').inner_text() == '2×'); q.click('[data-a=vdebit][data-v="1.5"]'); ok('vitesse gardée', q.evaluate('Donnees.reglages().allure') == 1.5); q.evaluate("Donnees.ecrire('reglages',{...Donnees.reglages(),allure:undefined,debit:1})"); ok('ancien réglage : 2 fois', q.evaluate('Donnees.reglages().allure') == 2); q.evaluate('DUREE=5'); q.click('[data-a=vpas][data-v="1"]'); q.wait_for_function("document.querySelector('#lecteur').hidden"); ok('lecture jusqu’au bout', lu() == '' and 'quinte' not in q.inner_text('#lecteur')); q.evaluate('DUREE=1e8')
    q.click('.cours .hp'); (q.click('nav [data-v=jour]'), q.click('[data-a=apage][data-v=seance]')); att10(); ok('la voix s’arrête si on quitte', q.is_hidden('#lecteur')); va('cercle/cours/c5'); q.evaluate('FR=false'); q.click('.cours .hp'); att10(); ok('sans voix française : aide', 'réglages' in q.inner_text('#lecteur'), q.inner_text('#lecteur')); q.click('[data-a=vfin]'); q.evaluate('FR=true')
    va('cercle'); q.click('[data-a=onglet][data-v=cahier]'); q.click('[data-a=famille] >> nth=4'); q.click('.b[data-a=dire][data-v=fam]'); att10(); ok('chapitre entier', 'Phrase 1 sur' in q.inner_text('#lecteur')); q.click('[data-a=vfin]'); q.click('.av .hp >> nth=1'); att10(); ok('une seule explication', lu().startswith('Au piano'), lu()); q.click('[data-a=vfin]')
    q.click('nav [data-v=parcours]'); q.check('#r-voix'); q.click('#b-s0-4 [data-a=but]'); q.click('[data-a=butlancer]'); q.click('[data-a=qnote] >> nth=0'); att10(2500); ok('correction lue toute seule', lu() in ('Juste', 'Pas encore'), lu()); q.click('[data-a=qsuivant]'); att10(); ok('question suivante : la voix s’arrête', q.is_hidden('#lecteur')); q.evaluate("Donnees.ecrire('reglages',{...Donnees.reglages(),voix:false})")
    # Suites : tous les accords visibles
    va('cercle'); q.locator('.cercle [data-a=ton][data-v="1"]').press('Enter'); q.select_option('#s-prog', '0'); nt = lambda i: q.locator('.ca').nth(i).locator('text').all_text_contents()
    ok('4 accords et 4 claviers', q.locator('.ca').count() == 4 and nt(1) == ['Do', 'Mi', 'Sol'] and q.locator('.ca i').all_inner_texts() == ['I', 'IV', 'V', 'I']); q.click('[data-a=pos][data-v="1"]'); ok('suite au 1er renversement', nt(0) == ['Si', 'Ré', 'Sol'] and nt(1) == ['Mi', 'Sol', 'Do']); q.click('[data-a=pos][data-v=doux]'); ok('suite en doux', nt(0) == ['Sol', 'Si', 'Ré'] and 'Sol reste en place' in q.inner_text('#jeu'), q.inner_text('#jeu')[-120:])
    q.click('[data-a=gpos][data-v=p2-1]'); att10(); ok('un accord de la suite change', nt(2) == ['Fa♯', 'La', 'Ré'], nt(2)); q.click('[data-a=gaccord][data-v=p1]'); att10(); ok('positions sous l’accord de la suite', q.locator('.cd .tr').count() == 3 and 'Mi, Sol, Do' in q.inner_text('.cd')); q.click('[data-a=gaccord][data-v=p1]')
    q.click('#g-tout'); att10(1500); ok('écouter la suite', q.locator('.ca.joue b').inner_text() == 'Do' and q.inner_text('#g-tout') == 'Arrêter'); q.click('[data-a=jouer]'); att10(); ok('clic : la lecture s’arrête', q.evaluate('Metro.etat.joue') and q.inner_text('#g-tout') == 'Écouter la suite'); q.wait_for_function("Metro.etat.joue && !Metro.etat.decompte"); att10(500); ok('accord joué allumé', q.locator('.ca.joue').count() == 1); q.click('[data-a=jouer]')
    q.select_option('#s-prog', '11'); ok('blues : 12 mesures, 3 accords', q.locator('.bande button').count() == 12 and q.locator('.ca b').all_inner_texts() == ['Sol7', 'Do7', 'Ré7'])
    # Exercices d'un cours
    va('cercle/cours/c9'); ok('4 suites sous le cours', q.locator('[data-a=xouvrir]').count() == 4); q.click('[data-a=xouvrir][data-v=jazz]'); att10(); ok('exercice en Do', q.inner_text('h1') == 'ii V I en Do' and '/cours/c9/jazz' in q.url and q.locator('.pas-x button').count() == 4); q.click('.pas-x button >> nth=1'); ok('accord choisi', 'accord V' in q.inner_text('#jeu') and 'voisin de gauche' in q.inner_text('#jeu'))
    q.click('[data-a=xvue][data-v=gamme]'); ok('gamme de l’exercice', 'Gamme de Do' in q.inner_text('#jeu') and 'Sol, Si, Ré, Fa' in q.inner_text('#jeu')); q.click('[data-a=xvue][data-v=accords]'); ok('accords de l’exercice', q.locator('.ligne-x').count() == 3 and 'restent en place' in q.inner_text('#jeu')); q.click('#g-tout'); att10(1500); ok('écoute dans l’exercice', 'Sol7' in q.inner_text('.ligne-x.ici')); q.click('#g-tout')
    q.click('[data-a=xreussi]'); att10(); ok('ton suivant', q.inner_text('h1') == 'ii V I en Sol' and '1 sur 12' in q.inner_text('main')); q.go_back(); att10(); ok('retour au cours', q.locator('[data-a=xouvrir]').count() == 4 and '1 sur 12' in q.inner_text('main')); q.click('[data-a=xouvrir][data-v=jazz]')
    for _ in range(11): q.click('[data-a=xreussi]')
    att10(); ok('12 tons réussis : retour au cours', '12 sur 12' in q.inner_text('main') and q.locator('[data-a=xouvrir]').count() == 4)
    # Ton d'un chant
    va('cercle/ton'); q.select_option('#t-racine', '2'); q.click('[data-a=tajout]'); ok('un accord : 3 tons', 'Ré seul ne suffit pas' in q.inner_text('main') and q.locator('[data-a=tplus]').count() == 3 and 'il est V' in q.locator('.roles').text_content()); q.click('[data-a=tplus][data-v="Sol La"]'); ok('ton trouvé et expliqué', 'Ton : Ré majeur' in q.inner_text('main') and 'Comment on le sait' in q.inner_text('main') and 'voisins' in q.inner_text('main')); q.click('[data-a=tgamme]'); s = q.inner_text('main'); ok('gamme du chant', 'Ré, Mi, Fa♯, Sol, La, Si, Do♯' in s and 'Ton de Sol' in s and 'Ton de La' in s and '2 touches noires' in s, s[:300]); q.go_back(); att10(); ok('retour au ton', 'Ton : Ré majeur' in q.inner_text('main'))
    q.click('[data-a=toreille]'); q.click('.b.large[data-a=tpas]'); q.locator('[data-a=trepos][data-v="69"]').press('Enter'); q.click('.b.large[data-a=tpas]'); q.click('[data-a=tgenre][data-v=m]'); q.click('.b.large[data-a=tpas]'); ok('à l’oreille : La mineur', 'La mineur' in q.inner_text('main') and 'Lam' in q.inner_text('.trois') and 'Rém' in q.inner_text('.trois'), q.inner_text('.trois')); q.click('[data-a=tgamme]'); s = q.inner_text('main'); ok('gamme mineure', 'La, Si, Do, Ré, Mi, Fa, Sol' in s and 'Aucune touche noire' in s, s[:300]); q.click('[data-a=tecoute]')
    # Accords : jour, galerie, fiche, 4 pas
    va('cercle/dico'); ok('5 accords du jour', q.locator('.cinq button').all_inner_texts() == ['Do', 'Fa', 'Sol', 'Lam', 'Rém']); q.click('.jour-acc [data-a=apprendre]'); ok('pas 1', 'Do est en bas, puis Mi, puis Sol' in q.inner_text('main')); [q.click('[data-a=apppas]') for _ in range(3)]
    for m in (60, 64, 69): q.locator(f'[data-a=apptouche][data-v="{m}"]').press('Enter')
    q.click('[data-a=appvalider]'); ok('faux : bonnes notes montrées', 'Pas encore' in q.inner_text('.scene') and 'Do, Mi, Sol' in q.inner_text('.scene')); q.click('[data-a=appencore]')
    for m in (60, 64, 67): q.locator(f'[data-a=apptouche][data-v="{m}"]').press('Enter')
    q.click('[data-a=appvalider]'); ok('juste et noté', 'Juste' in q.inner_text('.scene') and q.evaluate("Donnees.exos('dico')['0-M-0'].j") == 1); q.click('[data-a=appsuite]'); ok('accord suivant', 'Fa' in q.inner_text('h1')); q.click('[data-a=appquitter]'); ok('1 sur 5, liste stable', '1 sur 5' in q.inner_text('.jour-acc') and '✓' in q.inner_text('.cinq button >> nth=0') and q.locator('.cinq button').count() == 5); q.reload(); ok('liste gardée', '1 sur 5' in q.inner_text('.jour-acc'))
    q.click('[data-a=dgalerie][data-v="2"]'); ok('galerie : 32 genres', q.locator('.tu').count() == q.evaluate('Accords.GENRES.length')); q.click('.notes [data-v="7"]'); q.click('.tu[data-v=maj7]'); ok('fiche en couleurs', 'Solmaj7' in q.inner_text('main') and 'Septième : Fa♯' in q.inner_text('.lg') and q.locator('.trois button').count() == 4); q.go_back(); att10(); ok('retour à la galerie', q.locator('.tu').count() > 20 and 'Les accords de Sol' in q.inner_text('main')); q.go_back(); att10(); ok('retour à mes accords', q.locator('.jour-acc').count() == 1)
    # Chaque nouvel écran, sur petit et moyen téléphone
    lecons = q.evaluate("Donnees.cours().flatMap(l=>l.lecons.map(x=>x.id))"); progs = q.evaluate('Musique.PROGRESSIONS.length'); boite = "[document.documentElement.scrollWidth-innerWidth,[...document.querySelectorAll('main button')].filter(x=>x.getBoundingClientRect().height<43.5&&x.offsetParent).length,[...document.querySelectorAll('main button:not(.bandeau)')].filter(x=>x.scrollWidth>x.clientWidth+1).map(x=>x.textContent.slice(0,20)).join('|'),/undefined|NaN|null/.test(document.querySelector('main').innerText)]"; mal = []
    def voir(nom):
        d = q.evaluate(boite)
        if d[0] > 0 or d[1] or d[2] or d[3]: mal.append((nom, d))
    for w in (320, 390):
        q.set_viewport_size({'width': w, 'height': 800}); q.evaluate("location.hash='#cercle'"); att10()
        for i in range(progs):
            q.select_option('#s-prog', str(i))
            for t in (0, 5, 8): q.locator(f'.cercle [data-a=ton][data-v="{t}"]').press('Enter'); voir(f'{w} suite {i} ton {t}')
            q.click('[data-a=gaccord] >> nth=0'); voir(f'{w} suite {i} ouvert'); q.click('[data-a=gaccord] >> nth=0')
        for l in lecons:
            q.evaluate(f"location.hash='#cercle/cours/{l}'"); att10(30); voir(f'{w} cours {l}')
            for x in q.evaluate("[...document.querySelectorAll('[data-a=xouvrir]')].map(e=>e.dataset.v)"):
                q.evaluate(f"location.hash='#cercle/cours/{l}/{x}'"); att10(30)
                for v in ('cercle', 'gamme', 'accords'): q.click(f'[data-a=xvue][data-v={v}]'); voir(f'{w} exercice {x} {v}'); q.click('[data-a=xacc] >> nth=-1'); voir(f'{w} exercice {x} {v} fin')
        for pg in ('dico', 'dico/galerie', 'dico/fiche', 'ton', 'ton/gamme', 'ton/oreille'): q.evaluate(f"location.hash='#cercle/{pg}'"); att10(40); voir(f'{w} {pg}')
        q.evaluate("location.hash='#cercle/dico/fiche'"); att10(40); q.evaluate("document.querySelector('.plus').open=true")
        for z in q.evaluate('Accords.GENRES'):
            q.evaluate("document.querySelector('.plus').open=true"); q.select_option('#d-genre', z); voir(f'{w} fiche {z}'); q.click('[data-a=dvoir],[data-a=apprendre]'); voir(f'{w} pas 1 {z}'); [q.click('[data-a=apppas]') for _ in range(3)]; voir(f'{w} pas 4 {z}'); q.click('[data-a=appquitter]')
        for l in (['Ré'], ['Ré', 'Sol'], ['Lam'], ['Si°'], ['Do', 'Mi♭'], ['Sol7', 'Do7', 'Ré7', 'Sol7'], ['Lam', 'Fa', 'Do', 'Sol', 'Lam'], ['Do', 'Ré♭', 'Ré', 'Mi♭']):
            q.evaluate("location.hash='#cercle/ton'"); att10(40); q.locator('[data-a=tvide]').count() and q.click('[data-a=tvide]')
            for a_ in l: q.evaluate("a=>{const b=document.createElement('button');b.dataset.a='tplus';b.dataset.v=a;document.querySelector('main').append(b);b.click()}", a_)
            voir(f'{w} ton {l}')
    ok('nouveaux écrans : rien ne déborde', not mal, mal[::max(1, len(mal) // 12)])
    ok('aucune erreur dans la page', not err, err); b.close()
print('Échecs :', echecs); sys.exit(bool(echecs))

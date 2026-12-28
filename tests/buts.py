"""Mes objectifs : missions, tâches, sous-tâches, dates limites et cours. Usage : python3 tests/buts.py"""
import datetime, functools, http.server, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright
R = Path(__file__).resolve().parent.parent; cap = R / 'captures'; cap.mkdir(exist_ok=True); echecs = 0
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=str(R / 'appli'))); threading.Thread(target=srv.serve_forever, daemon=True).start(); U = f'http://127.0.0.1:{srv.server_port}/'
def ok(nom, v, vu=''):
    global echecs; echecs += not v; print('ok ' if v else 'ECHEC', nom, '' if v else vu)
j = lambda n: (datetime.date.today() + datetime.timedelta(n)).isoformat()
COURS = "Donnees.ecrire('cours',{livres:[{id:'cycle',t:'Le cycle des quintes',lecons:[{id:'c1',t:'Lire le cercle',x:'Texte'},{id:'c9',t:\"Les enchaînements d'accords\",x:'Texte'}]},{id:'acc',t:'300 accords',lecons:[{id:'a2',t:'Construire un accord',x:'Texte'}]}]})"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome'); err = []; c = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2); g = c.new_page(); g.on('pageerror', lambda e: err.append(str(e))); g.goto(U); ev = g.evaluate
    w = lambda n=150: g.wait_for_timeout(n); m = lambda: g.inner_text('main'); bo = lambda: g.inner_text('#boite'); ph = lambda n: (g.wait_for_timeout(3400), g.screenshot(path=cap / f'buts-{n}.png', full_page=True)); O = lambda x='': ev(f'Donnees.mesObjectifs()[0]{x}'); va = lambda x: (ev(f"location.hash='#{x}'"), w(250))
    ev(COURS); ok('accueil sans rappel', 'Bientôt' not in m()); va('parcours'); ok('zone dans Parcours', 'Mes objectifs' in m())
    # Écrire un objectif avec une date et un cours
    g.click('[data-a=obnouveau]'); g.click('#fobjectif [type=submit]'); ok('texte demandé', 'Écris quelques mots' in bo()); g.click('[data-a=obniveau][data-v="1"]'); ok('mission impossible sans objectif', 'd’abord écrire un objectif' in bo()); g.click('[data-a=obniveau][data-v="0"]')
    g.fill('#ob-t', 'Jouer <b>« Quand Il descend »</b> à deux mains'); g.click('[data-a=obcalendrier]'); g.click('[data-a=obmois][data-v="1"]'); g.click('[data-a=objour]:not([disabled]) >> nth=9'); d = ev("document.querySelector('.ob-cal [aria-pressed=true]').dataset.v"); g.screenshot(path=cap / 'buts-date.png'); g.click('[data-a=obdateok]'); ok('texte gardé après la date', '« Quand Il' in g.input_value('#ob-t'))
    g.click('[data-a=obcours]'); g.fill('#ob-q', 'enchainement'); ok('recherche sans accent', g.locator('[data-a=obcoche]').count() == 1); g.click('[data-a=obcoche]'); g.screenshot(path=cap / 'buts-cours.png'); g.click('#ob-n'); g.screenshot(path=cap / 'buts-ecrire.png'); g.click('#fobjectif [type=submit]'); w(300)
    ok('objectif ouvert', '#parcours/objectif-' in g.url and '<b>' in m() and O('.date') == d and O('.cours') == ['c9'], O())
    # Mission, tâches, sous-tâches
    def ajoute(sel, t, date=None):
        g.click(sel); g.fill('#ob-t', t)
        if date: g.click('[data-a=obcalendrier]'); g.click(f'[data-a=obrapide][data-v={date}]'); g.click('[data-a=obdateok]')
        g.click('#fobjectif [type=submit]'); w(300)
    ajoute('.b.v[data-a=obnouveau]', 'Connaître les accords', 'semaine'); ajoute('.ob-aj[data-v^="2@"]', 'Trouver les accords'); ajoute('.ob-aj[data-v^="2@"]', 'Jouer en 3 positions'); ajoute('.ob-aj[data-v^="3@"] >> nth=0', 'Lire le cours'); ajoute('.ob-aj[data-v^="3@"] >> nth=0', 'Jouer à 60', 'mois'); ajoute('.b.v[data-a=obnouveau]', 'Jouer la main gauche')
    M = O('.e'); ok('quatre étages rangés', [x['t'] for x in M] == ['Connaître les accords', 'Jouer la main gauche'] and [x['t'] for x in M[0]['e'][0]['e']] == ['Lire le cours', 'Jouer à 60'] and M[0]['date'] == j(7), M)
    g.click('.ob-l:has-text("Jouer à 60") .ob-m'); ok('prévient si la date dépasse la mission', 'c’est après la date' in bo(), bo()); g.click('#boite [data-a=fermer]'); w()
    g.locator('.ob-l', has_text='Lire le cours').locator('input').click(); w(); ok('jauge', '25 %' in m() and '1 pas fait sur 4' in m(), m()[:300]); g.locator('.ob-l', has_text='Trouver les accords').locator('input').click(); w(); ok('cocher la tâche coche ses sous-tâches', all(x['fait'] for x in O('.e[0].e[0].e')) and '50 %' in m()); g.locator('.ob-l', has_text='Jouer à 60').locator('input').click(); w(); ok('décocher rouvre la tâche', not O('.e[0].e[0].fait')); ph('objectif')
    g.click('.ob-l:has-text("Jouer en 3 positions") .ob-m'); g.click('[data-a=obmonter][data-v="-1"]'); ok('monter', O('.e[0].e[0].t') == 'Jouer en 3 positions'); g.click('[data-a=oboter]'); w(300); ok('supprimé', len(O('.e[0].e')) == 1); g.click('[data-a=annuler]'); w(); ok('annuler', len(O('.e[0].e')) == 2)
    # Cours dans les deux sens
    g.click('.ob-cours >> nth=0'); w(300); ok('le cours s’ouvre', 'cercle/cours/c9' in g.url and 'Ce cours sert à' in m(), g.url); ph('dans-le-cours'); g.click('[data-a=obrelier]'); g.locator('.ob-c', has_text='Lire le cours').click(); ok('relié depuis le cours', O('.e[0].e[1].e[0].cours') == ['c9'], O('.e[0]')); g.click('#boite .b.v.large[data-a=fermer]'); w(300); g.click('[data-a=obrelier]'); g.click('[data-a=obneufcours]'); g.fill('#ob-t', 'Relire demain'); g.click('#fobjectif [type=submit]'); w(400); ok('tâche créée depuis le cours', any(x['t'] == 'Relire demain' and x['cours'] == ['c9'] for y in O('.e') for x in y['e']) and '#parcours/objectif-' in g.url)
    g.go_back(); w(300); ok('bouton Retour du téléphone', 'cercle/cours/c9' in g.url, g.url)
    # Accueil : retard, rappel, changer la date
    ev(f"(()=>{{const o=Donnees.mesObjectifs()[0];o.e[1].date='{j(-1)}';Donnees.ecrire(o.id,o)}})()"); va('jour'); ok('rappels sur l’Accueil', 'Bientôt à finir' in m() and 'en retard de 1 jour' in m() and 'dans 7 jours' in m(), m()[:500]); ph('accueil'); g.click('[data-a=obdate] >> nth=0'); g.click('[data-a=obrapide][data-v=mois]'); g.click('[data-a=obdateok]'); w(300); ok('date changée', 'retard' not in m()); g.fill('#a-cherche', 'positions'); ok('recherche', 'Tâche' in g.inner_text('#a-resultats')); g.click('#a-resultats button'); w(300); ok('ouvert depuis la recherche', '#parcours/objectif-' in g.url)
    # Garder, restaurer, contrôler
    avant = O(); g.reload(); w(300); ok('gardé après rechargement', O() == avant); s = ev('Donnees.exporter()'); ev('localStorage.clear()'); g.goto(U); w(200); ok('sauvegarde restaurée', ev('s=>{const n=Donnees.importer(s);return n>0&&Donnees.mesObjectifs().length===1}', s) and O() == avant)
    ok('données abîmées refusées', ev("Donnees.propre('objectif-x',{t:' '})===null") and ev("(x=>x.cours.length===1&&x.date===''&&x.e.length===1&&x.e[0].e[0].e[0].e.length===0)(Donnees.propre('objectif-x',{t:'A',date:'hier',cours:['c1','c1','<b>'],e:[null,{t:'B',e:[{t:'C',e:[{t:'D',e:[{t:'E'}]}]}]}]}))"))
    ident = O('.id'); ev(f"(()=>{{const o=Donnees.mesObjectifs()[0];o.e=o.e.slice(0,1);o.e[0].e=[];Donnees.ecrire(o.id,o)}})()"); va('parcours/' + ident); g.locator('.ob-tete input').click(); w(); ok('objectif atteint', 'Bravo' in m() and '100 %' in m()); ev(f"Donnees.ecrire('{ident}',{ev('x=>JSON.stringify(x)', avant)})"); va('parcours'); ph('parcours')
    # Petits écrans
    mal = []; BOITE = "s=>{const z=document.querySelector(s);return [z.scrollWidth-z.clientWidth,document.documentElement.scrollWidth-innerWidth,[...z.querySelectorAll('button,input:not([type=checkbox]),select')].filter(x=>x.offsetParent&&x.getBoundingClientRect().height<43.5).map(x=>x.outerHTML.slice(0,70)),[...z.querySelectorAll('.b,.ob-niv button,.ob-cal button')].filter(x=>x.offsetParent&&x.scrollWidth>x.clientWidth+1).map(x=>x.textContent)]}"
    for l in (320, 390):
        g.set_viewport_size({'width': l, 'height': 700})
        for x in ('parcours', 'parcours/' + ident, 'cercle/cours/c9', 'jour'): va(x); z = ev(BOITE, 'main'); any(z[:2]) or z[2] or z[3] and 1; (z[0] > 0 or z[1] > 0 or z[2] or z[3]) and mal.append((l, x, z))
        va('parcours/' + ident)
        for a in ('.ob-l .ob-m >> nth=1', '[data-a=obcalendrier]', '[data-a=obdateok]', '[data-a=obcours]'): g.click(a); w(); z = ev(BOITE, '#boite'); (z[0] > 0 or z[2] or z[3]) and mal.append((l, a, z))
        g.click('#ob-n'); g.click('#boite [data-a=fermer]'); w()
    ok('rien ne déborde', not mal, mal); ok('aucune erreur dans la page', not err, err[:3]); b.close()
print('Échecs :', echecs); sys.exit(bool(echecs))

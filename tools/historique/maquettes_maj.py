import re,json
R=lambda f:open(f,encoding='utf8').read()
def W(f,s): open(f,'w',encoding='utf8').write(s)
def rep(s,a,b):
    assert s.count(a)==1,(s.count(a),a[:60]); return s.replace(a,b)
HAND="font-family: 'Caveat Brush', cursive"
def clavier(n,noires,h,w=390):  # blanches seulement en repère
    pass
# --- Accueil
s=R('Main.dc.html')
s=rep(s,'3 ans, 6 concerts','pour mon église')
s=rep(s,'2 heures, en 4 parties','2 heures, en 5 parties')
s=rep(s,'<a href="Lecon.dc.html" style="background: #fff','<a href="Culte.dc.html" style="background: #fff')
s=rep(s,'</svg>Jouer</a>','</svg>Chants</a>')
W('Main.dc.html',s)
# --- Séance
s=R('Seance.dc.html')
a=s.index('  <div style="display: flex; flex-direction: column; gap: 12px">'); b=s.index('  <div style="margin-top: auto; padding: 0 6px')
arts={
'th':'<svg aria-hidden="true" style="position: absolute; right: 14px; top: 16px" width="70" height="62" viewBox="0 0 70 62"><g fill="none" stroke="#141216" stroke-width="4"><circle cx="14" cy="48" r="9"/><circle cx="35" cy="31" r="9"/><circle cx="56" cy="14" r="9" fill="#141216"/></g></svg>',
'cu':'<span style="position: absolute; right: 10px; top: 26px; background: #B983FF; transform: rotate(-8deg); padding: 10px 12px; '+HAND+'; font-size: 19px; line-height: 1; clip-path: polygon(0 6%, 30% 0, 62% 6%, 100% 0, 96% 50%, 100% 100%, 66% 94%, 34% 100%, 0 94%, 4% 50%)">dimanche !</span>',
'cl':'<svg aria-hidden="true" style="position: absolute; right: 12px; top: 9px" width="86" height="74" viewBox="0 0 92 78"><g transform="rotate(-6 46 39)"><rect x="4" y="6" width="84" height="66" rx="6" fill="#fff"/><path d="M12 20h68M12 29h68M12 38h68M12 47h68M12 56h68" stroke="#141216" stroke-width="1.6"/><g fill="#141216"><ellipse cx="28" cy="52" rx="6.5" ry="5" transform="rotate(-18 28 52)"/><ellipse cx="50" cy="43" rx="6.5" ry="5" transform="rotate(-18 50 43)"/><ellipse cx="70" cy="34" rx="6.5" ry="5" transform="rotate(-18 70 34)"/></g><path d="M34 51V24M56 42V15M64 35v27" stroke="#141216" stroke-width="2.4"/></g></svg>',
'st':'<svg aria-hidden="true" style="position: absolute; right: 14px; top: 24px" width="80" height="46" viewBox="0 0 80 46"><g fill="none" stroke="#141216" stroke-width="3"><rect x="2" y="10" width="14" height="28"/><rect x="42" y="10" width="14" height="28"/></g><g fill="#141216"><rect x="21" y="2" width="16" height="42"/><rect x="61" y="2" width="16" height="42"/></g></svg>',
'or':'<svg aria-hidden="true" style="position: absolute; right: 18px; top: 18px" width="66" height="58" viewBox="0 0 78 68" fill="none" stroke="#141216" stroke-width="7" stroke-linecap="round"><path d="M6 28v12M22 14v40M38 4v60M54 18v32M70 28v12"/></svg>'}
cards=[('25','Théorie au clavier',"Les 3 positions de l'accord de sol",'#D3FF3D','Theorie',-1.4,'th'),('40','Chants du culte','À toi la gloire, puis 2 chants à revoir','#fff','Culte',1,'cu'),('30','Classique','Menuet en sol, mesures 1 à 8','#B983FF','Lecon',-.8,'cl'),('15','Style du jour','Reggae : accords à contretemps','#FF9F45','Theorie',1.2,'st'),('10','Oreille','Trouve la basse du chant','#FF8CC3','Lecon',-1,'or')]
o='  <div style="display: flex; flex-direction: column; gap: 11px">\n'
for m,t,d,c,l,r,k in cards:
    o+=f'''    <a href="{l}.dc.html" style="position: relative; display: flex; align-items: center; gap: 14px; height: 95px; box-sizing: border-box; padding: 0 16px; border-radius: 18px; background: {c}; transform: rotate({r}deg); text-decoration: none; overflow: hidden">
      <span style="width: 48px; height: 48px; flex: none; border-radius: 50%; background: #141216; color: #fff; display: flex; align-items: center; justify-content: center; flex-direction: column; line-height: 1; font-weight: 800; font-size: 18px">{m}<span style="font-size: 12px; font-weight: 600">min</span></span>
      <span style="display: flex; flex-direction: column; gap: 3px; width: 176px"><span style="font-size: 20px; font-weight: 800; letter-spacing: -0.03em; white-space: nowrap">{t}</span><span style="font-size: 14px; line-height: 1.3; font-weight: 500">{d}</span></span>
      {arts[k]}
    </a>
'''
s=s[:a]+o+'  </div>\n\n'+s[b:]
s=rep(s,'Fais les 30 premières.','Théorie et un chant.')
W('Seance.dc.html',s)
# --- Programme
s=R('Programme.dc.html')
a=s.index('  <div style="margin-top: 22px; display: flex'); b=s.index('  <div style="margin-top: auto; padding: 0 4px')
Y=[("Année 1 : soutenir un chant",[("#D3FF3D","5 chants, 3 accords","Menuet en sol, Petzold","pentatonique majeure","notes, rythme, gammes"),("#EAFFA0","15 chants à deux mains","Prélude en do, Bach","reggae, contretemps","accords et renversements")]),
("Année 2 : accompagner un culte",[("#B983FF","Un culte entier","Lettre à Élise, Beethoven","pentatonique mineure, blues","changer de ton"),("#DCC2FF","Un chant trouvé à l'oreille","Valse en la mineur, Chopin","premiers accords de jazz","accords de 7e, cadences")]),
("Année 3 : trouver ton style",[("#FF9F45","Intros et transitions","Sonate K. 545, Mozart","improviser en jazz","accords enrichis, gospel"),("#FFCB96","Mener la musique du culte","Consolation n° 3, Liszt","jazz et reggae mêlés","arranger un chant")])]
o='  <div style="margin-top: 22px; display: flex; flex-direction: column; gap: 9px; color: #141216">\n';n=0
for i,(y,L) in enumerate(Y):
    if i==0: o+=f'    <div style="display: flex; align-items: baseline; justify-content: space-between; color: #fff; padding: 0 4px"><h2 style="margin: 0; font-size: 18px; font-weight: 700">{y}</h2><span style="{HAND}; font-size: 19px; color: #D3FF3D">tu es ici</span></div>\n'
    else: o+=f'    <h2 style="margin: 12px 4px 0; font-size: 18px; font-weight: 700; color: #fff">{y}</h2>\n'
    for c,t,cl,st,th in L:
        n+=1
        lig=''.join(f'<span style="display: block; font-size: 14px; line-height: 1.4"><b>{k}</b> {v}</span>' for k,v in (("Classique",cl),("Style",st),("Théorie",th)))
        o+=f'    <div style="display: flex; align-items: center; gap: 14px; box-sizing: border-box; padding: 13px 16px; border-radius: 18px; background: {c}"><span style="width: 34px; flex: none; text-align: center; font-size: 50px; font-weight: 900; font-stretch: 66%; line-height: 1">{n}</span><span><span style="display: block; margin-bottom: 3px; font-size: 19px; font-weight: 800; letter-spacing: -0.02em">{t}</span>{lig}</span></div>\n'
s=s[:a]+o+'  </div>\n\n'+s[b:]
s=s.replace('900px; box-sizing','1080px; box-sizing').replace('"height":900','"height":1080')
s=rep(s,'La suite, après 3 ans','La fête de fin de parcours'); s=rep(s,'Études de Liszt, avec un professeur','Un culte, 3 classiques, un jazz, un reggae')
W('Programme.dc.html',s)
# --- Examen
s=R('Examen.dc.html')
s=rep(s,'Les 5 épreuves','Les 6 épreuves')
a=s.index('  <div style="background: #fff; border-radius: 22px'); b=s.index('  <div style="margin-top: 20px; align-self')
E=[('Chants du culte','3 chants, sans arrêt, en rythme','95 %'),('Classique','Menuet en sol, en entier','95 %'),('Théorie','20 questions, réponses au clavier','16 sur 20'),('Style','Pentatonique en do, fa et sol','72 bpm'),('Oreille','10 accords à reconnaître','8 sur 10'),("Avis d'un musicien",'Posture, écoute, sonorité','validé')]
o='  <div style="background: #fff; border-radius: 22px; padding: 2px 18px">\n'
for i,(t,d,v) in enumerate(E):
    bd='' if i==5 else '; border-bottom: 2px solid #E6E4EA'
    o+=f'    <div style="display: flex; align-items: center; justify-content: space-between; gap: 12px; min-height: 62px{bd}"><span><span style="display: block; font-size: 17px; font-weight: 700">{t}</span><span style="font-size: 14px; color: #5C5863">{d}</span></span><span style="font-size: 25px; font-weight: 900; font-stretch: 72%; white-space: nowrap">{v}</span></div>\n'
s=s[:a]+o+'  </div>\n\n'+s[b:]
W('Examen.dc.html',s)
# --- Progrès
s=R('Progres.dc.html')
P=[('Chants du culte',35,34,'#D3FF3D'),('Classique',25,24,'#B983FF'),('Théorie au clavier',21,20,'#FF5CAB'),('Styles',14,13,'#FF9F45'),('Oreille',9,9,'#7CC4FF')]
assert sum(p[1] for p in P)==104 and sum(p[2] for p in P)==100
c='';off=0
for t,h,p,k in P:
    c+=f'<circle cx="145" cy="145" r="124" stroke="{k}" pathLength="100" stroke-dasharray="{p} {100-p}" stroke-dashoffset="-{off}"/>';off+=p
s=re.sub(r'(stroke-width="38">).*?(</g>)',lambda m:m[1]+c+m[2],s,count=1,flags=re.S)
s=re.sub(r'aria-label="Morceaux[^"]*"','aria-label="'+', '.join(f'{t} {p} %' for t,h,p,k in P)+'"',s)
a=s.index('  <div style="margin-top: 22px; display: flex; flex-direction: column">'); b=s.index('  <div style="margin-top: auto; background: #fff')
o='  <div style="margin-top: 18px; display: flex; flex-direction: column">\n'+''.join(f'    <div style="display: flex; align-items: center; gap: 14px; height: 42px; font-size: 17px; font-weight: 600"><span style="width: 24px; height: 24px; border-radius: 50%; background: {k}"></span><span style="flex: 1">{t}</span><span>{h} h</span><span style="width: 48px; text-align: right; color: #C9C7CF; font-weight: 500">{p} %</span></div>\n' for t,h,p,k in P)
s=s[:a]+o+'  </div>\n\n'+s[b:]
s=rep(s,'Ton point faible : la lecture','Ton point faible : fa majeur'); s=rep(s,'La clé de fa te ralentit. Elle revient demain, puis dans 3 jours.','Tu hésites sur le si bémol. Il revient demain, puis dans 3 jours.'); s=rep(s,'Travailler la clé de fa','Travailler fa majeur')
W('Progres.dc.html',s)
# --- nouveaux écrans
head=lambda t:f'''<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<title>{t}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,400..900&family=Caveat+Brush&display=swap">
<style>
body{{margin:0}}
a{{color:#141216}}a:hover{{color:#5b21b6}}
</style>
</helmet>
'''
back='<a href="Seance.dc.html" aria-label="Retour à la séance" style="width: 46px; height: 46px; flex: none; border-radius: 50%; background: #fff; display: flex; align-items: center; justify-content: center"><svg aria-hidden="true" width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="#141216" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M17 10H3M9 4l-6 6 6 6"/></svg></a>'
# Théorie : pentatonique de do
bl=['do','ré','mi','fa','sol','la','si','do'];pen={0:'1',1:'2',2:'3',4:'5',5:'6'}
kb='<rect width="350" height="190" rx="12" fill="#141216"/>'
for i,x in enumerate(bl):
    on=i in pen; kb+=f'<rect x="{4+i*43}" y="4" width="41" height="182" rx="5" fill="{"#D3FF3D" if on else "#fff"}"/>'
for i in (0,1,3,4,5): kb+=f'<rect x="{4+i*43+29}" y="4" width="26" height="104" rx="3" fill="#141216"/>'
for i,x in enumerate(bl):
    kb+=f'<text x="{24.5+i*43}" y="174" text-anchor="middle" font-family="Archivo" font-weight="700" font-size="15" fill="#141216">{x}</text>'
    if i in pen: kb+=f'<circle cx="{24.5+i*43}" cy="136" r="14" fill="#141216"/><text x="{24.5+i*43}" y="141.5" text-anchor="middle" font-family="Archivo" font-weight="800" font-size="16" fill="#fff">{pen[i]}</text>'
use=lambda c,t,d:f'<div style="display: flex; align-items: center; gap: 14px"><span style="width: 78px; flex: none; text-align: center; padding: 7px 0; border-radius: 15px; background: {c}; font-size: 15px; font-weight: 700">{t}</span><span style="font-size: 15px; line-height: 1.3; font-weight: 500">{d}</span></div>'
W('Theorie.dc.html',head('Théorie au clavier')+f'''<div style="width: 390px; height: 844px; box-sizing: border-box; padding: 24px 20px 22px; background: #FF9F45; color: #141216; font-family: Archivo, sans-serif; display: flex; flex-direction: column; overflow: hidden">
  <div style="display: flex; align-items: center; justify-content: space-between">{back}<span style="background: #141216; color: #fff; transform: rotate(4deg); padding: 12px 18px; {HAND}; font-size: 20px; line-height: 1; clip-path: polygon(0 6%, 30% 0, 62% 6%, 100% 0, 97% 50%, 100% 100%, 66% 94%, 34% 100%, 0 94%, 3% 50%)">comprendre, puis jouer</span></div>
  <h1 style="margin: 20px 0 0; font-size: 44px; line-height: 0.94; font-weight: 900; font-stretch: 86%; letter-spacing: -0.035em">La gamme<br>pentatonique</h1>
  <p style="margin: 12px 0 18px; font-size: 16px; line-height: 1.4; font-weight: 500">Prends la gamme de do. Enlève le fa et le si. Il reste 5 notes qui sonnent bien ensemble.</p>
  <svg role="img" aria-label="Clavier : do, ré, mi, sol et la sont les 5 notes de la pentatonique de do" width="350" height="190" viewBox="0 0 350 190">{kb}</svg>
  <div style="margin-top: 18px; background: #fff; border-radius: 20px; padding: 16px 16px; display: flex; flex-direction: column; gap: 12px">
    <h2 style="margin: 0; font-size: 18px; font-weight: 800; letter-spacing: -0.02em">Où elle te sert</h2>
    {use('#D3FF3D','Culte','Répondre entre deux phrases du chant')}
    {use('#DCC2FF','Jazz','Improviser tes premiers solos')}
    {use('#FFCB96','Reggae','Créer une mélodie simple')}
  </div>
  <div style="margin-top: auto; display: flex; flex-direction: column; gap: 12px">
    <button style="height: 56px; border: 0; border-radius: 28px; background: #141216; color: #fff; font: 700 17px Archivo, sans-serif">Je la joue maintenant</button>
    <p style="margin: 0; text-align: center; font-size: 14px; font-weight: 600">La leçon compte seulement une fois jouée</p>
  </div>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":390,"height":844}}}}'>
class Component extends DCLogic {{ renderVals() {{ return {{}}; }} }}
</script>
</body>
</html>
''')
W('Culte.dc.html',head('Chants du culte')+f'''<div style="width: 390px; height: 844px; box-sizing: border-box; padding: 24px 0 0; background: #F1F0F4; color: #141216; font-family: Archivo, sans-serif; display: flex; flex-direction: column; overflow: hidden">
  <div style="padding: 0 20px; display: flex; align-items: center; gap: 14px">{back}<div><h1 style="margin: 0; font-size: 24px; font-weight: 800; letter-spacing: -0.03em">À toi la gloire</h1><div style="font-size: 14px; font-weight: 500">Refrain, accords simplifiés</div></div></div>

  <div style="margin: 20px 20px 0">
    <h2 style="margin: 0 0 8px; font-size: 15px; font-weight: 700">Change de ton selon les voix</h2>
    <div style="display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 8px">
      <sc-for list="{{{{ tons }}}}" as="t" hint-placeholder-count="5"><button onClick="{{{{ t.choisir }}}}" aria-pressed="{{{{ t.actif }}}}" style="height: 46px; border: 0; border-radius: 23px; background: {{{{ t.fond }}}}; color: {{{{ t.encre }}}}; font: 700 16px Archivo, sans-serif">{{{{ t.nom }}}}</button></sc-for>
    </div>
  </div>

  <div style="margin: 20px 16px 0; background: #D3FF3D; border-radius: 20px; padding: 18px 20px; transform: rotate(-1deg); display: flex; flex-direction: column; gap: 10px">
    <div><div style="font-size: 21px; font-weight: 900; line-height: 1.1">{{{{ a1 }}}}</div><div style="font-size: 19px; font-weight: 500">À toi la gloire,</div></div>
    <div><div style="font-size: 21px; font-weight: 900; line-height: 1.1">{{{{ a5 }}}}</div><div style="font-size: 19px; font-weight: 500">ô Ressuscité !</div></div>
    <div><div style="font-size: 21px; font-weight: 900; line-height: 1.1">{{{{ a1 }}}}</div><div style="font-size: 19px; font-weight: 500">À toi la victoire</div></div>
    <div><div style="display: flex; gap: 70px; font-size: 21px; font-weight: 900; line-height: 1.1"><span>{{{{ a57 }}}}</span><span>{{{{ a1 }}}}</span></div><div style="font-size: 19px; font-weight: 500">pour l'éternité !</div></div>
  </div>

  <div style="margin: 20px 20px 0">
    <h2 style="margin: 0 0 8px; font-size: 15px; font-weight: 700">Ta façon d'accompagner</h2>
    <div style="display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px">
      <sc-for list="{{{{ styles }}}}" as="t" hint-placeholder-count="3"><button onClick="{{{{ t.choisir }}}}" aria-pressed="{{{{ t.actif }}}}" style="height: 46px; border: 0; border-radius: 23px; background: {{{{ t.fond }}}}; color: {{{{ t.encre }}}}; font: 700 16px Archivo, sans-serif">{{{{ t.nom }}}}</button></sc-for>
    </div>
    <p style="margin: 12px 0 0; min-height: 42px; font-size: 15px; line-height: 1.4; font-weight: 500">{{{{ conseil }}}}</p>
  </div>

  <div style="margin-top: auto; padding: 0 20px 10px; font-size: 15px; font-weight: 700">Accord de {{{{ a1 }}}} : <span style="font-weight: 500">{{{{ notes }}}}</span></div>
  <div style="position: relative; width: 390px; height: 176px; flex: none; background: #141216">
    <sc-for list="{{{{ blanches }}}}" as="k" hint-placeholder-count="10"><div style="position: absolute; top: 5px; height: 171px; width: 37px; left: {{{{ k.x }}}}; background: {{{{ k.fond }}}}"></div></sc-for>
    <sc-for list="{{{{ noires }}}}" as="k" hint-placeholder-count="7"><div style="position: absolute; top: 0; height: 104px; width: 25px; box-sizing: border-box; border: 3px solid #141216; left: {{{{ k.x }}}}; background: {{{{ k.fond }}}}"></div></sc-for>
  </div>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":390,"height":844}}}}'>
class Component extends DCLogic {{
  constructor(props) {{ super(props); this.state = {{ ton: 0, style: 0 }}; }}
  renderVals() {{
    const st = this.state || {{ ton: 0, style: 0 }};
    const T = [
      {{ nom: 'Do', b: 0, q: 'Sol', n: 'do, mi, sol' }},
      {{ nom: 'Ré', b: 2, q: 'La', n: 'ré, fa dièse, la' }},
      {{ nom: 'Mi♭', b: 3, q: 'Si♭', n: 'mi bémol, sol, si bémol' }},
      {{ nom: 'Fa', b: 5, q: 'Do', n: 'fa, la, do' }},
      {{ nom: 'Sol', b: 7, q: 'Ré', n: 'sol, si, ré' }}
    ];
    const S = [
      {{ nom: 'Simple', c: 'Basse à la main gauche, accord tenu à la main droite.' }},
      {{ nom: 'Gospel', c: 'Basse en octaves, accords répétés et petites réponses entre les phrases.' }},
      {{ nom: 'Reggae', c: "Main droite courte, juste après chaque temps. La basse chante." }}
    ];
    const t = T[st.ton];
    const on = [t.b, t.b + 4, t.b + 7];
    const mk = (L, cur, cle) => L.map((x, i) => ({{ nom: x.nom, actif: i === cur, fond: i === cur ? '#141216' : '#FFFFFF', encre: i === cur ? '#FFFFFF' : '#141216', choisir: () => this.setState({{ [cle]: i }}) }}));
    const W = [0, 2, 4, 5, 7, 9, 11, 12, 14, 16];
    const N = [[1, 0], [3, 1], [6, 3], [8, 4], [10, 5], [13, 7], [15, 8]];
    return {{
      tons: mk(T, st.ton, 'ton'), styles: mk(S, st.style, 'style'),
      a1: t.nom, a5: t.q, a57: t.q + '7', notes: t.n, conseil: S[st.style].c,
      blanches: W.map((s, i) => ({{ x: (i * 39 + 1) + 'px', fond: on.includes(s) ? '#B983FF' : '#FFFFFF' }})),
      noires: N.map(([s, i]) => ({{ x: (i * 39 + 27) + 'px', fond: on.includes(s) ? '#B983FF' : '#141216' }}))
    }};
  }}
}}
</script>
</body>
</html>
''')
j=json.load(open('canvas.json'))
j['boards']['Programme.dc.html']['h']=1080
for f,x,t in (('Theorie.dc.html',2820,'7. Théorie au clavier'),('Culte.dc.html',3290,'8. Chants du culte')):
    j['boards'][f]={"x":x,"y":0,"w":390,"h":844,"title":t,"radius":44,"is_interactive":True}; j['order'].append(f)
j['boards']['Lecon.dc.html']['title']='3. Leçon classique'
W('canvas.json',json.dumps(j,ensure_ascii=False))

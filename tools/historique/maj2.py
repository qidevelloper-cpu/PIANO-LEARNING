import importlib.util
from openpyxl import load_workbook
s=importlib.util.spec_from_file_location("c","cahier.py");c=importlib.util.module_from_spec(s);s.loader.exec_module(c)
F="CAHIER-DE-CHARGE.xlsx";wb=load_workbook(F);f=wb["Tâches"]
A="Appli « Touche, mon piano », version 1"
for n,st,p in [(1,"À vérifier","Maquettes, 14 écrans"),(2,"Fait","Piano de 88 touches à la maison ; pas sûr à l'église"),(3,"Fait","1 heure par jour"),(4,"Fait","Quelques accords"),(7,"Fait",A+", 26 semaines"),(12,"Fait",A),(14,"Fait",A+" ; copie dans le compte et sauvegarde à copier"),(18,"Fait",A),(20,"Fait",A+" : gammes, blues, reggae, jazz")]: c.changer(wb,n,st,p)
f["C5"]="Dessiner les écrans"
for n in (8,13,19): c.changer(wb,n,"En cours",A)
f["D12"]="Objectifs écrits. Reste le détail semaine par semaine."
f["D17"]="Progrès faits. Reste les examens guidés."
f["D23"]="Accords, gammes et oreille faits. Reste les leçons expliquées."
for t,p,d,st,pr,pv in [("Liste à cocher, ajout de chants et liens vidéo","Appli","Ajout un par un ou liste collée","Fait","Haute",A),
("Fréquence de révision de chaque chant","Appli","Automatique ou choisie","Fait","Haute",A),
("Cercle des quintes, progressions et renversements","Appli","12 tons, 12 progressions, avec métronome","Fait","Haute",A),
("Métronome complet","Appli","Tempo, accents, subdivisions, swing, accélération, silences, polyrythmie","Fait","Haute",A),
("Contrôler la sécurité","Sécurité","Code contrôlé. À refaire avant une mise en ligne publique","Fait","Haute","Tests de l'appli"),
("Essayer l'appli et le son sur le téléphone","Tests","Métronome, vidéos, sauvegarde","À vérifier","Haute",""),
("Mettre le code sur GitHub","Appli","Pour continuer depuis un autre compte. Attend l'accord de Daniel","À faire","Haute","")]: c.ajouter(wb,t,p,d,st,pr,preuve=pv)
c.enregistrer(wb,F)

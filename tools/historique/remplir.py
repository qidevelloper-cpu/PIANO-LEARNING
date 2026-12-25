import subprocess,sys
import importlib.util
from openpyxl import load_workbook
s=importlib.util.spec_from_file_location("c","cahier.py");c=importlib.util.module_from_spec(s);s.loader.exec_module(c)
F="CAHIER-DE-CHARGE.xlsx"
subprocess.run([sys.executable,"cahier.py",F,"creer","Appli piano"])
wb=load_workbook(F)
L=[("Dessiner les 6 écrans","Accueil, séance, leçon, programme, examen, progrès","Maquettes","À vérifier","Haute","Maquettes « Appli piano »"),
("Répondre : quel instrument ?","Piano, clavier 88 touches, petit clavier ou rien","Choix de Daniel","À faire","Haute",""),
("Répondre : combien de temps par jour ?","Le programme est calculé sur 2 h, 6 jours sur 7","Choix de Daniel","À faire","Haute",""),
("Répondre : quel niveau de départ ?","Débutant complet ou déjà des bases","Choix de Daniel","À faire","Haute",""),
("Valider l'objectif à 3 ans","Récital avec un vrai morceau de Liszt ; le niveau de Liszt lui-même demande bien plus","Choix de Daniel","À faire","Haute",""),
("Choisir le nom de l'appli","« Touche » est un nom provisoire","Choix de Daniel","À faire","Normale",""),
("Écrire le programme du semestre 1, semaine par semaine","26 semaines","Programme","À faire","Haute",""),
("Écrire les programmes des semestres 2 à 6","","Programme","À faire","Normale",""),
("Préparer les partitions libres de droits","Petzold, Bach, Beethoven, Mozart, Liszt","Programme","À faire","Normale",""),
("Coder l'écoute du piano","Micro, et câble USB MIDI si le clavier le permet","Appli","À faire","Haute",""),
("Coder la leçon","Portée, clavier, vitesse qui monte après 3 réussites","Appli","À faire","Haute",""),
("Coder la séance du jour et la révision espacée","","Appli","À faire","Normale",""),
("Coder les examens de semestre et les progrès","","Appli","À faire","Normale",""),
("Sauvegarder la progression","3 ans de données : prévoir une copie de sécurité","Appli","À faire","Haute",""),
("Tester sur le téléphone de Daniel","","Tests","À faire","Haute",""),
("Trouver un professeur ou un pianiste","Au moins 1 fois par mois : posture, poignet, sonorité","Hors appli","À faire","Haute","")]
for t,d,p,s_,pr,pv in L: c.ajouter(wb,t,p,d,s_,pr,preuve=pv)
c.enregistrer(wb,F)

import importlib.util
from openpyxl import load_workbook
s=importlib.util.spec_from_file_location("c","cahier.py");c=importlib.util.module_from_spec(s);s.loader.exec_module(c)
F="CAHIER-DE-CHARGE.xlsx";wb=load_workbook(F)
A="Appli « Touche, mon piano », version 6"
c.changer(wb,27,"En cours","Dépôt prêt en local, commit 05a8eff")
for t,p,d,st,pr,pv in [("Mettre les 3 premiers chants de l'église dans l'appli","Chants","Tous en sol, 98 accords contrôlés, passages déjà découpés","Fait","Haute",A),
("Coller une feuille avec les accords au-dessus des paroles","Appli","Placement automatique des accords","Fait","Haute",A),
("Signature « Créé par Daniel Noufe »","Appli","Écrans Séance et Parcours, README","Fait","Moyenne",A),
("Audits : code, ergonomie, outils Python","Tests","Lecture seule. Aucune faille ni panne trouvée","Fait","Moyenne","Résultats dans la conversation du 25/12/2026"),
("Corriger le bouton Retour du téléphone","Appli","Il change d'onglet au lieu de revenir à la liste","À faire","Haute",""),
("Agrandir les accords à toucher dans un chant","Appli","34 px de haut, il en faut 44","À faire","Moyenne",""),
("Montrer les accords du passage dans l'atelier","Appli","Aujourd'hui, seul le début des paroles est écrit","À faire","Haute",""),
("Couper app.js en plusieurs fichiers","Appli","82 lignes de plus de 300 caractères","À faire","Basse",""),
("Écrire le tempo des 3 chants","Chants","Le taper dans l'onglet Rythme en écoutant la vidéo","À faire","Haute","")]: c.ajouter(wb,t,p,d,st,pr,preuve=pv)
c.enregistrer(wb,F)

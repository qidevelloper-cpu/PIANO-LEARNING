import importlib.util
from openpyxl import load_workbook
s=importlib.util.spec_from_file_location("c","cahier.py");c=importlib.util.module_from_spec(s);s.loader.exec_module(c)
F="CAHIER-DE-CHARGE.xlsx";wb=load_workbook(F)
c.changer(wb,27,"Fait","github.com/qidevelloper-cpu/PIANO-LEARNING")
for t,p,d,st,pr,pv in [("Renommer l'appli Piano learning","Appli","Titre, icône, README","Fait","Haute","Version 7"),
("Utiliser l'appli sans internet","Appli","Polices incluses, données gardées sur l'appareil","Fait","Haute","Testé sans internet"),
("Préparer l'installation Windows avec les 3 chants","Appli","Piano-learning-Windows.zip","Fait","Haute","Contenu testé, installateur non essayé sur Windows"),
("Installer Piano learning sur l'ordinateur","Tests","Double-clic sur l'installateur, ouvrir le raccourci","À vérifier","Haute",""),
("Installer sur le téléphone avec un lien","Appli","Demande d'activer la page web du dépôt","À faire","Haute","")]: c.ajouter(wb,t,p,d,st,pr,preuve=pv)
c.enregistrer(wb,F)

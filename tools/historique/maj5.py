import importlib.util
from openpyxl import load_workbook
s=importlib.util.spec_from_file_location("c","cahier.py");c=importlib.util.module_from_spec(s);s.loader.exec_module(c)
F="CAHIER-DE-CHARGE.xlsx";wb=load_workbook(F)
A="Appli « Touche, mon piano », version 4"
for t,p,d,st,pr,pv in [("Vérifier les 180 accords du dictionnaire PlayPopSongs","Livres","15 genres dans 12 tons, dont 3 nouveaux","Fait","Haute","180 sur 180 conformes"),
("Ajouter les neuvièmes et les positions sans la basse","Appli","384 accords, 1452 positions, main droite sur basse à gauche","Fait","Haute",A),
("Exercice « Compte les touches »","Appli","Construire un accord avec sa formule","Fait","Haute",A),
("Jouer un chant entier en rythme avec les accords appris","Tests","Avec le métronome, sans s'arrêter","À vérifier","Haute","")]: c.ajouter(wb,t,p,d,st,pr,preuve=pv)
c.enregistrer(wb,F)

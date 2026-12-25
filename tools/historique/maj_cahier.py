import sys,importlib.util
from openpyxl import load_workbook
s=importlib.util.spec_from_file_location("c","cahier.py");c=importlib.util.module_from_spec(s);s.loader.exec_module(c)
F="CAHIER-DE-CHARGE.xlsx";wb=load_workbook(F);f=wb["Tâches"]
c.changer(wb,5,"Fait","Message de Daniel du 25/12/2026")
f["D9"]="Accompagner le culte de son église, jouer du classique, du jazz et du reggae"
f["D5"]="8 écrans : accueil, séance, leçon classique, programme, examen, progrès, théorie, chants"
f["D13"]="Chants du culte, classiques et exercices libres de droits"
for t,p,d,pr in [("Donner 10 chants de l'église, avec leur ton","Choix de Daniel","Ce seront les premiers chants de l'appli","Haute"),
("Coder les grilles de chants","Appli","Accords, changement de ton, façons d'accompagner","Haute"),
("Coder la théorie jouée au clavier","Appli","Une leçon compte seulement une fois jouée","Haute"),
("Coder les styles : pentatonique, reggae, jazz","Appli","","Normale")]: c.ajouter(wb,t,p,d,"À faire",pr)
c.enregistrer(wb,F)

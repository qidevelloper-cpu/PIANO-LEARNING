import importlib.util
from openpyxl import load_workbook
s=importlib.util.spec_from_file_location("c","cahier.py");c=importlib.util.module_from_spec(s);s.loader.exec_module(c)
F="CAHIER-DE-CHARGE.xlsx";wb=load_workbook(F)
A="Appli « Touche, mon piano », version 5"
for t,p,d,st,pr,pv in [("Exploiter le livre de Chuan C. Chang","Livres","Chapitre 1 surtout. Chapitre 3, accordage, non repris","Fait","Haute",A),
("Atelier : apprendre un chant passage par passage","Appli","Découpage, 7 marches, séance guidée de 2 à 6 min","Fait","Haute",A),
("Préparer le prochain culte jour par jour","Appli","Date, chants, consignes et tempos","Fait","Haute",A),
("11 gestes à tester à chaque main","Appli","Avec doigts, écoute et métronome","Fait","Moyenne",A),
("Doigtés des 24 gammes, majeures et mineures harmoniques","Appli","Deux mains, tableaux de la page 74","Fait","Moyenne",A+", 48 doigtés testés"),
("Découper un vrai chant et travailler un passage au piano","Tests","Avec la séance guidée","À vérifier","Haute",""),
("Choisir la date et les chants du prochain culte","Tests","Onglet Chants, puis Culte","À faire","Haute","")]: c.ajouter(wb,t,p,d,st,pr,preuve=pv)
c.enregistrer(wb,F)

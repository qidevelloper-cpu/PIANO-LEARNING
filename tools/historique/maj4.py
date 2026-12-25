import importlib.util
from openpyxl import load_workbook
s=importlib.util.spec_from_file_location("c","cahier.py");c=importlib.util.module_from_spec(s);s.loader.exec_module(c)
F="CAHIER-DE-CHARGE.xlsx";wb=load_workbook(F)
A="Appli « Touche, mon piano », version 3"
for t,p,d,st,pr,pv in [("Vérifier les 300 accords du guide de Benoît Tournan","Livres","288 accords et 12 accords avec basse, relevés touche par touche","Fait","Haute","288 sur 288 conformes"),
("Dictionnaire d'accords avec tous les renversements","Appli","348 accords, doigts, usage, écritures, autre basse","Fait","Haute",A),
("Entraînement sur 1092 positions au clavier","Appli","Révision espacée, 2 accords nouveaux par série","Fait","Haute",A),
("Relier les accords d'un chant au dictionnaire","Appli","Toucher un accord, ou s'entraîner sur tout le chant","Fait","Haute",A),
("Faire une première série d'accords au piano","Tests","Vérifier que les touches sont assez grandes sur le téléphone","À vérifier","Haute","")]: c.ajouter(wb,t,p,d,st,pr,preuve=pv)
c.enregistrer(wb,F)

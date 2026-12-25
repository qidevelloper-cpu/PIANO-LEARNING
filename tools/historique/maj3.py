import importlib.util
from openpyxl import load_workbook
s=importlib.util.spec_from_file_location("c","cahier.py");c=importlib.util.module_from_spec(s);s.loader.exec_module(c)
F="CAHIER-DE-CHARGE.xlsx";wb=load_workbook(F)
A="Appli « Touche, mon piano », version 2"
c.changer(wb,11,"En cours",A); c.changer(wb,19,"Fait",A+" : cahier, question puis piano")
wb["Tâches"]["D15"]="Reste la partition et le suivi des morceaux classiques"
for t,p,d,st,pr,pv in [("Lire les 4 livres de Philip Jackson","Livres","Le cycle des quintes et les 3 cahiers d'exercices","Fait","Haute","1 323 pages de PDF"),
("Mettre les 211 exercices des cahiers dans l'appli","Livres","Correction, page du livre, autre ton à la révision","Fait","Haute","210 réponses comparées aux corrigés"),
("Trouver le ton d'un chant à partir de ses accords","Appli","Onglet Ton et fiche du chant","Fait","Haute",A),
("Parties pour trompette, sax et cor, et changement de ton","Appli","Dans la fiche du chant","Fait","Normale",A),
("Ajouter 7 progressions et 11 gammes des livres","Appli","Basse qui monte, triton, Bartók, mineur, modes","Fait","Normale",A),
("Faire une première série du cahier au piano","Tests","Dire ce qui est trop dur ou pas clair","À vérifier","Haute","")]: c.ajouter(wb,t,p,d,st,pr,preuve=pv)
c.enregistrer(wb,F)

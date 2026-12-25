import importlib.util
from openpyxl import load_workbook
s=importlib.util.spec_from_file_location("c","cahier.py");c=importlib.util.module_from_spec(s);s.loader.exec_module(c)
F="CAHIER-DE-CHARGE.xlsx";wb=load_workbook(F);w=wb["Tâches"]
nums={str(w.cell(r,3).value):w.cell(r,1).value for r in range(5,w.max_row+1) if w.cell(r,3).value}
n=lambda d:next(r-4 for r in range(5,w.max_row+1) if str(w.cell(r,3).value or '').startswith(d))
for d in ["Corriger le bouton Retour","Agrandir les accords","Montrer les accords du passage"]: c.changer(wb,n(d),"Fait","Commit 3521556, testé")
c.changer(wb,n("Installer sur le téléphone"),"À vérifier","https://qidevelloper-cpu.github.io/PIANO-LEARNING/")
c.enregistrer(wb,F)

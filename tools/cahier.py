#!/usr/bin/env python3
"""Cahier de charge Excel d'un projet : tâches faites, en cours et à faire.

Usage : python3 cahier.py FICHIER.xlsx creer "Nom du projet"
        python3 cahier.py FICHIER.xlsx ajouter "Tâche" --partie P --detail D --statut S --priorite Haute
        python3 cahier.py FICHIER.xlsx statut NUMERO "Fait" [--preuve "commit, lien ou fichier"]
        python3 cahier.py FICHIER.xlsx liste [STATUT]
Les cases, les totaux et le tableau de bord sont des formules : ils suivent aussi les changements faits à la main.
"""
import argparse
import datetime
import subprocess
import sys
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

STATUTS = ["À faire", "En cours", "À vérifier", "Fait"]
CASES = {"Fait": "☑", "En cours": "◐", "À vérifier": "?"}
COULEURS = {"À faire": "FFF3C4", "En cours": "CFE0FF", "À vérifier": "FFD9E2", "Fait": "C9F2E4"}
COLONNES = [("N°", 6), ("Case", 7), ("Tâche", 46), ("Détail", 52), ("Partie", 20), ("Statut", 13), ("Priorité", 11), ("Demandée le", 13), ("Terminée le", 13), ("Preuve ou lien", 34)]
PREMIERE, DERNIERE = 5, 304  # 300 lignes prêtes
T, B = "Tâches", "Tableau de bord"
FIN = Side(style="thin", color="CFC5B1")
POLICE = "Arial"


def style(c, taille=11, gras=False, fond=None, couleur="161513", centre=False):
    c.font = Font(name=POLICE, size=taille, bold=gras, color=couleur)
    c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center" if centre else "left")
    if fond:
        c.fill = PatternFill("solid", fgColor=fond)


def feuille_taches(wb, projet):
    f = wb.create_sheet(T)
    f["A1"] = f"Cahier de charge : {projet}"
    style(f["A1"], 16, True)
    f["A2"] = "Change seulement la colonne Statut : la case se coche toute seule. Pour ajouter une tâche, écris sur la première ligne vide."
    style(f["A2"], 10)
    f["A1"].alignment = f["A2"].alignment = Alignment(vertical="center")
    for i, (nom, largeur) in enumerate(COLONNES, 1):
        c = f.cell(PREMIERE - 1, i, nom)
        style(c, 11, True, "161513", "FFFFFF", True)
        f.column_dimensions[c.column_letter].width = largeur
    plage = lambda col, bas=DERNIERE: f"{col}${PREMIERE}:{col}{'$' if bas == DERNIERE else ''}{bas}"
    for r in range(PREMIERE, DERNIERE + 1):
        f[f"A{r}"] = f'=IF(C{r}="","",ROW()-{PREMIERE - 1})'
        f[f"B{r}"] = f'=IF(C{r}="","",IF(F{r}="Fait","☑",IF(F{r}="En cours","◐",IF(F{r}="À vérifier","?","☐"))))'
        # Rangs cachés : ils alimentent les listes du tableau de bord.
        f[f"L{r}"] = f'=IF(F{r}="En cours",COUNTIF({plage("F", r)},"En cours"),"")'
        f[f"M{r}"] = (
            f'=IF(F{r}<>"À faire","",IF(G{r}="Haute",COUNTIFS({plage("F", r)},"À faire",{plage("G", r)},"Haute"),'
            f'COUNTIFS({plage("F")},"À faire",{plage("G")},"Haute")+COUNTIFS({plage("F", r)},"À faire",{plage("G", r)},"<>Haute")))'
        )
        f[f"N{r}"] = f'=IF(F{r}="À vérifier",COUNTIF({plage("F", r)},"À vérifier"),"")'
        for col in "ABCDEFGHIJ":
            c = f[f"{col}{r}"]
            style(c, 16 if col == "B" else 11, col in "BC", centre=col in "ABFGHI")
            c.border = Border(bottom=FIN)
            if col in "HI":
                c.number_format = "dd/mm/yyyy"
    for col in "LMN":
        f.column_dimensions[col].hidden = True
    for col, liste in (("F", STATUTS), ("G", ["Haute", "Normale", "Basse"])):
        v = DataValidation(type="list", formula1='"' + ",".join(liste) + '"', allow_blank=True)
        f.add_data_validation(v)
        v.add(f"{col}{PREMIERE}:{col}{DERNIERE}")
    for s, couleur in COULEURS.items():
        regle = FormulaRule(formula=[f'$F{PREMIERE}="{s}"'], fill=PatternFill("solid", bgColor=couleur))
        f.conditional_formatting.add(f"B{PREMIERE}:F{DERNIERE}", regle)
    f.freeze_panes = f"D{PREMIERE}"
    f.auto_filter.ref = f"A{PREMIERE - 1}:J{DERNIERE}"
    f.page_setup.orientation, f.page_setup.fitToWidth, f.page_setup.fitToHeight = "landscape", 1, 0
    f.sheet_properties.pageSetUpPr.fitToPage = True
    f.print_title_rows = f"{PREMIERE - 1}:{PREMIERE - 1}"


def tableau_de_bord(wb):
    """Réécrit le tableau de bord ; les parties viennent des tâches présentes."""
    if B in wb.sheetnames:
        del wb[B]
    t, f = wb[T], wb.create_sheet(B, 0)
    p = lambda col: f"'{T}'!${col}${PREMIERE}:${col}${DERNIERE}"
    f["A1"] = f"='{T}'!A1"
    style(f["A1"], 18, True)
    f["A1"].alignment = Alignment(vertical="center")
    for col, w in zip("ABCDEF", (40, 13, 13, 13, 13, 13)):
        f.column_dimensions[col].width = w

    def entete(r, noms):
        for i, n in enumerate(noms, 1):
            style(f.cell(r, i, n), 11, True, "161513", "FFFFFF", i > 1)

    entete(3, ["Avancement", *STATUTS, "Total"])
    f["A4"] = f'=REPT("█",ROUND(20*IF(F4=0,0,E4/F4),0))&REPT("░",20-ROUND(20*IF(F4=0,0,E4/F4),0))'
    for col, s in zip("BCDE", STATUTS):
        f[f"{col}4"] = f'=COUNTIF({p("F")},"{s}")'
    f["F4"] = "=SUM(B4:E4)"
    f["A5"], f["B5"] = "Part des tâches faites", "=IF(F4=0,0,E4/F4)"
    f["B5"].number_format = "0%"
    for col in "ABCDEF":
        style(f[f"{col}4"], 14, True, centre=col != "A", fond=dict(zip("BCDE", COULEURS.values())).get(col))
    style(f["A4"], 11)  # la barre doit tenir sur une ligne
    style(f["A5"])
    style(f["B5"], 12, True, centre=True)
    r = 7
    for titre, col, n in (("En ce moment", "L", 5), ("À faire ensuite", "M", 8), ("Daniel doit vérifier", "N", 6)):
        entete(r, [titre, "", "", "", "", ""])
        f.merge_cells(f"A{r}:F{r}")
        for i in range(1, n + 1):
            c = f.cell(r + i, 1, f'=IFERROR(INDEX({p("C")},MATCH({i},{p(col)},0)),"")')
            style(c)
            f.merge_cells(f"A{r + i}:F{r + i}")
        r += n + 2
    entete(r, ["Partie", *STATUTS, "Total"])
    parties = sorted({t[f"E{x}"].value for x in range(PREMIERE, DERNIERE + 1) if t[f"E{x}"].value})
    for i, nom in enumerate(parties, r + 1):
        style(f.cell(i, 1, nom), gras=True)
        for j, s in enumerate(STATUTS, 2):
            style(f.cell(i, j, f'=COUNTIFS({p("E")},$A{i},{p("F")},"{s}")'), centre=True)
        style(f.cell(i, 6, f"=SUM(B{i}:E{i})"), gras=True, centre=True)
    f.sheet_view.showGridLines = False
    f.page_setup.fitToWidth, f.page_setup.fitToHeight = 1, 0
    f.sheet_properties.pageSetUpPr.fitToPage = True
    wb.active = 0
    for g in wb:  # une seule feuille sélectionnée, sinon Excel écrit dans les deux à la fois
        g.sheet_view.tabSelected = g.title == B


def lignes(f):
    return [r for r in range(PREMIERE, DERNIERE + 1) if f[f"C{r}"].value]


def ajouter(wb, tache, partie="", detail="", statut="À faire", priorite="Normale", demande=None, fini=None, preuve=""):
    f = wb[T]
    r = next((x for x in range(PREMIERE, DERNIERE + 1) if not f[f"C{x}"].value), None)
    if r is None:
        sys.exit("Les 300 lignes sont pleines : agrandir DERNIERE dans cahier.py.")
    jour = demande or datetime.date.today()
    for col, v in zip("CDEFGHIJ", (tache, detail, partie, statut, priorite, jour, fini or (jour if statut == "Fait" else None), preuve)):
        f[f"{col}{r}"] = v
    return r - PREMIERE + 1


def changer(wb, numero, statut, preuve):
    f, r = wb[T], numero + PREMIERE - 1
    if not PREMIERE <= r <= DERNIERE or not f[f"C{r}"].value:
        sys.exit(f"Aucune tâche numéro {numero}.")
    f[f"F{r}"] = statut
    f[f"I{r}"] = datetime.date.today() if statut == "Fait" else None
    if preuve:
        f[f"J{r}"] = preuve


def enregistrer(wb, fichier):
    tableau_de_bord(wb)
    wb.save(fichier)
    # Calcule les formules pour les aperçus de téléphone, quand l'outil est disponible.
    outil = Path("/mnt/skills/public/xlsx/scripts/recalc.py")
    if outil.exists():
        print(subprocess.run([sys.executable, str(outil), str(fichier), "90"], capture_output=True, text=True).stdout.strip())


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("fichier", type=Path)
    s = a.add_subparsers(dest="action", required=True)
    s.add_parser("creer").add_argument("projet")
    x = s.add_parser("ajouter")
    x.add_argument("tache")
    x.add_argument("--partie", default="Général")
    x.add_argument("--detail", default="")
    x.add_argument("--statut", choices=STATUTS, default="À faire")
    x.add_argument("--priorite", choices=["Haute", "Normale", "Basse"], default="Normale")
    x = s.add_parser("statut")
    x.add_argument("numero", type=int)
    x.add_argument("statut", choices=STATUTS)
    x.add_argument("--preuve", default="")
    s.add_parser("liste").add_argument("statut", nargs="?", choices=STATUTS)
    a = a.parse_args()
    if a.action == "creer":
        if a.fichier.exists():
            sys.exit("Ce cahier existe déjà : rien n'a été changé.")
        wb = Workbook()
        wb.remove(wb.active)
        feuille_taches(wb, a.projet)
        return enregistrer(wb, a.fichier)
    if not a.fichier.exists():
        sys.exit("Cahier introuvable. Le créer d'abord avec « creer ».")
    wb = load_workbook(a.fichier)
    if a.action == "liste":
        f = wb[T]
        for r in lignes(f):
            etat = f[f"F{r}"].value or "À faire"
            if a.statut in (None, etat):
                print(f"{r - PREMIERE + 1:>3} {CASES.get(etat, '☐')} [{etat}] {f[f'E{r}'].value} : {f[f'C{r}'].value}")
        return None
    if a.action == "ajouter":
        print("Tâche numéro", ajouter(wb, a.tache, a.partie, a.detail, a.statut, a.priorite))
    else:
        changer(wb, a.numero, a.statut, a.preuve)
    return enregistrer(wb, a.fichier)


if __name__ == "__main__":
    main()

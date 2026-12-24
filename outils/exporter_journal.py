"""Exporte en CSV les visites d'un journal de la démo Mall8 (FR-024).

Le jeu doit avoir été lancé avec -Mall8DemoTrace ou -Mall8DemoQA. Lecture seule du journal.
Exemple : python -B outils/exporter_journal.py <Windows.log> --sortie visites.csv
Durée : de l'apparition de la visite au verdict, à l'horloge du poste (sans valeur de jeu si -UseFixedTimeStep).
"""
import argparse, csv, re, sys
from datetime import datetime
from pathlib import Path

LINE = re.compile(r"^\[([\d.:-]+)\]\[\s*\d+\].*MALL8 DEMO (PRESENT|VERDICT|LINK_END)\b(.*)$")
COLUMNS = ["visite", "etage", "tiree", "active", "decision", "resultat", "destination", "enregistre", "duree_s"]


def visits(text):
    shown, rows = {}, []
    for line in text.splitlines():
        m = LINE.search(line)
        if not m: continue
        at = datetime.strptime(m[1], "%Y.%m.%d-%H.%M.%S:%f")
        data = dict(re.findall(r"(\w+)=(\S+)", m[3]))
        if m[2] == "PRESENT":
            if shown and int(data["visit"]) < max(map(int, shown)): shown = {}   # nouvelle partie : les numéros repartent
            shown.setdefault(data["visit"], (at, data["drawn"]))
        elif m[2] == "VERDICT":
            begun, drawn = shown.get(data["visit"], (None, ""))
            rows.append([data["visit"], data["floor"], drawn, data["presented"],
                         {"descend": "descente", "return": "retour"}.get(data["choice"], data["choice"]),
                         "juste" if data["correct"] == "1" else "erreur", data["destination"],
                         "oui" if data["saved"] == "1" else "non",
                         f"{(at - begun).total_seconds():.2f}" if begun else ""])
    return rows


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", newline="")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("journal", type=Path)
    parser.add_argument("--sortie", type=Path)
    a = parser.parse_args()
    rows = visits(a.journal.read_text("utf-8", "replace"))
    if not rows: sys.exit("Aucune décision dans ce journal. Le jeu était-il lancé avec -Mall8DemoTrace ?")
    out = a.sortie.open("w", encoding="utf-8-sig", newline="") if a.sortie else sys.stdout
    writer = csv.writer(out, delimiter=";")
    writer.writerow(COLUMNS); writer.writerows(rows)
    if a.sortie: out.close(); print(f"{len(rows)} visite(s) · {a.sortie}")

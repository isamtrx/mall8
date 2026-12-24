"""Mesures et plan des ancrages, à partir du relevé de MeasureMall8Demo.py (lecture seule de la carte).

Exemple : python -B outils/releve_carte.py <carte.json> <dossier de sortie>
"""
import json, math, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")
source, out = Path(sys.argv[1]), Path(sys.argv[2])
actors = json.loads(source.read_text("utf-8"))["actors"]
DECK, lines = 320, []


def named(text, z=None): return [a for a in actors if text in a["label"] and (z is None or z[0] <= a["low"][2] <= z[1])]
def note(name, value, target, ok): lines.append((name, value, target, "conforme" if ok else "ÉCART"))


# Sol : bandes marchables au niveau du palier et jours entre dalles voisines.
floors = [a for a in actors if a.get("mesh") and any("Terrazzo" in (m or "") for m in a["materials"])]
deck = [a for a in floors if abs(a["high"][2] - DECK) < 1 and a["low"][1] < -40 < a["high"][1] and a["low"][0] < 3000]
spans, gap, end = sorted((a["low"][0], a["high"][0]) for a in deck), 0.0, None
for lo, hi in spans:
    if end is not None: gap = max(gap, lo - end)
    end = hi if end is None else max(end, hi)
note("Sol du palier, jour entre dalles", f"{gap:.2f} cm sur {(end - spans[0][0]) / 100:.1f} m", "aucun jour", gap <= 0.05)
# Dalles de la galerie : l'arrière-boutique est exclue par la largeur courante.
low = max(a["low"][1] for a in deck if a["high"][0] - a["low"][0] > 600)
high = min(a["high"][1] for a in deck if a["high"][0] - a["low"][0] > 600)
note("Largeur utile de la galerie", f"{(high - low) / 100:.2f} m", "5 m", abs(high - low - 500) < 10)
ceiling = [a for a in actors if any("AcousticCeiling" in (m or "") for m in a.get("materials") or []) and a["low"][2] > 600]
height = min(a["low"][2] for a in ceiling) - DECK
note("Hauteur libre sous plafond", f"{height / 100:.2f} m", "3,2 m", abs(height - 320) < 5)
eyes = {round(a["at"][2] - DECK) for a in actors if a["class"] == "TargetPoint" and a["label"].startswith("Vue d")}
note("Hauteur de regard des poses de lecture", f"{sorted(eyes)} cm", "165 cm", eyes == {165})
rails = [a for a in actors if "main courante" in a["label"] and DECK < a["low"][2] < 640]
note("Main courante des garde-corps", f"{min(a['high'][2] for a in rails) - DECK:.0f} à {max(a['high'][2] for a in rails) - DECK:.0f} cm, {len(rails)} tronçons",
     "au moins 100 cm", bool(rails) and min(a["high"][2] for a in rails) - DECK >= 100)
glass = [a for a in actors if any("GuardGlass" in (m or "") for m in a.get("materials") or [])]
thick = {round(min(a["high"][i] - a["low"][i] for i in (0, 1)), 1) for a in glass}
clamps = [a for a in actors if "pince inox" in a["label"] or "sabot" in a["label"]]
note("Verre des garde-corps", f"{sorted(thick)} cm, {len(glass)} panneaux, {len(clamps)} fixations", "épais et fixé", min(thick) >= 1 and len(clamps) >= len(glass))
back = [a for a in actors if "fond opaque" in a["label"] or ("fond" in a["label"].lower() and any("fabricwall" in (m or "") for m in a.get("materials") or []))]
depths = sorted({round((-300 - a["high"][1]) / 100, 2) for a in back if a["high"][1] < -300 and a["low"][2] >= DECK - 5})
note("Profondeur derrière les vitrines", " ; ".join(f"{d:.2f}" for d in depths) + " m", "2 à 3 m", bool(depths) and min(depths) >= 2)
floating = [a["label"] for a in actors if a.get("mesh") and not a["hidden"] and any("WorldGridMaterial" in (m or "") for m in a["materials"])]
note("Volumes visibles sans matériau", f"{len(floating)} {sorted(set(floating))[:4]}", "0", not floating)
size = {}
for a in actors:
    if a.get("text"): size[a["text"]] = min(a["textSize"], size.get(a["text"], 999))
# Minute d'arc : 1 px vaut fov/largeur ; les capitales de Roboto font 0,71 du corps.
for text in ("DESCENTE", "SORTIE", "7"):
    cap = 0.71 * size[text]
    pixels = cap / 1000 * (1920 / 2) / math.tan(math.radians(85 / 2))
    note(f"« {text} » lu à 10 m", f"capitale {cap:.0f} cm, soit {pixels:.0f} px en 1080p", "au moins 12 px", pixels >= 12)
fonts = {(a["font"].split(".")[-1]) for a in actors if a.get("text")}
note("Police des panneaux", ", ".join(sorted(fonts)), "tracé net à toute distance", fonts == {"RobotoDistanceField"})

report = ["| Mesure | Relevé | Attendu | Résultat |", "| --- | --- | --- | --- |"] + [f"| {' | '.join(row)} |" for row in lines]
(out / "mesures-carte.md").write_text("\n".join(report) + "\n", "utf-8")
print("\n".join(report))

# Plan vu de dessus, un cadre par niveau.
levels = (("Galerie (+8, sol à 3,20 m)", 200, 700, (-2100, -1250, 4650, 350)), ("Palier bas", -60, 199, (3450, -350, 4650, 1150)),
          ("Rez-de-chaussée", -2300, -1700, (700, 300, 2500, 1500)))
font, small = ImageFont.truetype("arial.ttf", 22), ImageFont.truetype("arial.ttf", 17)
S = 0.42
sheet = Image.new("RGB", (int(6750 * S) + 60, 1560), "white"); draw = ImageDraw.Draw(sheet)
offsets = ((30, 50), (30, 830), (900, 830))
GATES = {"Return": 260, "Down": 260, "Street": 260, "Learn": 260, "SeamDown": 120, "SeamReturn": 120, "ArrivalLink": 120, "GroundLink": 120,
         "JointCurtain": 275, "JointAnnounce": 275, "JointTicket": 275}
for (title, z0, z1, (x0, y0, x1, y1)), (ox, oy) in zip(levels, offsets):
    put = lambda x, y: (ox + (x - x0) * S, oy + (y - y0) * S)
    draw.text((ox, oy - 34), title, "black", font)
    for a in actors:
        if not a.get("mesh") or a["high"][2] < z0 or a["low"][2] > z1 or a["low"][0] < x0 - 900 or a["high"][0] > x1 + 900: continue
        p, q = put(max(a["low"][0], x0), max(a["low"][1], y0)), put(min(a["high"][0], x1), min(a["high"][1], y1))
        if p[0] < q[0] and p[1] < q[1]:
            if a in floors: draw.rectangle((*p, *q), fill="#f1ede2")
            elif a["high"][2] - a["low"][2] > 60: draw.rectangle((*p, *q), outline="#b5b0a4")
    for a in actors:
        tags = [t.split("Demo.")[1] for t in a["tags"] if "Mall8.Demo." in t]
        x, y, z = a["at"]
        if not tags or not (z0 <= z <= z1 and x0 <= x <= x1 and y0 <= y <= y1): continue
        px, py = put(x, y)
        if a["class"] == "TargetPoint":
            half, r = GATES.get(tags[0], 0), math.radians(a["yaw"])
            color = "#b3261e" if tags[0].startswith("Joint") else "#0b57d0"
            if half: draw.line((*put(x - math.sin(r) * -half, y - math.cos(r) * half), *put(x - math.sin(r) * half, y + math.cos(r) * half)), fill=color, width=3)
            draw.line((px, py, px + 32 * math.cos(r), py + 32 * math.sin(r)), fill=color, width=4)
            draw.text((px + 6, py + 6), tags[0], color, small)
        elif tags[0] not in ("Basin", "Void", "LearnSign"):
            draw.ellipse((px - 5, py - 5, px + 5, py + 5), fill="#146c2e"); draw.text((px + 7, py - 20), tags[0], "#146c2e", small)
draw.text((1500, 1500), "Bleu : repères et seuils. Rouge : déclencheurs. Vert : objets et sons mobiles.", "black", small)
sheet.save(out / "plan-ancrages.png")
sys.exit(any(row[3] == "ÉCART" for row in lines))

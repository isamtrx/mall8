"""Plan continu au clavier, de l'arrivée au +1 jusqu'à la rue, sans replacement par commande (FR-028).

--reglage : mêmes touches sans rendu, pour contrôler le trajet. Sans son : le film ne prouve que l'image et la marche.
Exemple : python -B Filmer-Descente.py --package local/mall8/Windows/Demo-R5 --proof <dossier>
"""
import argparse, importlib.util, shutil, subprocess, sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
spec = importlib.util.spec_from_file_location("livraison", Path(__file__).with_name("Verifier-Livraison.py"))
base = importlib.util.module_from_spec(spec); spec.loader.exec_module(base)
# Images à 30 i/s : (touche, durée). Le palier bas et le couloir d'arrivée se prennent en pas de côté, regard droit devant.
ROUTE = [("W", 455), ("D", 49), ("W", 110)]

parser = argparse.ArgumentParser()
parser.add_argument("--package", required=True); parser.add_argument("--proof", required=True)
parser.add_argument("--reglage", action="store_true")
a = parser.parse_args()
bench = base.Bench(a.package, a.proof)
cal = base.Calendar().cross("Learn").force(1, "Normal").state(20)
begin = cal.frame
for key, held in ROUTE: cal.key(key, held).state(3)
cal.state(40)
command = bench.command
bench.command = lambda *args, **options: command(*args, **options) + ([] if a.reglage else ["-dumpmovie"])
run, profile, code, events = bench.play("reglage" if a.reglage else "film", cal, render=not a.reglage, timeout=1500)
for kind, data, _ in events:
    if kind in ("STATE", "VERDICT", "LINK_END", "STREET", "PRESENT"):
        print(kind, *(f"{k}={data[k]}" for k in ("floor", "x", "y", "z", "choice", "correct", "destination", "to_x", "to_y") if k in data))
base.need(code == 0, f"exécution {code}")
base.need(not [e for e in events if e[0] == "SCENE"], "scène en défaut")
base.need(len(base.pick(events, "VERDICT")) == 1 and len(base.pick(events, "STREET")) == 1, "la rue n'est pas atteinte")
if not a.reglage:
    frames = sorted(profile.rglob("MovieFrame*"))
    base.need(frames, "aucune image enregistrée")
    start = max(0, len(frames) - (cal.frame + 20 - begin))
    pattern = str(frames[0]).replace(frames[0].stem, "MovieFrame%05d")
    film = bench.proof / "Descente du +1 à la rue.mp4"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-framerate", "30", "-start_number",
                    str(int(frames[0].stem[-5:]) + start), "-i", pattern, "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", "-threads", "2", str(film)], check=True)
    for f in frames: f.unlink()
    print(f"{len(frames) - start} images · {film}")

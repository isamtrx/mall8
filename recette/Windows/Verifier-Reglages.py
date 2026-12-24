"""Réglages au clavier dans la vraie fenêtre du jeu, puis relance (T026). Profil isolé, mode joueur, son coupé.

Les touches sont postées à la seule fenêtre du jeu lancé ici : ni souris, ni autre application touchées.
Exemple : python -B Verifier-Reglages.py --package local/mall8/Windows/Demo-R4 --proof <dossier>
"""
import argparse, configparser, ctypes, importlib.util, json, os, re, subprocess, sys, time
from ctypes import wintypes
from datetime import datetime
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
spec = importlib.util.spec_from_file_location("livraison", Path(__file__).with_name("Verifier-Livraison.py"))
base = importlib.util.module_from_spec(spec); spec.loader.exec_module(base)
user = ctypes.windll.user32
KEYS = {"Enter": 0x0D, "Escape": 0x1B, "PageUp": 0x21, "PageDown": 0x22, "Left": 0x25, "Up": 0x26, "Right": 0x27,
        "Down": 0x28, **{f"F{i}": 0x6F + i for i in range(1, 13)}, **{f"NumPad{i}": 0x60 + i for i in range(10)}}
EXTENDED = {"PageUp", "PageDown", "Left", "Up", "Right", "Down"}


def window(pid):
    found = []
    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def visit(handle, _):
        owner = wintypes.DWORD()
        user.GetWindowThreadProcessId(handle, ctypes.byref(owner))
        name = ctypes.create_unicode_buffer(64); user.GetClassNameW(handle, name, 64)
        if owner.value == pid and user.IsWindowVisible(handle) and name.value == "UnrealWindow": found.append(handle)
        return True
    user.EnumWindows(visit, 0)
    return found[0] if found else None


def press(handle, name):
    code = KEYS.get(name) or ord(name)
    scan = user.MapVirtualKeyW(code, 0) << 16 | (1 << 24 if name in EXTENDED else 0)
    user.PostMessageW(handle, 0x100, code, scan | 1); time.sleep(0.6)
    user.PostMessageW(handle, 0x101, code, scan | 1 | 3 << 30); time.sleep(0.6)


def session(bench, name, profile, keys, ready="MALL8 DEMO OPEN"):
    run = bench.proof / f"{name}-{datetime.now():%Y%m%d-%H%M%S}"; run.mkdir(parents=True)
    base.foreign_game(bench.pids); base.wait_memory(1.0, 4.0)
    args = [str(bench.exe), "/Game/Mall8/Demo/Mall8Demo", "-d3d11", "-windowed", "-ResX=960", "-ResY=540", "-NoSplash",
            "-NoSound", "-Mall8DemoTrace", f"-UserDir={profile}", f"-abslog={run / 'Windows.log'}", "-forcelogflush"]
    process = subprocess.Popen(args, cwd=bench.exe.parent); bench.pids.add(process.pid)
    try:
        end = time.time() + 90
        log = run / "Windows.log"
        while time.time() < end and not re.search(ready, log.read_text("utf-8", "replace") if log.exists() else ""): time.sleep(0.5)
        handle = window(process.pid)
        base.need(handle, "fenêtre du jeu introuvable")
        time.sleep(4)
        for key in keys: press(handle, key)
        time.sleep(1)
        user.PostMessageW(handle, 0x10, 0, 0)
        process.wait(40)
    finally:
        if process.poll() is None: process.kill(); process.wait()
    return run, base.read(run / "Windows.log")


def options(profile):
    ini = configparser.ConfigParser(strict=False, interpolation=None, comment_prefixes=(";",))
    ini.read(Path(profile) / "Saved/Config/Windows/GameUserSettings.ini", encoding="utf-8-sig")
    return dict(ini["Mall8.Demo.Options"]) if ini.has_section("Mall8.Demo.Options") else {}


def conclude(bench, checks, **more):
    ok = all(checks.values())
    (bench.proof / "bilan.json").write_text(json.dumps({"paquet": str(bench.package), "sha256": bench.sha,
        "date": datetime.now().isoformat(), "controles": checks, "ok": ok, **more}, indent=1, ensure_ascii=False), "utf-8")
    print(json.dumps(checks, ensure_ascii=False)); print("OK" if ok else "ÉCHEC")
    return not ok


def touches(bench):
    """Chacune des quatre touches ouvre sa réaffectation, rangée du haut puis pavé numérique ; un doublon est refusé."""
    checks, seen = {}, {}
    for name, keys in (("rangee", "1234"), ("pave", ("NumPad1", "NumPad2", "NumPad3", "NumPad4"))):
        profile = bench.proof / f"profil-{name}-{datetime.now():%Y%m%d-%H%M%S}"; profile.mkdir()
        # I J K L aux quatre directions, puis I demandé pour Droite : refusé, L doit rester.
        session(bench, name, profile, ["F2", keys[0], "I", keys[1], "J", keys[2], "K", keys[3], "L", keys[3], "I", "Escape", "Escape"])
        seen[name] = options(profile)
        got = [seen[name].get(k) for k in ("forward", "back", "left", "right")]
        print(name, got); checks[name] = got == ["I", "J", "K", "L"]
    return conclude(bench, checks, ecrit=seen)


def archive(bench):
    """Emplacement tronqué, comme après une coupure en cours d'écriture : A archive, puis la visite valide reprend."""
    _, profile, code, events = bench.play("depart", base.Calendar().cross("Learn").force(5, "A03"))
    files = sorted(base.slots(profile).glob("run.*"), key=lambda f: f.stat().st_mtime_ns)
    base.need(code == 0 and len(files) == 2, "deux emplacements attendus")
    damaged, kept = files[1], files[0].read_bytes()   # le dernier écrit est celui qu'une coupure abîme
    damaged.write_bytes(damaged.read_bytes()[:20])
    before = damaged.read_bytes()
    run, events = session(bench, "archive", profile, ["A", "Enter"], ready="Took .* seconds to LoadMap")
    left = list(base.slots(profile).iterdir())
    saved = [f for f in left if ".endommage-" in f.name]
    opened = base.pick(events, "OPEN")
    print([f.name for f in left], opened)
    return conclude(bench, {"fichier abime conserve": len(saved) == 1 and saved[0].read_bytes() == before,
        "partie rouverte": len(opened) == 1, "visite presentee": len(base.pick(events, "PRESENT")) == 1}, ouverture=opened)


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--package", required=True); p.add_argument("--proof", required=True)
    p.add_argument("--lot", choices=["reglages", "touches", "archive"], default="reglages")
    a = p.parse_args()
    if a.lot != "reglages": sys.exit({"touches": touches, "archive": archive}[a.lot](base.Bench(a.package, Path(a.proof) / a.lot)))
    bench = base.Bench(a.package, Path(a.proof) / "reglages")
    profile = bench.proof / f"profil-{datetime.now():%Y%m%d-%H%M%S}"; profile.mkdir()
    checks = {}
    # Menu, options : FOV +10, sensibilité +0,04, volume -30 %, balancement, flou, sous-titres, avancer = I, conflit S refusé.
    first = ["F2", "Right", "Right", "PageUp", "PageUp", "F7", "F7", "F7", "B", "M", "T", "1", "I", "2", "I", "Escape", "Escape", "Enter"]
    run, events = session(bench, "ecriture", profile, first)
    saved = options(profile)
    print("Enregistré :", saved)
    checks["reglages ecrits"] = (float(saved.get("fov", 0)), round(float(saved.get("sensitivity", 0)), 2),
        round(float(saved.get("volume", 9)), 1), saved.get("forward"), saved.get("back", "")) == (95.0, 0.20, 0.7, "I", "")
    checks["bascules ecrites"] = [saved.get(k, "?").lower() for k in ("motion", "blur", "subtitles")] == ["true", "true", "false"]
    checks["partie presentee"] = len(base.pick(events, "PRESENT")) == 1
    # Relance : un cran de plus sur chaque curseur prouve que la valeur relue sert de départ, puis retour des touches par défaut.
    run, events = session(bench, "relance", profile, ["F2", "Right", "PageUp", "F7", "B", "Escape"])
    again = options(profile)
    print("Après relance :", again)
    checks["reglages relus"] = (float(again["fov"]), round(float(again["sensitivity"]), 2), round(float(again["volume"]), 1),
                                again["forward"]) == (100.0, 0.22, 0.6, "I")
    checks["bascule relue"] = again["motion"].lower() != saved["motion"].lower() and again["blur"] == saved["blur"] and again["subtitles"] == saved["subtitles"]
    checks["partie independante"] = len(base.pick(events, "OPEN")) == 1 and base.pick(events, "OPEN")[0]["visit"] == "1"
    ok = all(checks.values())
    (bench.proof / "bilan.json").write_text(json.dumps({"paquet": str(bench.package), "sha256": bench.sha, "date": datetime.now().isoformat(),
        "ecrit": saved, "relu": again, "controles": checks, "ok": ok}, indent=1, ensure_ascii=False), "utf-8")
    print(json.dumps(checks, ensure_ascii=False)); print("OK" if ok else "ÉCHEC"); sys.exit(not ok)

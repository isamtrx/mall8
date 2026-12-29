"""Contrôles complémentaires de livraison : seuils, sauvegarde interrompue, tirages, paires visuelles.

Complète Verifier-Demo.ps1 sans le remplacer. Chaque cas lance le paquet dans un profil isolé.
Exemple : python -B Verifier-Livraison.py --package local/mall8/Windows/Demo-R4 --proof <dossier> seuils
Les cas logiques tournent en parallèle (--jobs), sous garde de mémoire. Les rendus se lancent un par un.
"""
import argparse, ctypes, hashlib, json, math, os, random, re, shutil, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
FIELD = re.compile(r"(\w+)=([^\s]+)")
LINE = re.compile(r"MALL8 DEMO (STATE|OPEN|PRESENT|LEARN|GALLERY|STREET|VERDICT|WRITE_PENDING|LINK_START|LINK_END|LINK_FAILED|"
                  r"PLACE_FAILED|SCENE|SAVE|FORCE refused|KEY refused|PLACE)\b(.*)$|MALL8_DEMO_STAGE (\w+) (.*)$")
memory_lock = threading.Lock()


class Memory(ctypes.Structure):
    _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [
        (n, ctypes.c_ulonglong) for n in ("phys", "freePhys", "page", "freePage", "virt", "freeVirt", "ext")]


def free_memory():
    m = Memory()
    m.length = ctypes.sizeof(m)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.freePhys / 2**30, m.freePage / 2**30


def wait_memory(phys=0.9, commit=3.0, limit=60):
    end = time.time() + limit
    while time.time() < end:
        p, c = free_memory()
        if p >= phys and c >= commit:
            return
        time.sleep(1)
    print(f"Mémoire basse, le cas est lancé quand même : {p:.1f} Gio physiques, {c:.1f} Gio engageables")


def foreign_game(own):
    """Un jeu ouvert par quelqu'un d'autre a priorité : ne rien lancer à côté."""
    # Processus terminés que Windows ne libère pas : numéros donnés à la main, un redémarrage les efface.
    bloques = {int(n) for n in os.environ.get("MALL8_PROCESSUS_BLOQUES", "").split(",") if n}
    listing = subprocess.run(["tasklist", "/FO", "CSV", "/NH"], capture_output=True, text=True, errors="replace").stdout
    busy = [line for line in listing.splitlines() if re.match(r'"(Mall8Escalator|UnrealEditor(-Cmd)?|UnrealPak|cl)\.exe"', line) and
            int(line.split('","')[1]) not in own | bloques]
    if busy: raise RuntimeError("Jeu ou fabrication déjà actif, contrôle reporté : " + "; ".join(busy))


class Calendar:
    """Durées exprimées à 30 images/s puis ramenées à la cadence demandée."""
    def __init__(self, fps=30):
        self.frame, self.events, self.k = 95, [], fps / 30

    def add(self, command, delay=4):
        self.frame += max(1, round(delay * self.k))
        self.events.append(f"{self.frame}:{command}")
        return self

    def state(self, delay=5): return self.add("Mall8DemoState", delay)
    def key(self, name, held): return self.add(f"Mall8DemoKey {name} true").add(f"Mall8DemoKey {name} false", held)
    def place(self, gate): return self.add(f"Mall8DemoPlace {gate}")
    def cross(self, gate, held=34): return self.place(gate).key("W", held).state(44)
    def repere(self):
        """Première visite : la plaque n'accepte la fin du repérage qu'après un passage à la porte de service."""
        return self.place("Return").key("W", 8).state(6).cross("Learn")

    def force(self, floor, name): return self.add(f"Mall8DemoForce {floor} {name}").state(45)

    def pose(self, x, y, yaw, z=418.15, pitch=0):
        """Commande du moteur, réservée à la recette, puis retour à la marche au sol."""
        return self.add(f"BugItGo {x} {y} {z} {pitch} {yaw} 0").add("Walk", 1)


class Bench:
    def __init__(self, package, proof):
        self.package = Path(package).resolve()
        self.exe = self.package / "Mall8Escalator/Binaries/Win64/Mall8Escalator.exe"
        self.proof = Path(proof).resolve()
        self.proof.mkdir(parents=True, exist_ok=True)
        self.pids = set()
        self.sha = hashlib.sha256(self.exe.read_bytes()).hexdigest()

    def command(self, run, profile, cal, seed, fps, render, qa=True, fixed=True, tail=20, sound=False):
        args = [str(self.exe), "/Game/Mall8/Demo/Mall8Demo", "-Unattended", "-NoSplash", "-NoVSync",
                "-ExitAfterCsvProfiling", "-Mall8DemoTrace", f"-Mall8DemoSeed={seed}", f"-UserDir={profile}",
                f"-abslog={run / 'Windows.log'}", "-forcelogflush",
                f"-ExecCmds=EnableCheats,CsvProfile Frames={cal.frame + tail}",
                "-csvExecCmds=" + ",".join(cal.events)]
        if fixed: args += ["-UseFixedTimeStep", f"-fps={fps}"]
        if qa: args.append("-Mall8DemoQA")
        if not sound: args.append("-NoSound")
        args += ["-d3d11", "-RenderOffScreen", "-Windowed", "-ResX=1280", "-ResY=720"] if render else ["-NullRHI"]
        return args

    def start(self, name, cal, profile=None, seed=16, fps=30, render=False, qa=True, fixed=True, sound=False):
        run = self.proof / f"{name}-{datetime.now():%Y%m%d-%H%M%S%f}"
        run.mkdir(parents=True)
        profile = Path(profile) if profile else run / "User"
        profile.mkdir(parents=True, exist_ok=True)
        env = dict(os.environ)
        for key, folder in (("TEMP", "Temp"), ("TMP", "Temp"), ("LOCALAPPDATA", "Local"), ("APPDATA", "Roaming")):
            (run / folder).mkdir(exist_ok=True)
            env[key] = str(run / folder)
        cal = cal(run) if callable(cal) else cal
        args = self.command(run, profile, cal, seed, fps, render, qa, fixed, sound=sound)
        with memory_lock:
            foreign_game(self.pids)
            wait_memory(*((1.0, 4.0) if render else (0.9, 3.0)))
            process = subprocess.Popen(args, cwd=self.exe.parent, env=env, creationflags=subprocess.CREATE_NO_WINDOW)
            self.pids.add(process.pid)
            time.sleep(1.5)
        return run, profile, process, args

    def play(self, name, cal, timeout=240, shortcut=False, **options):
        """shortcut : la partie étant finie et son relevé écrit, n'attend pas la fermeture du moteur (environ 10 s)."""
        run, profile, process, args = self.start(name, cal, **options)
        begun = time.time()
        try:
            while shortcut and process.poll() is None and time.time() - begun < timeout:
                log = run / "Windows.log"
                if log.exists() and "CSV finalize time" in log.read_text("utf-8", "replace"):
                    process.kill(); process.wait()
                    break
                time.sleep(0.5)
            else:
                shortcut = False
            code = "relevé complet" if shortcut else process.wait(max(1, timeout - time.time() + begun))
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()
            code = "délai dépassé"
        events = read(run / "Windows.log")
        for folder in ("Temp", "Local", "Roaming"): shutil.rmtree(run / folder, ignore_errors=True)
        (run / "execution.json").write_text(json.dumps({"scenario": name, "exe": str(self.exe), "sha256": self.sha,
            "args": args, "exitCode": code, "seconds": round(time.time() - begun, 1)}, indent=1, ensure_ascii=False), "utf-8")
        return run, profile, code, events


def read(log):
    events = []
    if not log.exists(): return events
    for line in log.read_text("utf-8", "replace").splitlines():
        m = LINE.search(line)
        if m:
            kind = m[1] or "STAGE_" + m[3]
            events.append((kind, dict(FIELD.findall(m[2] or m[4] or "")), line))
    return events


def pick(events, kind): return [e[1] for e in events if e[0] == kind]


def need(ok, text):
    if not ok: raise AssertionError(text)


# --- Seuils (T008) ---------------------------------------------------------------------------------------------
def seuils(bench, jobs, names=()):
    def rebond(gate, fps):
        def build(_):
            c = Calendar(fps).repere().force(8, "Normal" if gate == "Down" else "A01")
            c.place(gate).key("W", 6).state().key("S", 14).state()          # approche, recul : aucun verdict
            c.key("W", 40).state().key("S", 60).state().key("W", 60).state()  # franchi, repassé à rebours, refranchi
            return c
        return build

    def reculons(gate, fps):
        x, yaw, z = (3575, 180, 98.15) if gate == "Down" else (-780, 0, 418.15)
        def build(_):
            c = Calendar(fps).repere().force(8, "Normal" if gate == "Down" else "A01")
            return c.pose(x, 0 if gate == "Down" else -46, yaw, z).key("S", 40).state(20)
        return build

    def arrivee(_):
        # Sortir du sas puis y revenir en restant avant la ligne d'armement ne valide rien.
        c = Calendar().repere().force(8, "Normal")
        return c.state().key("S", 20).state().key("W", 12).state().key("S", 20).state(20)

    cases = {}
    for gate, route in (("Down", "descend"), ("Return", "return")):
        for fps in (20, 30, 60, 120): cases[f"rebond-{gate}-{fps}"] = (rebond(gate, fps), fps, True, route, 1)
        for fps in (20, 60): cases[f"reculons-{gate}-{fps}"] = (reculons(gate, fps), fps, True, route, 1)
    cases["arrivee-sans-verdict"] = (arrivee, 30, True, None, 0)

    def variable(gate):
        """Temps réel : la limite de cadence change toutes les 6 images, de l'approche au franchissement."""
        def build(_):
            c = Calendar().repere().add("t.MaxFPS 60").add("Mall8DemoState", 90)
            c.force(8, "Normal" if gate == "Down" else "A01").add("Mall8DemoState", 90).place(gate)
            c.add("Mall8DemoKey W true")
            for i in range(20): c.add(f"t.MaxFPS {(8, 120, 12, 60)[i % 4]}", 6)
            return c.add("Mall8DemoKey W false").add("t.MaxFPS 60", 1).state(60)
        return build
    for gate, route in (("Down", "descend"), ("Return", "return")): cases[f"variable-{gate}"] = (variable(gate), 30, False, route, 1)

    def one(item):
        name, (build, fps, fixed, route, expected) = item
        run, _, code, events = bench.play(name, build, fps=fps, fixed=fixed)
        verdicts, links = pick(events, "VERDICT"), pick(events, "LINK_START")
        states = pick(events, "STATE")
        need(code == 0 and states, f"exécution {code}")
        need(len(verdicts) == expected and len(links) == expected, f"{len(verdicts)} verdict(s), attendu {expected}")
        if expected: need(verdicts[0]["choice"] == route and verdicts[0]["correct"] == "1", str(verdicts[0]))
        if name.startswith("variable"):
            times = [datetime.strptime(m[1], "%Y.%m.%d-%H.%M.%S:%f") for m in
                     re.finditer(r"\[([\d.:-]+)\]\[[\s\d]+\][^\n]*CSVEvent \"CsvExecCommand : t\.MaxFPS", (run / "Windows.log").read_text("utf-8", "replace"))]
            steps = [(b - a).total_seconds() / 6 * 1000 for a, b in zip(times[1:], times[2:])]
            need(steps and max(steps) > 2 * min(steps), f"cadence peu variable : {steps}")
            return f"1 verdict, durée d'image de {min(steps):.0f} à {max(steps):.0f} ms"
        if name.startswith("rebond"):
            kinds = [e[0] for e in events]
            need(kinds[:kinds.index("VERDICT")].count("STATE") >= 4, "Le recul avant le seuil n'est pas démontré")
            xs = [float(s["x"]) for s in states[-3:]]
            sign = 1 if route == "descend" else -1
            line = 3700 if route == "descend" else -1000
            need((xs[0] - line) * sign > 0 > (xs[1] - line) * sign and (xs[2] - line) * sign > 0,
                 f"Le rebond n'a pas repassé le seuil : {xs}")
        return f"{len(verdicts)} verdict, x finaux {[s['x'] for s in states[-3:]]}"
    return pool([c for c in cases.items() if not names or c[0] in names], one, jobs)


# --- Tirages (T009) --------------------------------------------------------------------------------------------
def tirages(bench, jobs, oracle, seeds):
    table = {}
    for line in subprocess.run([oracle, str(seeds[0]), str(seeds[1])], capture_output=True, text=True, check=True).stdout.splitlines():
        seed, *draws = line.split()
        table[int(seed)] = draws

    def one(item):
        name, (seed, draws) = item
        def build(_):
            c = Calendar().repere()
            for d in draws:
                gate = "Down" if d == "Normal" else "Return"
                c.cross(gate).cross("Seam" + gate)
            return c.cross("Street")
        run, profile, code, events = bench.play(name, build, seed=seed, shortcut=True)
        verdicts = pick(events, "VERDICT")
        seen = [v["presented"] for v in verdicts]
        need(code in (0, "relevé complet") and seen == draws, f"{code} · jeu {seen} · cœur {draws}")
        need(all(v["correct"] == "1" and v["saved"] == "1" for v in verdicts), "verdict faux ou non enregistré")
        need(len({v["visit"] for v in verdicts}) == 8 and len(pick(events, "STREET")) == 1, "sortie ou visites incorrectes")
        shutil.rmtree(profile, ignore_errors=True)
        shutil.rmtree(run / "User", ignore_errors=True)
        return " ".join(seen)
    return pool([(f"graine-{s}", (s, d)) for s, d in table.items()], one, jobs)


# --- Sauvegarde interrompue (T009) -----------------------------------------------------------------------------
def slots(profile): return Path(profile) / "Saved/SaveGames/Mall8"


def interruptions(bench, jobs):
    rng = random.Random(8)

    # Visites 3 à 32 : étage et tirage imposés par ce calendrier, juste après le repérage.
    forced = {str(i + 3): (str(8 - i % 8), ("Normal", "A02", "A05")[i % 3]) for i in range(30)}

    def busy(_):
        c = Calendar().repere()
        for floor, drawn in forced.values(): c.force(int(floor), drawn)
        return c

    def kill(item):
        name, delay = item
        run, profile, process, _ = bench.start(name, busy)
        log, end = run / "Windows.log", time.time() + 90
        while time.time() < end and "MALL8 DEMO LEARN" not in (log.read_text("utf-8", "replace") if log.exists() else ""):
            need(process.poll() is None, "arrêt prématuré")
            time.sleep(0.05)
        time.sleep(delay)
        need(process.poll() is None, "le jeu s'est terminé avant la coupure")
        process.kill(); process.wait()
        before = [e for k, e, _ in read(log) if k in ("PRESENT", "LEARN", "STATE") and e.get("saved") == "1"]
        known = {(e["floor"], e["visit"], e["drawn"], e["phase"]) for e in before}
        _, _, code, events = bench.play(name + "-reprise", Calendar().state(), timeout=900, profile=profile)
        opened = pick(events, "OPEN")
        need(code == 0 and len(opened) == 1, "partie non rouverte après la coupure")
        got = opened[0]
        last = int(before[-1]["visit"])
        # Le moteur garde les dernières lignes du journal en mémoire : une coupure les perd alors que la partie est enregistrée.
        # Une visite absente du journal doit donc correspondre exactement au calendrier.
        need((got["floor"], got["visit"], got["drawn"], got["phase"]) in known
             or got["phase"] == "evaluated" and forced.get(got["visit"]) == (got["floor"], got["drawn"]),
             f"reprise inconnue {got}")
        need(int(got["visit"]) >= last, f"reprise antérieure au dernier enregistrement : {got['visit']} < {last}")
        return f"dernière visite journalisée {last}, repris à {got['visit']} (+{got['floor']})"

    def seeded():
        run, profile, code, events = bench.play("depart", Calendar().repere().force(5, "A03"))
        need(code == 0 and len(list(slots(profile).iterdir())) == 2, "deux emplacements attendus")
        return profile
    source = seeded()

    def damaged(item):
        name, mode = item
        profile = bench.proof / f"{name}-profil"
        shutil.copytree(source, profile)
        folder = slots(profile)
        files = sorted(folder.glob("run.*"))
        if mode == "tronqué": files[1].write_bytes(files[1].read_bytes()[:20])
        elif mode == "octet": 
            data = bytearray(files[0].read_bytes()); data[-6] ^= 0x40; files[0].write_bytes(data)
        elif mode == "vide": files[1].write_bytes(b"")
        elif mode == "lecture seule":
            for f in files: f.chmod(0o444)
        state = {f.name: f.read_bytes() for f in files}
        cal = Calendar().state() if mode != "lecture seule" else Calendar().state(45).cross("Return")
        _, _, code, events = bench.play(name, cal, profile=profile)
        same = state == {f.name: f.read_bytes() for f in files}
        for f in files: f.chmod(0o666)
        need(code == 0 and same, f"code {code}, fichiers modifiés : {not same}")
        if mode == "lecture seule":
            need(pick(events, "WRITE_PENDING") and not pick(events, "LINK_END"), "échec d'écriture non signalé")
            return "échec d'écriture signalé, passage suspendu, fichiers intacts"
        need(not pick(events, "OPEN") and not pick(events, "PRESENT"), "partie endommagée ouverte sans avertissement")
        return "écran de protection, aucun fichier modifié"

    def mixed(item): return kill(item) if isinstance(item[1], float) else damaged(item)
    cases = [(f"coupure-{i:02}", round(rng.uniform(0.2, 2.5), 3)) for i in range(12)]
    cases += [("tronque", "tronqué"), ("octet-altere", "octet"), ("vide", "vide"), ("lecture-seule", "lecture seule")]
    return pool(cases, mixed, jobs)


# --- Mode joueur (T024) ----------------------------------------------------------------------------------------
def joueur(bench, jobs):
    def one(item):
        c = Calendar().state().force(3, "A02").place("Down").key("W", 34).state(20)
        _, _, code, events = bench.play(item[0], c, qa=False)
        kinds = {e[0] for e in events}
        need(code == 0 and pick(events, "OPEN"), f"exécution {code}")
        need(not kinds & {"STATE", "PLACE", "VERDICT", "PRESENT"}, f"aide de recette active en mode joueur : {kinds}")
        return "forçage, placement et touches simulées sans effet"
    return pool([("mode-joueur", None)], one, 1)


# --- Paires visuelles (T019 à T023) ----------------------------------------------------------------------------
VIEWS = {  # poses de lecture de CreateMall8Demo.py ; A03 et A06 depuis le nouveau hall
    "A02": [("allee", 60, -46, 0, 0), ("vitrine", 452, 60, -90, -4)],
    "A03": [("depart", 2140, -35, 2.2, -5.7), ("garde-corps", 2559, 6, 40, -16)],
    "A04": [("enseigne", 805, -60, -90, 6), ("retour", 1150, -50, 200, 3)],
    "A05": [("aller", 1000, -50, 0, 5), ("retour", 1480, -50, 180, 5)],
    "A06": [("proche", 1762, -316, -92, -14), ("loin", 1585, -109, -64, -8)],
}
JOINT = {"A04": "JointCurtain", "A05": "JointAnnounce", "A06": "JointTicket"}


def paires(bench, jobs, names):
    from PIL import Image, ImageFilter
    import numpy as np

    def one(item):
        name, (anomaly, fps) = item
        views = VIEWS[anomaly]
        def build(run):
            c = Calendar(fps).repere()
            def shots(label):
                for view, x, y, yaw, pitch in views:
                    c.add(f"BugItGo {x} {y} 418.15 {pitch} {yaw} 0").state(12)
                    c.add(f"Shot FILENAME={run / (label + '-' + view + '.png')} -NOSUFFIX", 1)
                c.add("Walk", 6)
            def joint():
                if anomaly == "A04":  # à reculons, le joueur tourne le dos à sa marche
                    c.pose(540, -50, 180).key("S", 29).state(20)
                elif anomaly in JOINT: c.place(JOINT[anomaly]).key("W", 29).state(20)
            c.force(8, "Normal"); joint(); c.add("Mall8DemoState", 130 if anomaly in JOINT else 1); shots("1-temoin")
            c.force(8, anomaly); joint(); c.add("Mall8DemoState", 300 if anomaly == "A04" else 130 if anomaly in JOINT else 1); shots("2-anomalie")
            c.cross("Return").cross("SeamReturn")
            c.force(8, "Normal"); joint(); c.add("Mall8DemoState", 130 if anomaly in JOINT else 1); shots("3-suivante")
            return c
        run, _, code, events = bench.play(name, build, fps=fps, render=True, timeout=560)
        need(code == 0, f"exécution {code}")
        need([v["presented"] for v in pick(events, "VERDICT")] == [anomaly], "un verdict sur l'anomalie attendu")
        if anomaly in JOINT:
            need([t["anomaly"] for t in pick(events, "STAGE_triggered")] == [anomaly], "déclenchement unique attendu")
        result = {}
        for view, *_ in views:
            a, b, c = (np.asarray(Image.open(run / f"{l}-{view}.png").convert("RGB"), np.int16)
                       for l in ("1-temoin", "2-anomalie", "3-suivante"))
            # Le lissage temporel (depuis R10) fait trembler les contours d'un pixel d'une photo à l'autre :
            # seuls comptent les écarts d'au moins 3 x 3 pixels. Les valeurs brutes restent consignées.
            mask = lambda p, q: np.abs(p - q).max(2) > 24
            solid = lambda m: np.asarray(Image.fromarray(m.astype("uint8") * 255).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))) > 0
            pct = lambda m: round(float(m.mean() * 100), 3)
            m, r = mask(a, b), mask(a, c)
            result[view] = {"anomalie_%": pct(solid(m)), "retabli_%": pct(solid(r)), "brut_%": [pct(m), pct(r)]}
            sheet = Image.new("RGB", (1920, 360))
            for i, p in enumerate((a, b, c)): sheet.paste(Image.fromarray(p.astype("uint8")).resize((640, 360)), (640 * i, 0))
            sheet.save(bench.proof / f"planche-{name}-{view}.jpg", quality=85)
        (run / "comparaison.json").write_text(json.dumps(result, indent=1), "utf-8")
        need(all(r["anomalie_%"] > max(0.1, 4 * r["retabli_%"]) for r in result.values()), f"écart non concluant {result}")
        return json.dumps(result)
    cases = [(a, (a, 30)) for a in VIEWS] + [("A06-60", ("A06", 60))]
    return pool([c for c in cases if not names or c[0] in names], one, jobs)


# --- Visite muette (T026) --------------------------------------------------------------------------------------
def options(profile, **values):
    folder = Path(profile) / "Saved/Config/Windows"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "GameUserSettings.ini").write_text(
        ";METADATA=(Diff=true, UseCommands=true)\n[Mall8.Demo.Options]\n" + "".join(f"{k}={v}\n" for k, v in values.items()) +
        "\n[/Script/Engine.GameUserSettings]\nVersion=5\n", "utf-8")   # sans version, le moteur efface le fichier


def muette(bench, jobs):
    """Partie à volume nul, sortie audio active : chaque signal sonore doit avoir son sous-titre à l'image."""
    from PIL import Image
    import numpy as np

    def one(item):
        name, subtitles = item
        profile = bench.proof / f"{name}-profil-{datetime.now():%H%M%S}"
        options(profile, Volume="0.000000", Subtitles=subtitles)
        def build(run):
            def shot(c, label, delay): c.add(f"Shot FILENAME={run / (label + '.png')} -NOSUFFIX", delay)
            c = Calendar().repere()
            for anomaly, joint in JOINT.items():
                c.force(8, anomaly).place(joint).key("W", 29)
                shot(c, anomaly, 20)
                shot(c, anomaly + "-apres", 190)
            c.force(8, "Normal").cross("Return").place("SeamReturn").key("W", 34)   # erreur : carillon du palier
            shot(c, "carillon", 6)
            return c.state(60)
        run, _, code, events = bench.play(name, build, profile=profile, render=True, timeout=500, sound=True)
        need(code == 0, f"exécution {code}")
        need([t["anomaly"] for t in pick(events, "STAGE_triggered")] == list(JOINT), "trois déclenchements attendus")
        need([v["correct"] for v in pick(events, "VERDICT")] == ["0"], "une erreur attendue")
        def band(label):   # part du cartouche vert sombre à la hauteur du sous-titre
            image = np.asarray(Image.open(run / f"{label}.png").convert("RGB"), np.int16)
            h, w, _ = image.shape
            zone = image[int(h * .875):int(h * .875) + 5, w // 2 - 50:w // 2 + 50]
            return round(float(((zone[..., 1] - zone[..., 0] > 7) & (zone[..., 1] < 110)).mean()), 2)
        seen = {label: band(label) for label in (*JOINT, "carillon", *(a + "-apres" for a in JOINT))}
        (run / "sous-titres.json").write_text(json.dumps(seen, indent=1), "utf-8")
        for label, part in seen.items():
            expected = subtitles == "True" and not label.endswith("-apres")
            need((part > .6) == expected, f"sous-titre {'absent' if expected else 'inattendu'} : {label} {seen}")
        kept = (profile / "Saved/Config/Windows/GameUserSettings.ini").read_text("utf-8", "replace")
        need("Volume=0" in kept and f"Subtitles={subtitles}" in kept, "réglages non pris en compte")
        return f"{json.dumps(seen)} · {run.name}"
    return pool([("muette-avec", "True"), ("muette-sans", "False")], one, 1)


# --- Restauration impossible (E1) ------------------------------------------------------------------------------
def restauration(bench, jobs):
    """Détruit les enseignes gérées par la scène : la visite suivante doit s'arrêter sur un message, partie intacte."""
    def one(item):
        name, (anomaly, gate) = item
        def build(run):
            c = Calendar().repere().force(5, anomaly)
            c.add("DestroyAll TextRenderActor").cross(gate).place("Seam" + gate).key("W", 34).state(20)
            c.add(f"Shot FILENAME={run / 'message.png'} -NOSUFFIX", 10)
            return c.key("W", 34).state(20)
        run, profile, code, events = bench.play(name, build, render=True, timeout=400)
        kinds = [e[0] for e in events]
        need(code == 0, f"exécution {code}")
        verdicts = pick(events, "VERDICT")
        need(len(verdicts) == 1 and verdicts[0]["correct"] == "1" and verdicts[0]["saved"] == "1", f"verdicts {verdicts}")
        need("LINK_END" in kinds, "raccord non atteint")
        after = events[kinds.index("LINK_END"):]
        need(not pick(after, "PRESENT"), "visite présentée malgré une restauration incomplète")
        still = [(s["x"], s["y"]) for s in pick(after, "STATE")]
        need(len(still) == 2 and still[0] == still[1], f"le joueur avance encore : {still}")
        _, _, code, again = bench.play(name + "-reprise", Calendar().state(), profile=profile)
        opened, shown = pick(again, "OPEN"), pick(again, "PRESENT")
        need(code == 0 and len(opened) == 1 and shown, "partie non reprise après relance")
        need(opened[0]["floor"] == verdicts[0]["destination"] and int(opened[0]["visit"]) == int(verdicts[0]["visit"]) + 1,
             f"reprise incorrecte {opened[0]}")
        return f"arrêt signalé, puis reprise au +{opened[0]['floor']}, visite {opened[0]['visit']} · {run.name}"
    return pool([("restauration-descente", ("Normal", "Down")), ("restauration-service", ("A05", "Return"))], one, 1)


# --- Moiré de la volée (T013) ----------------------------------------------------------------------------------
def moire(bench, jobs):
    """Avance de 1 cm par image, sans anomalie, vers la volée et la silhouette lointaine. Images à regarder."""
    def one(item):
        name, (x, y, yaw, pitch) = item
        def build(run):
            c = Calendar().repere().force(8, "Normal")
            for i in range(8):
                c.add(f"BugItGo {x + i} {y} 418.15 {pitch} {yaw} 0", 6)
                c.add(f"Shot FILENAME={run / f'{i}.png'} -NOSUFFIX", 6)
            return c
        run, _, code, _ = bench.play(name, build, render=True, timeout=500)
        need(code == 0 and len(list(run.glob("*.png"))) == 8, f"exécution {code}")
        return run.name
    return pool([("moire-approche", (2350, 0, 0, -8)), ("moire-loin", (1300, 40, 0, -3))], one, 1)


def pas(bench, jobs):
    """Bruits de pas : cadence en marche, silence à l'arrêt et porté par les marches, jamais deux fois le même de suite."""
    def one(item):
        name, fps = item
        cal = Calendar(fps).repere().force(8, "Normal")
        cal.pose(-900, -46, 0).state(10).key("W", 180).add("Mall8DemoState", 8).state(60)            # galerie (600 cm/s, sans atteindre la volée), puis arrêt
        cal.pose(2880, 0, 0).state(10).key("W", 32).add("Mall8DemoState", 8).state(40).key("W", 12).state(8)  # volée
        run, _, code, _ = bench.play(name, cal, fps=fps, timeout=300)
        need(code == 0, f"exécution {code}")
        parts, x = [[]], []
        for line in (run / "Windows.log").read_text("utf-8", "replace").splitlines():
            if m := re.search(r"MALL8_DEMO_STEP sound=(\w+)", line): parts[-1].append(m[1])
            elif m := re.search(r"MALL8 DEMO STATE .* x=(-?[\d.]+)", line): parts.append([]); x.append(float(m[1]))
        walk, still, ride, carried, last = parts[-7], parts[-6], parts[-4], parts[-3], parts[-2]
        steps = sum(parts, [])
        need(11 <= len(walk) <= 13, f"{len(walk)} pas en 6 s, 12 attendus")
        need(all(s.startswith("Pas_Dalle") for s in walk) and len(set(walk)) == 4, f"dalle {walk}")
        need(not still, f"pas à l'arrêt {still}")
        need(x[-3] - x[-4] > 100 and x[-2] - x[-3] > 30, f"le joueur doit être porté par les marches {x[-6:]}")
        need(not carried, f"pas en étant porté {carried}")
        need(any(s.startswith("Pas_Peigne") for s in ride + last), f"volée {ride + last}")
        need(all(p != q for p, q in zip(steps, steps[1:])), f"répétition {steps}")
        return f"{len(walk)} pas en 6 s, volée {ride + last}"
    return pool([(f"pas-{fps}", fps) for fps in (30, 60)], one, 1)


# --- Obstacles du hall de départ --------------------------------------------------------------------------------
def hall(d, l):
    """Repère du hall : d vers l'escalator et l vers la droite, en mètres depuis le départ ; rend des centimètres du monde."""
    c, s = math.cos(math.radians(2.2)), math.sin(math.radians(2.2))
    return round(2140 + 100 * (d * c - l * s)), round(-35 + 100 * (d * s + l * c))


def obstacles(bench, jobs):
    """Marche libre contre les murs, le garde-corps, le banc et le pilier : ni chute, ni traversée."""
    # nom : départ (d, l), cap, limite à ne pas franchir le long du cap, en mètres
    fronts = {"banc": ((2.6, -1.73), 0, 2.0), "pilier": ((6.56, 0.2), -90, 1.6), "garde-corps": ((3.0, 0.0), 90, 2.6),
              "vitrines": ((3.2, -2.6), -90, 3.0)}
    free = [(0, 0), (3.4, -2.7), (9.2, -2.4), (-3.5, 0), (-5.0, -1.8)]

    def face(_):
        c = Calendar().repere().force(8, "Normal")
        for (at, yaw, _l) in fronts.values(): c.pose(*hall(*at), yaw + 2.2).state(12).key("W", 60).state(8)
        return c

    def around(at):
        def build(_):
            c = Calendar().repere().force(8, "Normal")
            for turn in range(45, 316, 30): c.pose(*hall(*at), turn + 2.2).state(12).key("W", 75).state(8)
            return c
        return build

    def one(item):
        name, at = item
        run, _, code, events = bench.play(name, face if at is None else around(at), timeout=300)
        need(code == 0, f"exécution {code}")
        need(not pick(events, "VERDICT"), "verdict inattendu")
        n = 2 * (len(fronts) if at is None else 10)
        states = [tuple(float(e[k]) for k in "xyz") for e in pick(events, "STATE")[-n:]]
        need(len(states) == n and all(405 <= z <= 432 or x > 2950 and abs(y) < 80 and z > 90 for x, y, z in states), f"hauteur anormale : {[tuple(map(round, p)) for p in states]}")
        moved = [round(math.dist(a[:2], b[:2]) / 100, 2) for a, b in zip(states[::2], states[1::2])]
        if at is None:
            for (label, (_, _, limit)), m in zip(fronts.items(), moved): need(0.15 < m < limit, f"{label} : {m} m parcourus, limite {limit} ({moved})")
        need(max(moved) > 0.3, f"joueur bloqué : {moved}")
        return f"parcours en mètres {moved} · arrivées {[tuple(map(round, p[:2])) for p in states[1::2]]}"
    return pool([("de-face", None)] + [(f"libre-{i}", p) for i, p in enumerate(free)], one, jobs)


def pool(cases, run_one, jobs):
    def guarded(item):
        begun = time.time()
        try: ok, detail = True, run_one(item)
        except Exception as error: ok, detail = False, f"{type(error).__name__} : {error}"
        print(f"{'OK   ' if ok else 'ÉCHEC'} {item[0]} ({time.time() - begun:.0f} s) {detail}", flush=True)
        return {"cas": item[0], "ok": ok, "detail": detail}
    with ThreadPoolExecutor(jobs) as executor: return list(executor.map(guarded, list(cases)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("lot", choices=["seuils", "tirages", "interruptions", "joueur", "paires", "muette", "restauration", "moire", "pas", "obstacles"])
    parser.add_argument("noms", nargs="*")
    parser.add_argument("--package", required=True)
    parser.add_argument("--proof", required=True)
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--oracle")
    parser.add_argument("--seeds", type=int, nargs=2, default=(1, 40))
    a = parser.parse_args()
    bench = Bench(a.package, Path(a.proof) / a.lot)
    extra = {"tirages": (a.oracle, a.seeds), "paires": (a.noms,), "seuils": (a.noms,)}.get(a.lot, ())
    begun = datetime.now()
    results = {"seuils": seuils, "tirages": tirages, "interruptions": interruptions, "joueur": joueur, "paires": paires,
               "muette": muette, "restauration": restauration, "moire": moire, "pas": pas, "obstacles": obstacles}[a.lot](bench, a.jobs, *extra)
    failed = [r["cas"] for r in results if not r["ok"]]
    report = bench.proof / f"bilan-{begun:%Y%m%d-%H%M%S}.json"
    report.write_text(json.dumps({"lot": a.lot, "paquet": str(bench.package), "sha256": bench.sha, "debut": begun.isoformat(),
        "fin": datetime.now().isoformat(), "resultats": results}, indent=1, ensure_ascii=False), "utf-8")
    print(f"{len(results) - len(failed)}/{len(results)} réussis · {report}")
    sys.exit(bool(failed) or not results)

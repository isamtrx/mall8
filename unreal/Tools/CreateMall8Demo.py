"""Build the approved Mall8 master gallery in the Demo content package."""

import argparse
import base64
import hashlib
import io
import json
import math
import random
import shutil
import struct
import subprocess
import sys
import tempfile
import wave
from pathlib import Path
from unittest.mock import patch


MAP = "/Game/Mall8/Demo/Mall8Demo"
DEMO = MAP.rsplit("/", 1)[0]
PROJECT = Path(__file__).resolve().parents[1]
DEMO_FILES = PROJECT / "Content" / "Mall8" / "Demo"
TAG = "Mall8.Demo."
DECK = 320
CEILING = 640
RDC = -2240
START, NOSE = -1000, 3000
SHOP, GUARD = -300, 200
# Two to three metres behind every glazed front; the wall outside the route starts at -546.
SHOP_DEPTH = 226
SHELF_Y = SHOP - SHOP_DEPTH + 26
PLAYER_CENTER = 98.15
# The FBX import maps the ribbon's outward axis to +X; the gallery is towards +Y.
TICKET_YAW = 90
LOWER_FRONT = 3555
LOWER_END = 4290
LOWER_ROOF_START = 3970
LOWER_SIGN_X = LOWER_END - 15
ATRIUM_NORTH_X = 3130
ATRIUM_NORTH_EDGE = 208
ATRIUM_FAR_EDGE = 2136
ATRIUM_NORTH_BASE = -2477
LINK_CEILING = 278
LINK_WALL = 16
# The upper part of the escalator enclosure joins the gallery ceiling at the nose.
# The lower walls and clearance through the turn are set by LOWER_WALLS.
FLIGHT_SHELL = (
    ("Mur gauche de la volée", (NOSE, LOWER_FRONT, -128, -112, -36, DECK - 35), "wall"),
    ("Mur droit de la volée", (NOSE, LOWER_FRONT, 112, 128, -36, DECK - 35), "wall"),
    ("Chant gauche de trémie", (LOWER_FRONT, LOWER_END, -128, -112, LINK_CEILING, DECK - 35), "wall"),
    ("Linteau droit au-dessus du coude bas", (LOWER_FRONT, LOWER_END, 112, 128, LINK_CEILING, DECK - 35), "wall"),
    ("Mur supérieur du côté des boutiques", (NOSE, LOWER_END + 8, SHOP - 8, SHOP + 8, DECK, CEILING), "wall"),
    ("Retour supérieur du mur de l’atrium", (ATRIUM_NORTH_X, LOWER_END + 8, ATRIUM_NORTH_EDGE, ATRIUM_NORTH_EDGE + 16,
                                              DECK, CEILING), "wall"),
    ("Fond de la cage au-dessus de la plaque", (LOWER_END - 8, LOWER_END + 8, SHOP, ATRIUM_NORTH_EDGE,
                                                LINK_CEILING, CEILING), "wall"),
    ("Plafond acoustique de la volée", (NOSE, LOWER_END + 8, SHOP, ATRIUM_NORTH_EDGE, CEILING, CEILING + 16), "ceiling"),
    ("Fond maçonné sous les marches", (NOSE, LOWER_FRONT, -128, 128, -54, -36), "slab_edge"),
)
FLIGHT_RIMS = (
    ("Dalle côté boutiques", NOSE, LOWER_END, SHOP, -120, DECK),
    ("Dalle côté atrium", NOSE, LOWER_END, 120, ATRIUM_NORTH_EDGE, DECK),
)
ATRIUM_NORTH_WALL = (ATRIUM_NORTH_X - 12.5, ATRIUM_NORTH_X + 12.5, ATRIUM_NORTH_EDGE, ATRIUM_FAR_EDGE,
                     ATRIUM_NORTH_BASE, CEILING)
CREAM = (239, 234, 215)
DARK = (3, 26, 29)
RATE = 48000
MARKERS = {
    "Arrival": ((-1118, -46, DECK + PLAYER_CENTER), 0),
    "Return": ((START, -46, DECK + PLAYER_CENTER), 180),
    "Learn": ((2750, 0, DECK + PLAYER_CENTER), 0),
    "Down": ((3700, 0, PLAYER_CENTER), 0),
    "SeamDown": ((4170, 350, PLAYER_CENTER), 90),
    "SeamReturn": ((-1640, -420, DECK + PLAYER_CENTER), -90),
    "ArrivalLink": ((-1640, -640, DECK + PLAYER_CENTER), 90),
    "GroundLink": ((920, 610, RDC + PLAYER_CENTER), 90),
    "Ground": ((1190, 1070, RDC + PLAYER_CENTER), 0),
    "Street": ((2130, 1070, RDC + PLAYER_CENTER), 0),
    "JointCurtain": ((615, -50, DECK + PLAYER_CENTER), 0),
    "JointAnnounce": ((1095, -50, DECK + PLAYER_CENTER), 0),
    "JointTicket": ((1610, -50, DECK + PLAYER_CENTER), 0),
    "ManikinOut": ((452, -51, DECK), -28),
}
AUDIO_POSITIONS = {
    "Curtain": ((780, -330, 526), 0.62, 900),
    "Announce": ((1235, -76, 623), 0.86, 1550),
    "Ticket": ((1745, -384, 442), 0.59, 550),
    "Chime": ((-1640, -500, DECK + 244), 0.75, 1100),
}
LOT1_MATERIALS = {
    "floor": "Terrazzo", "wall": "Plaster", "slab_edge": "SlabEdge",
    "column": "Column", "steel": "BrushedSteel", "ceiling": "AcousticCeiling",
    "shutter": "RollingShutter", "water": "BasinWater", "frame": "frame", "trim": "trim",
    "fabricwall": "fabricwall", "warmstone": "warmstone", "mannequin": "mannequin",
    "white": "Diffuser", "exit_sign": "ExitEnamel", "shop_ceiling": "ShopCeiling",
    "balcony_ceiling": "BalconyCeiling", "roof_glazing": "RoofMidnight",
    "roof_structure": "VaultRibs", "roof_sill": "VaultSill", "display_back": "AtriumDisplay",
    "jet": "FountainJet",
}
EXIT_MATERIALS = {
    "exterior_floor": "M_PavesParvis", "entry_mat": "M_TapisSortie", "outside_wall": "M_FacadeParvis",
    "outside_window": "M_FenetreNocturne", "outside_sky": "M_CielNuitSortie",
    "showcase_plinth": "M_PierrePodiumVitrine",
}
# The second set of tags corresponds to the editor-facing anomaly definitions.
# The stage uses only the Mall8.Demo tags, in its compile-time scene contract.
CUE_TAGS = {
    "Return": "Sas.ReturnThreshold",
    "Down": "Escalator.DownstreamThreshold",
    "ManikinOut": "Gallery.Mannequin.Stand",
    "JointCurtain": "Gallery.Joint.Curtain",
    "JointAnnounce": "Gallery.Joint.Announcement",
    "JointTicket": "Gallery.Joint.Register",
}
# Areas are floor rectangles. Each wall segment runs between two corners just outside the walkable band.
SERVICE_FLOORS = (
    ("Sas de galerie", -1520, START + 1, -186, 94, DECK),
    ("Couloir de service", -1760, -1520, -1154, 94, DECK),
    ("Dégagement de service", -2010, -1760, -1154, -874, DECK),
)
SERVICE_WALLS = (
    (-1760, 94, START, 94), (-1520, -186, START, -186),
    (-1760, -874, -1760, 94), (-1520, -1154, -1520, -186),
    (-2010, -1154, -1520, -1154), (-2010, -874, -1760, -874),
    (-2010, -1154, -2010, -874),
)
LOWER_FLOORS = (
    ("Palier bas", LOWER_FRONT, 4050, -120, 120, 0),
    ("Couloir sous la dalle", 4050, LOWER_END, -120, 1084, 0),
    ("Dégagement du couloir bas", LOWER_END, 4550, 804, 1084, 0),
)
LOWER_WALLS = (
    (LOWER_FRONT, -120, LOWER_END, -120), (LOWER_FRONT, 120, 4050, 120),
    (4050, 120, 4050, 1084), (LOWER_END, -120, LOWER_END, 804),
    (4050, 1084, 4550, 1084), (LOWER_END, 804, 4550, 804),
    (4550, 804, 4550, 1084),
)
GROUND_LINK_FLOORS = (
    ("Couloir d’arrivée RDC", 800, 1040, 380, 1344, RDC),
    ("Coude vers le hall RDC", 1040, 1076, 1064, 1305, RDC),
)
GROUND_LINK_WALLS = (
    (800, 380, 800, 1344), (1040, 380, 1040, 1064),
    (800, 380, 1040, 380), (800, 1344, 1040, 1344),
    (1040, 1305, 1040, 1344), (1040, 1064, 1075, 1064),
    (1040, 1305, 1075, 1305),
)
GROUND_FLOORS = (
    ("Réception RDC", 1075, 1595, 825, 1305, RDC),
    ("Liaison RDC", 1594, 1823, 894, 1246, RDC),
)
VOLUMES = (
    ("Galerie", START, NOSE + 1, SHOP, GUARD, DECK),
    *SERVICE_FLOORS, *LOWER_FLOORS, *GROUND_LINK_FLOORS, *GROUND_FLOORS,
    ("Vestibule", 1822, 2050, 894, 1246, RDC),
    ("Parvis", 2045, 2370, 870, 1270, RDC),
)


def validate_geometry():
    """Check the dimensional contract without loading the editor."""
    assert NOSE - START == 4000 and GUARD - SHOP == 500
    assert MARKERS["Arrival"][0][0] < START == MARKERS["Return"][0][0]
    assert MARKERS["Return"][1] == 180
    assert MARKERS["Learn"][0][0] < NOSE - 104
    assert NOSE + 619 < MARKERS["Down"][0][0] < LOWER_END - 80
    assert MARKERS["Street"][0][0] > max(1830 + 93.5, 2050)
    assert {key: yaw for key, (_, yaw) in MARKERS.items() if yaw} == {
        "Return": 180, "SeamDown": 90, "SeamReturn": -90, "ArrivalLink": 90, "GroundLink": 90,
        "ManikinOut": -28,
    }
    assert START < MARKERS["JointCurtain"][0][0] < 780
    assert 1000 < MARKERS["JointAnnounce"][0][0] < 1235
    assert MARKERS["JointTicket"][0][0] < 1745 < MARKERS["Learn"][0][0]
    assert min(MARKERS["ManikinOut"][0][1] - SHOP, GUARD - MARKERS["ManikinOut"][0][1]) >= 240
    for key in ("Arrival", "Learn", "Down", "SeamDown", "SeamReturn", "ArrivalLink", "GroundLink", "Ground", "Street"):
        x, y, z = MARKERS[key][0]
        assert any(lo <= x <= hi and ymin <= y <= ymax and abs(z - floor - PLAYER_CENTER) < 0.02
                   for _, lo, hi, ymin, ymax, floor in VOLUMES), key
    rdc_spans = [(start, end) for _, start, end, lower, upper, _ in VOLUMES[-4:]
                 if lower + 44 < 1070 < upper - 44]
    assert all(following[0] <= previous[1] for previous, following in zip(rdc_spans, rdc_spans[1:]))
    validate_links()
    validate_flight()


def validate_links():
    # Continuous centre lines. Sample a slightly oversized 42 cm capsule footprint through each turn.
    links = (
        (SERVICE_FLOORS, SERVICE_WALLS, ((-1000, -46), (-1640, -46), (-1640, -440))),
        (SERVICE_FLOORS, SERVICE_WALLS, ((-1640, -640), (-1640, -46), (-1060, -46))),
        (LOWER_FLOORS, LOWER_WALLS, ((3700, 0), (4170, 0), (4170, 370))),
        ((*GROUND_LINK_FLOORS, *GROUND_FLOORS), GROUND_LINK_WALLS,
         ((920, 610), (920, 1180), (1200, 1180))),
    )
    for areas, walls, path in links:
        floor = areas[0][-1]
        for start, end in zip(path, path[1:]):
            for step in range(101):
                t = step / 100
                x, y = (a + (b - a) * t for a, b in zip(start, end))
                for direction in range(16):
                    angle = direction * math.tau / 16
                    px = x + 42 * math.cos(angle)
                    py = y + 42 * math.sin(angle)
                    assert any(lo <= px <= hi and low <= py <= high and z == floor
                               for _, lo, hi, low, high, z in (*areas, VOLUMES[0])), (path, px, py)
                    assert not any(min(x0, x1) - LINK_WALL / 2 <= px <= max(x0, x1) + LINK_WALL / 2
                                   and min(y0, y1) - LINK_WALL / 2 <= py <= max(y0, y1) + LINK_WALL / 2
                                   for x0, y0, x1, y1 in walls), (path, px, py)
    assert LINK_CEILING > 2 * PLAYER_CENTER and ATRIUM_NORTH_EDGE >= GUARD


def intersects_box(start, end, bounds):
    enter, leave = 0.0, 1.0
    for axis, (a, b) in enumerate(zip(start, end)):
        low, high = bounds[2 * axis:2 * axis + 2]
        if a == b:
            if not low <= a <= high:
                return False
            continue
        first, last = sorted(((low - a) / (b - a), (high - a) / (b - a)))
        enter, leave = max(enter, first), min(leave, last)
        if enter > leave:
            return False
    return True


def validate_flight():
    additions = [bounds for _, bounds, _ in FLIGHT_SHELL]
    assert all(bounds[0] >= NOSE for bounds in additions)
    assert 112 - 45 > 42, "Dégagement latéral de la capsule sur la volée"
    lower_roof = (LOWER_ROOF_START, LOWER_END, -120, 120, LINK_CEILING, LINK_CEILING + 18)
    half_wall = LINK_WALL / 2
    lower_walls = [
        (min(x0, x1) - (half_wall if x0 == x1 else 0), max(x0, x1) + (half_wall if x0 == x1 else 0),
         min(y0, y1) - (half_wall if y0 == y1 else 0), max(y0, y1) + (half_wall if y0 == y1 else 0),
         0, LINK_CEILING)
        for x0, y0, x1, y1 in LOWER_WALLS
    ]
    decks = [(x0, x1, y0, y1, z - 36, z) for _, x0, x1, y0, y1, z in (*LOWER_FLOORS, *FLIGHT_RIMS)]
    closed_surfaces = [*additions, lower_roof, *lower_walls, *decks, ATRIUM_NORTH_WALL]
    for eye_x in (2700, 2860, 2920):
        for eye_y in (-45, 0, 45):
            start = (eye_x, eye_y, DECK + 165)
            for sign_z in (161, 197, 210):
                for sign_y in (-33, 0, 33):
                    end = (LOWER_SIGN_X, sign_y, sign_z)
                    assert not any(intersects_box(start, end, bounds) for bounds in closed_surfaces), (start, end)
            # Sample the head and the upper half of the aperture where the R2 exposed the void.
            scale = (LOWER_END + 200 - eye_x) / (NOSE + 8 - eye_x)
            for y in (-180, -115, -90, 0, 90, 115, 180):
                for z in (450, 490, 550, 630):
                    end = (LOWER_END + 200, eye_y + (y - eye_y) * scale, start[2] + (z - start[2]) * scale)
                    assert any(intersects_box(start, end, bounds) for bounds in closed_surfaces), (start, end)


def read_voice():
    """Render a French announcement offline with the Windows system voice."""
    shell = shutil.which("powershell.exe")
    if not shell:
        raise RuntimeError("La fabrication de la voix locale demande Windows PowerShell et une voix SAPI fr-FR.")
    script = r"""
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Speech
$speech = [System.Speech.Synthesis.SpeechSynthesizer]::new()
$stream = [System.IO.MemoryStream]::new()
try {
    $voice = $speech.GetInstalledVoices() | Where-Object {
        $_.Enabled -and $_.VoiceInfo.Culture.Name -eq 'fr-FR'
    } | Select-Object -First 1
    if (!$voice) { throw 'Aucune voix locale compatible avec le francais de France.' }
    $speech.SelectVoice($voice.VoiceInfo.Name)
    $speech.Rate = -1
    $format = [System.Speech.AudioFormat.SpeechAudioFormatInfo]::new(
        24000, [System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen,
        [System.Speech.AudioFormat.AudioChannel]::Mono)
    $speech.SetOutputToAudioStream($stream, $format)
    $speech.Speak('Le dernier client a quitté cet étage. Le niveau est vide.')
    $speech.SetOutputToNull()
    [Console]::WriteLine($voice.VoiceInfo.Name)
    [Console]::WriteLine([Convert]::ToBase64String($stream.ToArray()))
} finally {
    $speech.Dispose()
    $stream.Dispose()
}
"""
    encoded = base64.b64encode(script.encode("utf-16le")).decode("ascii")
    result = subprocess.run(
        [shell, "-NoProfile", "-NonInteractive", "-EncodedCommand", encoded],
        capture_output=True, timeout=30, check=False,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    if result.returncode:
        raise RuntimeError("Synthèse vocale locale impossible : " + result.stderr.decode(errors="replace")[:1500])
    voice, raw = result.stdout.decode("utf-8").strip().splitlines()[-2:]
    speech = base64.b64decode(raw, validate=True)
    if speech[:4] == b"RIFF":
        with wave.open(io.BytesIO(speech)) as wav:
            assert (wav.getframerate(), wav.getnchannels(), wav.getsampwidth()) == (24000, 1, 2)
            speech = wav.readframes(wav.getnframes())
    samples = [value / 32768 for (value,) in struct.iter_unpack("<h", speech)]
    assert len(samples) > 24000 and max(map(abs, samples)) > 0.05, "Synthèse locale vide."
    # Band-limit the loudspeaker and interpolate the 24 kHz voice at the project rate.
    low = high = 0.0
    filtered = []
    for sample, following in zip(samples, samples[1:]):
        for value in (sample, (sample + following) / 2):
            high += 0.029 * (value - high)
            low += 0.33 * (value - high - low)
            filtered.append(0.82 * low)
    return voice, filtered


def chime():
    samples = []
    for index in range(round(0.88 * RATE)):
        t = index / RATE
        value = 0.0
        for start, freq in ((0.0, 523.25), (0.18, 659.25)):
            elapsed = t - start
            if elapsed >= 0:
                envelope = min(1.0, 200 * elapsed) * math.exp(-7.4 * elapsed)
                value += 0.32 * envelope * (math.sin(math.tau * freq * elapsed)
                                            + 0.14 * math.sin(math.tau * freq * 2 * elapsed))
        samples.append(value)
    return samples


def motor_effect(name):
    rng = random.Random(901 if name == "Curtain" else 906)
    duration = 1.53 if name == "Curtain" else 4.0
    samples = []
    for index in range(round(duration * RATE)):
        t = index / RATE
        if name == "Curtain":
            phase = t % 0.6
            envelope = min(1.0, 95 * phase) * max(0.0, 1 - phase / 0.29) ** 1.6
            frequency, noise = 94, 0.22
        else:
            envelope = min(1.0, t * 38) * min(1.0, (duration - t) * 11)
            envelope *= 0.44 + 0.56 * math.sin(math.tau * 12 * t) ** 8
            frequency, noise = 380, 0.15
        value = envelope * (0.38 * math.sin(math.tau * frequency * t) + noise * rng.uniform(-1, 1))
        samples.append(value)
    return samples


def wav_bytes(samples):
    frames = bytearray()
    last = len(samples) - 1
    for index, value in enumerate(samples):
        fade = min(1.0, index / 360, (last - index) / 540)
        frames.extend(struct.pack("<h", round(32767 * max(-0.94, min(0.94, value * fade)))))
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as target:
        target.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        target.writeframes(frames)
    return buffer.getvalue()


def generate_audio():
    voice, speech = read_voice()
    tones = chime()
    samples = {
        "Curtain": motor_effect("Curtain"),
        "Announce": tones + [0.0] * round(RATE * 0.10) + speech,
        "Ticket": motor_effect("Ticket"),
        "Chime": tones,
    }
    return voice, {name: wav_bytes(values) for name, values in samples.items()}


def ticket_mesh_source():
    """Small two-sided paper ribbon. Z=0 is the mouth of the printer."""
    # The last five breaks create the folded accumulation beside the printer.
    # It clears the counter top (12 cm out, 20 cm down) before hanging in front of the wood.
    profile = ((0, -4, 0), (0, 5, -2), (0, 12, -9), (0, 13, -41), (1, 15, -68),
               (4, 18, -95), (5, 19, -119), (9, 29, -122), (16, 20, -124), (24, 30, -128))
    vertices = []
    faces = []
    for side in (-1, 1):
        base = len(vertices)
        for x, y, z in profile:
            vertices.extend(((x - 6, y + 0.17 * side, z), (x + 6, y + 0.17 * side, z)))
        for pair in range(len(profile) - 1):
            face = tuple(base + 2 * pair + offset for offset in (0, 1, 3, 2))
            faces.append(face if side > 0 else face[::-1])
    assert max(point[2] for point in vertices) == 0
    assert min(point[2] for point in vertices) == -128
    vert = ",".join(f"{coordinate:g}" for point in vertices for coordinate in point)
    polygon = ",".join(str(index) for face in faces for index in (*face[:-1], -face[-1] - 1))
    uv = ",".join(f"{value:g}" for _ in (-1, 1) for _, _, z in profile
                  for edge in (0, 1) for value in (edge, -z / 128))
    uv_indices = ",".join(str(index) for face in faces for index in face)
    return f"""; FBX 7.4.0 project file
FBXHeaderExtension:  {{
  FBXHeaderVersion: 1003
  FBXVersion: 7400
  Creator: "Mall8 procedural paper"
}}
GlobalSettings:  {{
  Version: 1000
  Properties70:  {{
    P: "UpAxis", "int", "Integer", "",2
    P: "UpAxisSign", "int", "Integer", "",1
    P: "FrontAxis", "int", "Integer", "",0
    P: "FrontAxisSign", "int", "Integer", "",1
    P: "CoordAxis", "int", "Integer", "",1
    P: "CoordAxisSign", "int", "Integer", "",1
    P: "UnitScaleFactor", "double", "Number", "",1
  }}
}}
Definitions:  {{
  Version: 100
  Count: 2
  ObjectType: "Model" {{
    Count: 1
  }}
  ObjectType: "Geometry" {{
    Count: 1
  }}
}}
Objects:  {{
  Geometry: 1, "Geometry::TicketLong", "Mesh" {{
    GeometryVersion: 124
    Vertices: *{len(vertices) * 3} {{
      a: {vert}
    }}
    PolygonVertexIndex: *{len(faces) * 4} {{
      a: {polygon}
    }}
    LayerElementUV: 0 {{
      Version: 101
      Name: "Paper"
      MappingInformationType: "ByPolygonVertex"
      ReferenceInformationType: "IndexToDirect"
      UV: *{len(vertices) * 2} {{
        a: {uv}
      }}
      UVIndex: *{len(faces) * 4} {{
        a: {uv_indices}
      }}
    }}
    Layer: 0 {{
      Version: 100
      LayerElement: {{
        Type: "LayerElementUV"
        TypedIndex: 0
      }}
    }}
  }}
  Model: 2, "Model::TicketLong", "Mesh" {{
    Version: 232
    Properties70: {{
      P: "Lcl Translation", "Lcl Translation", "", "A",0,0,0
      P: "Lcl Rotation", "Lcl Rotation", "", "A",0,0,0
      P: "Lcl Scaling", "Lcl Scaling", "", "A",1,1,1
    }}
    Shading: T
    Culling: "CullingOff"
  }}
}}
Connections:  {{
  C: "OO",1,2
  C: "OO",2,0
}}
"""


def check_sources(with_audio=False):
    validate_geometry()
    assert MAP.startswith("/Game/Mall8/Demo/") and DEMO_FILES.name == "Demo"
    materials = PROJECT / "Content" / "Mall8" / "Materials"
    expected = [materials / f"M_Mall8Lot1_{suffix}.uasset" for suffix in LOT1_MATERIALS.values()]
    expected.extend(materials / f"{name}.uasset" for name in EXIT_MATERIALS.values())
    expected.extend(PROJECT / "Content" / "Mall8" / "Production" / subdir / f"{name}.uasset"
                    for subdir, names in (
                        ("Materials", ("M_Mall8Lot1_GuardGlass", "M_Mall8Lot1_ShopGlass")),
                        ("Audio", ("Escalator_Moteur_Loop", "Ventilation_Plafond_Loop")),
                    ) for name in names)
    expected.extend(PROJECT / "Content" / "Mall8" / "Meshes" / f"{name}.uasset" for name in (
        "Mall8_BlouseSkirt", "Mall8_SleevelessDress", "Mall8_ShirtTrousers", "SM_Mall8Plant",
        "SM_Mall8Deco_Bench", "SM_Mall8Deco_Textiles", "SM_Mall8Escalator_Rubber",
        "SM_Mall8Escalator_Steel", "SM_Mall8Escalator_Glass", "SM_Mall8Escalator_Step"))
    missing = [str(path) for path in expected if not path.is_file()]
    assert not missing, missing
    mesh = ticket_mesh_source()
    result = {
        "map": MAP, "markers": MARKERS, "historicalAssetsFound": len(expected),
        "ticketSourceSha256": hashlib.sha256(mesh.encode("ascii")).hexdigest(),
    }
    if with_audio:
        voice, audio = generate_audio()
        result["voice"] = voice
        result["audio"] = {}
        for name, content in audio.items():
            with wave.open(io.BytesIO(content)) as stream:
                assert (stream.getframerate(), stream.getnchannels(), stream.getsampwidth()) == (RATE, 1, 2)
                values = struct.unpack(f"<{stream.getnframes()}h", stream.readframes(stream.getnframes()))
                peak = max(map(abs, values))
                assert 500 < peak < 31000 and values[0] == values[-1] == 0
                result["audio"][name] = {
                    "seconds": round(stream.getnframes() / RATE, 4),
                    "peak": peak, "sha256": hashlib.sha256(content).hexdigest(),
                }
    print(json.dumps(result, indent=2, ensure_ascii=False))


def load_readonly(path, cls=None):
    asset = unreal.load_asset(path)
    if not asset or (cls is not None and not isinstance(asset, cls)):
        raise RuntimeError(f"Ressource existante introuvable ou de type inattendu : {path}")
    return asset


def floor_material():
    """The approved Tiles040 floor from its 4K source: 4096 px over 480 cm, the slab stays 60 x 60 cm."""
    textures = lot1.scanned_material("Tiles040", "Mall8Demo_Tiles040", "Tiles040_4K-JPG_Color.jpg",
                                     "Tiles040_4K-JPG_NormalDX.jpg", "Tiles040_4K-JPG_Roughness.jpg", 4096)
    for texture in textures.values():
        texture.set_editor_property("never_stream", True)
        assert esc.assets.save_loaded_asset(texture)
    material = lot1.floor_surface("M_Mall8Demo_Floor", textures)
    assert esc.assets.save_loaded_asset(material)
    return material


def material_set():
    result = {key: lot1.load_material(name) for key, name in lot1.MATERIALS.items()}
    result.update({key: lot1.load_material(f"M_Mall8Lot1_{suffix}")
                   for key, suffix in LOT1_MATERIALS.items()})
    result.update({key: lot1.load_material(name) for key, name in EXIT_MATERIALS.items()})
    result["glass"] = load_readonly("/Game/Mall8/Production/Materials/M_Mall8Lot1_GuardGlass")
    result["shop_glass"] = load_readonly("/Game/Mall8/Production/Materials/M_Mall8Lot1_ShopGlass")
    result["gallery_floor"] = result["floor"]
    result["wood"] = result["oak"]
    return result


def mesh_asset(name):
    return load_readonly(f"/Game/Mall8/Meshes/{name}", unreal.StaticMesh)


def material_box(label, point, size, material, *, collision=False, **options):
    return esc.box(label, point, size, material, collision=collision, **options)


def demo_tag(actor, name, *anchors, hidden=False):
    return esc.mark(actor, TAG + name, *anchors, hidden=hidden)


def marker(name, point, yaw=0, *anchors):
    target = esc.spawn(unreal.TargetPoint, name, point, unreal.Rotator(yaw=yaw))
    esc.mark(target, *anchors)
    return target


def stamp_markers():
    for name, (point, yaw) in MARKERS.items():
        target = marker(name, point, yaw)
        anchors = (CUE_TAGS[name],) if name in CUE_TAGS else ()
        demo_tag(target, name, *anchors)
    position, yaw = MARKERS["Arrival"]
    esc.spawn(unreal.PlayerStart, "Départ dans le sas", position, unreal.Rotator(yaw=yaw))


def lay_floors(volumes, surfaces):
    for name, lo, hi, ymin, ymax, floor in volumes:
        lot1.slab(f"Dalle · {name}", lo, hi, ymin, ymax, floor, surfaces)


def build_link_shell(label, volumes, walls, surfaces, *, roof_start=None):
    lay_floors(volumes, surfaces)
    floor = volumes[0][-1]
    for x0, y0, x1, y1 in walls:
        center = ((x0 + x1) / 2, (y0 + y1) / 2, floor + LINK_CEILING / 2)
        size = (max(LINK_WALL, abs(x1 - x0)), max(LINK_WALL, abs(y1 - y0)), LINK_CEILING)
        esc.box(f"Paroi · {label}", center, size, surfaces["wall"])
    for _, xmin, xmax, ymin, ymax, _ in volumes:
        if roof_start is not None:
            xmin = max(xmin, roof_start)
        if xmax <= xmin:
            continue
        center = ((xmin + xmax) / 2, (ymin + ymax) / 2, floor + LINK_CEILING + 9)
        material_box(f"Plafond · {label}", center, (xmax - xmin, ymax - ymin, 18), surfaces["ceiling"])


def link_lights(label, x, ys, floor, surfaces):
    for y in ys:
        lot1.build_fluorescent_fixture(esc.box, surfaces, label, x, y, floor + LINK_CEILING - 5, 96, 42)
        lot1.rectangle_light(label, (x, y, floor + LINK_CEILING - 18), 40, 84, 450, 455, 4300, shadows=False)


def double_panel(label, point, size, text, font_size, surfaces, *, tag=None, anchor=None):
    x, y, z = point
    depth, width, height = size
    body = material_box(label, point, size, surfaces["exit_sign"])
    for side in (-1, 1):
        face = esc.sign(text, (x + side * (depth / 2 + 0.45), y, z), 180 if side < 0 else 0,
                        font_size, CREAM)
        if tag:
            demo_tag(face, tag, *((anchor,) if anchor else ()))
    return body


def load_figure(spawn, surfaces, index, point, yaw):
    mesh = mesh_asset(meshes.FIGURE_FILES[index])
    component = meshes.place_mesh(spawn, f"Mannequin de vitrine {index + 1}", mesh, point, yaw)
    meshes.assign_slots(mesh, component, meshes.FIGURE_SLOTS, surfaces)
    actor = component.get_owner()
    esc.mark(actor, f"Shop.Mannequin.{chr(65 + index)}")
    if index == 1:
        component.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
        demo_tag(actor, "Manikin")
        # A fixed collider protects the normal display. The stage disables it while A02 is active.
        # Keep it independent so restoration order cannot apply the moving figure's offset twice.
        collider = material_box("Collision du mannequin", (point[0], point[1], point[2] + 85),
                                (48, 48, 157), None, collision=True, hidden=True, cast_shadow=False)
        demo_tag(collider, "ManikinCollision")
    return actor


def textiles(surface_label, point, yaw, surfaces, *, scale=1, cast_shadow=True):
    mesh = mesh_asset("SM_Mall8Deco_Textiles")
    component = meshes.place_mesh(esc.spawn, surface_label, mesh, point, yaw, scale=scale,
                                  cast_shadow=cast_shadow)
    meshes.assign_slots(mesh, component, lot1.TEXTILE_SLOTS, surfaces)


def plant(surfaces, point, scale=1):
    mesh = mesh_asset("SM_Mall8Plant")
    component = meshes.place_mesh(esc.spawn, "Bac planté", mesh, point, 0, scale=scale)
    meshes.assign_slots(mesh, component, {"planter": "steel", "foliage": "leaves"}, surfaces)


def gallery(s):
    lay_floors(VOLUMES[:1], s)
    build_link_shell("couloir de service", SERVICE_FLOORS, SERVICE_WALLS, s)
    # Each pair matches the same local spacing around the two sides of the raccord.
    link_lights("Veilleuse service", -1640, (-790, -530, -270), DECK, s)
    lot1.rectangle_light("Applique du coude de service", (-1640, -46, DECK + 260),
                         40, 84, 450, 455, 4300, shadows=False)
    for index in range(10):
        lo = START + 400 * index
        center = lo + 200
        material_box("Travée acoustique 4 m", (center, -49, CEILING + 8), (400, 502, 16), s["ceiling"])
        for y in (-102, 74):
            lot1.build_fluorescent_fixture(esc.box, s, "Cassette de galerie", center, y, CEILING - 2.4, 115, 53)
        lot1.rectangle_light("Éclairage de travée", (center, -18, CEILING - 7.5), 120, 115, 730, 530, 4650,
                             shadows=index in (0, 3, 5, 9))
    lot1.guardrail("Balustrade principale", (START, GUARD), (NOSE, GUARD), DECK, s)
    esc.box("Mur de boutique hors parcours", (970, -555, DECK + 150), (4050, 18, 300), s["wall"])
    for low, high in ((SHOP, -156), (64, GUARD)):
        esc.box("Retour du mur de service", (START - 7, (low + high) / 2, DECK + 139),
                (14, high - low, 278), s["wall"])
    for y in (-160, 68):
        esc.box("Montant du sas", (START, y, DECK + 111), (23, 8, 222), s["steel"])
    esc.box("Linteau du sas", (START, -46, DECK + 237), (26, 232, 31), s["frame"])
    lot1.rectangle_light("Applique sas", (-1260, -45, DECK + 254), 45, 80, 460, 430, 4375, shadows=False)
    esc.sign("SERVICE", (START + 13, -46, DECK + 236), 0, 22, CREAM)
    esc.sign("SERVICE\nÀ DROITE", (-1751, -64, DECK + 176), 0, 21, CREAM)
    esc.sign("GALERIE\nÀ GAUCHE", (-1640, 85, DECK + 176), -90, 21, CREAM)
    esc.sign("GALERIE\nÀ GAUCHE", (-1640, -1145, DECK + 176), 90, 21, CREAM)
    instructions = "Normal : descendez.\nUn détail a changé : revenez par le sas."
    material_box("Consigne dans le monde", (-978, 111, DECK + 164), (8, 104, 49), s["exit_sign"])
    esc.sign(instructions, (-983, 111, DECK + 164), 180, 6, CREAM)

    cx, cy = -604, -154
    esc.post("Pilier de pierre", (cx, cy, DECK), (cx, cy, CEILING), 45, s["column"],
             collision=True, cast_shadow=True)
    esc.post("Plinthe du pilier", (cx, cy, DECK), (cx, cy, DECK + 13), 46, s["steel"], cast_shadow=True)
    for yaw in (145, 15):
        angle = math.radians(yaw)
        face = esc.sign("8", (cx + 45.8 * math.cos(angle), cy + 45.8 * math.sin(angle), DECK + 171),
                        yaw, 101, DARK)
        demo_tag(face, "FloorSign", "Pillar.Number")
    bench = mesh_asset("SM_Mall8Deco_Bench")
    component = meshes.place_mesh(esc.spawn, "Banc public, lattes de chêne", bench, (-757, -244, DECK), -90)
    meshes.assign_slots(bench, component, {"shopoak": "oak", "steel": "steel", "frame": "frame"}, s)
    esc.box("Assise du banc", (-757, -244, DECK + 22), (181, 70, 44), hidden=True, cast_shadow=False)
    plant(s, (-155, -243, DECK), 0.88)
    material_box("Bac de galerie", (-155, -243, DECK + 21), (48, 47, 42), None,
                 collision=True, hidden=True, cast_shadow=False)
    for x, text in ((-278, "SORTIE"), (2500, "DESCENTE")):
        double_panel(text, (x, 17, DECK + 243), (10, 178, 39), text, 25, s)

    for lo, hi, text in ((-1000, -600, "PAPETERIE"), (-600, -200, "OPTIQUE"), (-200, 80, "MAISON"),
                        (1000, 1470, "LIBRAIRIE"), (1970, 2470, "CHAUSSURES"),
                        (2470, 3000, "MAROQUINERIE")):
        lot1.storefront(text, lo, hi, SHOP, DECK, -1, s)
        esc.sign(text, ((lo + hi) / 2, SHOP + 7, DECK + 265), 90, 22, CREAM)
    with patch.object(lot1, "place_figure", load_figure), patch.object(lot1, "place_textiles", textiles):
        lot1.storefront("MODE · devanture V9", 80, 615, SHOP, DECK, -1, s, display=True, hero=True)
    esc.sign("MODE", (347, SHOP + 7, DECK + 265), 90, 24, CREAM)
    marker("Vue des mannequins", (452, -114, DECK + 165), -90, "Shop.Mannequin.View")
    (podium,) = [actor for actor in esc.actors.get_all_level_actors()
                 if actor.get_actor_label().startswith("MODE · devanture V9 piédestal pierre")
                 and abs(actor.get_actor_location().x - (80 + 535 * 0.49)) < 0.2]
    esc.mark(podium, "Shop.Mannequin.EmptyPlinth")
    curtain_store(s)
    announcement(s)
    register_store(s)


def back_shelves(label, lo, hi, levels, s):
    """Oak shelving against the rear wall of a shop, with a fixed arrangement of boxes and folded cloth."""
    goods = (("cream", 34, 13), ("rust", 27, 19), ("warmstone", 30, 24), ("sage", 36, 11), ("frame", 24, 27),
             ("trousers", 32, 14), ("cream", 25, 22), ("charcoal", 35, 12))
    for x in (lo + 2, hi - 2):
        material_box(f"{label} montant", (x, SHELF_Y, DECK + 18 + (levels[-1] + 4) / 2), (4, 34, levels[-1] + 4), s["frame"])
    for row, height in enumerate(levels):
        material_box(f"{label} tablette", ((lo + hi) / 2, SHELF_Y, DECK + 18 + height), (hi - lo - 4, 34, 3), s["oak"])
        x, index = lo + 26, 3 * row
        while x < hi - 26:
            surface, width, tall = goods[index % len(goods)]
            material_box(f"{label} article", (x, SHELF_Y + 2, DECK + 19.5 + height + tall / 2), (width, 25, tall), s[surface])
            x, index = x + 47, index + 1


def curtain_store(s):
    # The glass/physical plane stays fixed behind the moving visual apron.
    lot1.storefront("Accessoires", 615, 1000, SHOP, DECK, -1, s, display=True, depth=SHOP_DEPTH)
    material_box("Coffre du rideau", (810, -309, DECK + 268), (381, 27, 86), s["frame"])
    for x in (628, 992):
        material_box("Coulisse du rideau", (x, -318, DECK + 115), (6, 9, 213), s["steel"])
    moving = material_box("Tablier mobile", (811, -306.0, DECK + 284), (363, 6, 118), s["shutter"])
    moving.static_mesh_component.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    demo_tag(moving, "Curtain", "Shop.Curtain")
    # At -115 cm the apron covers the line; the two display panes still show the shop.
    panel = esc.sign("ATELIER", (812, SHOP - SHOP_DEPTH + 8, DECK + 175), 90, 52, CREAM)
    esc.mark(panel, "Shop.Curtain.InteriorSign")
    lot1.rectangle_light("Éclairage de l’atelier", (813, -400, DECK + 209), 65, 110, 430, 300, 4150, shadows=False)
    back_shelves("Étagère de l’atelier", 650, 966, (38, 84), s)
    material_box("Table de présentation", (808, -418, DECK + 18 + 35), (150, 52, 70), s["warmstone"])
    for x, width, tall, surface in ((756, 36, 16, "rust"), (808, 30, 24, "cream"), (857, 38, 11, "sage")):
        material_box("Article de présentation", (x, -416, DECK + 88 + tall / 2), (width, 27, tall), s[surface])
    marker("Vue du rideau", (805, -105, DECK + 165), -90, "Shop.Curtain.View")
    material_box("Joint du rideau à fleur de dalle", (615, -50, DECK + 0.17), (2, 497, 0.22), s["frame"])


def announcement(s):
    double_panel("Information service", (1235, -50, DECK + 237), (11, 258, 46), "Service de nuit", 20, s,
                 tag="Announce", anchor="Gallery.Panel.Service")
    for y in (-129, 29):
        esc.post("Suspente de l’information", (1235, y, DECK + 260), (1235, y, CEILING), 1.2, s["steel"])
    speaker = material_box("Haut-parleur", (1235, -76, CEILING - 11), (31, 24, 16), s["frame"])
    esc.mark(speaker, "Ceiling.Speaker")
    marker("Information depuis l’aller", (1060, -50, DECK + 165), 0, "Gallery.Panel.Service.ViewA")
    marker("Information depuis le retour", (1420, -50, DECK + 165), 180, "Gallery.Panel.Service.ViewB")


def register_store(s):
    lot1.storefront("Caisse", 1470, 1970, SHOP, DECK, -1, s, display=True, depth=SHOP_DEPTH)
    back_shelves("Étagère derrière la caisse", 1500, 1940, (38, 84, 130), s)
    esc.sign("CAISSE", (1722, SHOP + 7, DECK + 265), 90, 24, CREAM)
    material_box("Comptoir de la caisse", (1696, -368, DECK + 52), (125, 53, 102), s["oak"])
    material_box("Plateau de caisse", (1696, -368, DECK + 105), (132, 60, 5), s["warmstone"])
    material_box("Tiroir caisse", (1662, -363, DECK + 114), (39, 38, 12), s["frame"])
    material_box("Clavier caisse", (1664, -367, DECK + 124), (32, 29, 8), s["steel"], pitch=16)
    material_box("Écran de caisse", (1658, -389, DECK + 139), (33, 7, 23), s["exit_sign"])
    printer = material_box("Boîtier imprimante", (1744, -365, DECK + 117), (27, 25, 16), s["frame"])
    esc.mark(printer, "Shop.Register.Printer")
    material_box("Gorge imprimante", (1745, -351, DECK + 125), (13, 3, 2), s["steel"])
    short = material_box("Ticket court", (1745, -346, DECK + 122), (11.8, 9, 0.35), s["jet"],
                         pitch=34, cast_shadow=False)
    demo_tag(short, "TicketShort")
    mesh = load_readonly(f"{DEMO}/Geometry/TicketLong", unreal.StaticMesh)
    bounds = mesh.get_bounds()
    end_z = bounds.origin.z + bounds.box_extent.z
    assert 62 < bounds.box_extent.z < 66 and abs(end_z) < 0.5, f"Pivot du ticket invalide : {bounds}"
    # The ribbon begins above the print roller, in front of the counter, and finishes at the floor.
    component = meshes.place_mesh(esc.spawn, "Ticket long, pivot au rouleau", mesh,
                                  (1745, -346, DECK + 128), TICKET_YAW, cast_shadow=False)
    component.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    component.set_material(0, s["jet"])
    demo_tag(component.get_owner(), "Ticket", "Shop.Register.Ticket", hidden=True)
    lot1.rectangle_light("Éclairage de caisse", (1722, -350, DECK + 208), 69, 107, 360, 290, 4200, shadows=False)
    lot1.rectangle_light("Éclairage du fond de la caisse", (1722, -455, DECK + 208), 60, 220, 330, 300, 4200, shadows=False)
    marker("Vue de la caisse", (1745, -118, DECK + 165), -90, "Shop.Register.View")


def escalator(s):
    def retain_meshes(spawn, surfaces, point, yaw):
        for part, material in meshes.RAIL_PARTS.items():
            mesh = mesh_asset(f"SM_Mall8Escalator_{part}")
            assert meshes.escalator_axes_valid(mesh, mesh.get_name())
            component = meshes.place_mesh(spawn, f"Escalator {part}", mesh, point, yaw,
                                          cast_shadow=part in {"Rubber", "Steel"})
            component.set_material(0, surfaces[material])

    def retain_step():
        mesh = mesh_asset("SM_Mall8Escalator_Step")
        assert meshes.escalator_axes_valid(mesh, mesh.get_name())
        return mesh

    with patch.object(esc, "place_escalator", retain_meshes), patch.object(esc, "escalator_step_mesh", retain_step):
        belt = esc.build_escalator(s, (NOSE, 0, 0), yaw=0, flight_id=8)
    for field in ("step_mesh", "support_actor", "tread_material", "edge_material"):
        assert belt.get_editor_property(field), field
    marker("Peigne bas", (NOSE + 590, 0, 1), 0, "Escalator.CombPlate")
    marker("Vue de la plaque du bas", (2860, 0, DECK + 165), 0, "Escalator.UpperLanding.View")
    for label, (x0, x1, y0, y1, z0, z1), material in FLIGHT_SHELL:
        center = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
        size = (x1 - x0, y1 - y0, z1 - z0)
        material_box(label, center, size, s[material], collision=material == "wall")
    for label, x0, x1, y0, y1, z in FLIGHT_RIMS:
        lot1.slab(label, x0, x1, y0, y1, z, s, collision=False)
    for y, outside in ((-122, SHOP), (122, ATRIUM_NORTH_EDGE)):
        lot1.guardrail("Garde-corps de trémie", (NOSE + 3, y), (LOWER_END - 9, y), DECK, s)
        lot1.guardrail("Fermeture latérale de la trémie", (NOSE + 3, y), (NOSE + 3, outside), DECK, s)
    for x in (3180, 3540, 3900, 4190):
        lot1.build_fluorescent_fixture(esc.box, s, "Cassette de la cage", x, 0, CEILING - 5, 85, 48)
        lot1.rectangle_light("Éclairage de la cage", (x, 0, CEILING - 18),
                             55, 88, 705, 598, 4530, shadows=False)
    build_link_shell("passage sous la dalle", LOWER_FLOORS, LOWER_WALLS, s, roof_start=LOWER_ROOF_START)
    link_lights("Veilleuse sous dalle", 4170, (200, 460, 720), 0, s)
    lot1.rectangle_light("Lumière du palier bas", (4110, 0, 252), 65, 87, 510, 420, 4125, shadows=False)
    material_box("Plaque du palier inférieur", (LOWER_SIGN_X + 5, 0, 161), (5, 178, 98), s["exit_sign"])
    demo_tag(esc.sign("7", (LOWER_SIGN_X, 0, 161), 180, 67, CREAM),
             "LowerSign", "Escalator.LowerLanding.Sign")
    esc.sign("GALERIE\nÀ DROITE", (LOWER_SIGN_X, 0, 233), 180, 20, CREAM)
    esc.sign("GALERIE\nÀ GAUCHE", (4170, 1075, 176), -90, 21, CREAM)
    learn = double_panel("Plaque de repérage", (2715, -9, DECK + 227), (9, 186, 34),
                         "Fin du repérage", 18, s, tag="LearnSign")
    demo_tag(learn, "LearnSign", "Escalator.Plaque")


def atrium(s):
    # Layered low-detail architecture across the open space. The near rail never belongs to A03.
    far, back = 1740, ATRIUM_NORTH_X
    for index in range(7):
        z = DECK - index * 320
        lot1.slab(f"Balcon sur cour {index}", -1200, back, far, far + 358, z, s, collision=False)
        material_box("Bandeau filant opposé", (970, far + 358, z + 108), (4330, 12, 208), s["display_back"])
        material_box("Main courante lointaine", (970, far + 3, z + 105), (4330, 7, 7), s["steel"])
        for bay in range(9):
            x = -965 + bay * 476
            material_box("Trumeau opposé", (x - 219, far + 322, z + 135), (13, 30, 270), s["wall"])
            material_box("Vitrine lointaine", (x, far + 315, z + 103), (412, 4, 198),
                         s["shop_glass"] if (bay + index) % 4 else s["shutter"], cast_shadow=False)
            material_box("Lumière des commerces lointains", (x, far + 310, z + 204), (360, 3, 7),
                         s["white"], cast_shadow=False)
        lot1.rectangle_light("Lumière des balcons", (965, far + 229, z + 253), 75, 260, 850, 1430, 4530,
                             shadows=False)
    x0, x1, y0, y1, z0, z1 = ATRIUM_NORTH_WALL
    material_box("Pignon nord de l’atrium", ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2),
                 (x1 - x0, y1 - y0, z1 - z0), s["slab_edge"])
    material_box("Pignon sud de l’atrium", (-1208, 1130, -872), (22, 2000, 3000), s["slab_edge"])
    material_box("Nuit au-dessus de l’atrium", (970, 1002, 1128), (4360, 1650, 17), s["roof_glazing"])
    for x in range(-1080, back, 397):
        for y0, y1, dz in ((208, 552, 140), (552, 1740, 0), (1740, 2095, -140)):
            z = 960 if y0 == 208 else 1100
            esc.post("Nervure de verrière", (x, y0, z), (x, y1, z + dz), 4, s["roof_structure"])
    crown = material_box("Limite distante du sous-sol", (970, 1070, RDC - 2240), (4350, 1610, 18),
                         s["outside_sky"], cast_shadow=False)
    demo_tag(crown, "Void", "Atrium.DeepBalconies", hidden=True)
    for index in range(6):
        z = RDC - 12 - index * 320
        for center, size in (((970, 347, z), (4320, 282, 27)), ((970, 1740, z), (4320, 370, 27)),
                             ((-1009, 1015, z), (364, 1100, 27)), ((2940, 1015, z), (360, 1100, 27))):
            shelf = material_box("Anneau prolongé de l’atrium", center, size, s["slab_edge"], cast_shadow=False)
            demo_tag(shelf, "Void", "Atrium.DeepBalconies", hidden=True)
        lip = material_box("Filet des balcons anormaux", (864, 1560, z + 20), (4100, 3, 4),
                           s["outside_sky"], cast_shadow=False)
        demo_tag(lip, "Void", hidden=True)
    base = material_box("Fond normal de l’atrium", (975, 1052, RDC - 18), (4290, 1689, 35), s["warmstone"])
    demo_tag(base, "Basin", "Atrium.Floor.RDC")
    for label, z, depth, diameter, surface in (
        ("Margelle de la fontaine du RDC", RDC + 20, 40, 363, s["warmstone"]),
        ("Eau de la fontaine du RDC", RDC + 40.1, 0.7, 324, s["water"]),
        ("Socle du jet", RDC + 67, 55, 55, s["slab_edge"]),
    ):
        part = material_box(label, (815, 1240, z), (diameter, diameter, depth), surface,
                            mesh=esc.cylinder, cast_shadow=False)
        demo_tag(part, "Basin", "Atrium.Fountain")
    for dx, dy, radius in ((0, 0, 4.1), (12, -9, 2.8), (-15, 11, 2.6)):
        jet = esc.post("Jet d’eau", (815 + dx, 1240 + dy, RDC + 88), (815 + dx, 1240 + dy, RDC + 163),
                       radius, s["jet"])
        demo_tag(jet, "Basin", "Atrium.Fountain")
    marker("Atrium · lecture près du joint", (1250, 154, DECK + 165), 103, "Atrium.Rail.ViewA")
    marker("Atrium · lecture latérale", (1700, 153, DECK + 165), 115, "Atrium.Rail.ViewB")


def ground(s):
    # The playable floor of the RDC is independent from the hidden visual surface of A03.
    lay_floors(GROUND_FLOORS, s)
    build_link_shell("arrivée au rez-de-chaussée", GROUND_LINK_FLOORS, GROUND_LINK_WALLS, s)
    link_lights("Veilleuse RDC", 920, (460, 720, 980), RDC, s)
    esc.sign("HALL\nÀ GAUCHE", (920, 1335, RDC + 176), -90, 21, CREAM)
    for y in (825, 1305):
        esc.box("Mur du vestibule RDC", (1333, y, RDC + 147), (520, 17, 294), s["wall"])
    esc.box("Mur d’arrivée RDC", (1075, 944.5, RDC + 147), (18, 239, 294), s["wall"])
    for center, width in ((855, 62), (1280, 61)):
        esc.box("Retour du mur RDC", (1592, center, RDC + 147), (18, width, 294), s["wall"])
    for y in (889, 1251):
        esc.box("Mur de liaison vers la rue", (1708, y, RDC + 147), (236, 18, 294), s["wall"])
    material_box("Plafond du dégagement RDC", (1332, 1065, RDC + 297), (520, 491, 18), s["ceiling"])
    for x in (1180, 1450):
        lot1.build_fluorescent_fixture(esc.box, s, "Cassette RDC", x, 1070, RDC + 286, 104, 51)
        lot1.rectangle_light("Lumière de circulation RDC", (x, 1070, RDC + 276), 53, 107, 740, 522, 4440,
                             shadows=False)
    # Use the project vestibule, doors, street volumes and paving. The Demo mode uses its own Street marker.
    exit_module.build_exit(esc.box, esc.post, esc.spot, esc.sign, lambda *_: None, level_module.deck,
                           level_module.side_wall, s, RDC, 1830, lambda point, scale: plant(s, point, scale))


def footsteps():
    return {path.stem: path.read_bytes() for path in sorted((PROJECT / "SourceArt/Audio/Production").glob("Pas_*.wav"))}


def import_demo_assets(audio, temp, ticket=True):
    # All import destinations are under the Demo folder. Existing V9 assets are only read.
    tasks = []
    files = [(f"{name}.wav", f"{DEMO}/Audio", content, None) for name, content in audio.items()]
    ui = unreal.FbxImportUI()
    for name in ("import_as_skeletal", "import_animations", "import_materials", "import_textures",
                 "automated_import_should_detect_type"):
        ui.set_editor_property(name, False)
    ui.set_editor_property("import_mesh", True)
    ui.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_STATIC_MESH)
    options = ui.get_editor_property("static_mesh_import_data")
    for name in ("combine_meshes", "convert_scene", "convert_scene_unit", "force_front_x_axis"):
        options.set_editor_property(name, True)
    options.set_editor_property("auto_generate_collision", False)
    options.set_editor_property("build_nanite", False)
    if ticket:
        files.append(("TicketLong.fbx", f"{DEMO}/Geometry", ticket_mesh_source().encode("ascii"), ui))
    for filename, destination, content, settings in files:
        source = temp / filename
        source.write_bytes(content)
        task = unreal.AssetImportTask()
        for key, value in {
            "filename": str(source), "destination_path": destination, "destination_name": source.stem,
            "automated": True, "replace_existing": True, "replace_existing_settings": True, "save": False,
        }.items():
            task.set_editor_property(key, value)
        if settings is not None:
            task.set_editor_property("options", settings)
            task.set_editor_property("factory", unreal.FbxFactory())
        tasks.append(task)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
    for task, (filename, destination, _, options) in zip(tasks, files):
        asset_class = unreal.StaticMesh if options is not None else unreal.SoundWave
        if not task.get_editor_property("imported_object_paths"):
            raise RuntimeError(f"Import Demo impossible : {filename}")
        asset = load_readonly(f"{destination}/{Path(filename).stem}", asset_class)
        if isinstance(asset, unreal.SoundWave):
            asset.set_editor_property("looping", False)
            asset.set_sound_asset_compression_type(unreal.SoundAssetCompressionType.PCM)
        assert esc.assets.save_loaded_asset(asset), filename


def audio_source(label, position, sound, auto, volume, falloff, *, inner=70.0, occlusion=False):
    actor = esc.spawn(unreal.AmbientSound, label, position)
    component = actor.get_editor_property("audio_component")
    component.set_sound(sound)
    component.set_editor_property("allow_spatialization", True)
    component.set_editor_property("override_attenuation", True)
    component.set_editor_property("attenuation_overrides",
                                  audio_module.spatial_attenuation(inner, falloff, occlusion=occlusion))
    component.set_editor_property("volume_multiplier", volume)
    component.set_editor_property("auto_activate", auto)
    return actor


def place_audio():
    for name, (position, volume, falloff) in AUDIO_POSITIONS.items():
        sound = load_readonly(f"{DEMO}/Audio/{name}", unreal.SoundWave)
        demo_tag(audio_source(name, position, sound, False, volume, falloff), f"Audio.{name}")
    for x in (-350, 955, 2270):
        sound = load_readonly("/Game/Mall8/Production/Audio/Ventilation_Plafond_Loop", unreal.SoundWave)
        audio_source("Ventilation d’origine", (x, -65, 629), sound, True, 0.22, 695, inner=95)
    for label, point in (
        ("Ventilation du service", (-1640, -530, DECK + 244)),
        ("Ventilation du passage bas", (4170, 460, 244)),
        ("Ventilation du hall bas", (920, 720, RDC + 244)),
    ):
        audio_source(label, point, sound, True, 0.09, 360, inner=90)
    motor = load_readonly("/Game/Mall8/Production/Audio/Escalator_Moteur_Loop", unreal.SoundWave)
    audio_source("Moteur d’origine", (NOSE + 35, 0, 290), motor, True, 0.55, 1350,
                 inner=110, occlusion=True)


def create_demo():
    global unreal, esc, lot1, meshes, exit_module, level_module, audio_module
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import unreal
    import CreateEscalator as esc
    import CreateMall8Lot1 as lot1
    import Mall8Exit as exit_module
    import Mall8Level as level_module
    import Mall8Lot1Audio as audio_module
    import Mall8Meshes as meshes

    validate_geometry()
    demo_mode = unreal.Mall8DemoMode.static_class()
    voice, sounds = generate_audio()
    surfaces = material_set()
    surfaces["floor"] = surfaces["gallery_floor"] = floor_material()
    DEMO_FILES.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="_Fabrication-", dir=DEMO_FILES) as work:
        import_demo_assets(sounds | footsteps(), Path(work))
    if esc.assets.does_asset_exist(MAP):
        assert esc.levels.load_level(MAP), MAP
    else:
        assert esc.levels.new_level(MAP, is_partitioned_world=False), MAP
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    assert world.get_path_name().split(".", 1)[0] == MAP, world.get_path_name()
    previous = [actor for actor in esc.actors.get_all_level_actors()
                if esc.GENERATED_TAG in actor.get_editor_property("tags")]
    if previous:
        assert esc.actors.destroy_actors(previous)
    lot1.configure_world()
    settings = unreal.GameplayStatics.get_actor_of_class(world, unreal.WorldSettings)
    settings.set_editor_property("default_game_mode", demo_mode)
    stamp_markers()
    gallery(surfaces)
    escalator(surfaces)
    atrium(surfaces)
    ground(surfaces)
    place_audio()
    from Mall8DemoValidation import check_scene
    check_scene(unreal, esc, PROJECT, MARKERS, AUDIO_POSITIONS, TAG)
    assert esc.levels.save_current_level(), MAP
    unreal.log(f"MALL8_DEMO_READY {MAP} 4000x500cm voice={voice}")


if __name__ == "__main__":
    if "--verify-only" in sys.argv:
        parser = argparse.ArgumentParser(description=__doc__)
        parser.add_argument("--verify-only", action="store_true")
        parser.add_argument("--audio", action="store_true")
        args = parser.parse_args()
        check_sources(with_audio=args.audio)
    else:
        create_demo()

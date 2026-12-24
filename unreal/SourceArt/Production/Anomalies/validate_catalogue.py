"""Check the edit-time A01–A06 contracts without starting Unreal."""
import argparse
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[2]
CORE = Path(r"coeur")
IDS = [f"A{number:02}" for number in range(1, 7)]
PAGES = {key: [8, 9 if index < 3 else 10] for index, key in enumerate(IDS)}
PDF_HASH = "33a7226755cadf61bfc459c0b639eb04171bd7ada779435a25019516d3e7b979"
GATES = ["Escalator.DownstreamThreshold", "Sas.ReturnThreshold"]

# These semantic requirements are transcribed independently from the production brief.
VARIANTS = {
    "A01": {
        "target": "Escalator.LowerLanding.Sign",
        "normalLabel": "label_of_next_floor",
        "anomalyLabel": "label_of_current_floor",
        "streetLabel": "RDC",
        "mutatesUpperPillar": False,
        "mutatesDecision": False,
    },
    "A02": {
        "normalFiguresBehindGlass": 3,
        "actorsRelocated": 1,
        "duplicateActorsCreated": 0,
        "keepOriginalOutfit": True,
        "emptyOriginalPlinth": True,
        "target": "Gallery.Mannequin.Stand",
        "feetOnFloor": True,
        "castsContactShadow": True,
        "freePassage": "both_sides_when_gauge_allows",
    },
    "A03": {
        "hideFountain": True, "substituteNormalGround": True,
        "extendBelowNormalDepth": "simplified_balcony_rings",
        "preserveNearRail": True, "preserveCurrentFloorShops": True,
        "nearRailParallax": True, "lowerVolumeReachable": False,
    },
    "A04": {
        "triggerJoint": "first_floor_joint_in_front_of_shop",
        "impulses": 3, "finalLoweredFraction": 0.5,
        "obscuresLitInteriorSign": True, "spatialMetalSound": True, "curtainCollisionPlane": "shopfront",
    },
    "A05": {
        "triggerLocation": "middle_of_gallery", "chime": True,
        "announceLastCustomerAlreadyLeftFloor": True, "originalCeilingFilteredVoice": True,
        "panelDoubleSided": True, "normalText": "Service de nuit", "anomalyText": "Étage vide · 0 personne",
    },
    "A06": {
        "triggerLocation": "alongside_register", "normalTicket": "short_stationary",
        "ticketMotion": "authored_curve", "reachesFloorBehindGlass": True,
        "freePhysics": False, "glassCollision": False,
        "stableAfterMotorStops": True, "preserveRegisterAndLights": True,
    },
}

TEST_SETTINGS = {
    "A01": {"resolution": [1920, 1080], "useShippingAntialiasingPreset": True},
    "A02": {"angles": ["outbound", "return", "through_side_glazing"]},
    "A03": {},
    "A04": {"reinspectAfterSeconds": 10},
    "A05": {},
    "A06": {"distanceCount": 2, "frameRates": [30, 60]},
}

REQUIRED_CASES = {
    "A01": {"A01_top_bottom_8_7_vs_8_8", "A01_top_bottom_1_RDC_vs_1_1", "A01_commit_after_comb_plate"},
    "A02": {"A02_unique_actor_same_outfit", "A02_passage_gauge", "A02_grounded_feet_and_visible_shadow"},
    "A03": {"A03_compare_matched_viewpoints", "A03_distinct_lateral_parallax", "A03_lower_volume_unreachable"},
    "A04": {"A04_first_backward_crossing", "A04_three_impulses_then_half_height", "A04_back_after_ten_seconds"},
    "A05": {"A05_exact_sign_both_faces_before_both_choices", "A05_sign_readable_muted"},
    "A06": {"A06_paired_near_and_far", "A06_reaches_floor_after_motor_stops", "A06_no_glass_clipping"},
}

REQUIRED_RESTORE = {
    "A01": {"lower_sign_text"},
    "A02": {"transform", "pose", "collision"},
    "A03": {"normal_depth_for_logical_floor", "ground_floor", "fountain"},
    "A04": {"curtain_height", "curtain_collision", "motor_audio", "timeline"},
    "A05": {"both_panel_faces", "speaker_audio", "timers"},
    "A06": {"short_ticket", "printer_motor_audio", "event_queue"},
}

REQUIRED_RESOURCE_ROLES = {
    "A01": {"lower_sign_text", "lower_sign_material"},
    "A02": {"movable_dressed_mannequin", "display_plinth"},
    "A03": {"normal_fountain", "normal_ground_floor", "simplified_balcony_rings"},
    "A04": {"sliding_rolling_curtain_and_box", "lit_interior_sign", "local_metal_motor_audio"},
    "A05": {"chime", "original_filtered_voice", "double_sided_panel"},
    "A06": {"authored_ticket_ribbon_curve", "register_and_printer", "printing_audio"},
}

EXTRA_ANCHORS = {
    "A01": {"Pillar.Number", "Escalator.Plaque", "Escalator.CombPlate", "Escalator.DownstreamThreshold"},
    "A02": set(),
    "A03": {"Atrium.Floor.RDC", "Atrium.Rail.ViewA", "Atrium.Rail.ViewB"},
    "A04": {"Shop.Curtain.InteriorSign"},
    "A05": {"Gallery.Panel.Service.ViewA", "Gallery.Panel.Service.ViewB"},
    "A06": set(),
}


def unique_object(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise ValueError(f"Clé JSON dupliquée : {key}")
        value[key] = item
    return value


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_object)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load_core_validator(path):
    spec = importlib.util.spec_from_file_location("mall8_core_catalogue", path)
    if spec is None or spec.loader is None:
        raise ValueError(f"Validateur du cœur introuvable : {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def package_file(package, suffix):
    require(isinstance(package, str) and re.fullmatch(r"/Game/(?:[A-Za-z0-9_]+/)*[A-Za-z0-9_]+", package),
            f"Package Unreal invalide : {package}")
    return PROJECT / "Content" / (package.removeprefix("/Game/") + suffix)


ACTOR_ROLES = {
    "lower_sign_text": "Escalator.LowerLanding.Sign",
    "movable_dressed_mannequin": "Shop.Mannequin.B",
    "display_plinth": "Shop.Mannequin.EmptyPlinth",
    "normal_fountain": "Atrium.Fountain",
    "normal_ground_floor": "Atrium.Floor.RDC",
    "simplified_balcony_rings": "Atrium.DeepBalconies",
    "sliding_rolling_curtain_and_box": "Shop.Curtain",
    "lit_interior_sign": "Shop.Curtain.InteriorSign",
    "double_sided_panel": "Gallery.Panel.Service",
    "register_and_printer": "Shop.Register.Printer"
}
ASSET_ROLES = {
    "lower_sign_material": "Materials/M_Mall8Lot1_ExitEnamel",
    "local_metal_motor_audio": "Demo/Audio/Curtain",
    "chime": "Demo/Audio/Chime",
    "original_filtered_voice": "Demo/Audio/Announce",
    "authored_ticket_ribbon_curve": "Demo/Geometry/TicketLong",
    "printing_audio": "Demo/Audio/Ticket"
}


def asset_path_is_real(path):
    require(isinstance(path, str) and "." in path, f"Objet Unreal invalide : {path}")
    package, name = path.rsplit(".", 1)
    require(package.rsplit("/", 1)[-1] == name, f"Objet et package divergent : {path}")
    require(package_file(package, ".uasset").is_file(), f"Ressource UE absente : {path}")


def validate_anchors(anchor_data):
    anchors = anchor_data["anchors"]
    states = anchor_data["anchorStates"]
    require(len(anchors) == len(set(anchors)) and set(anchors) == set(states),
            "Liste des ancres et états incohérents")
    scene = package_file("/Game/Mall8/Demo/Mall8Demo", ".umap").read_bytes()
    for anchor, entry in states.items():
        state, binding = entry["state"], entry["binding"]
        require(state in {"unplaced", "placed"}, f"{anchor}: état d’ancrage inconnu")
        if state == "unplaced":
            require(binding is None, f"{anchor}: lien présent sur une ancre non posée")
        else:
            require(isinstance(binding, dict) and binding.get("actorTag"),
                    f"{anchor}: carte et tag d’acteur requis")
            require(binding.get("map") == "/Game/Mall8/Demo/Mall8Demo" and binding["actorTag"] == anchor
                    and anchor.encode("ascii") + b"\0" in scene, f"{anchor}: tag absent de la carte maître")
    return set(anchors), states


def validate_sheet(sheet, original, core, anchors, states, require_bindings):
    key = sheet["id"]
    core_errors = core.validate(sheet, anchors, f"{key}.json")
    require(not core_errors, "\n".join(core_errors))
    require(all(sheet.get(field) == value for field, value in original.items()),
            f"{key}: écart avec les champs versionnés du cœur")
    require(sheet["sourcePages"] == PAGES[key], f"{key}: pages du cahier incorrectes")
    require(sheet["variant"] == VARIANTS[key], f"{key}: l’effet ne correspond pas au cahier")
    authored = sheet["editorRequiredAnchors"]
    required = set(sheet["requiredAnchors"]) | {sheet["observationAnchor"]} | EXTRA_ANCHORS[key]
    require(required <= set(authored) <= anchors and len(authored) == len(set(authored)),
            f"{key}: ancrages d’édition incomplets, inconnus ou dupliqués")
    position = sheet["positioning"]
    views = position["observationAnchors"]
    require(position["space"] == "master_floor_local" and position["levelRule"] == "derive_using_logical_floor"
            and position["notes"] and views and set(views) <= set(authored), f"{key}: positionnement invalide")
    if key in {"A03", "A05"}:
        require(len(set(views)) == 2, f"{key}: les deux vues doivent être distinctes")

    activation = sheet["activationRules"]
    require(activation == {
        "scope": "active_visit_id", "maxActivationsPerVisit": 1,
        "applyBeforeExposure": key in {"A01", "A02", "A03"},
        "event": sheet["activation"], "triggerAnchor": sheet["trigger"],
    }, f"{key}: cycle d’activation incorrect")
    evidence = sheet["evidence"]
    for field in ("durable", "worksMuted", "persistsAfterTurningAway", "availableBeforeEitherDecision"):
        require(evidence[field] is True, f"{key}: preuve non conforme ({field})")
    require(evidence["sequencePairs"] == "same_camera_normal_and_anomaly",
            f"{key}: comparatifs non appariés")
    require(evidence["status"] in {"awaiting_master_floor", "measured"},
            f"{key}: état de preuve inconnu")
    require(bool(evidence["receipts"]) == (evidence["status"] == "measured"),
            f"{key}: une mesure demande un reçu effectivement fourni")

    restoration = sheet["restoration"]
    require(restoration["method"] == sheet["restore"] and restoration["test"] == sheet["restorationTest"]
            and REQUIRED_RESTORE[key] <= set(restoration["properties"]),
            f"{key}: restauration incomplète")
    for field in ("restoreNormalForLogicalFloor", "clearTimersAndSubscriptions", "removeTemporaryActors", "repeatable"):
        require(restoration[field] is True, f"{key}: contrat de restauration invalide ({field})")

    resources = sheet["resourceBindings"]
    roles = [item["role"] for item in resources]
    require(REQUIRED_RESOURCE_ROLES[key] == {item["role"] for item in resources if item["required"] is True}
            and len(roles) == len(set(roles)), f"{key}: ressources requises manquantes ou dupliquées")
    for row in resources:
        if row["state"] == "unbound":
            require(row["assetPath"] is None, f"{key}: ressource non liée munie d’un faux chemin")
        else:
            require(row["state"] == "bound", f"{key}: état de ressource inconnu")
            role = row["role"]
            if role in ACTOR_ROLES:
                tag = row.get("anchor")
                require(tag == ACTOR_ROLES[role] and states[tag]["state"] == "placed"
                        and row["assetPath"] is None, f"{key}: acteur incorrect pour {role}")
            elif role == "descriptive_caption":
                stage = (PROJECT / "Source/Mall8Escalator/Mall8DemoStage.cpp").read_text(encoding="utf-8")
                require(row.get("function") == "FMall8DemoStage::Subtitle" and row["function"] in stage
                        and "[Annonce]" in stage, "Sous-titre A05 absent")
            else:
                asset = ASSET_ROLES[role]
                require(row["assetPath"] == "/Game/Mall8/" + asset + "." + asset.split("/")[-1],
                        f"{key}: ressource incorrecte pour {role}")
                asset_path_is_real(row["assetPath"])
        if require_bindings and row["required"]:
            require(row["state"] == "bound", f"{key}: ressource à relier {row['role']}")
    if require_bindings:
        missing = [anchor for anchor in authored if states[anchor]["state"] != "placed"]
        require(not missing, f"{key}: ancrages à poser {', '.join(missing)}")

    tests = sheet["tests"]
    require(tests["levels"] == [8, 4, 1] and tests["commonCases"],
            f"{key}: cas par niveau incomplets")
    require(REQUIRED_CASES[key] <= set(tests["cases"]) and all(
        tests.get(field) == value for field, value in TEST_SETTINGS[key].items()
    ), f"{key}: recette insuffisante")
    return sum(row["state"] == "unbound" for row in resources)


def validate_catalogue(root, core_root, brief, require_bindings=False):
    index = read_json(root / "catalogue.json")
    require(index["schemaVersion"] == 1, "Version de catalogue incompatible")
    require(index["source"]["sha256"] == PDF_HASH, "Empreinte du cahier erronée")
    if brief:
        require(hashlib.sha256(brief.read_bytes()).hexdigest() == PDF_HASH,
                "Le fichier PDF diffère du cahier vérifié")
    require(index["validDecisionGates"] == GATES and index["entryDisarmsReturnGate"] is True
            and index["descendDecisionPlacement"] == "beyond_comb_plate_on_lower_deck"
            and index["maxActiveAnomaliesPerVisit"] == 1 and index["proofAvailableBeforeDecision"] is True,
            "Cycle et seuils du catalogue incorrects")
    fallback = index["runtime"]["failedBinding"]
    require(fallback == {"development": "block", "shipping": "show_and_judge_normal_before_exposure",
                         "reportActuallyPresented": True}
            and index["runtime"]["unchosenAnomalyEffects"] is False,
            "Repli incorrect en cas d’ancrage manquant")
    require(index["runtime"]["teardownOrder"] == ["stop_events_and_audio", "restore_properties",
                                                  "destroy_temporary_actors"],
            "Ordre de restauration incorrect")
    expected = [{"id": key, "version": 1, "file": f"{key}.json"} for key in IDS]
    require(index["sheets"] == expected, "Le catalogue doit référencer A01 à A06 en ordre, version 1")
    require({path.name for path in root.glob("A[0-9][0-9].json")} == {entry["file"] for entry in expected},
            "Ensemble de fiches inattendu")
    require(index["anchorCatalogue"] == "ancrages.json", "Nom du registre d’ancres incorrect")
    anchors, states = validate_anchors(read_json(root / index["anchorCatalogue"]))
    core = load_core_validator(core_root / "tools" / "catalogue.py")
    pending_resources = 0
    for entry in expected:
        name = entry["file"]
        sheet = read_json(root / name)
        require(sheet["id"] == entry["id"] and sheet["version"] == entry["version"], f"{name}: ID/version incorrect")
        pending_resources += validate_sheet(sheet, read_json(core_root / "catalogue" / name),
                                            core, anchors, states, require_bindings)
    return len(expected), sum(entry["state"] == "unplaced" for entry in states.values()), pending_resources


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--core", type=Path, default=CORE)
    parser.add_argument("--cahier", type=Path, help="Vérifie aussi l’empreinte du PDF de production")
    parser.add_argument("--require-bindings", action="store_true",
                        help="Bloque en présence d’ancres à poser ou de ressources requises à relier")
    parser.add_argument("--generate", action="store_true", help="Régénérer la liste C++ depuis les fiches validées")
    args = parser.parse_args()
    try:
        fiches, anchors, resources = validate_catalogue(ROOT, args.core, args.cahier, args.require_bindings)
        rows = "".join('    {"%s", %d},\n' % (item["id"], item["version"])
                       for item in read_json(ROOT / "catalogue.json")["sheets"])
        include = PROJECT / "Source/Mall8Escalator/Mall8DemoCatalog.inl"
        if args.generate:
            include.write_text(rows, encoding="utf-8")
        if args.require_bindings:
            require(include.read_text(encoding="utf-8") == rows, "Catalogue C++ périmé, relancer --generate")
    except (OSError, KeyError, TypeError, ValueError) as error:
        print(f"MALL8 ANOMALIES ERREUR : {error}", file=sys.stderr)
        return 1
    print(f"MALL8 ANOMALIES OK : {fiches} fiches conformes, {anchors} ancres à poser, {resources} ressources à relier")
    return 0


if __name__ == "__main__":
    sys.exit(main())

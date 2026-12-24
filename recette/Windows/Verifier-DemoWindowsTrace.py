import argparse
import json
import re
from pathlib import Path

VERDICT = re.compile(
    r"MALL8 DEMO VERDICT visit=(\d+) floor=(\d+) choice=(descend|return) "
    r"presented=(\w+) correct=([01]) destination=(\d+) saved=([01])"
)
EVENT = re.compile(r"MALL8 DEMO (STATE|PRESENT|LEARN|STREET) (.*)")
STATE_KEYS = ("phase", "floor", "visit", "drawn", "presented", "saved")
SEED0 = ("a03", "a04", "normal", "a02", "normal", "a06", "normal", "a05")

def require(condition, message):
    if not condition:
        raise ValueError(message)

def inspect(path):
    report = json.loads(path.read_text(encoding="utf-8-sig"))
    require(not report.get("timedOut") and report.get("exitCode") == 0, "Processus en erreur")
    require(report.get("exactMap") == 1 and report.get("mode") == 1, "Carte ou mode incorrect")
    traces = report.get("trace", [])
    verdicts, events = [], []
    for line in traces:
        match = VERDICT.search(line)
        if match:
            vid, floor, choice, shown, correct, destination, saved = match.groups()
            verdicts.append((int(vid), int(floor), choice, shown.casefold(), int(correct), int(destination), int(saved)))
        match = EVENT.search(line)
        if match:
            kind, fields = match.groups()
            events.append((kind, dict(re.findall(r"(\w+)=([^ ]+)", fields))))
    require(len({v[0] for v in verdicts}) == len(verdicts), "Identifiant de verdict répété")
    return report, verdicts, events

def filtered(events, name):
    return [fields for kind, fields in events if kind == name]

def expected_verdicts(verdicts, expected):
    require([v[1:] for v in verdicts] == expected, f"Verdicts : {verdicts}, attendus : {expected}")

def check_street(events):
    streets = filtered(events, "STREET")
    require(len(streets) == 1 and streets[0].get("phase") == "completed" and streets[0].get("saved") == "1",
            f"Sortie non confirmée : {streets}")

def check(receipt, prior):
    report, verdicts, events = inspect(receipt)
    scenario = report["scenario"]
    if scenario == "Boot":
        require(not verdicts, "Verdict inattendu au démarrage")
    elif scenario == "Witness":
        learn = filtered(events, "LEARN")
        require(not verdicts and len(learn) == 1 and learn[0].get("floor") == "8",
                f"Témoin incorrect : {learn}, {verdicts}")
    elif scenario == "Errors":
        expected_verdicts(verdicts, [(8, "return", "normal", 0, 8, 1), (1, "return", "normal", 0, 8, 1)])
    elif scenario == "Anomalies":
        expected_verdicts(verdicts, [(8, "return", f"a0{i}", 1, 7, 1) for i in range(1,7)])
        shown = [entry.get("presented", "").casefold() for entry in filtered(events, "PRESENT")]
        cursor = 0
        for i in range(1,7):
            try:
                at = shown.index(f"a0{i}", cursor)
                cursor = shown.index("normal", at+1)+1
            except ValueError as exc:
                raise ValueError(f"A0{i} / retour au normal non retrouvé : {shown}") from exc
    elif scenario == "ResumeWrite":
        expected_verdicts(verdicts, [(5, "return", "a03", 1, 4, 1)])
    elif scenario == "ResumeRead":
        require(prior is not None, "Reçu ResumeWrite requis")
        old, _, prior_events = inspect(prior)
        require(old["scenario"] == "ResumeWrite" and old["profile"] == report["profile"] and
                old["buildSha256"] == report["buildSha256"], "Reprise hors du profil ou du build")
        before, after = filtered(prior_events, "STATE"), filtered(events, "STATE")
        require(before and after and not verdicts, "États de reprise manquants ou verdict supplémentaire")
        require([before[-1].get(k) for k in STATE_KEYS] == [after[0].get(k) for k in STATE_KEYS],
                f"Écart de reprise : {before[-1]} -> {after[0]}")
    elif scenario == "Street":
        expected_verdicts(verdicts, [(1, "descend", "normal", 1, 0, 1)])
        check_street(events)
    elif scenario == "Eight":
        require(len(filtered(events, "LEARN")) == 1, "Témoin non franchi")
        expected_verdicts(verdicts, [(floor, "descend" if anomaly == "normal" else "return",
                                      anomaly, 1, floor-1, 1)
                                     for floor, anomaly in zip(range(8,0,-1), SEED0)])
        check_street(events)
    else:
        raise ValueError(f"Scénario inconnu : {scenario}")
    return {"scenario": scenario, "result": "passed", "verdicts": len(verdicts),
            "events": len(events), "receipt": str(receipt.resolve())}

p = argparse.ArgumentParser()
p.add_argument("receipt", type=Path)
p.add_argument("--prior", type=Path)
args = p.parse_args()
try:
    result = check(args.receipt, args.prior)
except (ValueError, KeyError) as error:
    print(json.dumps({"result": "failed", "error": str(error)}, ensure_ascii=False))
    raise SystemExit(1)
print(json.dumps(result, ensure_ascii=False))

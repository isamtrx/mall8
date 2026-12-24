"""Raccord Spec Kit / ASEF de Mall8.

Sans option : traçabilité SCOPE.md -> spec.md -> tasks.md -> preuves.
--porte-implement : refuse aussi de lancer une réalisation quand les conditions manquent.
Lecture seule. Code 0 : conforme. Code 1 : écarts. Code 2 : projet illisible.
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ID = r"(?:L\d-\d\d|A0\d)"
# Même critère que la fabrication : UnrealBuildTool tourne sous dotnet.exe, seul sa ligne de commande le montre.
HEAVY_QUERY = (
    "Get-CimInstance Win32_Process | Where-Object { "
    "$_.Name -match '^(UnrealEditor(-Cmd)?|UnrealBuildTool|UnrealPak|AutomationTool|ShaderCompileWorker|cl|link|Mall8Escalator)\\.exe$' -or "
    "($_.Name -eq 'dotnet.exe' -and $_.CommandLine -match 'UnrealBuildTool\\.dll|AutomationTool\\.dll') "
    "} | ForEach-Object { \"$($_.Name)#$($_.ProcessId)\" }"
)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def check_traceability(root: Path, feature: Path) -> list[str]:
    scope, spec, tasks = read(root / "SCOPE.md"), read(feature / "spec.md"), read(feature / "tasks.md")
    errors = []
    scope_ids = set(re.findall(rf"^\|\s*({ID})\s*\|", scope, re.M))
    if "| A02 à A06 |" in scope:
        scope_ids |= {f"A0{n}" for n in range(2, 7)}
    requirements = dict(re.findall(r"^- \*\*((?:FR|SC)-\d{3})\*\* \[([^\]]+)\]", spec, re.M))
    declared = re.findall(r"^- \*\*((?:FR|SC)-\d{3})\*\*", spec, re.M)
    for name in declared:
        if name not in requirements:
            errors.append(f"{name} ne cite aucun identifiant de SCOPE.md")
    if len(declared) != len(set(declared)):
        errors.append("identifiant d'exigence en double dans spec.md")
    cited = set()
    for name, refs in requirements.items():
        for ref in (part.strip() for part in refs.split(",")):
            cited.add(ref)
            if ref not in scope_ids:
                errors.append(f"{name} cite {ref}, absent de SCOPE.md")
    for missing in sorted(scope_ids - cited):
        errors.append(f"{missing} de SCOPE.md n'a aucune exigence dans spec.md")

    covered = set()
    seen = []
    for line in tasks.splitlines():
        match = re.match(r"- \[([ xX])\] (T\d{3}) ", line)
        if not match:
            continue
        done, task = match.group(1) != " ", match.group(2)
        seen.append(task)
        refs = set(re.findall(r"(?:FR|SC)-\d{3}", line))
        covered |= refs
        if not refs:
            errors.append(f"{task} ne cite aucune exigence")
        for ref in refs - set(requirements):
            errors.append(f"{task} cite {ref}, absente de spec.md")
        if done:
            proof = re.search(r"Preuve : \[[^\]]+\]\(([^)]+)\)", line)
            if not proof:
                errors.append(f"{task} est cochée sans preuve")
            else:
                target = proof.group(1).split("#")[0]
                path = Path(target) if re.match(r"[A-Za-z]:", target) else feature / target
                if not path.exists():
                    errors.append(f"{task} : preuve introuvable ({target})")
    if len(seen) != len(set(seen)):
        errors.append("identifiant de tâche en double dans tasks.md")
    for name in sorted(set(requirements) - covered):
        errors.append(f"{name} n'a aucune tâche")

    if "NEEDS CLARIFICATION" in spec + read(feature / "plan.md"):
        errors.append("clarification en attente dans spec.md ou plan.md")
    if feature.name not in read(root / "SUIVI.md"):
        errors.append(f"SUIVI.md ne mentionne pas {feature.name}")
    return errors


def running_tools() -> list[str]:
    result = subprocess.run(["powershell", "-NoProfile", "-Command", HEAVY_QUERY], capture_output=True, text=True, errors="replace", check=True)
    return sorted(line.strip() for line in result.stdout.splitlines() if line.strip())


def check_implement(root: Path, feature: Path, task: str | None) -> list[str]:
    errors = []
    busy = running_tools()
    if busy:
        errors.append("outil lourd actif, attendre sa fin : " + ", ".join(busy))
    constitution = read(root / ".specify" / "memory" / "constitution.md")
    version = re.search(r"\*\*Version\*\*: (\S+)", constitution)
    if not version or f"Ratifiée {version.group(1)}" not in constitution:
        errors.append("la version courante de la constitution n'est pas ratifiée par L")
    if task:
        line = next((l for l in read(feature / "tasks.md").splitlines() if re.match(rf"- \[[ xX]\] {task} ", l)), None)
        if line is None:
            errors.append(f"{task} introuvable dans tasks.md")
        else:
            for mark in ("(L)", "(personnes)", "(matériel)"):
                if mark in line:
                    errors.append(f"{task} demande {mark[1:-1]} : un agent ne peut pas la réaliser seul")
            if "(G2)" in line and "Accord G2 :" not in line:
                errors.append(f"{task} attend l'accord de L (G2)")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--racine", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--porte-implement", action="store_true")
    parser.add_argument("--tache")
    args = parser.parse_args()
    try:
        root = args.racine.resolve()
        feature = root / json.loads(read(root / ".specify" / "feature.json"))["feature_directory"]
        errors = check_traceability(root, feature)
        if args.porte_implement:
            errors += check_implement(root, feature, args.tache)
    except (OSError, KeyError, ValueError, subprocess.CalledProcessError) as error:
        print(f"ILLISIBLE : {error}")
        return 2
    for error in errors:
        print(f"ÉCART : {error}")
    print(f"{'REFUSÉ' if errors else 'CONFORME'} : {feature.name}, {len(errors)} écart(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())

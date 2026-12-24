"""Remplace les chemins du poste par des chemins relatifs au dépôt, puis refuse ce qui resterait.

Les correspondances vivent dans local/chemins.json, hors Git. Sans ce fichier, seul le contrôle général s'applique.
--verifier : ne modifie rien. Code 1 s'il reste un chemin de disque ou un mot interdit.
"""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "local" / "chemins.json"
DRIVE = re.compile(r"\b[A-Za-z]:[\\/]+(?=[A-Za-z0-9_.<])(?!Program Files)")


def tracked() -> list[Path]:
    out = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z", "-co", "--exclude-standard"], capture_output=True, check=True).stdout
    return [ROOT / name for name in out.decode("utf-8").split("\0") if name and not name.startswith("installation/")]


def convert(text: str, path: Path, pairs: list) -> str:
    up = os.path.relpath(ROOT, path.parent).replace("\\", "/")
    up = "" if up == "." else up + "/"
    for source, target in pairs:
        parts = [re.escape(p) for p in re.split(r"[\\/]", source)]
        body = r"[\\/]+".join(parts) + r"(?![A-Za-z0-9_-])"
        def link(match):
            return match.group(1) + ((up + target.replace("\\", "/") + "/") if target != "." else up)
        text = re.sub(r"(\]\(<?)(?:file:///)?" + body + "/", link, text, flags=re.I)
        if target == ".":
            text = re.sub(body + r"[\\/]+(?=\S)", "", text, flags=re.I)
        def plain(match):
            slash = "/" if "/" in match.group(0) else "\\"
            return target.replace("\\", slash)
        text = re.sub(body, plain, text, flags=re.I)
    return text


def main() -> int:
    config = json.loads(CONFIG.read_text(encoding="utf-8-sig")) if CONFIG.exists() else {"chemins": [], "interdits": []}
    words = re.compile("|".join(map(re.escape, config["interdits"])) or r"(?!)", re.I)
    left = []
    for path in tracked():
        if not path.is_file():
            continue
        data = path.read_bytes()
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            continue
        if "\0" in text:
            continue
        if "--verifier" not in sys.argv:
            changed = convert(text, path, config["chemins"])
            if changed != text:
                path.write_bytes(changed.encode("utf-8"))
                text = changed
        for number, line in enumerate(text.splitlines(), 1):
            if DRIVE.search(line) or words.search(line):
                left.append(f"{path.relative_to(ROOT)}:{number}: {line.strip()[:160]}")
    print("\n".join(left) if left else "Aucun chemin de poste ni donnée interdite.")
    return 1 if left else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())

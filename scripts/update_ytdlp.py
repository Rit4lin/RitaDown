from __future__ import annotations

import json
import re
from pathlib import Path
from urllib.request import urlopen


def update(requirements: str, app_version: str, latest: str) -> tuple[str, str, bool]:
    pattern = r"(?m)^(yt-dlp\[default,curl-cffi\]==)(\d{4}\.\d{1,2}\.\d{1,2}(?:\.\d+)?)$"
    matches = list(re.finditer(pattern, requirements))
    if len(matches) != 1 or not re.fullmatch(r"\d{4}\.\d{1,2}\.\d{1,2}(?:\.\d+)?", latest):
        raise ValueError("No se pudo identificar una versión estable de yt-dlp")
    old = matches[0].group(2)
    if tuple(map(int, latest.split('.'))) <= tuple(map(int, old.split('.'))):
        return requirements, app_version, False
    if not re.fullmatch(r"(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)", app_version.strip()):
        raise ValueError("VERSION no es una versión semántica válida")
    major, minor, patch = map(int, app_version.strip().split('.'))
    updated = requirements[:matches[0].start(2)] + latest + requirements[matches[0].end(2):]
    return updated, f"{major}.{minor}.{patch + 1}\n", True


def main() -> None:
    with urlopen("https://pypi.org/pypi/yt-dlp/json", timeout=30) as response:
        latest = json.load(response)["info"]["version"]
    requirements_path, version_path = Path("requirements.txt"), Path("VERSION")
    requirements, version, changed = update(requirements_path.read_text(), version_path.read_text(), latest)
    if changed:
        requirements_path.write_text(requirements, encoding="utf-8")
        version_path.write_text(version, encoding="utf-8")
    print(f"yt-dlp disponible: {latest}; actualización necesaria: {changed}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Download and validate an official Astrub Companion macOS release."""

import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import sys
import urllib.request
import zipfile
from io import BytesIO


API_URL = "https://api.github.com/repos/AstrubNET/astrub-companion/releases/latest"
ASSET_NAME = "Astrub-Companion-macOS.zip"
REQUIRED = {
    "macos/install.sh",
    "macos/astrub_companion.py",
    "macos/RechercherUneMiseAJour.command",
    "macos/release_update.py",
    "macos/net.astrub.companion.plist",
    "macos/net.astrub.companion.update.plist",
}


def version_tuple(text):
    if not re.fullmatch(r"v?\d+\.\d+\.\d+", str(text)):
        raise ValueError("Version de release invalide")
    return tuple(map(int, str(text).lstrip("v").split(".")))


def select_release(release, current_version):
    if release.get("draft") or release.get("prerelease"):
        return None
    tag = release.get("tag_name", "")
    if version_tuple(tag) <= version_tuple(current_version):
        return None
    expected_url = (
        "https://github.com/AstrubNET/astrub-companion/releases/download/"
        + tag + "/" + ASSET_NAME
    )
    assets = [asset for asset in release.get("assets", []) if asset.get("name") == ASSET_NAME]
    if len(assets) != 1 or assets[0].get("browser_download_url") != expected_url:
        raise ValueError("Archive officielle macOS introuvable")
    digest = assets[0].get("digest", "")
    if not re.fullmatch(r"sha256:[0-9a-f]{64}", digest):
        raise ValueError("Empreinte SHA-256 absente ou invalide")
    return {"version": tag.lstrip("v"), "url": expected_url, "digest": digest[7:]}


def extract_verified_archive(data, expected_digest, destination):
    if hashlib.sha256(data).hexdigest() != expected_digest:
        raise ValueError("L'archive téléchargée ne correspond pas à son empreinte SHA-256")
    destination = Path(destination)
    with zipfile.ZipFile(BytesIO(data)) as archive:
        names = set()
        for member in archive.infolist():
            name = member.filename
            path = PurePosixPath(name)
            if (path.is_absolute() or ".." in path.parts or "\\" in name
                    or not path.parts or path.parts[0] not in {"macos", "LICENSE", "README.md", "PRIVACY.md", "SECURITY.md", "ARCHITECTURE.md", "FAQ.md"}):
                raise ValueError("Chemin inattendu dans l'archive")
            if (member.external_attr >> 16) & 0o170000 == 0o120000:
                raise ValueError("Lien symbolique interdit dans l'archive")
            if member.file_size > 30 * 1024 * 1024:
                raise ValueError("Fichier d'archive trop volumineux")
            if not member.is_dir() and path.parts[0] == "macos":
                names.add(name)
        if not REQUIRED.issubset(names):
            raise ValueError("Installateur incomplet")
        for member in archive.infolist():
            if member.is_dir() or PurePosixPath(member.filename).parts[0] != "macos":
                continue
            target = destination / member.filename
            target.parent.mkdir(parents=True, exist_ok=True)
            with archive.open(member) as source, target.open("wb") as output:
                while True:
                    chunk = source.read(1024 * 1024)
                    if not chunk:
                        break
                    output.write(chunk)
    installer = destination / "macos" / "install.sh"
    installer.chmod(0o700)
    return installer


def latest_release():
    request = urllib.request.Request(
        API_URL, headers={"Accept": "application/vnd.github+json", "User-Agent": "Astrub-Companion-Updater/1.2.4"}
    )
    with urllib.request.urlopen(request, timeout=15) as response:
        return json.load(response)


def main(argv):
    if len(argv) < 3 or argv[1] not in {"check", "download"}:
        raise SystemExit("Usage: release_update.py check VERSION | download VERSION EXPECTED_VERSION DESTINATION")
    selected = select_release(latest_release(), argv[2])
    if selected is None:
        return
    if argv[1] == "check":
        print(selected["version"])
        return
    if len(argv) != 5:
        raise ValueError("Dossier temporaire manquant")
    if selected["version"] != argv[3]:
        raise ValueError("La release a changé depuis la confirmation")
    with urllib.request.urlopen(selected["url"], timeout=60) as response:
        data = response.read(30 * 1024 * 1024 + 1)
    if len(data) > 30 * 1024 * 1024:
        raise ValueError("Archive trop volumineuse")
    print(extract_verified_archive(data, selected["digest"], argv[4]))


if __name__ == "__main__":
    try:
        main(sys.argv)
    except (OSError, ValueError, zipfile.BadZipFile) as error:
        print(error, file=sys.stderr)
        raise SystemExit(1)

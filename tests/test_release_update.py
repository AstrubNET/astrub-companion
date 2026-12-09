"""Verify the macOS update accepts only the expected GitHub release archive."""

import hashlib
import io
import tempfile
import unittest
import zipfile
from pathlib import Path
import importlib.util
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("release_update", ROOT / "macos" / "release_update.py")
release_update = importlib.util.module_from_spec(spec)
spec.loader.exec_module(release_update)


def archive(extra=None):
    entries = {
        "macos/install.sh": b"#!/bin/bash\n",
        "macos/astrub_companion.py": b"print('ok')\n",
        "macos/RechercherUneMiseAJour.command": b"#!/bin/bash\n",
        "macos/release_update.py": b"print('ok')\n",
        "macos/net.astrub.companion.plist": b"<plist/>",
        "macos/net.astrub.companion.update.plist": b"<plist/>",
    }
    if extra:
        entries.update(extra)
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        for name, content in entries.items():
            z.writestr(name, content)
    return out.getvalue()


def release(data, **updates):
    info = {
        "tag_name": "v1.2.4", "draft": False, "prerelease": False,
        "assets": [{
            "name": "Astrub-Companion-macOS.zip",
            "browser_download_url": "https://github.com/AstrubNET/astrub-companion/releases/download/v1.2.4/Astrub-Companion-macOS.zip",
            "digest": "sha256:" + hashlib.sha256(data).hexdigest(),
        }],
    }
    info.update(updates)
    return info


class ReleaseUpdateTests(unittest.TestCase):
    def test_selects_new_stable_official_release_and_extracts_installer(self):
        data = archive()
        selected = release_update.select_release(release(data), "1.2.3")
        self.assertEqual(selected["version"], "1.2.4")
        with tempfile.TemporaryDirectory() as d:
            installer = release_update.extract_verified_archive(data, selected["digest"], Path(d))
            self.assertEqual(installer.read_bytes(), b"#!/bin/bash\n")

    def test_rejects_untrusted_release_and_archive(self):
        data = archive()
        self.assertIsNone(release_update.select_release(release(data, draft=True), "1.2.3"))
        self.assertIsNone(release_update.select_release(release(data), "1.2.4"))
        bad = release(data)
        bad["assets"][0]["browser_download_url"] = "https://example.com/update.zip"
        with self.assertRaises(ValueError):
            release_update.select_release(bad, "1.2.3")
        selected = release_update.select_release(release(data), "1.2.3")
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                release_update.extract_verified_archive(data + b"tampered", selected["digest"], Path(d))
            malicious = archive({"macos/../../outside": b"bad"})
            with self.assertRaises(ValueError):
                release_update.extract_verified_archive(malicious, hashlib.sha256(malicious).hexdigest(), Path(d))

    def test_download_keeps_the_version_the_user_approved(self):
        with mock.patch.object(release_update, "latest_release", return_value=release(archive())):
            with tempfile.TemporaryDirectory() as d:
                with self.assertRaisesRegex(ValueError, "release a changé"):
                    release_update.main(["release_update.py", "download", "1.2.3", "1.2.5", d])


if __name__ == "__main__":
    unittest.main()

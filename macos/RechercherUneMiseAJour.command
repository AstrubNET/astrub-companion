#!/bin/bash
set -euo pipefail

CURRENT_VERSION="1.2.5"
VERSION_FILE="/Library/Application Support/Astrub Companion/version"
[[ -r "$VERSION_FILE" ]] && CURRENT_VERSION="$(tr -d '[:space:]' < "$VERSION_FILE")"
PYTHON_BIN="${1:-$(command -v python3 || true)}"
[[ -x "$PYTHON_BIN" ]] || exit 0
UPDATER="$(cd "$(dirname "$0")" && pwd)/release_update.py"

LATEST_VERSION="$("$PYTHON_BIN" "$UPDATER" check "$CURRENT_VERSION")" || exit 0
[[ -n "$LATEST_VERSION" ]] || exit 0

CHOICE="$(osascript - "$LATEST_VERSION" <<'APPLESCRIPT'
on run argv
    set latestVersion to item 1 of argv
    return button returned of (display dialog ("Astrub Companion " & latestVersion & " est disponible. Télécharger et installer cette mise à jour maintenant ?") with title "Mise à jour Astrub Companion" buttons {"Plus tard", "Installer"} default button "Installer")
end run
APPLESCRIPT
)" || exit 0
[[ "$CHOICE" == "Installer" ]] || exit 0

TEMP_DIR="$(mktemp -d "${TMPDIR:-/tmp}/astrub-companion-update.XXXXXXXX")"
trap 'rm -rf "$TEMP_DIR"' EXIT
if ! INSTALLER="$("$PYTHON_BIN" "$UPDATER" download "$CURRENT_VERSION" "$LATEST_VERSION" "$TEMP_DIR")"; then
    osascript -e 'display alert "Astrub Companion" message "Le téléchargement ou la vérification de la mise à jour a échoué." as critical' || true
    exit 1
fi

if ! osascript - "$INSTALLER" "$PYTHON_BIN" <<'APPLESCRIPT'
on run argv
    set installerPath to item 1 of argv
    set pythonPath to item 2 of argv
    do shell script (quoted form of installerPath & " --update " & quoted form of pythonPath) with administrator privileges
end run
APPLESCRIPT
then
    osascript -e 'display alert "Astrub Companion" message "Installation annulée ou échouée. La version installée n’a pas été modifiée si l’autorisation a été refusée." as critical' || true
    exit 1
fi
osascript -e 'display notification "Mise à jour installée." with title "Astrub Companion"' || true

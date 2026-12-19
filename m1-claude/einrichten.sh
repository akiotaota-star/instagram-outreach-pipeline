#!/bin/sh
# Richtet auf dem Heim-M1 einen Claude-Arbeitsordner für den Instagram-Outreach ein.
# Installiert keine Programme. Einzige Systemänderung: auf Nachfrage die Claude-App als Anmeldeobjekt.
# Aufruf: ./m1-claude/einrichten.sh [Arbeitsordner]   (Standard: ~/Claude-Outreach)
set -eu
HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
APP="$HOME/Applications/Instagram-M1"
WS=${1:-"$HOME/Claude-Outreach"}
export PYTHONDONTWRITEBYTECODE=1

if [ "$(uname -s)" != "Darwin" ]; then
  echo "Nur für macOS auf dem Heim-M1." >&2; exit 1
fi
if [ ! -f "$APP/codex_mcp.py" ]; then
  echo "Instagram-M1 ist nicht installiert ($APP)." >&2
  echo "Zuerst Instagram-M1-Mit-Daten.zip entpacken und Installieren.command starten." >&2
  exit 1
fi

mkdir -p "$WS/.claude/skills/instagram-m1" "$WS/runden" "$WS/berichte"

# Vorhandene, eventuell angepasste Dateien bleiben erhalten.
copy() {
  if [ -e "$2" ]; then echo "Behalten:  $2"; else cp "$1" "$2" && echo "Angelegt:  $2"; fi
}
copy "$HERE/CLAUDE.md" "$WS/CLAUDE.md"
copy "$HERE/settings.json" "$WS/.claude/settings.json"
for f in "$HERE"/runden/*.md; do copy "$f" "$WS/runden/$(basename "$f")"; done
copy "$APP/instagram-m1/SKILL.md" "$WS/.claude/skills/instagram-m1/SKILL.md"

if [ -e "$WS/.mcp.json" ]; then
  echo "Behalten:  $WS/.mcp.json"
else
  /usr/bin/python3 -I -B - "$APP/codex_mcp.py" "$WS/.mcp.json" <<'EOF'
import json, sys
server, target = sys.argv[1], sys.argv[2]
config = {"mcpServers": {"instagram-m1": {
    "type": "stdio", "command": "/usr/bin/python3", "args": ["-I", "-B", server],
    "env": {"PYTHONDONTWRITEBYTECODE": "1"}}}}
with open(target, "w") as fh:
    json.dump(config, fh, indent=2)
    fh.write("\n")
EOF
  echo "Angelegt:  $WS/.mcp.json"
fi

# Autostart der Claude-App: nur nach Bestätigung im Terminal.
if [ -d /Applications/Claude.app ]; then
  ITEMS=$(/usr/bin/osascript -e 'tell application "System Events" to get the name of every login item' 2>/dev/null || true)
  case ",$ITEMS," in
    *Claude*) echo "Autostart: Claude startet bereits bei Anmeldung." ;;
    *)
      if [ -t 0 ]; then
        printf "Claude-App bei jeder Anmeldung automatisch starten? [j/N] "
        read -r ANSWER || ANSWER=""
        case "$ANSWER" in
          j|J|ja|Ja)
            if /usr/bin/osascript -e 'tell application "System Events" to make login item at end with properties {path:"/Applications/Claude.app", hidden:false}' >/dev/null; then
              echo "Autostart: Claude zu den Anmeldeobjekten hinzugefügt."
            else
              echo "Autostart: Konnte nicht eingetragen werden. macOS fragt eventuell nach Zugriff auf System Events."
            fi ;;
          *) echo "Autostart: übersprungen." ;;
        esac
      else
        echo "Autostart: übersprungen (kein Terminal). Skript im Terminal erneut starten."
      fi ;;
  esac
fi

echo
/usr/bin/python3 -I -B "$HERE/m1_check.py" --workspace "$WS" || true
echo
echo "Nächster Schritt: In der Claude-App den Ordner $WS öffnen, den MCP-Server prüfen"
echo "und zunächst nur betriebsstatus, outreach_bestand und rundenstatus lesen."

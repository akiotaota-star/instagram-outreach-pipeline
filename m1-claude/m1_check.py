"""Prüft, ob der Heim-M1 für Claude im Dauerbetrieb bereit ist.

Liest nur. Ändert keine Einstellungen und ruft keine Meta-Schnittstelle auf.
Läuft mit dem System-Python von macOS (3.9) ohne zusätzliche Pakete.
"""
import argparse
import json
import platform
import subprocess
import sys
from pathlib import Path

EXPECTED_TOOLS = {
    "betriebsstatus", "rundenstatus", "outreach_bestand", "outreach_liste",
    "outreach_kontakt", "kontaktpruefung", "priorisierte_followups",
    "instagram_profil", "profil_merkliste", "vorbereitung", "profil_bestaetigen",
}
OK, WARN, MISSING = "OK", "WARNUNG", "FEHLT"


def mcp_tools(command, timeout=25):
    """Run an MCP stdio handshake and return the advertised tool names."""
    messages = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize",
         "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                    "clientInfo": {"name": "m1-check", "version": "1"}}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
    ]
    payload = "".join(json.dumps(m) + "\n" for m in messages)
    proc = subprocess.run(command, input=payload, capture_output=True,
                          text=True, timeout=timeout)
    for line in proc.stdout.splitlines():
        try:
            msg = json.loads(line)
        except ValueError:
            continue
        if msg.get("id") == 2 and "result" in msg:
            return {tool["name"] for tool in msg["result"].get("tools", [])}
    raise RuntimeError((proc.stderr or "Keine Werkzeugliste erhalten.").strip()[:200])


def run(cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=10).stdout
    except (OSError, subprocess.SubprocessError):
        return ""


def check_mcp(command):
    try:
        tools = mcp_tools(command)
    except (OSError, subprocess.SubprocessError, RuntimeError) as err:
        return MISSING, "MCP-Server", "Startet nicht: {}".format(err)
    missing = sorted(EXPECTED_TOOLS - tools)
    if missing:
        return MISSING, "MCP-Server", "Es fehlen: " + ", ".join(missing)
    return OK, "MCP-Server", "{} Werkzeuge".format(len(tools))


def check_system():
    results = []
    batt = run(["/usr/bin/pmset", "-g", "batt"])
    results.append((OK, "Netzteil", "Am Strom") if "AC Power" in batt
                   else (MISSING, "Netzteil", "Läuft auf Akku. Für Dauerbetrieb Netzteil anschließen."))
    openlid = bool(run(["/usr/bin/pgrep", "-x", "OpenLid"]).strip())
    installed = Path("/Applications/OpenLid.app").exists()
    if openlid:
        results.append((OK, "Zugeklappt wach", "OpenLid läuft"))
    elif installed:
        results.append((WARN, "Zugeklappt wach", "OpenLid installiert, läuft aber nicht. Starten und auf Active stellen."))
    else:
        results.append((MISSING, "Zugeklappt wach", "OpenLid fehlt. Über Heimserver.command einrichten."))
    custom = run(["/usr/bin/pmset", "-g", "custom"])
    ac = custom.split("AC Power:")[-1] if "AC Power:" in custom else ""
    sleep = next((line.split()[1] for line in ac.splitlines()
                  if line.split()[:1] == ["sleep"] and len(line.split()) > 1), None)
    if sleep == "0":
        results.append((OK, "Ruhezustand am Netz", "Aus"))
    else:
        results.append((WARN, "Ruhezustand am Netz",
                        "Steht auf {}. In Systemeinstellungen > Batterie > Optionen "
                        "„Automatischen Ruhezustand am Netzteil verhindern“ einschalten.".format(sleep or "unbekannt")))
    results.append((OK, "Claude-App", "Installiert") if Path("/Applications/Claude.app").exists()
                   else (MISSING, "Claude-App", "Fehlt. Von claude.ai/download installieren und anmelden."))
    results.extend(check_autostart(run(LOGIN_ITEMS_CMD), run(["/usr/bin/fdesetup", "status"])))
    return results


LOGIN_ITEMS_CMD = ["/usr/bin/osascript", "-e",
                   'tell application "System Events" to get the name of every login item']


def parse_login_items(text):
    """osascript prints login items as 'A, B, C'."""
    return {item.strip().lower() for item in text.split(",") if item.strip()}


def check_autostart(login_items_output, filevault_output):
    results = []
    items = parse_login_items(login_items_output)
    if not login_items_output.strip():
        results.append((WARN, "Autostart Claude", "Anmeldeobjekte nicht lesbar oder leer. Unter "
                        "Systemeinstellungen > Allgemein > Anmeldeobjekte prüfen."))
    elif "claude" in items:
        results.append((OK, "Autostart Claude", "Startet bei Anmeldung"))
    else:
        results.append((MISSING, "Autostart Claude", "Startet nicht bei Anmeldung. einrichten.sh erneut "
                        "ausführen oder unter Anmeldeobjekte hinzufügen."))
    if "openlid" in items:
        results.append((OK, "Autostart OpenLid", "Startet bei Anmeldung"))
    else:
        results.append((WARN, "Autostart OpenLid", "Nicht in den Anmeldeobjekten gefunden. In den "
                        "OpenLid-Einstellungen „Start bei Anmeldung“ prüfen."))
    if "FileVault is On" in filevault_output:
        results.append((WARN, "Nach Neustart", "FileVault ist an: Nach einem Neustart musst du dich "
                        "einmal am M1 anmelden, erst dann laufen OpenLid und Claude."))
    elif "FileVault is Off" in filevault_output:
        results.append((OK, "Nach Neustart", "FileVault aus. Automatische Anmeldung lässt sich unter Benutzer & Gruppen einschalten."))
    return results


def check_workspace(workspace):
    needed = ["CLAUDE.md", ".mcp.json", ".claude/settings.json",
              ".claude/skills/instagram-m1/SKILL.md", "runden/recherche.md"]
    missing = [name for name in needed if not (workspace / name).is_file()]
    if missing:
        return MISSING, "Claude-Arbeitsordner", "Es fehlen: " + ", ".join(missing)
    return OK, "Claude-Arbeitsordner", str(workspace)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--app-dir", type=Path, default=Path.home() / "Applications" / "Instagram-M1")
    parser.add_argument("--workspace", type=Path, default=Path.home() / "Claude-Outreach")
    parser.add_argument("--mcp-command", help="JSON-Liste, ersetzt den Standardstart (für Tests)")
    parser.add_argument("--skip-system", action="store_true", help="Strom, OpenLid und App nicht prüfen")
    args = parser.parse_args(argv)

    results = []
    server = args.app_dir / "codex_mcp.py"
    if args.mcp_command:
        results.append(check_mcp(json.loads(args.mcp_command)))
    elif server.is_file():
        results.append((OK, "Instagram-M1-Anwendung", str(args.app_dir)))
        results.append(check_mcp(["/usr/bin/python3", "-I", "-B", str(server)]))
    else:
        results.append((MISSING, "Instagram-M1-Anwendung",
                        "Nicht unter {}. Zuerst Installieren.command aus dem Paket starten.".format(args.app_dir)))
    if not args.skip_system:
        if platform.system() == "Darwin":
            results.extend(check_system())
        else:
            results.append((WARN, "System", "Kein macOS, Strom und Deckel nicht geprüft."))
    results.append(check_workspace(args.workspace))

    for status, name, detail in results:
        print("{:8} {:24} {}".format(status, name, detail))
    failed = [r for r in results if r[0] == MISSING]
    print()
    print("Bereit für den Dauerbetrieb." if not failed
          else "{} Punkt(e) fehlen noch, siehe oben.".format(len(failed)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

# Claude auf dem Heim-M1

Mit diesem Ordner arbeitet Claude den ganzen Tag auf einem Mac, der zugeklappt am Netz läuft. Gesteuert wird er per Remote Control vom Handy. Claude recherchiert Profile, prüft Kontakte gegen den Bestand und bereitet Erstkontakte und Follow-ups vor. **Es sendet nichts.** Den Versand machst du selbst oder deine bestehende Versandautomation, mit höchstens 25 Erstkontakten am Tag.

Kontaktdaten und Kampagnendetails liegen nicht in diesem Repo. Sie kommen aus der lokal installierten Instagram-M1-Anwendung (`~/Applications/Instagram-M1`).

## Inhalt

| Datei | Zweck |
|---|---|
| `CLAUDE.md` | Feste Regeln: kein Versand, Freigabe ab Nachricht 3, zuerst Kontaktprüfung |
| `settings.json` | Lesende MCP-Werkzeuge laufen ohne Rückfrage, `profil_bestaetigen` fragt immer |
| `runden/` | Prompts für die geplanten Aufgaben: Recherche, Follow-ups, Tagesbericht |
| `einrichten.sh` | Legt `~/Claude-Outreach` an, ohne vorhandene Dateien zu überschreiben |
| `m1_check.py` | Prüft Anwendung, MCP (11 Werkzeuge), Netzteil, OpenLid, Ruhezustand und Claude-App |

## Einrichtung am M1

1. **Instagram-M1 installieren:** `Instagram-M1-Mit-Daten.zip` entpacken und `Installieren.command` starten.
2. **Zugeklappt wach halten:** Bei der Installation OpenLid annehmen oder später `~/Applications/Instagram-M1/Heimserver.command` öffnen. In OpenLid „Start bei Anmeldung“ einschalten und „Keep display awake“ ausschalten. In den Systemeinstellungen unter Batterie > Optionen „Automatischen Ruhezustand am Netzteil verhindern“ einschalten.
3. **Claude-App** installieren und anmelden.
4. **Dieses Repo klonen und einrichten:**
   ```sh
   git clone https://github.com/akiotaota-star/instagram-outreach-pipeline.git
   cd instagram-outreach-pipeline
   ./m1-claude/einrichten.sh
   ```
   Am Ende steht eine Prüfliste. Erst wenn sie „Bereit für den Dauerbetrieb“ meldet, ist alles da.
5. **In der Claude-App** (Code-Tab) den Ordner `~/Claude-Outreach` öffnen und den MCP-Server `instagram-m1` freigeben, wenn danach gefragt wird.
6. **Remote Control** für diese Session einschalten.
7. Schreib „**Richte die Runden ein**“. Claude legt dann die geplanten Aufgaben aus `CLAUDE.md` an.

Die Prüfung lässt sich jederzeit wiederholen:

```sh
/usr/bin/python3 -B m1-claude/m1_check.py
```

## Deckeltest

Bildschirm sperren (Ctrl-⌘-Q), den M1 am Netz 12 Minuten zuklappen und danach `~/Applications/Instagram-M1/Heimserver.command --status` aufrufen. Es müssen zwei Messpunkte mit geschlossenem Deckel erscheinen. Nach einem Neustart musst du dich einmal anmelden, sonst laufen OpenLid und Claude nicht.

## Grenzen

- Geplante Aufgaben laufen nur, solange der M1 wach und die Claude-App geöffnet ist.
- Die Berichte landen in `~/Claude-Outreach/berichte/`. Nichts wird automatisch mit dem M3 abgeglichen.
- Die Meta-Schnittstelle erlaubt keine kalten Erst-DMs. Deshalb bereitet dieses Setup nur vor.

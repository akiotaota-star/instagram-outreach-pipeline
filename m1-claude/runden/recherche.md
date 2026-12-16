Profilrecherche-Runde auf dem Heim-M1. Halte dich an CLAUDE.md und den Skill instagram-m1. Nichts versenden.

1. `betriebsstatus` aufrufen. Ist der Dienst aus, der Meta-Zugang gesperrt oder fehlt er, schreib das in den Bericht und hör auf.
2. `rundenstatus` aufrufen. Notiere, wie viele Erstkontakte heute schon belegt sind. Sind es 25 oder mehr, schreib „Tageslimit erreicht“ in den Bericht und hör auf.
3. Lies die Kampagnenkriterien aus `~/Applications/Instagram-M1/work/coach-campaign.json`. Ziel sind bis zu 5 neue, belegte Kandidaten für die nächste Versandrunde.
4. Kandidaten kommen aus öffentlichen Quellen und aus `outreach_liste` (Gruppe `pruefen`). Prüfe für jeden:
   - `kontaktpruefung` und `outreach_kontakt`. Bei einem Treffer, einem Opt-out, einer Sperre oder einem unklaren Status überspringen und den Grund notieren.
   - `instagram_profil`. Followergrenzen, Sprache, Standort und eigene Trainingsinhalte müssen öffentlich belegt sein. Keine Schlüsse aus Bild oder Name allein.
5. Neue passende Handles mit `profil_merkliste` vormerken (höchstens 5).
6. Für geprüfte Kandidaten mit `vorbereitung` Textvorschläge erstellen. Nur den verifizierten Rufnamen und die Formfrage aus der Kampagne verwenden.
7. Bericht schreiben nach `berichte/<heute>/<HHMM>-recherche.md`:
   - Zeile 1: Status (OK, Tageslimit erreicht oder Fehler mit Grund)
   - Kandidaten mit Handle, Belegen (Bio- oder Post-Ausschnitt), Followerzahl und Entwurf
   - Übersprungene Handles mit Grund
   - Heutiger Stand: x von 25 Erstkontakten belegt

Am Ende eine kurze Zusammenfassung von höchstens 3 Zeilen ausgeben, damit Aki sie per Remote Control sofort sieht.

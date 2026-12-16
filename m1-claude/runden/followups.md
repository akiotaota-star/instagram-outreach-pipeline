Follow-up-Prüfung auf dem Heim-M1. Halte dich an CLAUDE.md und den Skill instagram-m1. Nichts versenden.

1. `betriebsstatus` aufrufen. Bei einem Fehler im Bericht vermerken und aufhören.
2. `priorisierte_followups` mit `limit` 10 aufrufen. Trenne historische Einträge von aktuellen Meta-Daten.
3. Für jeden Eintrag `outreach_kontakt` aufrufen:
   - Bei einer Sperre, einem Opt-out oder einem geschlossenen Gespräch überspringen.
   - Die Zahl der bisher vom Assistenten gesendeten Nachrichten im Gespräch aus den Belegen bestimmen. Ist sie unklar, gilt sie als 2 oder mehr.
4. Einen kurzen, ehrlichen Follow-up-Entwurf schreiben, der an die letzte belegte Nachricht anknüpft. Nichts erfinden.
5. Wäre der Entwurf die dritte oder eine spätere Nachricht des Assistenten (oder ist das unklar), markiere ihn mit **FREIGABE NÖTIG** und nenne Empfänger und genauen Text.
6. Bericht nach `berichte/<heute>/<HHMM>-followups.md`: zuerst die Einträge mit FREIGABE NÖTIG, dann die übrigen Entwürfe, dann die übersprungenen mit Grund.

Am Ende höchstens 3 Zeilen Zusammenfassung ausgeben, zum Beispiel: „3 Follow-ups bereit, 2 brauchen deine Freigabe.“

# data: Messungen

| Ordner | Was |
|---|---|
| [evkit_gui/selbsttest_2026-12-25/](evkit_gui/selbsttest_2026-12-25/) | Selbsttests mit der Analog-Devices-GUI (eingebaute Testsignale, keine Person) |
| [evkit_gui/messung_2026-12-25/](evkit_gui/messung_2026-12-25/) | Referenz am Körper mit der GUI: EKG, BioZ, R-R, zwei Elektrodenpositionen |
| [esp/](esp/) | Aufnahmen über den ESP mit `tests/esp_max30001/` |

Zwei Formate:
- **GUI-Export**: Dezimalkomma, Trennzeichen `", "` (Komma + Leerzeichen), erste Zeile beginnt mit `%`.
- **ESP**: Punkt als Dezimalzeichen, Trennzeichen `,`, Kommentarzeilen beginnen mit `#`. PowerShell schreibt ein BOM an den Anfang (mit `utf-8-sig` lesen).

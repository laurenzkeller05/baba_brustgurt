# platine: eigene Platine (MAX30001 + XIAO ESP32-S3)

Stand: Schaltplanentwurf **Rev 0.5, ungetestet**. Das KiCad-Projekt (`max30001.kicad_pro`, KiCad 8) liegt **nicht** im Repo.

| Datei | Was |
|---|---|
| `UEBERGABE.md` | **Hier anfangen:** Abgleich mit Datenblatt und EV-Kit, Entscheidungen, getestete Registerwerte, offene Punkte |
| `blockschaltbild.svg` | Blockschaltbild der Platine ohne USB-Sperre |
| `platine_max30001.md` | Beschreibung des Schaltplans: Sicherheit, Herkunft der Beschaltung, USB-Sperre, Jumper, Firmware-Startwerte, Layout-Hinweise, To-dos vor dem PCB |
| `stueckliste.csv` | Bauteile mit Wert, Footprint und Hinweis (Trennzeichen `;`) |
| `netzliste_pruefung.txt` | Netzliste zum Gegenprüfen: welches Bauteil-Pin an welchem Netz |
| `nachbestellung.md` | Merkliste, was noch bestellt werden muss |

## Worauf achten

- Was am EV-Kit inzwischen getestet ist (Registerwerte, INTB als Push-Pull, BioZ mit 8 µA): [tests/esp_max30001/](../../tests/esp_max30001/).
- Die getesteten Registerwerte stehen in `UEBERGABE.md` Abschnitt 5. `platine_max30001.md`, `stueckliste.csv` und `netzliste_pruefung.txt` beschreiben noch Rev 0.5 (mit USB-Sperre).
- MOSI auf D10 ist auf der Platine in Ordnung. D2 im Testaufbau kommt nur von einer wackligen Lötstelle an einem XIAO.

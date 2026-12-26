# esp_max30001: ESP liest den MAX30001 (EV-Kit) über SPI

Verkabelung und Jumper: [docs/testaufbau/](../../docs/testaufbau/). Alle Skripte sind am 2026-12-26 am echten Aufbau getestet.

| Datei | Läuft auf | Was | Ergebnis 2026-12-26 |
|---|---|---|---|
| `01_spi_test.py` | ESP | Chip antwortet (INFO), Schreiben/Zurücklesen, INTB-Pegel | INFO 0x521052, Schreiben ok |
| `02_ecg_lesen.py` | ESP | EKG: Modus `cal` (eingebaute Testspannung) oder `koerper` | Körper: R ca. 1,9 mV, 59 bpm, kein Überlauf |
| `03_bioz_lesen.py` | ESP | Bioimpedanz: Modus `cal` (Testwiderstand 1000 Ω) oder `koerper` (8 µA, 80 kHz) | cal 927,9 Ω (GUI 927,7), Körper ca. 795 Ω mit Atemwelle |
| `zeichnen.py` | Laptop | zeichnet eine CSV aus 02 oder 03 | – |

## Messen und zeichnen

```
mpremote connect COM5 run tests/esp_max30001/02_ecg_lesen.py | Out-File -Encoding utf8 data/esp/ecg.csv
uv run --with matplotlib tests/esp_max30001/zeichnen.py data/esp/ecg.csv
```

Oben in jedem Skript stehen `MODUS` und `DAUER_S`: das Einzige, was man normalerweise ändert.

## Worauf achten

- **Modus `koerper` nur mit Laptop auf Akku** (Sicherheitsliste in [PLAN.md](../../PLAN.md)). Modus `cal` ist ohne Elektroden.
- MOSI liegt auf **D2 (GPIO3)**, weil die Lötstelle an D10 dieses XIAO wackelt. Auf der eigenen Platine darf MOSI auf D10 bleiben.
- Jedes Skript schreibt zuerst `SW_RST`: Der Chip hängt am Strom des FTHR und behält sonst alte Einstellungen.
- INTB läuft als Push-Pull (`EN_INT` Bit 1..0 = 01). Die Werkseinstellung Open Drain gab pro Meldung zwei Interrupts.
- Die ersten ca. 10 s (EKG) bzw. 2 s (BioZ) sind Einschwingen des Hochpasses und für die Auswertung wegzulassen.
- Umrechnung: EKG `mV = Rohwert × 1000 / (2^17 × Gain)`, BioZ `Ohm = Rohwert / (2^19 × Strom × Gain)`.

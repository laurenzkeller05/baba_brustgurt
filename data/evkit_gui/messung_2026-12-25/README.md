# Referenzmessungen EV-Kit (2026-12-25)

Aufgenommen mit der Analog-Devices-GUI am MAX30001EVSYS, Laptop im Akkubetrieb.
Verkabelung und Jumper: `docs/testaufbau/evkit_verkabelung.md` (Betrieb: EKG + BioZ über 2 Elektroden an C_ECGP/C_ECGN).

- **Ohne BB** (keine dritte Elektrode, kein Body Bias)
- EKG 128 Hz, BioZ 64 Hz (aus den Zeitstempeln)
- Zwischen beiden Aufnahmen wurde an den Einstellungen nichts geändert.
- Dateien: GUI-Export, Dezimalkomma, Trennzeichen ", ". `rtor` = R-Zacken-Abstände vom Chip (Wert / 128 = Sekunden).
- Absichtlich eingebaut: einige tiefe Atemzüge, etwas Bewegung, Husten.

| | `good_position/` | `final_position/` (Brustgurt) |
|---|---|---|
| Elektroden | ECGN oben rechts, ECGP unten links | Minus links, Plus rechts |
| Dauer | 108 s | 173 s |
| R-Zacke | nach oben, ca. 1,8 mV | **nach unten**, ca. 0,8 mV |
| Puls (eigene Zählung = Chip-RtoR) | 63,5 bpm | 69,2 bpm |
| BioZ-Grundwert | ca. 498 Ω, stabil | driftet von ca. 448 auf 505 Ω |
| Atmung | ca. 12/min, Hub ca. 3,7 Ω | ca. 12/min, Hub ca. 1,9 Ω |
| tiefe Atemzüge | ca. 73–82 s | ca. 79–86 s und 120–161 s |
| Störstellen | ca. 98–99 s (Pace-Kanal schlägt an) | ca. 162–163 s (Chip erkennt Schläge 0,34 s auseinander), ca. 89 s (Pace) |

Bei beiden: kein Lead-off, kein FIFO-Überlauf (ETAG/BTAG nur 0 und 2), kein BOVER/BUNDR.
Die ersten ca. 2 s sind Einschwingen der Filter.

Hinweise für die Auswertung:
- Brustgurt-EKG vor dem Vergleich mit −1 multiplizieren.
- BioZ-Drift mit Hochpass entfernen, für die Atmung zählt die Schwankung, nicht der Grundwert.
- Der Pace-Kanal ist für uns nicht nötig. Seine Meldungen sind hier Störungen (Bewegung, Husten).

## Einstellungen

Aus den Daten zurückgerechnet (GUI-Umrechnung laut Datenblatt):
- EKG: 1 LSB = 0,00038147 mV = 1 V / (2^17 · Gain) → **ECG_GAIN = 20 V/V**, 128 Hz
- BioZ: 1 LSB = 0,00596 Ω = 1 V / (2^19 · CGMAG · GAIN) → **CGMAG · GAIN = 320 µA·V/V**, 64 Hz.
  Passt z. B. zu 32 µA mit Gain 10. Das war die Einstellung im Selbsttest (`data/evkit_gui/selbsttest_2026-12-25/max30001-register_data_2026-12-25_18-30-32.csv`: CGMAG = 32 µA, GAIN = 10, FCGEN = 1, also ca. 80 kHz).
  Andere Kombinationen (8 µA mit Gain 40, 16 µA mit Gain 20) ergeben denselben Faktor.

Register-Exporte in diesem Ordner, beide **nicht** die Messeinstellung:
- `max30001-register_data_2026-12-25_19-56-10.csv`: nur Nullen, Kit war nicht verbunden.
- `max30001-register_data_2026-12-25_20-06-18.csv`: nach Aus- und Wiedereinschalten des Kits. Der Chip war zurückgesetzt:
  EN_ECG = 0, EN_BIOZ = 0, BIOZ_CGMAG = 0 (Strom aus), FCGEN = 8 (ca. 500 Hz), Eingänge isoliert. Das sind Startwerte.

**Offen:** Einstellung wie bei der Messung in der GUI setzen, Messung starten, dann exportieren.
Kontrolle: ECG_GAIN muss 20 sein und CGMAG · BIOZ_GAIN 320 µA·V/V ergeben.

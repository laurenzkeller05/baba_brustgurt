# esp: Aufnahmen über den ESP (2026-12-26)

Aufgenommen mit `tests/esp_max30001/`, gezeichnet mit `tests/esp_max30001/zeichnen.py`. Elektroden wie bei `good_position` der GUI-Referenz, ohne BB.

| Datei | Skript, Modus | Dauer | Ergebnis |
|---|---|---|---|
| `cal_test.csv` | 02, `cal` (Polling) | 10 s | Rechteck 1 Hz, ±0,25 mV, pendelt sich in ca. 8 s um 0 ein |
| `koerper_1.csv` | 02, `koerper` (Polling) | 30 s | R ca. 1,9 mV, 59 bpm |
| `koerper_intb.csv` | 02, `koerper` (INTB, noch Open Drain) | 30 s | R ca. 1,9 mV, 58 bpm |
| `bioz_cal.csv` | 03, `cal` | 10 s | 927,9 Ω am Testwiderstand 1000 Ω |
| `bioz_koerper.csv` | 03, `koerper` (8 µA) | 20 s | ca. 795 Ω, Atmung ca. 13/min, ±5 Ω |

Spalten EKG: `n, roh, mV, etag` (128 Werte/s). Spalten BioZ: `n, roh, ohm, btag` (64 Werte/s).
`etag`/`btag`: 0 = gültig, 2 = gültig und letzter Wert im FIFO. Die erste Sekunde ist Einschwingen.

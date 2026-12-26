# Selbsttests mit der EV-Kit-GUI (2026-12-25)

Eingebaute Testsignale des MAX30001, keine Person angeschlossen.

| Datei | Was | Ergebnis |
|---|---|---|
| `max30001-ecg-selftest.csv` | EKG mit Kalibrierspannung (0,5 mV pro Eingang, ca. 1 Hz) | 128 Hz, Spitze ca. 1,0 mV pro Sekunde, danach Absinken (digitaler Hochpass) |
| `max30001-bioz-selftest.csv` | BioZ mit eingebautem Testwiderstand 1000 Ω (RMOD BIST) | 64 Hz, 927,7 Ω |
| `max30001-register_data_2026-12-25_18-30-32.csv` | Register-Export zum BioZ-Selbsttest | CNFG_BMUX 0x301C01, CNFG_BIOZ 0x601130 |

Die genauen GUI-Einstellungen beim EKG-Selbsttest (Pulsdauer) sind nicht exportiert.

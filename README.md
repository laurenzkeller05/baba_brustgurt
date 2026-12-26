# Brustgurt: EKG, Atmung, Bewegung und Ort

Uni-Projekt (3. Semester). Ein Seeed XIAO ESP32-S3 liest EKG und Bioimpedanz (Atmung) vom MAX30001,
dazu IMU, GPS und Akkustand, und schickt alles per WLAN an den Laptop.
Stand und nächste Schritte: [PLAN.md](PLAN.md).

> Kein Medizinprodukt. Vor jeder Messung mit Elektroden die Sicherheitsliste in [PLAN.md](PLAN.md) lesen
> (Laptop auf Akku, nichts umstecken, solange Elektroden am Körper sind).

## Ordner

| Ordner | Inhalt |
|---|---|
| [firmware/](firmware/) | Das Programm, das auf den ESP kommt (`main.py` + Sensor-Klassen) |
| [tests/](tests/) | Einzeltests zum Ausprobieren: MAX30001 über SPI, I2C-Module, WLAN |
| [docs/datasheets/](docs/datasheets/) | Datenblätter und EV-Kit-Handbuch (PDF) |
| [docs/platine/](docs/platine/) | Eigene Platine: Schaltplan-Beschreibung, Stückliste, Netzliste, Bestellliste |
| [docs/testaufbau/](docs/testaufbau/) | Prototyp auf dem Tisch: EV-Kit-Jumper, Verkabelung ESP ↔ EV-Kit, XIAO-Pinout |
| [data/](data/) | Messungen: Referenz mit der EV-Kit-Software und Aufnahmen über den ESP |

Jeder Ordner hat eine eigene README mit den Details.

## Schnellstart

1. MicroPython auf dem XIAO, am Laptop `mpremote` (z. B. `uv tool install mpremote`).
2. Einen Test starten, z. B.: `mpremote connect COM5 run tests/esp_max30001/01_spi_test.py`
3. Messung speichern und zeichnen: siehe [tests/esp_max30001/](tests/esp_max30001/).

Nicht im Repo: `secrets.py` (WLAN-Passwort), `lernen/` (persönliche Lernnotizen), KiCad-Projekt der Platine (siehe [docs/platine/](docs/platine/)).

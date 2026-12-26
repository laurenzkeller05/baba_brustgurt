# XIAO ESP32S3 statt FTHR: Verkabelung und erster Test

![Verkabelung](esp_verkabelung.svg)

Quellen: EV-Kit-Handbuch `docs/datasheets/max30001evsys.pdf` (Tabelle 1 Seite 19, Schaltplan Seite 27),
Datenblatt `docs/datasheets/MAX30001.pdf` (Absolute Maximum Ratings, SPI, Register INFO). ESP-Pins wie in `docs/platine/platine_max30001.md`.

## Was die Bauteile am EV-Kit sind

- **3er-Jumper `J_SCLK`, `J_SDI`, `J_SDO`, `J_CSB`, `J_INTB`, `J_INT2B`**: Weichen zwischen Chip und FTHR.
  Tabelle 1: Käppchen auf 1–2 verbindet die Leitung mit dem MAX32630FTHR; die andere Stellung „nicht benutzen“.
  Schaltplan: Stift 1 (eckiges Pad) geht zum FTHR-Stecker J8, also ist **Stift 2 (Mitte) die Chip-Seite**.
  Stift 3 ist im Schaltplan bei dieser Auflösung nicht sicher lesbar: nicht benutzen.
- **Schleifen `CSB`, `SCLK`, `SDI`, `SDO` (ohne J_)**: Testpunkte zum Messen (Multimeter, Oszi, Logic Analyzer).
  Sie hängen laut Schaltplan direkt an der Chip-Leitung, vor dem Jumper.

## Kabelplan

| Signal | Bedeutung | XIAO | EV-Kit |
|---|---|---|---|
| SCLK | Takt, gibt der ESP vor | D8 (GPIO7) | `J_SCLK` Stift 2 |
| SDI / MOSI | ESP → Chip | **D2 (GPIO3)**, nicht D10 (Lötstelle an D10 wackelt) | `J_SDI` Stift 2 |
| SDO / MISO | Chip → ESP | D9 (GPIO8) | `J_SDO` Stift 2 |
| CSB | LOW = Chip ist angesprochen | D3 (GPIO4) | `J_CSB` Stift 2 |
| INTB | Chip meldet „FIFO hat Daten“ | D0 (GPIO1) | `J_INTB` Stift 2 |
| INT2B (optional) | zweiter Interrupt | D1 (GPIO2) | `J_INT2B` Stift 2 |
| GND | gemeinsame Masse | GND | `GND1` Stift 3 (freier Stift, piept zur AGND-Schleife, geprüft 2026-12-25) |
| SDA (I2C) | Daten zu den Modulen | D4 (GPIO5) | IMU, GPS, Akku (STEMMA QT blau) |
| SCL (I2C) | Takt zu den Modulen | D5 (GPIO6) | IMU, GPS, Akku (STEMMA QT gelb) |
| 3V3 | Versorgung | 3V3 | **nur** STEMMA-Module, nicht ans EV-Kit |

Kabel: Female-Female, auf Stift 2 des Jumpers. INT2B wird für den ersten Test nicht gebraucht.
EV-Kit und I2C-Module brauchen beide GND, der XIAO hat nur einen GND-Pin: später über eine Masseschiene (Steckbrett oder Lochraster) verteilen.

## Strom fürs EV-Kit

Erster Test, am wenigsten Umbau: Der FTHR bleibt drauf und hängt per USB am Laptop. Er versorgt das Kit mit 1,8 V / 3,3 V wie bisher.
Nur die 6 Signal-Käppchen abziehen und aufheben. `GND1`/`GND2` bleiben gesteckt. Die GUI nicht starten.

- Den 3,3-V-Pin des ESP **nicht** ans Kit: Zwei Netzteile auf derselben Leitung arbeiten gegeneinander.
- OVDD ist die Logikspannung des Chips (soll etwa 3,3 V sein); SDO schaltet nur bis OVDD. Kein eigener Messschritt nötig:
  Liest der ESP `INFO` richtig, reicht der Pegel. Liest er Unsinn, als Erstes den Jumper `3V3` auf 1–2 (3,3 V vom FTHR, Tabelle 1).
  Kaputt geht dabei nichts: CSB, SCLK und SDI vertragen laut Datenblatt bis 3,6 V, unabhängig von OVDD.
  (Der vorhandene Würth Multi-Tester Pro II ist ein zweipoliger Spannungsprüfer, kein Multimeter: Durchgang ja, 3,3 V genau messen eher nicht.)
- Später ohne FTHR: über `J_EXT_PWR` 1–2 und 5 V an den Testpunkt `EXT_PWR` (Tabelle 1). Noch nicht ausprobiert, vorher prüfen.

## Piepstest vor dem Anstecken (USB überall ab)

1. Multimeter auf Durchgang (Piepser).
2. Eine Spitze an die Schleife `SCLK`, die andere nacheinander an die 3 Stifte von `J_SCLK`. Der Stift, der piept, ist die Chip-Seite. Erwartet: Mitte.
3. Genauso: `SDI` ↔ `J_SDI`, `SDO` ↔ `J_SDO`, `CSB` ↔ `J_CSB`, `INTB` ↔ `J_INTB`, `INT2B` ↔ `J_INT2B`.
4. Ergebnis 2026-12-25: Piepstest am eigenen Board bestätigt, Kabelplan oben gilt.

## Erster Softwaretest (ohne Elektroden)

- SPI-Modus 0 (CPOL = 0, CPHA = 0), langsam anfangen, z. B. 1 MHz.
- Register `INFO` (0x0F) lesen: CSB LOW, Befehlsbyte `(0x0F << 1) | 1 = 0x1F` senden, 3 Bytes lesen, CSB HIGH.
- Erwartet laut GUI-Export vom 2026-12-25: `52 10 52`. Das erste Halbbyte `5` (Bitmuster 0101) gibt das Datenblatt fest vor;
  einige Bits sind laut Datenblatt „x“ und können abweichen. `00 00 00` oder `FF FF FF` heißt: Kabel, CSB oder Strom prüfen.
- Danach ein Register schreiben und zurücklesen, dann weiter wie in `PLAN.md` Schritt 3.
- I2C: Scan muss 0x6A, 0x10 und 0x36 finden.
- Skript: `tests/esp_max30001/01_spi_test.py` (Tests INFO, Schreiben/Zurücklesen, INTB).

## Ergebnis Testlauf

| Test | Datum | Ausgabe | ok? |
|---|---|---|---|
| INFO (0x0F) | 2026-12-25 | erst `0x000000` (Wackelkontakt D10), nach Umstecken auf D2: `0x521052`, 200/200 | **ja** |
| CNFG_CAL schreiben/lesen | 2026-12-25 | alt `0x004800`, geschrieben `0x004000`, gelesen `0x004000` | **ja** |
| INTB in Ruhe | 2026-12-25 | 1 (kein Interrupt aktiv, erwartet) | ja |
| I2C-Scan | | | |

Fehlersuche 2026-12-25 (Prüfspitze an D2, mit dem ESP gemessen):
- Leitungen: Muster von CSB (D3), SCLK (D8), MOSI (D10) kommen an den Testpunkt-Schleifen an, Schleife SDO ist mit D9 verbunden.
- Spannungen: OVDD ≥ 3,1 V (Grenze des ESP-ADC), AVDD und DVDD ca. 1,8 V. LEDs an FTHR und EV-Kit leuchten.
- MISO bleibt LOW, auch mit Pull-up im ESP und CSB HIGH (zuletzt gemessen). Laut Datenblatt ist SDO bei CSB HIGH hochohmig.
  Möglich: Pull-down auf der SDO-Leitung (R15–R17 über `P_DOWN`, im Handbuch „DNI“, unser Kit weicht aber schon bei den Jumpern ab).
- `P_DOWN` abgezogen: keine Änderung. Geklärt am 2026-12-26: Der Jumper legt R15 (SDO), R16 (SDI), R17 (SCLK) an GND, diese Widerstände sind aber nicht bestückt (Schaltplan „DNI“, leere Lötflächen auf dem Foto). Er bewirkt nichts.
- SDO-Kabel am EV-Kit abgezogen: D9 lässt sich wieder hoch- und runterziehen → ESP-Seite in Ordnung.
- Stromlos piept J_SDO (alle 3 Stifte) und die SDO-Schleife nicht gegen GND → kein Kurzschluss auf dem Board.
- Folgerung: Mit Strom zieht der Chip SDO selbst auf LOW, auch bei CSB HIGH (laut Datenblatt sollte SDO dann hochohmig sein).
- GUI-Gegentest (alle Käppchen drauf): INFO = `521052`, EKG-Selbsttest gut → Chip gesund.
- Mithörtest (J_SDO-Käppchen ab, GUI „Read All“): Am SDO-Bügel kommt bei jedem Klick ein Datenpaket → **Mitte = Chip-Seite bestätigt**, ESP-Kabel steckten richtig.
- FCLK-Bügel ohne GUI: Takt läuft durchgehend (50 % HIGH) → fehlender Takt ist nicht die Ursache.
- J_CSB-Spannungstest ohne GUI: aussagelos (der FTHR hält CSB im Ruhezustand nicht auf HIGH; nur der freie Stift 3 liegt fest auf 3,1 V).
- ESP-Test neu gesteckt, INFO 3× pro Sekunde gelesen, Kabel nacheinander angedrückt: zeitweise **INFO = `0x521052` (OK)**, zwischendurch `FFFFFF`/`000000` → **Verbindung ESP ↔ Chip funktioniert grundsätzlich, Ursache ist ein Wackelkontakt** (2026-12-25).
- MOSI/MISO vertauscht getestet: kein Unterschied → Belegung stimmt.
- Einzeln angedrückt: `OK` kommt beim **gelben Kabel (D10 = MOSI → J_SDI)** → dieses Kabel bzw. dieser Kontakt wackelt.
- Ursache genauer: nicht das Kabel, sondern die Lötstelle/das Pad von D10 am XIAO (Kontakt nur, wenn der Stift seitlich gebogen wird).
- Lösung: MOSI auf **D2 (GPIO3)** umgelegt → **INFO 200 von 200 Lesungen = `0x521052`** ohne Andrücken ✅ (2026-12-25).
- Test 2 (Schreiben/Zurücklesen) mit D2: bestanden ✅.
- Offen: I2C-Scan; D10 bei Gelegenheit nachlöten.

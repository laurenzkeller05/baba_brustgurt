# Übergabe Platine (für Cedi), Stand 2026-12-26 (geprüfte Fassung)

Überblick: [blockschaltbild.svg](blockschaltbild.svg). Bestehender Entwurf: [platine_max30001.md](platine_max30001.md),
[stueckliste.csv](stueckliste.csv), [netzliste_pruefung.txt](netzliste_pruefung.txt). Alle drei beschreiben **Rev 0.5**; was sich ändert, steht hier.

Quellen: Datenblatt `docs/datasheets/MAX30001.pdf` (**DS**, Abb. 12 S. 33, Abb. 17a S. 82, Abb. 18 S. 85)
und EV-Kit-Handbuch `docs/datasheets/max30001evsys.pdf` (**EV**, Schaltplan S. 26/27).

**Fehlt noch, bevor das Layout anfangen kann:** KiCad-Projekt samt U1-Footprint (liegt nicht im Repo) und die Entscheidungen aus Abschnitt 6.

## 1. Was am EV-Kit mit dem XIAO getestet ist

Skripte: [tests/esp_max30001/](../../tests/esp_max30001/), Aufnahmen: [data/esp/](../../data/esp/).

- SPI Modus 0, 1 MHz: 500 von 500 INFO-Lesungen richtig. Alle Werte aus Abschnitt 5 geschrieben und richtig zurückgelesen.
- EKG am Körper (2 Elektroden, ohne Body Bias): R-Zacke ca. 1,9 mV, 59 bpm, kein FIFO-Überlauf.
- BioZ am Körper (8 µA, Gain 40): ca. 795 Ω mit Atemwelle.
- EKG und BioZ gleichzeitig, 10 s, **Elektroden offen**: 1279 + 640 Werte, kein Überlauf, INTB arbeitet. Am Körper noch nicht getestet.
- `EXT_RBIAS` mit dem 324-kΩ-Widerstand des Kits: interner 1000-Ω-Test 959 Ω statt 928 Ω.
- BioZ-Messbereich mit den internen Testwiderständen (8 µA):

| Testwiderstand | Gain 40 | Gain 20 | Gain 10 |
|---|---|---|---|
| 1000 Ω | 958 | 958 | 956 |
| 2500 Ω | 2530 | 2531 | 2530 |
| 5000 Ω | **3119, am Anschlag** | 5163 | 5162 |

**Gilt nur für das Kit, nicht automatisch für die Platine:** Dort fehlen die Schutzwiderstände und die Eingangsfilter, und an CAPP/CAPN sitzen 10 µF.
Den EKG-Filter 200 kΩ / 2 nF hat noch niemand gemessen.

## 2. Entscheidungen

| Was | Entscheidung | Grund |
|---|---|---|
| USB-Sperre (K1–K4 usw.) | **entfällt** (Laurenz, 2026-12-26, im Team bestätigen) | 19 Bauteile, PhotoMOS im Signalweg, ca. 20 mA Dauerstrom |
| Ersatz dafür | **mechanische Sperre**: USB-C nur erreichbar, wenn die Elektroden abgesteckt sind. Aufdruck „Elektroden ab vor USB“ | Muss konstruiert werden: Der Elektrodenstecker muss steckbar sein und USB-C verdecken. Auch der Akkuanschluss am MAX17048-Modul muss innen liegen, sonst umgeht ein externes Ladegerät die Sperre |
| MOSI | Platine **D10 (GPIO9)** | Im Testaufbau D2 (GPIO3). Skripte vor dem Einsatz auf `Pin(9)` umstellen |
| Body Bias | keiner, interner Lead Bias | So getestet, mit Klebeelektroden. Siehe Abschnitt 6 für trockene Elektroden |
| EKG-Hochpass CAPP/CAPN | **1 µF** | typ. 0,35 Hz (0,27–0,5 Hz je nach Chip), Einschwingen ca. 2 s statt 20 s mit den 10 µF des Kits |

## 3. Abgleich mit dem Datenblatt

| Funktion | Datenblatt | EV-Kit | Rev 0.5 | Bewertung |
|---|---|---|---|---|
| CAPP–CAPN | 1 µF | 10 µF | C6 1 µF X7R 25 V | ok |
| VBG / VREF / VCM | 1 / 10 / 10 µF | gleich | C7 / C8 / C9 | ok |
| CPLL | 1 nF | 1 nF C0G | C10 1 nF C0G | ok |
| RBIAS | 324 kΩ | 324 kΩ 0,1 % | R5 324 kΩ 0,1 % **0402** | Wert ok, **Bauform 0603** nehmen (am Kit: TE RN73C1J324KB) |
| AVDD + DVDD | zusammen 1 × 10 µF, 2 × 0,1 µF | je 10 µF + 0,1 µF | C11–C14 | ok. C14 (zweiter 10 µF) ist nicht nötig, schadet nicht |
| OVDD | 10 µF + 0,1 µF | gleich | C15, C16 | ok |
| FCLK | vom Mikrocontroller oder Oszillator | Oszillator | Y1 | ok |
| BioZ-Strom DRVP/DRVN | 47 nF Pflicht. Anschluss: Abb. 12 am BIP/BIN-Knoten, Abb. 17a und 18 auf der Elektrodenseite | an BIP/BIN, 0 Ω | wie Abb. 12 | erlaubt, aber ungünstig: **ändern, 4b** |
| BioZ-Messweg BIP/BIN | 200 Ω, 47 pF, 2 × 10 pF | direkt | 200 Ω + 1 kΩ, C3–C5 | ok, 1 kΩ ist ESD-Schutz |
| EKG-Eingang ECGP/ECGN | eigener Zweig: 200 kΩ, 2 nF, 2 × 10 pF | direkt | direkt an BIP/BIN | **fehlt, 4a** |
| Body Bias | optional | über BB_SEL | weggelassen | ok |

Netzliste geprüft: Alle 30 Anschlüsse von U1 stimmen (C2 = AOUT bleibt frei), dazu XIAO, U4, Y1 und die Pinfolge der STEMMA-Buchsen.
Achtung beim Layout: Die Reihenfolge am Chip ist BIN (A3) vor BIP (A4), aber ECGP (A5) vor ECGN (A6).

### Was vom EV-Kit bewusst nicht übernommen wird

| Am Kit | Funktion | Auf der Platine |
|---|---|---|
| **P_DOWN** | legt R15 (SDO), R16 (SDI), R17 (SCLK), je 100 kΩ, an GND | **nein.** Die Widerstände sind gar nicht bestückt, der Jumper bewirkt nichts |
| P_UP | legt 100 kΩ von CSB, INTB, INT2B an OVDD | nein, bis auf den CSB-Widerstand in 4e |
| EP_UNBAL / EN_UNBAL | überbrücken 51 kΩ ‖ 47 nF, die eine schlechte Elektrode nachbilden | nein |
| RP / RN | 100-Ω-Testwiderstand | nein |
| BB_SEL, BUFF1_IN, U4 | Body Bias, Zusatzverstärker | nein |
| J_RBIAS, J_AVDD, J_DVDD, J_OVDD, XTL_PWR, ONBRD_FCLK | auftrennbare Pflichtverbindungen | fest verdrahten |
| EP_BP, EN_BN, DP_BP, DN_BN | EKG, BioZ und Strom auf dieselben Elektroden | fest verdrahten wie in Abschnitt 4 |

## 4. Änderungen am Schaltplan

### Soll-Verdrahtung Frontend (nach Abb. 18)

```
                 +-- R6 200R -- R7 1k -- C1 47nF ---------------> DRVP (A1)
J1.1 = ELEC_P ---+
                 +-- R1 200R -- R2 1k --+-- IN_P ---------------> BIP  (A4)
                                        +-- R18 200k -- ECGP_F -> ECGP (A5)

                 +-- R8 200R -- R9 1k -- C2 47nF ---------------> DRVN (A2)
J1.2 = ELEC_N ---+
                 +-- R3 200R -- R4 1k --+-- IN_N ---------------> BIN  (A3)
                                        +-- R19 200k -- ECGN_F -> ECGN (A6)

IN_P  –IN_N  : C5  47pF    IN_P  –GND: C3  10pF    IN_N  –GND: C4  10pF
ECGP_F–ECGN_F: C18 2nF     ECGP_F–GND: C21 10pF    ECGN_F–GND: C22 10pF
```

Vollständige Pin-Liste der geänderten Netze:

```
ELEC_P: J1.1, R1.1, R6.1            ELEC_N: J1.2, R3.1, R8.1
MID_P:  R1.2, R2.1                  MID_N:  R3.2, R4.1
IN_P:   R2.2, U1.A4, C3.1, C5.1, R18.1
IN_N:   R4.2, U1.A3, C4.1, C5.2, R19.1
ECGP_F: R18.2, U1.A5, C18.1, C21.1  ECGN_F: R19.2, U1.A6, C18.2, C22.1
MID_DP: R6.2, R7.1                  MID_DN: R8.2, R9.1
DRV_P:  R7.2, C1.1                  DRV_N:  R9.2, C2.1
DRVP:   C1.2, U1.A1                 DRVN:   C2.2, U1.A2
AFE_CSB: U1.E6, U2.4, R20.1         +3V3: zusätzlich R20.2
GND: zusätzlich C21.2, C22.2
```

a. **EKG-Zweig ergänzen** (R18, R19, C18, C21, C22). Er hält die 80 kHz der BioZ-Stromquelle vom EKG-Eingang fern (Grenze ca. 200 Hz).
   Anschluss bewusst **hinter** R1/R2 bzw. R3/R4, damit der pulsfeste 1 kΩ auch die EKG-Pins schützt (DS S. 20 verlangt ihn).

b. **BioZ-Strom an die Elektrodenseite legen, über R6 + R7 bzw. R8 + R9.** Diese Widerstände gibt es in Rev 0.5 schon (4-Elektroden-Zweig).
   - Grund: In Rev 0.5 misst BioZ die 2 × 1,2 kΩ mit. Mit Körper sind das ca. 3,2 kΩ, bei Gain 40 ist aber bei 3,1 kΩ Schluss.
     Neu misst BioZ nur noch Körper + Elektrodenkontakt.
   - **Den 47-nF-Kondensator nicht direkt an die Elektrode hängen.** DRVP/DRVN sind nur bis ±2,5 kV HBM ausgelegt (DS S. 10), die Widerstände müssen davor.

c. **USB-Sperre entfernen:** K1–K4, R10–R17, JP3–JP6, Q2, Q3, D1 und die Netze USB_5V, USB_SENSE, EN_GATE, LED_*.
   Die Elektroden liefen bisher **durch** K1–K4. Nach dem Löschen SW_P mit IN_P und SW_N mit IN_N verbinden, sonst ist der Eingang offen.

d. **Fest 2 Elektroden:** JP1, JP2 und J2 streichen. Beide Jumper sind ab Werk offen, ohne Lötbrücke flösse kein BioZ-Strom.

e. **R20 100 kΩ von CSB nach +3V3** (Empfehlung, keine Datenblatt-Pflicht). GPIO4 ist beim Start des ESP hochohmig, so bleibt der Chip sicher abgewählt.

f. **Pin-Typen in den Symbolen setzen**, damit der ERC etwas findet. No-Connect-Flags an U1.C2, U2.3, U2.7, U2.8, U2.14, U4.4.

g. **Testpunkte:** 3V3, 1V8, GND, FCLK, SCLK, MOSI, MISO, CSB, INTB.

Optional: Footprint für bidirektionale TVS-Dioden (wenig Leckstrom und Kapazität) an ELEC_P/ELEC_N, unbestücktes Pad an VCM über 200 kΩ für eine dritte Elektrode.

### Restrisiko, bitte wissen

BIP/BIN haben auch in der Datenblatt-Schaltung keinen Gleichstrom-Block. Im schlimmsten Chipfehler (beide Pins an entgegengesetzten Versorgungen, 1,8 V)
begrenzen nur 2 × 1,2 kΩ, das wären gerechnet ca. 0,5 mA durch den Körper. Als Orientierung: Medizingeräte dürfen im Fehlerfall 50 µA Gleichstrom.
Die Platine ist **kein Medizinprodukt**. Nur gesunde Erwachsene, nur Akku, kein Herzschrittmacher.

## 5. Firmware-Startwerte

Zuerst `SW_RST` (0x08) = 0, am Ende `SYNCH` (0x09) = 0. EKG 128 Hz, BioZ 64 Hz.

| Register | EKG | BioZ | beide zusammen | Bedeutung |
|---|---|---|---|---|
| CNFG_GEN 0x10 | 0x080017 | 0x040027 | **0x0C0017** | Kanäle an, Lead Bias 100 MΩ, bei zwei Kanälen nur am EKG |
| CNFG_EMUX 0x14 | 0x000000 | – | 0x000000 | Elektroden verbunden |
| CNFG_ECG 0x15 | 0x805000 | – | 0x805000 | 128 Hz, Gain 20, Hochpass 0,5 Hz, **Tiefpass 28 Hz** |
| CNFG_BMUX 0x17 | – | 0x000040 | 0x000040 | Elektroden verbunden, kein Testwiderstand |
| CNFG_BIOZ 0x18, am Kit | – | 0x221110 | 0x221110 | 8 µA, ca. 80 kHz, **Gain 40**, Analog-Hochpass 800 Hz, Tiefpass 4 Hz |
| CNFG_BIOZ 0x18, **Platine** | – | **0x281110** | **0x281110** | wie oben, aber **Gain 10** und `EXT_RBIAS` = 1 |
| EN_INT 0x02 | 0x800001 | 0x080001 | 0x880001 | Interrupt bei 16 von 32 EKG- bzw. 4 von 8 BioZ-Werten, INTB Push-Pull |

- **Warum Gain 10 auf der Platine:** Trockene Gurtelektroden können mehrere kΩ Kontaktwiderstand haben. Gain 10 reicht rechnerisch bis 12,5 kΩ, Gain 20 bis 6,2 kΩ,
  Gain 40 bis 3,1 kΩ. Das Rauschen bleibt weit unter der Atemwelle. Gemessen ist Gain 10 bis 5 kΩ, darüber begrenzt evtl. schon der Eingang (DS S. 33: 90 mV).
- **R5 wirkt nur mit `EXT_RBIAS` = 1.** Dann ist der Strom laut Datenblatt auf ±10 % genau statt ±30 %.
- Umrechnung: EKG `mV = Rohwert × 1000 / (2^17 × 20)`, BioZ `Ohm = Rohwert / (2^19 × 8 µA × Gain)`. **Gain muss zum Register passen.**
- Absolutwerte erst nach Abgleich mit einem externen 1-kΩ-Widerstand glauben. Für den internen nennt das Datenblatt keine Toleranz.
- Übersteuerung erkennt der Chip nur mit `EN_BLOFF`: CNFG_GEN dann 0x0C8017.
- Mit zwei Kanälen: beide FIFOs leeren, bis INTB wieder HIGH ist. Der BioZ-FIFO fasst nur 8 Werte (125 ms). Nach einem Überlauf `SYNCH`, nicht `FIFO_RST`.
- Die Testspannung (`CNFG_CAL`, EN_VCAL) vor `CNFG_EMUX` setzen: Ohne sie liest EMUX 0x300000 statt 0x3B0000.
- Direkt nach `SW_RST` liefert die erste INFO-Lesung 0x520000, ab der zweiten 0x521052. Kein Fehler.

## 6. Vor der Bestellung

Entscheidungen im Team:
- [ ] USB-Sperre weg, mechanische Sperre dafür: bestätigen.
- [ ] Elektroden und Stecker J1 (bisher nur Platzhalter-Stiftleiste). Muss die mechanische Sperre ermöglichen.
- [ ] Umriss, Höhe, Befestigungslöcher, Platz für Akku, Ein/Aus-Schalter ja oder nein.
- [ ] XIAO-Montage: `nachbestellung.md` nennt FlexyPins (Federkontakte). Für einen Gurt in Bewegung besser auflöten oder Buchsenleiste. Das bestimmt den Footprint.
      Akkudrähte gehen an die Pads auf der **Unterseite** des XIAO: Aussparung oder Abstand einplanen.
- [ ] IMU fest verschrauben, nicht lose am Kabel (Sturzerkennung).

Im CAD:
- [ ] Änderungen 4a–4g, danach ERC und DRC mit den Regeln des Fertigers.
- [ ] U1-Footprint gegen Zeichnung 21-100074: Raster 0,5 mm, 5 × 6 Reihen, 2,74 × 2,93 mm. Via-in-Pad oder Microvias mit dem Fertiger klären.
- [ ] Y1 ECS-327MVATX: 2,5 × 2,0 mm. Pads 1,1 × 0,9 mm, Mitten 1,8 × 1,4 mm. 1 = Enable, 2 = GND, 3 = OUT, 4 = VDD.
- [ ] XIAO-Footprint: Die Padnummern der Akkupads unterscheiden sich je nach Seeed-Variante, prüfen.
- [ ] Layout: Elektroden- und DRV-Leitungen kurz und symmetrisch, weg von Antenne, SPI, FCLK, Regler. Durchgehende GND-Lage.
- [ ] Bestückung beim Fertiger (WLP). Klären, ob er die 3 schon gekauften MAX30001 verarbeitet.

Freiwillig, vor der Bestellung am Kit möglich: Die Filterplätze C8, C24, C29 sind leer, R29/R30 sind 0 Ω. Mit 200 kΩ, 2 nF und 10 pF lässt sich der EKG-Filter vorab testen.

## 7. Stückliste: Änderungen gegenüber Rev 0.5

| Status | Bauteile |
|---|---|
| **neu** | R18, R19 200 kΩ 1 % · C18 2 nF C0G · C21, C22 10 pF C0G · R20 100 kΩ |
| **geändert** | R5 Bauform 0603 · R6–R9 jetzt fest im BioZ-Stromweg · J1 echter Elektrodenstecker |
| **entfällt** | K1–K4, R10–R17, JP1–JP6, J2, Q2, Q3, D1 |
| **optional** | C14, TVS-Dioden |
| geprüft, ok | C1–C13, C15–C17, C23, C24, R1–R4, U1 (CWV+ und CWV+T sind derselbe Chip), U4 TPS7A2018PDBVR, Y1 ECS-327MVATX-2-CN-TR, J3–J5 |
| noch festzulegen | Spannungsfestigkeit (Vorschlag: 10 µF ≥ 10 V, C0G 50 V), Dielektrikum X7R/X5R bei C11–C17, C19, C20, C23, C24, Hersteller-Nummern für R und C |
| Kabel | Akku-Modul → XIAO: **Adafruit 261** (Buchsenstecker) statt 3814 (das ist die Gegenseite und passt nicht) |

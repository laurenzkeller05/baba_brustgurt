# MAX30001 + XIAO ESP32S3: Schaltplanentwurf Rev 0.5 (ungetestet)

> **Stand 2026-12-26:** Abgleich mit Datenblatt Abb. 17a und EV-Kit, getestete Registerwerte und geplante Änderungen
> (USB-Sperre und JP1/JP2 entfallen, EKG-Filter 200k/2nF neu, BioZ-Strom über R6–R9 an die Elektrode, R5 in 0603) stehen in [UEBERGABE.md](UEBERGABE.md). Dieses Dokument beschreibt noch Rev 0.5.

Öffnen: max30001.kicad_pro (Format KiCad 8). Rev 0.5: gezeichnete Leitungen. Einige Verbindungen zwischen den Blöcken laufen über gleichnamige Labels
(LED_A1 bis LED_A4, LED_K, USB_5V) und Versorgungssymbole (GND, +3V3, +1V8). Verbindungen wie in Rev 0.4.

## Sicherheit
- Kein Medizinprodukt, keine geprüfte Patiententrennung.
- Am Körper nur mit Akku. Der XIAO lädt den Akku über USB-C: Vor dem Anstecken von USB die Elektroden vom Körper trennen.
  Keine netzbetriebenen Messgeräte anschließen. Dafür gibt es keine technische Sperre.
- Qualifizierten 3,7-V-LiPo mit Schutzschaltung an die BAT-Pads des XIAO anschließen. Minus liegt auf der Seite näher am USB-Anschluss.
  Kein Verpolschutz und kein Schalter auf dieser Platine.
- Nicht bei Personen mit Herzschrittmacher oder anderem Implantat. Nicht defibrillationsfest.

## Grenzen der Messung
- Bei 2 Elektroden misst BioZ Körper + Elektrodenkontakt + Vorwiderstände (2 x 1,2 kOhm = 2,4 kOhm).
  Geeignet für Änderungen wie die Atmung, nicht für absolute Werte wie Körperfett oder Körperwasser.
- EKG und BioZ teilen sich die Elektroden (IN_P/IN_N).

## Herkunft der Beschaltung
- Laut Datenblatt 19-100133 Rev 3: Bump-Belegung, C an CAPP/CAPN, VBG, VREF, VCM, CPLL, 47 nF an DRVP/N,
  RBIAS 324k, 1k ESD-Serienwiderstand, FCLK 32,768 kHz, Versorgungsbereiche.
- Von mir abgeleitet: Anordnung des Frontends (200R, 1k, 47pF, 10pF). Ich hatte nur den Text des Datenblatts,
  nicht die Zeichnungen. Bitte mit Abb. 17a, Abb. 12 und Abb. 18 vergleichen.
  Abb. 17a nennt außerdem 200k und 2nF, deren Anschluss aus dem Text nicht hervorgeht; sie fehlen hier.
  → Inzwischen geklärt: Abb. 17a zeigt einen eigenen EKG-Zweig, siehe UEBERGABE.md Punkt 4a.
- Weggelassen: optionaler Body-Bias über VCM (wäre eine dritte Elektrode). Dafür internen Lead-Bias aktivieren.
- Eigene Wahl (nicht aus dem MAX30001-Datenblatt): 1,8-V-Regler, Oszillator, Stecker. XIAO-GPIOs laut Seeed-Wiki.
  Pinbelegung von U4 und Y1 sowie die Padnummern 1 bis 14 von U2 stammen nicht aus abgerufenen Datenblättern: unbedingt prüfen.

## USB-Sperre (neu in Rev 0.4, entfällt laut Entscheidung vom 2026-12-26, siehe UEBERGABE.md)
- K1 bis K4 (AQY221N2S) liegen zwischen den 1k-Widerstaenden und den Messknoten bzw. JP1/JP2.
- Akkubetrieb: Q2 leitet, K1 bis K4 sind angesteuert, D1 leuchtet. 5 V am XIAO-Pin 5V: Q3 sperrt Q2, alles aus.
- D1 zeigt nur die Ansteuerung. Ein defekter Kontakt wird nicht erkannt.
- KEINE zertifizierte Patiententrennung. Einzelne Fehler (z. B. R16 offen, Q2 Kurzschluss, defektes PhotoMOS, Lötbrücke)
  heben die Sperre auf. Kein Schutz gegen Netzfehler oder Überspannung. Erkennt nur USB am XIAO.
- Zusätzlich mechanische Sperre im Gehäuse: USB erst zugänglich, wenn alle Elektrodenstecker (J1, J2) abgezogen sind.
- JP3 bis JP6 überbrücken die PhotoMOS: nur für Vergleichsmessungen an Testwiderständen, am Menschen immer offen.
- AQY221N2S laut Panasonic-Produktseite: Ron 9,5 Ohm typ. (12,5 max.), Cout 1,0 pF typ. (1,5 max.),
  Leckstrom offen 0,01 nA typ. (10 nA max.), 40 V, Isolation 1500 Vrms.
- Pinbelegung 1 = Anode, 2 = Kathode, 3/4 = Ausgang ist nur teilweise belegt: mit Datenblattzeichnung prüfen.
- BSS138: Typ und Pinbelegung (1 G, 2 S, 3 D) mit Datenblatt des bestellten Teils prüfen, Gate-Schwelle muss zu 3,3 V passen.
- Zusatzverbrauch grob 20 bis 25 mA, solange die Elektroden freigegeben sind (berechnet, nicht gemessen).
- ESD: Festigkeit der PhotoMOS prüfen. Die ESD-Angabe des MAX30001 gilt nicht automatisch für diese Schaltung.

## Test vor dem ersten Einsatz (nur Rev 0.5 mit USB-Sperre; ohne Person, JP3 bis JP6 offen)
1. Akku: D1 an. Widerstand/Signal mit Testwiderstand messbar.
2. USB anstecken: D1 aus. Spannung an USB_SENSE ca. 3,4 V, EN_GATE nahe 0 V.
3. Trennung jedes PhotoMOS stromlos bzw. mit Testaufbau einzeln prüfen (K1 bis K4), nicht nur D1 ansehen.
4. Auch mit USB-Netzteil (nur Laden) prüfen.
5. Signalvergleich: an Testwiderständen mit JP3 bis JP6 gebrückt und offen messen, danach Brücken entfernen und kontrollieren.

## 2 oder 4 Elektroden (nur Rev 0.5; JP1 und JP2 immer gleich setzen, nur stromlos und vom Körper getrennt umlöten)
- 1-2: 2 Elektroden an J1 (Brustgurt). J2 bleibt offen.
- 2-3: 4 Elektroden (experimentell): Strom über J2, Messung über J1.
- Beide Jumper sind im Auslieferzustand offen: ohne Lötbrücke fließt kein BioZ-Strom.
- Vor Messungen am Menschen mit Testwiderständen kalibrieren.

## Module (STEMMA QT)
- IMU an J3, GPS an J4, Akkustandsmodul an J5, alle am selben I2C-Bus mit 3,3 V.
- I2C-Adressen: LSM6DSOX 0x6A, MAX17048 0x36, PA1010D 0x10 (diese vor Ort per I2C-Scan prüfen).
- GPS: Antenne ist auf dem Modul, nach oben zum Himmel ausrichten. CR1220 kommt auf das GPS-Modul.
- Akku nicht über diese Platine: Akku an einen JST-PH-Anschluss des MAX17048-Moduls, vom zweiten Anschluss
  mit dem Kabel Adafruit 261 (nicht 3814, das ist die falsche Steckerseite) an die BAT-Pads des XIAO. Polarität vorher mit dem Multimeter messen.

## Firmware-Startwerte
- Am EV-Kit getestete Registerwerte (EKG, BioZ 8 µA, INTB Push-Pull): UEBERGABE.md Abschnitt 5.
- Pins: SCLK D8 (GPIO7), MISO D9 (GPIO8), MOSI D10 (GPIO9), CSB D3 (GPIO4), INTB D0 (GPIO1), INT2B D1 (GPIO2). SPI-Modus 0.
- I2C: SDA D4 (GPIO5), SCL D5 (GPIO6). D2, D6, D7 sind frei.
- Annahme: XIAO ESP32S3. Beim Sense teilt sich die SD-Karte D8 bis D10 (siehe Seeed-Wiki, Lötbrücke J3).
- BioZ-Strom mit 8 uA beginnen. Das Datenblatt nennt 90 mV als Eingangsbereich, einmal als Spitze-Spitze,
  einmal als Spitzenwert. Mit 2,7 kOhm Netzwerk und 32 uA wird es nach der ersten Angabe zu viel.
- Injektionsfrequenz z. B. 40 oder 80 kHz.

## Hinweise für das Layout
- U1 gibt es laut Datenblatt als 30-Bump-WLP (ca. 2,7 x 2,9 mm). Rastermaß 0,5 mm (Zeichnung 21-100074).
  Padgröße und Maske nach AN1891 prüfen. Die inneren Bumps brauchen je nach Fertiger Via-in-Pad
  (gefüllt und verschlossen) oder Microvias. Vorher beim Fertiger klären. Handlöten ist nicht realistisch.
- 4 Lagen: Signal / GND / Versorgung / Signal. AGND und DGND auf eine durchgehende Massefläche.
- Abblockkondensatoren, C6 bis C10 und R5 direkt an U1.
- IN_P/IN_N und DRVP/DRVN kurz und symmetrisch, fern von Antenne, SPI, FCLK und Reglern.
- Antenne und USB-Buchse des XIAO zugänglich halten, Antennenvorgaben von Seeed beachten.
- Unterseite des XIAO: freie Pads dürfen keine Leiterbahnen oder Vias darunter berühren.

## Vor dem PCB
1. ERC in KiCad ausführen. Alle Symbolpins sind "passiv", ERC findet daher keine Pintyp-Fehler.
2. Footprints für U2 und Y1 zuweisen, alle anderen prüfen.
3. Frontend und Pinbelegungen mit den Datenblättern vergleichen.

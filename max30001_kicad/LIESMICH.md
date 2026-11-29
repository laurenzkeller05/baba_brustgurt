# MAX30001 + ESP32-C3: Schaltplanentwurf Rev 0.1 (ungetestet)
Öffnen: max30001.kicad_pro (Format KiCad 8). Die Verbindungen laufen über Netzlabels.

## Sicherheit
- Kein Medizinprodukt, keine geprüfte Patiententrennung.
- Am Körper nur mit Akku. J2 (USB) abgesteckt, Akku nicht am Ladegerät, keine Messgeräte (Oszilloskop, Debugger) angeschlossen.
- Der Akku wird extern geladen. 1S-LiPo mit Schutzschaltung verwenden.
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
- Weggelassen: optionaler Body-Bias über VCM (wäre eine dritte Elektrode). Dafür internen Lead-Bias aktivieren.
- Eigene Wahl (nicht aus dem MAX30001-Datenblatt): ESP32-C3, Regler, Verpolschutz, Oszillator, Stecker.
  Pinbelegung von Q1, U3, U4 und Y1 stammt nicht aus abgerufenen Datenblättern: unbedingt prüfen.

## Firmware-Startwerte
- Pins: SCLK IO6, MOSI IO7, MISO IO5, CSB IO10, INTB IO4, INT2B IO3. SPI-Modus 0.
- BioZ-Strom mit 8 uA beginnen. Das Datenblatt nennt 90 mV als Eingangsbereich, einmal als Spitze-Spitze,
  einmal als Spitzenwert. Mit 2,7 kOhm Netzwerk und 32 uA wird es nach der ersten Angabe zu viel.
- Injektionsfrequenz z. B. 40 oder 80 kHz.

## Hinweise für das Layout
- U1 gibt es laut Datenblatt als 30-Bump-WLP (ca. 2,7 x 2,9 mm). Footprint nach Zeichnung 21-100074 und
  AN1891 anlegen; Rastermaß dort prüfen. Die inneren Bumps brauchen voraussichtlich Via-in-Pad
  (gefüllt und verschlossen) oder Microvias. Vorher beim Fertiger klären. Handlöten ist nicht realistisch.
- 4 Lagen: Signal / GND / Versorgung / Signal. AGND und DGND auf eine durchgehende Massefläche.
- Abblockkondensatoren, C6 bis C10 und R5 direkt an U1.
- IN_P/IN_N und DRVP/DRVN kurz und symmetrisch, fern von Antenne, SPI, FCLK und Reglern.
- ESP32-Antenne an den Platinenrand, Sperrfläche laut Espressif ohne Kupfer.

## Vor dem PCB
1. ERC in KiCad ausführen. Alle Symbolpins sind "passiv", ERC findet daher keine Pintyp-Fehler.
2. Footprints für U1, Y1, SW1 bis SW3 zuweisen, alle anderen prüfen.
3. Frontend und Pinbelegungen mit den Datenblättern vergleichen.

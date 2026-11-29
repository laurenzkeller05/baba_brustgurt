# MAX30001 + XIAO ESP32S3: Schaltplanentwurf Rev 0.2 (ungetestet)
Öffnen: max30001.kicad_pro (Format KiCad 8). Die Verbindungen laufen über Netzlabels.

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
- Weggelassen: optionaler Body-Bias über VCM (wäre eine dritte Elektrode). Dafür internen Lead-Bias aktivieren.
- Eigene Wahl (nicht aus dem MAX30001-Datenblatt): 1,8-V-Regler, Oszillator, Stecker. XIAO-GPIOs laut Seeed-Wiki.
  Pinbelegung von U4 und Y1 sowie die Padnummern 1 bis 14 von U2 stammen nicht aus abgerufenen Datenblättern: unbedingt prüfen.

## Firmware-Startwerte
- Pins: SCLK D8 (GPIO7), MISO D9 (GPIO8), MOSI D10 (GPIO9), CSB D3 (GPIO4), INTB D4 (GPIO5), INT2B D5 (GPIO6). SPI-Modus 0.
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

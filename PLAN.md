# Bauplan Brustgurt

**Ziel:** Der ESP32 liest EKG, IMU, GPS und Akku und schickt alles live per WLAN an den Laptop.
Der Laptop speichert die Daten als CSV. Puls und Stürze werden erkannt.

**Aufbau des Prototyps:** MAX30001 auf dem EV-Kit, dazu die Lochrasterplatine mit ESP und I2C-Sensoren, mit Kabeln verbunden.
Ein kleiner, tragbarer Gurt mit eigener Platine kommt erst danach.

## Reihenfolge

| Schritt | Was | Fertig, wenn ... | ✔ |
|---|---|---|---|
| 1 | Referenz mit der EV-Kit-Software aufnehmen | EKG-Aufnahmen und Register-Werte sind gesichert | [ ] |
| 2 | Verkabelung ESP ↔ EV-Kit klären | Kabelplan ist ausgefüllt und kontrolliert | [ ] |
| 3 | ESP liest das EKG | EKG-Kurve kommt vom ESP und passt zur Referenz | [ ] |
| 4 | WLAN | IMU-Daten kommen live am Laptop an und landen in einer CSV | [ ] |
| 5 | Sturzerkennung | Sturz wird erkannt, Hinsetzen und Hüpfen lösen keinen Alarm aus | [ ] |
| 6 | Alles zusammen | 10 Minuten Messung ohne Absturz und ohne Lücken in der CSV | [ ] |

Die Schritte 4 und 5 brauchen das EV-Kit nicht. Hängt es bei Schritt 3, kann dort weitergearbeitet werden.

## Sicherheit, vor jeder Messung mit Elektroden

- Laptop läuft auf **Akku**: Netzteil abgezogen, kein Monitor oder Dock angesteckt
- Kein Ladegerät an EV-Kit oder ESP
- Nicht umstecken, solange Elektroden am Körper sind
- Niemand mit Herzschrittmacher oder Defibrillator
- Vor dem ersten Anstecken eines Akkus die Polarität mit dem Multimeter messen

---

## 1. Referenz mit dem EV-Kit aufnehmen

Mit diesen Aufnahmen wird später verglichen, ob der ESP richtig misst.

- [ ] EKG ruhig sitzend, 60 s
- [ ] EKG mit Bewegung, 60 s (zeigt, wie Störungen aussehen)
- [ ] BioZ, 60 s: 20 s normal atmen, 20 s Luft anhalten, 20 s tief atmen
- [ ] Aufnahmen als Datei speichern, möglichst als CSV
- [ ] Register-Einstellungen exportieren, sonst Screenshots von jeder Seite
- [ ] Abtastrate, Verstärkung (Gain), Filter und Position der Elektroden notieren
- [ ] Alle Jumper am EV-Kit gut lesbar fotografieren

## 2. Verkabelung ESP ↔ EV-Kit

Auf dem EV-Kit steuert ein eigener Controller (MAX32630FTHR) den MAX30001. Diese Aufgabe übernimmt der ESP über SPI.

- [ ] Handbuch „MAX30001EVSYS“: Jumper-Tabelle und Schaltplan suchen
- [ ] Bei `J_SDO`, `J_SDI`, `J_SCLK`, `J_CSB` und `J_INTB` klären, welcher Pin zum Chip und welcher zum FTHR geht
- [ ] Klären, woher 1,8 V und 3,3 V kommen, mit und ohne FTHR
- [ ] Kabelplan ausfüllen und ein zweites Mal kontrollieren
- [ ] SPI-Lesebefehl im [Datenblatt](docs/datasheets/MAX30001.pdf) nachschlagen

| Signal | ESP-Pin | Jumper am EV-Kit, Seite zum Chip |
|---|---|---|
| Takt SCLK | D8 (GPIO7) | `J_SCLK`, Pin ___ |
| Chip → ESP (SDO / MISO) | D9 (GPIO8) | `J_SDO`, Pin ___ |
| ESP → Chip (SDI / MOSI) | D2 (GPIO3, D10 defekt) | `J_SDI`, Pin ___ |
| Auswahl CSB | D3 (GPIO4) | `J_CSB`, Pin ___ |
| Interrupt INTB | D0 (GPIO1) | `J_INTB`, Pin ___ |
| Masse | GND | GND |

**Regeln:** Die Jumper der Signale abziehen, bevor der ESP angeschlossen wird, sonst steuern zwei Chips dieselbe Leitung.
Masse ist immer verbunden. Umstecken nur stromlos.

## 3. ESP liest das EKG

Zuerst ohne Elektroden am Körper. Jeder Punkt baut auf dem vorigen auf.

- [ ] Register `INFO` (0x0F) lesen: immer derselbe Wert, nicht `000000` oder `FFFFFF`
- [ ] Ein Einstellungs-Register schreiben und zurücklesen
- [ ] Einstellungen aus Schritt 1 übernehmen (Abtastrate, Gain, Filter)
- [ ] EKG-FIFO auslesen
- [ ] Werte am Laptop zeichnen, erst danach mit Elektroden messen (Sicherheitsliste!)
- [ ] Mit der Referenz aus Schritt 1 vergleichen

Der EKG-FIFO fasst 32 Werte. Bei 128 Hz ist er nach 32 / 128 = 0,25 s voll, der ESP muss ihn also öfter als viermal pro Sekunde leeren.

## 4. WLAN

- [ ] ESP mit dem WLAN verbinden, Passwort nur in `secrets.py`
- [ ] Eine Testnachricht pro Sekunde an den Laptop schicken
- [ ] Empfänger am Laptop: Daten ausgeben und als CSV speichern
- [ ] IMU-Werte in Paketen schicken, nicht jeden Wert einzeln

## 5. Sturzerkennung

- [ ] IMU rund 100-mal pro Sekunde lesen (jetzt 1-mal)
- [ ] Messbereich von ±2 g auf ±16 g stellen und den Umrechnungsfaktor anpassen
- [ ] Daten sammeln: gehen, hinsetzen, hüpfen, Platine auf ein Kissen fallen lassen
- [ ] Erkennung bauen: freier Fall (unter 0,5 g) → Aufprall (über 2,8 g) → danach ruhig und andere Lage
- [ ] Prüfen, dass Hinsetzen und Hüpfen keinen Alarm auslösen

Die Schwellen sind Startwerte und werden mit den eigenen Daten angepasst.

## 6. Alles zusammen

- [ ] Ein Programm für EKG, IMU, GPS und Akku
- [ ] GPS in kleinen Stücken lesen, damit währenddessen der EKG-FIFO nicht überläuft
- [ ] Puls aus den R-Abständen berechnen und mit dem am Handgelenk gezählten Puls vergleichen
- [ ] 10 Minuten am Stück messen, ohne Absturz und ohne Lücken in der CSV

**Zuerst streichen, falls es eng wird:** Atmung aus BioZ, GPS-Auswertung, schöne Diagramme.
**Nicht streichen:** EKG live, IMU mit Sturzerkennung, CSV am Laptop.

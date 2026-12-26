# MAX30001-EV-Kit: Jumper und Elektroden

Gilt für das MAX30001EVSYS-Kit (Board + MAX32630FTHR), gemessen mit der Analog-Devices-GUI.
Quellen: EV-Kit-Handbuch `docs/datasheets/max30001evsys.pdf` (Tabelle 1, Abb. 18 und 19), Datenblatt `docs/datasheets/MAX30001.pdf`.

![Jumper im Betrieb](evkit_jumper.svg)

## Was die Jumper verbinden

Jeder Jumper ist eine Stiftleiste mit 2 Stiften. Käppchen oder Female-Female-Kabel drauf = verbunden.
Immer nur die zwei Stifte **derselben** Beschriftung verbinden. Umstecken nur ohne USB.

| Jumper | verbindet | Lieferzustand unseres Kits | Betrieb (EKG + BioZ) |
|---|---|---|---|
| J_ECGN / J_ECGP | Chip-Pin ECGN/ECGP ↔ Buchse C_ECGN/C_ECGP | gesteckt | gesteckt |
| J_BIP / J_BIN | Chip-Pin BIP/BIN ↔ Buchse C_BIP/C_BIN | gesteckt | gesteckt |
| J_DRVP / J_DRVN | Chip-Pin DRVP/DRVN ↔ Buchse C_DRVP/C_DRVN | offen | egal, solange C_DRVP/C_DRVN leer sind (Foto 2026-12-26: gesteckt) |
| DP_BP / DN_BN | DRVP ↔ BIP, DRVN ↔ BIN (Messstrom auf die Messleitung) | gesteckt | gesteckt |
| **EP_BP / EN_BN** | ECGP ↔ BIP, ECGN ↔ BIN (EKG und BioZ teilen Elektroden) | offen | **gesteckt** |
| RP / RN | 100-Ω-Testwiderstand R28 zwischen BIP und BIN | offen | **offen** |
| EP_EN / BP_BN | Kurzschluss ECGP–ECGN bzw. BIP–BIN (nur Test) | offen | offen |
| EN_UNBAL, EP_UNBAL, J_RBIAS, BB_SEL | nicht anfassen | wie geliefert | wie geliefert |

Achtung: Unser Kit kam anders bestückt, als Tabelle 1 im Handbuch angibt (dort: RP/RN gesteckt, DP_BP/DN_BN offen).
Maßgeblich ist der echte Stand oben.

**Für den Betrieb gegenüber dem Lieferzustand also nur EP_BP und EN_BN zusätzlich stecken.**

## Elektroden

- 2 Kabel in **C_ECGP** und **C_ECGN**. C_BIP/C_BIN sind durch die Jumper dieselben Leitungen, also nur ein Paar benutzen.
- **Kein BB** (keine dritte Elektrode). Stattdessen Lead Bias im Chip, laut Datenblatt bei geteilten Elektroden nur auf einem Kanal (`EN_RBIAS` in `CNFG_GEN`).
- Polarität: Der Chip misst ECGP − ECGN. Liegt ECGP links am Körper (Richtung, in die die Erregung läuft), zeigt die R-Zacke nach oben.
  - Gute Position: ECGN oben rechts (unter dem Schlüsselbein), ECGP unten links (Rippenbogen). R-Zacke nach oben.
  - Brustgurt-Position: Minus links, Plus rechts. R-Zacke **nach unten**. Im Code mit −1 multiplizieren oder Polarität im Chip umschalten.

## Kurztest ohne Körper (100 Ω)

Keine Kabel einstecken, RP und RN zusätzlich stecken, in der GUI nur BioZ.
GUI: BIP/BIN „Connected“, RMOD BIST aus, Messstrom-Frequenz hoch (ca. 40 kHz), Strom 8 µA.
Ergebnis am 2026-12-25: ca. 90 Ω. Liegt im Rahmen der Stromtoleranz (±10 % mit externem RBIAS, ±30 % mit internem).
Für den Betrieb RP und RN danach wieder ziehen.

## Sicherheit

Siehe `PLAN.md`: Laptop nur auf Akku (kein Netzteil, Monitor, Dock), nicht umstecken, solange Elektroden am Körper sind,
niemand mit Herzschrittmacher. Bei BioZ fließt ein kleiner Wechselstrom durch den Körper: hohe Frequenz, kleinster Strom.

# testaufbau: Prototyp auf dem Tisch (EV-Kit + XIAO)

| Datei | Was |
|---|---|
| `evkit_verkabelung.md` + `evkit_jumper.svg` | Jumper am MAX30001EVSYS: Auslieferzustand und Betrieb (EKG + BioZ über 2 Elektroden), Polarität, 100-Ω-Test |
| `esp_verkabelung.md` + `esp_verkabelung.svg` | Kabelplan XIAO ↔ EV-Kit (SPI, INTB, GND), Stromversorgung, Piepstest |
| `xiao_esp32s3_pinout_stemma_qt.png` | Pinbelegung des XIAO ESP32-S3 mit STEMMA-QT-Anschluss |

## Worauf achten

- Unser Kit kam mit gestecktem DP_BP und DN_BN, RP/RN offen. Das weicht vom Handbuch ab.
- Vor dem Anstecken des ESP die 6 Signal-Käppchen (`J_SCLK`, `J_SDI`, `J_SDO`, `J_CSB`, `J_INTB`, `J_INT2B`) abziehen. GND immer verbinden.
- MOSI auf D2 statt D10 (Wackelkontakt an diesem XIAO).

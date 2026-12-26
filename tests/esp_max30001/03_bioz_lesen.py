# 03: Bioimpedanz (BioZ) vom MAX30001 (EV-Kit) mit dem XIAO ESP32-S3 lesen (MicroPython)
#
# MODUS "cal":     eingebauter Testwiderstand (RMOD BIST, nominal 1000 Ohm). Elektroden trotzdem abnehmen:
#                  Der Testwiderstand liegt an DRVP/DRVN, die Buchsen sind darüber evtl. mit verbunden.
#                  Wie der GUI-Selbsttest (data/evkit_gui/selbsttest_2026-12-25/max30001-bioz-selftest.csv: 927,7 Ohm).
# MODUS "koerper": 8 uA bei ca. 80 kHz durch die Elektroden an C_ECGP/C_ECGN (Jumper EP_BP, EN_BN, DP_BP, DN_BN).
#                  Nur mit Laptop auf Akku (Sicherheitsliste in PLAN.md).
#
# Starten am Laptop:
#   mpremote connect COM5 run tests/esp_max30001/03_bioz_lesen.py | Out-File -Encoding utf8 data/esp/bioz.csv
# Verkabelung: docs/testaufbau/esp_verkabelung.md   Registerwerte: docs/datasheets/MAX30001.pdf

import time
from machine import SPI, Pin

# ---- 1. Hier einstellen --------------------------------------------------------------
MODUS = "koerper"           # "cal" oder "koerper"
DAUER_S = 20            # so viele Sekunden wird gemessen

# ---- 2. SPI-Verbindung zum Chip -------------------------------------------------------
# SCK D8 (GPIO7), MOSI D2 (GPIO3, nicht D10: Wackelkontakt), MISO D9 (GPIO8), CSB D3 (GPIO4)
csb = Pin(4, Pin.OUT, value=1)          # HIGH = Chip hört nicht zu
intb = Pin(1, Pin.IN, Pin.PULL_UP)      # INTB an D0 (GPIO1): LOW = Chip hat Daten
spi = SPI(1, baudrate=1_000_000, polarity=0, phase=0,
          sck=Pin(7), mosi=Pin(3), miso=Pin(8))


def lesen(reg):
    buf = bytearray(4)
    csb.value(0)
    spi.write_readinto(bytes([(reg << 1) | 1, 0, 0, 0]), buf)
    csb.value(1)
    return (buf[1] << 16) | (buf[2] << 8) | buf[3]


def schreiben(reg, wert):
    csb.value(0)
    spi.write(bytes([reg << 1, (wert >> 16) & 0xFF, (wert >> 8) & 0xFF, wert & 0xFF]))
    csb.value(1)


# ---- 3. Registeradressen (Datenblatt, Register Map) -----------------------------------
EN_INT = 0x02           # welche Ereignisse INTB auf LOW ziehen
SW_RST = 0x08           # Befehl: Werkszustand
SYNCH = 0x09            # Befehl: Messung neu starten, FIFO leeren
FIFO_RST = 0x0A         # Befehl: nur FIFO leeren
CNFG_GEN = 0x10         # Kanäle ein/aus, Lead Bias
CNFG_BMUX = 0x17        # Eingangs-Umschalter des BioZ-Kanals, Testwiderstand
CNFG_BIOZ = 0x18        # Abtastrate, Gain, Filter, Messstrom
BIOZ_FIFO = 0x23        # hier kommen die Messwerte raus

# ---- 4. Chip zurücksetzen (immer zuerst) ----------------------------------------------
# Der Chip hängt am Strom des FTHR und behält alte Einstellungen, auch wenn nur der ESP neu startet.
schreiben(SW_RST, 0)

# ---- 5. Einstellungen je Modus --------------------------------------------------------
if MODUS == "cal":
    STROM_A, GAIN = 32e-6, 10
    EINSTELLUNGEN = [
        (CNFG_GEN, 0x040004),   # BioZ-Kanal an, kein Lead Bias
        (CNFG_BMUX, 0x301C01),  # Buchsen getrennt, Testwiderstand 1000 Ohm (BIST), Stromquelle "chopped"
        (CNFG_BIOZ, 0x601130),  # 64 Hz, Analog-Hochpass aus, Gain 10, Tiefpass 4 Hz, ca. 80 kHz, 32 uA
    ]
elif MODUS == "koerper":
    STROM_A, GAIN = 8e-6, 40    # 4-mal weniger Strom als die GUI, dafür 4-mal mehr Gain: gleiche Auflösung
    EINSTELLUNGEN = [
        (CNFG_GEN, 0x040027),   # BioZ-Kanal an, Lead Bias (100 MOhm) an BIP und BIN
        (CNFG_BMUX, 0x000040),  # Buchsen verbunden, kein Testwiderstand
        (CNFG_BIOZ, 0x221110),  # 64 Hz, Analog-Hochpass 800 Hz, Gain 40, Tiefpass 4 Hz, ca. 80 kHz, 8 uA
    ]
else:
    raise ValueError("MODUS muss 'cal' oder 'koerper' sein")

# EN_INT: Bit 19 EN_BINT = INTB meldet "4 BioZ-Werte da" (Werkswert BFIT). Bit 1..0 = 01: Push-Pull.
EINSTELLUNGEN.append((EN_INT, 0x080001))

# ---- 6. Chip einstellen und Messung starten -------------------------------------------
for reg, wert in EINSTELLUNGEN:
    schreiben(reg, wert)
    if lesen(reg) != wert:      # zurücklesen: hat der Chip es wirklich übernommen?
        print("# WARNUNG: 0x{:02X} gelesen 0x{:06X} statt 0x{:06X}".format(reg, lesen(reg), wert))
time.sleep_ms(100)
schreiben(SYNCH, 0)

# ---- 7. Rohwert in Ohm umrechnen ------------------------------------------------------
# Datenblatt: Ohm = Rohwert x 1 V / (2^19 x Strom x Gain). Bei 32 uA x 10 und 8 uA x 40: 0,00596 Ohm pro Schritt
OHM_PRO_LSB = 1 / (2 ** 19 * STROM_A * GAIN)


def roh_aus_wort(w):
    # FIFO-Wort: Bit 23..4 = Messwert (20 Bit, Zweierkomplement), Bit 2..0 = BTAG
    roh = w >> 4
    return roh - 0x100000 if roh & 0x80000 else roh


assert roh_aus_wort(0x000010) == 1 and roh_aus_wort(0xFFFFF0) == -1 and roh_aus_wort(0x25FFE0) == 155646


# ---- 8. FIFO leeren: lesen bis "letzter Wert" oder "leer" -----------------------------
def fifo_auslesen(n):
    while True:
        w = lesen(BIOZ_FIFO)
        btag = w & 0b111
        if btag == 0b111:               # Überlauf: Werte verloren
            print("# FIFO-Ueberlauf")
            schreiben(FIFO_RST, 0)
            return n
        if btag == 0b110:               # FIFO leer
            return n
        roh = roh_aus_wort(w)           # BTAG 001/011: außerhalb des Messbereichs (meldet der Chip nur mit EN_BLOFF)
        print("{},{},{:.2f},{}".format(n, roh, roh * OHM_PRO_LSB, btag))
        n += 1
        if btag in (0b010, 0b011):      # das war der letzte Wert
            return n


# ---- 9. Messen: auf INTB warten, dann abholen -----------------------------------------
daten_da = False


def klingel(pin):               # läuft als Interrupt, sobald INTB von HIGH auf LOW fällt
    global daten_da
    daten_da = True


intb.irq(trigger=Pin.IRQ_FALLING, handler=klingel)

print("n,roh,ohm,btag")
n = 0
ende = time.ticks_add(time.ticks_ms(), DAUER_S * 1000)
while time.ticks_diff(ende, time.ticks_ms()) > 0:
    if daten_da or intb.value() == 0:   # zweite Bedingung: falls eine Flanke verpasst wurde
        daten_da = False
        n = fifo_auslesen(n)

# ---- 10. Ende: Chip wieder aus --------------------------------------------------------
schreiben(SW_RST, 0)
print("# fertig: {} Werte in {} s".format(n, DAUER_S))

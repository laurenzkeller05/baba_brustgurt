# 01: SPI-Test MAX30001 (EV-Kit) am XIAO ESP32-S3 (MicroPython), PLAN.md Schritt 3
# Prüft: Chip antwortet (INFO), Schreiben klappt (CNFG_CAL), INTB-Pegel. Ohne Elektroden am Körper testen.
#
# Starten am Laptop:
#   mpremote connect COM5 run tests/esp_max30001/01_spi_test.py
# Verkabelung: docs/testaufbau/esp_verkabelung.md

from machine import SPI, Pin

# ---- 1. SPI-Verbindung zum Chip -------------------------------------------------------
# SCK D8 (GPIO7), MOSI D2 (GPIO3, nicht D10: Wackelkontakt), MISO D9 (GPIO8), CSB D3 (GPIO4), INTB D0 (GPIO1)
csb = Pin(4, Pin.OUT, value=1)          # HIGH = Chip hört nicht zu
intb = Pin(1, Pin.IN, Pin.PULL_UP)      # INTB ist active-low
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


# ---- 2. Registeradressen --------------------------------------------------------------
SW_RST = 0x08           # Befehl: Werkszustand
INFO = 0x0F             # feste Kennung, GUI hat 0x521052 gelesen
CNFG_CAL = 0x12         # eingebaute Testspannung (bleibt hier aus)

# ---- 3. Chip zurücksetzen (immer zuerst) ----------------------------------------------
schreiben(SW_RST, 0)

# ---- 4. Test 1: Antwortet der Chip? ---------------------------------------------------
# Die oberen 4 Bit von INFO sind laut Datenblatt fest 0101 = 5.
info = lesen(INFO)
print("INFO = 0x{:06X}".format(info))
if info in (0x000000, 0xFFFFFF):
    print("  FEHLER: keine Antwort. Kabel, CSB, GND und OVDD prüfen.")
elif info >> 20 == 0x5:
    print("  ok: Chip antwortet")
else:
    print("  komisch: erstes Halbbyte ist nicht 5. Kabel/Takt prüfen, langsamer probieren.")

# ---- 5. Test 2: Kommt Geschriebenes an? -----------------------------------------------
# Bit 11 (CAL_FIFTY) umdrehen, zurücklesen, alten Wert wiederherstellen.
# Harmlos, weil die Testspannung nach dem Reset aus ist (EN_VCAL = 0).
alt = lesen(CNFG_CAL)
test = alt ^ (1 << 11)
schreiben(CNFG_CAL, test)
zurueck = lesen(CNFG_CAL)
schreiben(CNFG_CAL, alt)
print("CNFG_CAL: alt 0x{:06X}, geschrieben 0x{:06X}, gelesen 0x{:06X}".format(alt, test, zurueck))
print("  ok: Schreiben klappt" if zurueck == test else "  FEHLER: Schreiben klappt nicht (MOSI prüfen)")

# ---- 6. Test 3: INTB-Pegel ------------------------------------------------------------
# 1 = Ruhe, 0 = Chip will Aufmerksamkeit (z. B. voller FIFO).
print("INTB =", intb.value())

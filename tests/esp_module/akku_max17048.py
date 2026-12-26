# MAX17048 Akkustandsmesser (Fuel Gauge) für Seeed XIAO ESP32-S3 (MicroPython)
# Verdrahtung (I2C/STEMMA QT): SDA -> D4 (GPIO5), SCL -> D5 (GPIO6), 3V3, GND
# Wichtig: Der Chip wird vom LiPo-Akku versorgt – ohne Akku am JST-PH-Stecker antwortet er nicht.
from machine import I2C, Pin
import time

ADDR = 0x36
REG_VCELL = 0x02     # Zellspannung, 78.125 µV pro LSB
REG_SOC = 0x04       # Ladezustand, 1/256 % pro LSB
REG_MODE = 0x06
REG_VERSION = 0x08
REG_CRATE = 0x16     # Lade-/Entladerate, 0.208 %/h pro LSB (vorzeichenbehaftet)
REG_STATUS = 0x1A

i2c = I2C(0, sda=Pin(5), scl=Pin(6), freq=100_000)

found = i2c.scan()
print("I2C-Geräte:", [hex(a) for a in found])
if ADDR not in found:
    raise SystemExit("MAX17048 nicht gefunden (0x36) – Akku angeschlossen? Verdrahtung prüfen")


def read16(reg):
    d = i2c.readfrom_mem(ADDR, reg, 2)
    return (d[0] << 8) | d[1]


version = read16(REG_VERSION)
print("MAX17048 gefunden, Version 0x{:04X}".format(version))

status = read16(REG_STATUS)
if status & 0x0100:   # RI-Bit: Chip wurde frisch zurückgesetzt
    print("Hinweis: Chip frisch gestartet – SOC ist in den ersten Sekunden noch ungenau")
    # RI-Bit löschen
    i2c.writeto_mem(ADDR, REG_STATUS, bytes([(status >> 8) & ~0x01, status & 0xFF]))

print("\n Spannung |  Ladung |   Rate")
while True:
    vcell = read16(REG_VCELL) * 78.125 / 1_000_000          # Volt
    soc = read16(REG_SOC) / 256                              # Prozent
    crate = read16(REG_CRATE)
    if crate & 0x8000:
        crate -= 0x10000
    crate *= 0.208                                           # %/h

    trend = "lädt" if crate > 0.5 else "entlädt" if crate < -0.5 else "stabil"
    print(" {:6.3f} V | {:5.1f} % | {:+6.1f} %/h ({})".format(vcell, soc, crate, trend))
    time.sleep(2)

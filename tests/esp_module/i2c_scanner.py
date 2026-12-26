# I2C-Scanner für Seeed XIAO ESP32-S3 (MicroPython)
# Standard: SDA D4 (GPIO5), SCL D5 (GPIO6). Testet zusätzlich vertauschte Pins.
from machine import SoftI2C, Pin

KNOWN = {0x6A: "LSM6DSOX (IMU)", 0x6B: "LSM6DSOX (IMU, alt. Adr.)",
         0x36: "MAX17048 (Akku)", 0x10: "PA1010D (GPS)"}

PIN_PAIRS = [(5, 6, "SDA=D4, SCL=D5 (richtig)"),
             (6, 5, "SDA=D5, SCL=D4 (vertauscht)")]

for sda, scl, label in PIN_PAIRS:
    i2c = SoftI2C(sda=Pin(sda), scl=Pin(scl), freq=100_000)
    devices = i2c.scan()
    print("{}: {} Gerät(e)".format(label, len(devices)))
    for addr in devices:
        print("   {}  {}".format(hex(addr), KNOWN.get(addr, "unbekannt")))

# Pegel-Check: ohne Pull-ups bzw. ohne Strom am Modul sind die Leitungen LOW
sda_lvl = Pin(5, Pin.IN).value()
scl_lvl = Pin(6, Pin.IN).value()
print("\nRuhepegel SDA={} SCL={}  (beide 1 = Pull-ups/Strom ok)".format(sda_lvl, scl_lvl))

# GPS-Test PA1010D (Adafruit Mini GPS) für Seeed XIAO ESP32-S3 (MicroPython)
# Verdrahtung (I2C/STEMMA QT): SDA -> D4 (GPIO5), SCL -> D5 (GPIO6), 3V3, GND
from machine import I2C, Pin
import time

GPS_ADDR = 0x10
SHOW_RAW = False     # True = alle NMEA-Sätze roh ausgeben

i2c = I2C(0, sda=Pin(5), scl=Pin(6), freq=100_000)

found = i2c.scan()
print("I2C-Geräte:", [hex(a) for a in found])
if GPS_ADDR not in found:
    raise SystemExit("PA1010D nicht gefunden (0x10) – Verdrahtung prüfen")


def checksum_ok(line):
    if not line.startswith("$") or "*" not in line:
        return False
    body, cs = line[1:].split("*", 1)
    calc = 0
    for c in body:
        calc ^= ord(c)
    try:
        return calc == int(cs[:2], 16)
    except ValueError:
        return False


def to_deg(value, hemi):
    # NMEA ddmm.mmmm -> Dezimalgrad
    if not value:
        return None
    dot = value.index(".")
    deg = float(value[:dot - 2]) + float(value[dot - 2:]) / 60
    return -deg if hemi in ("S", "W") else deg


FIX = {"0": "kein Fix", "1": "GPS-Fix", "2": "DGPS-Fix"}
buf = b""
last_print = 0
in_view = {}   # Satelliten laut Almanach in Sicht
snr_ok = {}    # davon tatsächlich mit Signal empfangen

print("Warte auf NMEA-Daten... (Kaltstart draußen ca. 30 s bis einige Minuten)\n")
while True:
    data = i2c.readfrom(GPS_ADDR, 255)
    # leerer Puffer wird vom Modul mit 0x0A aufgefüllt: \n nur nach \r behalten
    out = bytearray()
    prev = buf[-1] if buf else 0
    for b in data:
        if b != 0x0A or prev == 0x0D:
            out.append(b)
        prev = b
    buf += out

    while b"\n" in buf:
        raw, buf = buf.split(b"\n", 1)
        line = raw.strip().decode("ascii", "ignore")
        if not checksum_ok(line):
            continue
        if SHOW_RAW:
            print(line)

        f = line.split("*")[0].split(",")
        if f[0][3:] == "GSV" and len(f) > 3:
            # Satelliten in Sicht pro System (GP=GPS, GL=GLONASS, ...)
            talker = f[0][1:3]
            if f[2] == "1":
                in_view[talker] = int(f[3] or 0)
                snr_ok[talker] = 0
            # je Satellit 4 Felder: PRN, Elevation, Azimut, SNR
            for i in range(7, len(f), 4):
                if f[i]:
                    snr_ok[talker] = snr_ok.get(talker, 0) + 1
        if f[0][3:] == "GGA" and time.ticks_diff(time.ticks_ms(), last_print) > 1000:
            last_print = time.ticks_ms()
            utc = f[1][:2] + ":" + f[1][2:4] + ":" + f[1][4:6] if len(f[1]) >= 6 else "--:--:--"
            fix = FIX.get(f[6], "Fix " + f[6])
            sats = f[7] or "0"
            if f[6] != "0":
                lat, lon = to_deg(f[2], f[3]), to_deg(f[4], f[5])
                print("UTC {} | {} | Sats {} | {:.6f}, {:.6f} | Höhe {} m".format(
                    utc, fix, sats, lat, lon, f[9]))
            else:
                print("UTC {} | {} | Sats {} | in Sicht {} / mit Signal {}".format(
                    utc, fix, sats, sum(in_view.values()), sum(snr_ok.values())))

    time.sleep_ms(100)

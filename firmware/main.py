# main.py: fragt einmal pro Sekunde alle Sensoren ab und gibt die Werte aus.
# Sensoren, die beim Start nicht gefunden werden, werden einfach übersprungen.
# Beenden: Ctrl-C
from machine import I2C, Pin
import time

import config
from imu import IMU
from gps import GPS
from akku import Akku

# --- 1. Hardware vorbereiten -------------------------------------------------
led = Pin(config.LED_PIN, Pin.OUT)
i2c = I2C(config.I2C_ID, sda=Pin(config.I2C_SDA), scl=Pin(config.I2C_SCL), freq=config.I2C_FREQ)

gefunden = i2c.scan()
print("I2C-Geräte gefunden:", [hex(a) for a in gefunden])

# Welche Sensoren es gibt: Name -> (Klasse, Adresse)
SENSOREN = {
    "IMU ": (IMU, config.ADDR_IMU),
    "GPS ": (GPS, config.ADDR_GPS),
    "Akku": (Akku, config.ADDR_AKKU),
}

# --- 2. Nur die Sensoren starten, die wirklich am Bus antworten --------------
aktiv = {}
for name, (Klasse, addr) in SENSOREN.items():
    if addr not in gefunden:
        print("{}: nicht gefunden ({}), wird übersprungen".format(name, hex(addr)))
        continue
    try:
        aktiv[name] = Klasse(i2c, addr)
        print("{}: ok".format(name))
    except OSError as e:
        print("{}: Fehler beim Start: {}".format(name, e))

if not aktiv:
    print("Kein Sensor gefunden: Kabel, Lötstellen und Stromversorgung prüfen.")

# --- 3. Hauptschleife: jede Sekunde alles einmal lesen ------------------------
print("\nStarte Messung, Ctrl-C zum Beenden\n")
durchlauf = 0
while True:
    start = time.ticks_ms()
    led.value(durchlauf % 2)        # LED blinkt = Programm läuft noch
    print("--- Messung", durchlauf)

    for name, sensor in aktiv.items():
        try:
            werte = sensor.lesen()
            print("{} | {}".format(name, sensor.text(werte)))
        except OSError as e:          # z. B. Wackelkontakt: weitermachen statt abstürzen
            print("{} | Lesefehler: {}".format(name, e))

    durchlauf += 1
    # Rest der Sekunde warten (das Lesen selbst hat schon etwas Zeit gebraucht)
    vergangen = time.ticks_diff(time.ticks_ms(), start)
    time.sleep_ms(max(0, config.INTERVALL_S * 1000 - vergangen))

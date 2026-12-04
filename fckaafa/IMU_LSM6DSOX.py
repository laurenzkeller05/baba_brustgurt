# LSM6DSOX IMU-Test für Seeed XIAO ESP32-S3 (MicroPython)
# Verdrahtung (I2C): SDA -> D4 (GPIO5), SCL -> D5 (GPIO6), VCC -> 3V3, GND -> GND
from machine import I2C, Pin
import struct
import time

SDA_PIN = 5
SCL_PIN = 6

WHO_AM_I = 0x0F      # erwartet 0x6C
CTRL1_XL = 0x10      # Accelerometer-Konfiguration
CTRL2_G = 0x11       # Gyro-Konfiguration
CTRL3_C = 0x12       # BDU / Auto-Increment
OUT_TEMP_L = 0x20    # Temp (2 Byte), danach Gyro (6), dann Accel (6)

ACC_SENS = 0.061 / 1000 * 9.80665   # ±2 g   -> m/s² pro LSB
GYR_SENS = 8.75 / 1000              # ±250 dps -> dps pro LSB

i2c = I2C(0, sda=Pin(SDA_PIN), scl=Pin(SCL_PIN), freq=400_000)

found = i2c.scan()
print("I2C-Geräte:", [hex(a) for a in found])
addr = 0x6A if 0x6A in found else 0x6B if 0x6B in found else None
if addr is None:
    raise SystemExit("Kein LSM6DSOX gefunden (0x6A/0x6B) – Verdrahtung prüfen")

who = i2c.readfrom_mem(addr, WHO_AM_I, 1)[0]
print("Adresse {}, WHO_AM_I = {}".format(hex(addr), hex(who)))
if who != 0x6C:
    print("Warnung: WHO_AM_I ist nicht 0x6C – evtl. anderer Sensor")

i2c.writeto_mem(addr, CTRL3_C, b"\x44")   # BDU=1, IF_INC=1
i2c.writeto_mem(addr, CTRL1_XL, b"\x40")  # Accel 104 Hz, ±2 g
i2c.writeto_mem(addr, CTRL2_G, b"\x40")   # Gyro 104 Hz, ±250 dps
time.sleep_ms(100)

print("\n  Temp |      ax      ay      az [m/s²] |      gx      gy      gz [dps]")
while True:
    t, gx, gy, gz, ax, ay, az = struct.unpack("<7h", i2c.readfrom_mem(addr, OUT_TEMP_L, 14))
    print("{:5.1f}C | {:7.2f} {:7.2f} {:7.2f}        | {:7.2f} {:7.2f} {:7.2f}".format(
        25 + t / 256,
        ax * ACC_SENS, ay * ACC_SENS, az * ACC_SENS,
        gx * GYR_SENS, gy * GYR_SENS, gz * GYR_SENS))
    time.sleep_ms(200)

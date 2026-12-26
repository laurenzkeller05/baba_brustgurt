# IMU LSM6DSOX: Beschleunigung (m/s²), Drehrate (°/s) und Temperatur.
# Vorlage: tests/esp_module/imu_lsm6dsox.py (Cedi)
import struct

# Register-Adressen aus dem Datenblatt
WHO_AM_I = 0x0F      # Kennung, muss 0x6C sein
CTRL1_XL = 0x10      # Einstellungen Beschleunigungssensor
CTRL2_G = 0x11       # Einstellungen Gyroskop
CTRL3_C = 0x12       # allgemeine Einstellungen
OUT_TEMP_L = 0x20    # ab hier 14 Byte Messwerte: Temp, Gyro xyz, Accel xyz

# Umrechnung Rohwert -> Einheit (passt zu den Einstellungen in __init__)
ACC_FAKTOR = 0.061 / 1000 * 9.80665   # Messbereich ±2 g  -> m/s² pro Schritt
GYR_FAKTOR = 8.75 / 1000              # Messbereich ±250 °/s -> °/s pro Schritt


class IMU:
    def __init__(self, i2c, addr):
        self.i2c = i2c
        self.addr = addr

        kennung = i2c.readfrom_mem(addr, WHO_AM_I, 1)[0]
        if kennung != 0x6C:
            print("IMU: WHO_AM_I ist {} statt 0x6C, anderer Sensor?".format(hex(kennung)))

        i2c.writeto_mem(addr, CTRL3_C, b"\x44")   # Werte nur komplett aktualisieren, Adressen automatisch weiterzählen
        i2c.writeto_mem(addr, CTRL1_XL, b"\x40")  # Beschleunigung: 104 Messungen/s, ±2 g
        i2c.writeto_mem(addr, CTRL2_G, b"\x40")   # Gyro: 104 Messungen/s, ±250 °/s

    def lesen(self):
        """Gibt ein Dictionary mit den aktuellen Messwerten zurück."""
        rohdaten = self.i2c.readfrom_mem(self.addr, OUT_TEMP_L, 14)
        # "<7h" = 7 Zahlen, je 2 Byte, mit Vorzeichen, niedriges Byte zuerst
        t, gx, gy, gz, ax, ay, az = struct.unpack("<7h", rohdaten)
        return {
            "temp": 25 + t / 256,
            "ax": ax * ACC_FAKTOR, "ay": ay * ACC_FAKTOR, "az": az * ACC_FAKTOR,
            "gx": gx * GYR_FAKTOR, "gy": gy * GYR_FAKTOR, "gz": gz * GYR_FAKTOR,
        }

    @staticmethod
    def text(w):
        """Messwerte als eine lesbare Zeile."""
        return "a = {:6.2f} {:6.2f} {:6.2f} m/s² | g = {:7.1f} {:7.1f} {:7.1f} °/s | {:4.1f} °C".format(
            w["ax"], w["ay"], w["az"], w["gx"], w["gy"], w["gz"], w["temp"])

# Akkustand MAX17048: Spannung, Ladezustand in %, Lade-/Entladerate.
# Vorlage: tests/esp_module/akku_max17048.py (Cedi)
# Achtung: Der Chip wird vom LiPo versorgt. Ohne Akku antwortet er nicht.

REG_VCELL = 0x02     # Zellspannung, 78,125 µV pro Schritt
REG_SOC = 0x04       # Ladezustand, 1/256 % pro Schritt
REG_CRATE = 0x16     # Rate, 0,208 %/h pro Schritt (mit Vorzeichen)


class Akku:
    def __init__(self, i2c, addr):
        self.i2c = i2c
        self.addr = addr

    def _lese16(self, reg):
        # Der MAX17048 schickt 2 Byte, das hohe Byte zuerst
        d = self.i2c.readfrom_mem(self.addr, reg, 2)
        return (d[0] << 8) | d[1]

    def lesen(self):
        spannung = self._lese16(REG_VCELL) * 78.125 / 1_000_000
        prozent = self._lese16(REG_SOC) / 256
        rate = self._lese16(REG_CRATE)
        if rate & 0x8000:        # oberstes Bit gesetzt = negative Zahl
            rate -= 0x10000
        return {"spannung": spannung, "prozent": prozent, "rate": rate * 0.208}

    @staticmethod
    def text(w):
        trend = "lädt" if w["rate"] > 0.5 else "entlädt" if w["rate"] < -0.5 else "stabil"
        return "{:.3f} V | {:5.1f} % | {:+.1f} %/h ({})".format(
            w["spannung"], w["prozent"], w["rate"], trend)

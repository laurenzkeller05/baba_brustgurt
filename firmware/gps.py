# GPS PA1010D: Position, Uhrzeit (UTC), Anzahl Satelliten.
# Vorlage: tests/esp_module/gps_pa1010d.py (Cedi)
#
# Das GPS schickt ständig Textzeilen im NMEA-Format, z. B.
#   $GNGGA,123519.000,4807.0380,N,01131.0000,E,1,08,0.9,545.4,M,...*47
# Wir sammeln die Zeichen, zerlegen sie in Zeilen und merken uns die letzte GGA-Zeile
# (die enthält Uhrzeit, Position, Fix und Satelliten).


def _pruefsumme(text):
    # XOR über alle Zeichen zwischen $ und *
    summe = 0
    for c in text:
        summe ^= ord(c)
    return summe


def _pruefsumme_ok(zeile):
    if not zeile.startswith("$") or "*" not in zeile:
        return False
    inhalt, cs = zeile[1:].split("*", 1)
    try:
        return _pruefsumme(inhalt) == int(cs[:2], 16)
    except ValueError:
        return False


def _in_grad(wert, richtung):
    # NMEA schreibt Grad und Minuten zusammen: 4807.0380 = 48° 07.0380'
    if not wert:
        return None
    punkt = wert.index(".")
    grad = float(wert[:punkt - 2]) + float(wert[punkt - 2:]) / 60
    return -grad if richtung in ("S", "W") else grad


class GPS:
    def __init__(self, i2c, addr):
        self.i2c = i2c
        self.addr = addr
        self.puffer = b""
        self.letzte = {"fix": False, "zeit": "--:--:--", "sats": 0,
                       "lat": None, "lon": None, "hoehe": None}
        # Nur GGA- und RMC-Zeilen senden lassen, damit weniger Daten anfallen
        self._befehl("PMTK314,0,1,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0")

    def _befehl(self, text):
        zeile = "${}*{:02X}\r\n".format(text, _pruefsumme(text))
        self.i2c.writeto(self.addr, zeile.encode())

    def _daten_holen(self):
        # Ein Durchlauf liefert max. 255 Byte. Mehrmals lesen, bis der Puffer im GPS leer ist.
        # Leere Stellen füllt das Modul mit 0x0A ("\n") auf.
        for _ in range(10):
            stueck = self.i2c.readfrom(self.addr, 255)
            sauber = bytearray()
            vorher = self.puffer[-1] if self.puffer else 0
            for b in stueck:
                if b != 0x0A or vorher == 0x0D:   # echtes Zeilenende ist "\r\n"
                    sauber.append(b)
                vorher = b
            self.puffer += sauber
            if not sauber:
                break
        if len(self.puffer) > 1000:               # Sicherheitsgrenze gegen Müll
            self.puffer = self.puffer[-1000:]

    def lesen(self):
        self._daten_holen()
        while b"\n" in self.puffer:
            roh, self.puffer = self.puffer.split(b"\n", 1)
            zeile = roh.strip().decode("ascii", "ignore")
            if not _pruefsumme_ok(zeile):
                continue
            f = zeile.split("*")[0].split(",")
            if f[0][3:] == "GGA" and len(f) > 9:
                z = f[1]
                self.letzte = {
                    "fix": f[6] not in ("", "0"),
                    "zeit": z[:2] + ":" + z[2:4] + ":" + z[4:6] if len(z) >= 6 else "--:--:--",
                    "sats": int(f[7] or 0),
                    "lat": _in_grad(f[2], f[3]),
                    "lon": _in_grad(f[4], f[5]),
                    "hoehe": float(f[9]) if f[9] else None,
                }
        return self.letzte

    @staticmethod
    def text(w):
        if not w["fix"]:
            return "UTC {} | kein Fix ({} Satelliten), nach draußen gehen".format(w["zeit"], w["sats"])
        return "UTC {} | {:.6f}, {:.6f} | {} m | {} Satelliten".format(
            w["zeit"], w["lat"], w["lon"], w["hoehe"], w["sats"])

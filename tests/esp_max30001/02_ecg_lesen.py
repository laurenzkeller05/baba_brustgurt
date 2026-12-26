# 02: EKG vom MAX30001 (EV-Kit) mit dem XIAO ESP32-S3 lesen (MicroPython), PLAN.md Schritt 3
#
# MODUS "cal":     eingebaute Testspannung, Elektrodenbuchsen getrennt. KEINE Elektroden.
# MODUS "koerper": Elektroden an C_ECGP/C_ECGN. Nur mit Laptop auf Akku (Sicherheitsliste in PLAN.md).
#
# Starten am Laptop:
#   mpremote connect COM5 run tests/esp_max30001/02_ecg_lesen.py | Out-File -Encoding utf8 data/esp/ecg.csv
# Verkabelung: docs/testaufbau/esp_verkabelung.md   Registerwerte: docs/datasheets/MAX30001.pdf

import time
from machine import SPI, Pin

# ---- 1. Hier einstellen --------------------------------------------------------------
MODUS = "koerper"           # "cal" oder "koerper"
DAUER_S = 30            # so viele Sekunden wird gemessen
ABHOLEN = "intb"        # "polling": ESP fragt alle 10 ms nach. "intb": Chip meldet sich über INTB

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
STATUS = 0x01           # Bit 23 EINT: genug Werte im FIFO
EN_INT = 0x02           # welche Ereignisse INTB auf LOW ziehen
SW_RST = 0x08           # Befehl: Werkszustand
SYNCH = 0x09            # Befehl: Messung neu starten, FIFO leeren
FIFO_RST = 0x0A         # Befehl: nur FIFO leeren
CNFG_GEN = 0x10         # Kanäle ein/aus, Lead Bias
CNFG_CAL = 0x12         # eingebaute Testspannung
CNFG_EMUX = 0x14        # Eingangs-Umschalter des EKG-Kanals
CNFG_ECG = 0x15         # Abtastrate, Gain, Filter
ECG_FIFO = 0x21         # hier kommen die Messwerte raus

# ---- 4. Chip zurücksetzen (immer zuerst) ----------------------------------------------
# Der Chip hängt am Strom des FTHR und behält alte Einstellungen, auch wenn nur der ESP neu startet.
schreiben(SW_RST, 0)

# ---- 5. Einstellungen je Modus --------------------------------------------------------
if MODUS == "cal":
    EINSTELLUNGEN = [
        (CNFG_GEN, 0x080004),   # EKG-Kanal an, kein Lead Bias (Eingänge sind ja getrennt)
        (CNFG_CAL, 0x404800),   # Testspannung an: unipolar, 0,25 mV, 1 Hz, 50 % an
        (CNFG_EMUX, 0x3B0000),  # Buchsen getrennt, ECGP = VCALP, ECGN = VCALN
        (CNFG_ECG, 0x801000),   # 128 Hz, Gain 20, digitaler Hochpass aus, Tiefpass ca. 28 Hz
    ]
elif MODUS == "koerper":
    EINSTELLUNGEN = [
        (CNFG_GEN, 0x080017),   # EKG-Kanal an, Lead Bias (100 MOhm) an ECGP und ECGN
        (CNFG_CAL, 0x004800),   # Testspannung aus (Werkswert)
        (CNFG_EMUX, 0x000000),  # Elektroden verbunden, keine Testspannung
        (CNFG_ECG, 0x805000),   # wie GUI-Referenz: 128 Hz, Gain 20, Hochpass 0,5 Hz, Tiefpass ca. 28 Hz
    ]
else:
    raise ValueError("MODUS muss 'cal' oder 'koerper' sein")

# ---- 6. Chip einstellen und Messung starten -------------------------------------------
# EN_INT: Bit 23 EN_EINT = INTB meldet "16 Werte da". Bit 1..0 = 01: Chip treibt INTB aktiv HIGH und LOW.
# (Werkswert 11 = Open Drain mit schwachem Pull-up: gab je Meldung 2 Interrupts, getestet 2026-12-26)
EINSTELLUNGEN.append((EN_INT, 0x800001))
for reg, wert in EINSTELLUNGEN:
    schreiben(reg, wert)
    if lesen(reg) != wert:      # zurücklesen: hat der Chip es wirklich übernommen?
        print("# WARNUNG: 0x{:02X} gelesen 0x{:06X} statt 0x{:06X}".format(reg, lesen(reg), wert))
time.sleep_ms(100)
schreiben(SYNCH, 0)

# ---- 7. Rohwert in mV umrechnen -------------------------------------------------------
LSB_MV = 1000 / (2 ** 17 * 20)          # 1 V Referenz, 18 Bit, Gain 20: 0,000381 mV pro Schritt


def roh_aus_wort(w):
    # FIFO-Wort: Bit 23..6 = Messwert (18 Bit, Zweierkomplement), Bit 5..3 = ETAG, Bit 2..0 = PTAG
    roh = w >> 6
    return roh - 0x40000 if roh & 0x20000 else roh


assert roh_aus_wort(0x000040) == 1 and roh_aus_wort(0xFFFFC0) == -1 and roh_aus_wort(0x800000) == -131072


# ---- 8. FIFO leeren: lesen bis "letzter Wert" oder "leer" -----------------------------
def fifo_auslesen(n):
    while True:
        w = lesen(ECG_FIFO)
        etag = (w >> 3) & 0b111
        if etag == 0b111:               # Überlauf: Werte verloren
            print("# FIFO-Ueberlauf")
            schreiben(FIFO_RST, 0)
            return n
        if etag == 0b110:               # FIFO leer
            return n
        roh = roh_aus_wort(w)
        print("{},{},{:.4f},{}".format(n, roh, roh * LSB_MV, etag))
        n += 1
        if etag == 0b010:               # das war der letzte Wert
            return n


# ---- 9. Messen: warten, bis 16 Werte da sind, dann abholen ----------------------------
daten_da = False
klingeln = 0


def klingel(pin):               # läuft als Interrupt, sobald INTB von HIGH auf LOW fällt
    global daten_da, klingeln   # nur merken, kein SPI hier: der Interrupt soll sofort fertig sein
    daten_da = True
    klingeln += 1


if ABHOLEN == "intb":
    intb.irq(trigger=Pin.IRQ_FALLING, handler=klingel)

print("n,roh,mV,etag")
n = 0
ende = time.ticks_add(time.ticks_ms(), DAUER_S * 1000)
while time.ticks_diff(ende, time.ticks_ms()) > 0:
    if ABHOLEN == "intb":
        if daten_da or intb.value() == 0:   # zweite Bedingung: falls eine Flanke verpasst wurde
            daten_da = False
            n = fifo_auslesen(n)
        # hier hat der ESP später Zeit für IMU, GPS und WLAN
    elif lesen(STATUS) & 0x800000:      # Polling: EINT gesetzt?
        n = fifo_auslesen(n)
    else:
        time.sleep_ms(10)

# ---- 10. Ende: Chip wieder aus --------------------------------------------------------
schreiben(SW_RST, 0)
print("# fertig: {} Werte in {} s ({}, {} Interrupts)".format(n, DAUER_S, ABHOLEN, klingeln))


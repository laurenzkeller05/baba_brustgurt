# Am LAPTOP (nicht am ESP): CSV von 02_ecg_lesen.py (EKG) oder 03_bioz_lesen.py (BioZ) als Kurve zeichnen.
#   uv run --with matplotlib tests/esp_max30001/zeichnen.py data/esp/cal_test.csv
import csv
import sys

import matplotlib.pyplot as plt

datei = sys.argv[1]
with open(datei, encoding="utf-8-sig") as f:      # utf-8-sig: PowerShell schreibt ein BOM davor
    zeilen = [z for z in csv.DictReader(f) if z["n"][:1].isdigit()]   # Kommentarzeilen (#) überspringen

spalte = list(zeilen[0])[2]                       # "mV" (EKG) oder "ohm" (BioZ)
rate = 64 if spalte == "ohm" else 128             # BioZ 64, EKG 128 Werte pro Sekunde
t = [int(z["n"]) / rate for z in zeilen]
werte = [float(z[spalte]) for z in zeilen]

plt.plot(t, werte, linewidth=0.8)
plt.xlabel("Zeit [s]")
plt.ylabel("EKG [mV]" if spalte == "mV" else "BioZ [Ohm]")
plt.title(datei)
plt.grid(alpha=0.3)
plt.show()

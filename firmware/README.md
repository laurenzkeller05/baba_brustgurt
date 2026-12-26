# firmware: Programm für den ESP

Das eigentliche Programm (bisher in `tests/setup/`). Fragt einmal pro Sekunde IMU, GPS und Akku über I2C ab und gibt die Werte aus.
Der MAX30001 (EKG, BioZ) ist hier noch nicht eingebaut; die getesteten Bausteine dafür liegen in [tests/esp_max30001/](../tests/esp_max30001/).

| Datei | Inhalt |
|---|---|
| `main.py` | Startet beim Einschalten, liest alle Sensoren, überspringt fehlende |
| `config.py` | Alle Pins und I2C-Adressen an einer Stelle |
| `imu.py` | LSM6DSOX (Beschleunigung, Drehrate). Vorlage: `tests/esp_module/imu_lsm6dsox.py` |
| `gps.py` | PA1010D. Vorlage: `tests/esp_module/gps_pa1010d.py` |
| `akku.py` | MAX17048 Akkustand. Vorlage: `tests/esp_module/akku_max17048.py` |

Auf den ESP kopieren (alle Dateien flach ins Wurzelverzeichnis, weil `main.py` sie per `import config` usw. lädt):

```
mpremote connect COM5 cp firmware/config.py firmware/imu.py firmware/gps.py firmware/akku.py firmware/main.py :
```

Achtung: `machine.Pin()` will die GPIO-Nummer, nicht die Beschriftung D0..D10 (Tabelle in `config.py`).

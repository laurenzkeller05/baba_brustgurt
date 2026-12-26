# esp_module: Tests für die I2C-Module und WLAN

Von Cedi. Vorlage für die Klassen in [firmware/](../../firmware/). Alle Module hängen per STEMMA QT an SDA D4 (GPIO5) und SCL D5 (GPIO6).

| Datei | Was | Achtung |
|---|---|---|
| `i2c_scanner.py` | Sucht alle I2C-Geräte, probiert auch vertauschte Pins | Erster Test, wenn ein Modul nicht antwortet |
| `imu_lsm6dsox.py` | Beschleunigung und Drehrate | Adresse 0x6A, manche Boards 0x6B |
| `gps_pa1010d.py` | Position und Zeit | Braucht freien Himmel für einen Fix |
| `akku_max17048.py` | Akkuspannung und Ladestand | Antwortet nur mit angestecktem LiPo am JST-PH |
| `wifi_scan.py` | Listet WLANs in der Nähe | Kommentar oben nennt einen macOS-Port; unter Windows `COM5` o. ä. |

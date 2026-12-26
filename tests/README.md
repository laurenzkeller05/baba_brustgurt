# tests: Einzeltests auf dem ESP

Jede Datei ist ein eigenständiges MicroPython-Skript: einmal starten, Ausgabe lesen. Nichts muss vorher auf den ESP kopiert werden.

```
mpremote connect COM5 run tests/<ordner>/<datei>.py
```

| Ordner | Was |
|---|---|
| [esp_max30001/](esp_max30001/) | MAX30001 auf dem EV-Kit über SPI: Verbindungstest, EKG, BioZ, dazu ein Zeichen-Skript für den Laptop |
| [esp_module/](esp_module/) | I2C-Module (IMU, GPS, Akku), I2C-Scanner, WLAN-Scan |

Den COM-Port zeigt `mpremote connect list`.

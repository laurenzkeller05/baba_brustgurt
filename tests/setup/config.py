# Alle Pins und I2C-Adressen an EINER Stelle.
# Die anderen Dateien holen sich die Werte mit:  import config
# Wichtig: machine.Pin() will die GPIO-Nummer, nicht die Beschriftung D0..D10.

# I2C-Bus: alle STEMMA-QT-Module hängen an denselben zwei Leitungen
I2C_ID = 0
I2C_SDA = 5          # D4
I2C_SCL = 6          # D5
I2C_FREQ = 100_000   # 100 kHz reicht für 1 Messung pro Sekunde

# I2C-Adressen der Sensoren
ADDR_IMU = 0x6A      # LSM6DSOX (manche Boards: 0x6B)
ADDR_GPS = 0x10      # PA1010D
ADDR_AKKU = 0x36     # MAX17048

# Onboard-LED des XIAO ESP32S3: leuchtet, wenn der Pin auf 0 steht
LED_PIN = 21

# Wie oft main.py alle Sensoren abfragt (Sekunden)
INTERVALL_S = 1

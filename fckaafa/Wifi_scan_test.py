# WiFi-Scan-Test für Seeed XIAO ESP32-S3 (MicroPython)
# Ausführen: mpremote connect /dev/cu.usbmodem101 run Wifi_scan_test.py
import network
import time

AUTH = {0: "open", 1: "WEP", 2: "WPA-PSK", 3: "WPA2-PSK", 4: "WPA/WPA2-PSK",
        5: "WPA2-ENT", 6: "WPA3-PSK", 7: "WPA2/WPA3-PSK"}

wlan = network.WLAN(network.STA_IF)
wlan.active(True)
time.sleep(1)

print("Scanne...")
t0 = time.ticks_ms()
nets = wlan.scan()
dt = time.ticks_diff(time.ticks_ms(), t0)

nets.sort(key=lambda n: n[3], reverse=True)  # nach RSSI sortieren
print("{} Netze gefunden in {} ms\n".format(len(nets), dt))
print("{:<32} {:>4} {:>5}  {}".format("SSID", "CH", "RSSI", "Auth"))
print("-" * 56)
for ssid, bssid, ch, rssi, auth, hidden in nets:
    name = ssid.decode("utf-8", "replace") or "<versteckt>"
    print("{:<32} {:>4} {:>5}  {}".format(name, ch, rssi, AUTH.get(auth, auth)))

wlan.active(False)

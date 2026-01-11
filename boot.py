# boot.py
import network
import json
import time
from machine import Pin

# Load config
try:
    with open('config.json', 'r') as f:
        config = json.load(f)
except:
    config = {}

def connect_wifi():
    if 'wifi_ssid' not in config:
        return
    
    sta_if = network.WLAN(network.STA_IF)
    if not sta_if.isconnected():
        print('Connecting to network...')
        sta_if.active(True)
        sta_if.connect(config['wifi_ssid'], config['wifi_pass'])
        max_wait = 10
        while not sta_if.isconnected() and max_wait > 0:
            print('.', end='')
            time.sleep(1)
            max_wait -= 1
    
    if sta_if.isconnected():
        print('\nNetwork config:', sta_if.ifconfig())
    else:
        print('\nWifi connection failed (continuing offline)')

# Setup Pins (Enable power to peripherals if needed)
# Example for some ESP32-S3 boards with VCC control
# power = Pin(XX, Pin.OUT)
# power.value(1)

connect_wifi()
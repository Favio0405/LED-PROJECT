import network, time
from machine import Pin

oe = Pin(1, Pin.OUT)
oe.value(1)   # enable shifter

wlan = network.WLAN(network.STA_IF)
wlan.active(True)
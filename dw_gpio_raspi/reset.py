from gpiozero import LED 
import time

led = LED(27)

led.on()
time.sleep(0.1)
led.off()
time.sleep(0.5)



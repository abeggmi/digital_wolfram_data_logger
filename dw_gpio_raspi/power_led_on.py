from gpiozero import LED 
import time
led = LED(17)

led.on()

print("LED ON")
while 1: 
	time.sleep(60)
	





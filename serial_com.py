import serial
import numpy as np
import matplotlib.pyplot as plt

ser = serial.Serial(
    port='/dev/ttyACM0',
    baudrate = 115200,
    parity = serial.PARITY_EVEN, 
    stopbits = serial.STOPBITS_ONE,
    bytesize = serial.EIGHTBITS
)

ser.isOpen()



data = []

for i in range(1):
    out = ser.read(2048)
    print(out[2047])
    for t in range(500):
        #print(int.from_bytes(out[4*t:4*t+4],'little',signed="True"))
        data.append(int.from_bytes(out[4*t:4*t+4],'little',signed="True"))
        
fig = plt.figure()
plt.plot(data)
plt.show()

ser.close()

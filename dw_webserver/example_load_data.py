
import matplotlib.pyplot as plt
from load_data import ChannelDataContainer
from load_data import load_data

file_path = "/home/isc/temp/240424093003_allChannels.bin"

channelDataContainer, legal_data = load_data(file_path)

fig = plt.figure()
plt.plot(channelDataContainer.dataCH0)
plt.show()


print("legal_data ", legal_data)


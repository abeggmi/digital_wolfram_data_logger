from sensor_config import LoggerConfig
import toml
from load_data import ChannelDataContainer, ChannelData
import time

with open("config.toml", 'r') as f:
    config = toml.load(f)
    
loggerConfig = LoggerConfig(config)

loggerConfig.channels[5].print()


# print("hello world")

filepath = "/home/isc/temp/240508191437_testDIG5.bin"

with open(filepath,"rb") as file:
    data = file.read()

num_bytes = len(data)

channelDataContainer = ChannelDataContainer(loggerConfig.nr_of_channels)


start = time.time()
channelDataContainer.runParsing(data,num_bytes)
stop = time.time()

channelDataContainer.checkLegality()

print(channelDataContainer.channels[18].data)


print(stop-start)

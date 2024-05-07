from sensor_config import LoggerConfig
import toml

with open("config.toml", 'r') as f:
    config = toml.load(f)
    
loggerConfig = LoggerConfig(config)

loggerConfig.channels[5].print()


print("hello world")
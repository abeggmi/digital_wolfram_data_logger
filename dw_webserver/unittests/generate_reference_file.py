
import sys
import os

import toml
import json

import pandas as pd

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))
from DW_Controller.load_data import ChannelDataContainer
from DW_Controller.logger_config import LoggerConfig
from DW_Model.dw_session_controller import DWSessionController

if __name__ == '__main__':
    with open('config/local_config.json') as local_configuration:
        config_data = json.load(local_configuration)
        channel_config = config_data['channel_configuration']
        specification = config_data['specification']
        upload_folder = config_data['upload_folder']
        technical_config = config_data['technical_configuration']

    # load configuration
    with open(channel_config, 'r') as f:
        config = toml.load(f)

    with open(specification, 'r') as f:
        spec = toml.load(f)

    with open(technical_config, 'r') as f:
        tech = toml.load(f)

    
    # create model
    model = DWSessionController(config, spec, tech)
    loggerConfig = LoggerConfig(config)
    channel_data = ChannelDataContainer(30)

    for file_name in os.listdir(upload_folder):
        if str(file_name).endswith('.bin'):
            print("Converting: ", file_name)

            file_path = upload_folder + file_name
            out_file_name = file_name.replace('.bin', '.csv')

            # load data
            with open(file_path,"rb") as file:
                data = file.read()
            num_bytes = len(data)
            
            channel_data.runParsing(data, num_bytes)
            
            for ch in loggerConfig.channels:
                channel_data.channels[ch.channel_index].scaleChannel(ch.scale,ch.offset)
            
            nr_of_chunks = len(channel_data.channels[2].data)//1000

            condition_dict = {}
            for i in range(nr_of_chunks):
                condition = model.evaluateData(channel_data.channels[2].data[i*1000:i*1000+1000],channel_data.channels[3].data[i*1000:i*1000+1000],channel_data.channels[4].data[i*10:i*10+10],channel_data.channels[7].data[i*10:i*10+10])
                if i == 0:
                    condition_dict['chunk'] = [1]
                    for k,v in condition.items():
                        condition_dict[k] = [v]
                else:
                    condition_dict['chunk'].append(i)
                    for k,v in condition.items():
                        condition_dict[k].append(v)

            df = pd.DataFrame.from_dict(condition_dict)
            filename = "./test/Test_Reference/" + out_file_name
            df.to_csv(filename)

            model.reset()
            channel_data.resetBuffers()
    
# Digital Wolfram Datalogger

* Python Webserver to publish measurment data in realtime. 
* Data Streaming Application in C: Reception of Measurement Data from STM32 over Serial Port

## Requirements

* Python (for Webserver)
* GCC (for Stream Data Application)

## Installation and Use of Webserver 

* Clone Repo `git clone --recurse-submodules https://github.zhaw.ch/abem/digital_wolfram_data_logger.git`
* Navigate inside folder `cd digital_wolfram_data_logger`
* Create python environment `python -m venv venv`
* Activate python enviornment `.\venv\Scripts\activate` (On Windows)
* Install requirements `pip install -r requirements.txt`
* Start Application `python .\dw_webserver\app.py --replay_folder_path E:/temp/example_data/`


## ToDo's
* Data Transmission Protocol from Webserver to Client according to File Save
* Latency of Plotting
* Remove Hardcoded Parts


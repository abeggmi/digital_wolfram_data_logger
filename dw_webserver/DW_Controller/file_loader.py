import numpy as np
from numba import njit
from DW_Controller.load_data import ChannelDataContainer, parse_spectrum

class FileBuffer():

    @staticmethod
    @njit
    def parseArray(data,nr_of_values):
        result = np.zeros(nr_of_values, dtype=np.int16)
        for i in range(nr_of_values):
            byte1 = data[2*i]
            byte2 = data[2*i + 1]
            value = (byte2 << 8) | byte1
            if value & 0x8000:
                value -= 65536
                
            result[i] = value
        
        return result
    
    @staticmethod
    def bytes_to_int(data, i):
        # Extract two bytes from the data starting at index i
        byte1 = data[i]
        byte2 = data[i + 1]

        # Convert bytes to an integer, considering little-endian order
        value = (byte2 << 8) | byte1

        # If the number is signed and the most significant bit is set, convert to negative
        if value & 0x8000:  # Check if the highest bit is set for a signed 16-bit integer
            value -= 65536

        return value

    def __init__(self):
        self.file = ''
        self.file_pointer = None
        self.loading_done = False
        self.interval_indices = [0, 0]
        self.interval_timestamps = [0, 0]

    def reset(self):
        self.file = ''
        if self.file_pointer is not None:
            self.file_pointer.close()
        self.file_pointer = None
        self.interval_indices = [0, 0]
        self.interval_timestamps = [0, 0]
        self.channel_container.resetBuffers()

    def restart_file_load(self):
        self.set_file(self.file)

    def set_channel_container(self, channel_container: ChannelDataContainer):
        self.channel_container = channel_container
    
    def get_channel_container(self) -> ChannelDataContainer:
        return self.channel_container

    def set_file(self, file: str):
        if file != self.file:
            self.interval_indices = [0, 0]
            self.interval_timestamps = [0, 0]
            self.file = file
            if self.file_pointer is not None:
                self.file_pointer.close()
            self.file_pointer = open(file, 'rb')
            self.loading_done = False

    def load_segment(self, interval_start: int=None, interval_end: int=None, timestamp_start: int=None, timestamp_end: int=None, relative_time: bool=False):
        """
        Read an interval between boundaries defined by either timestamps of byte indices.
        Starts reading at the higher of interval_start and timestamp_start and reads until the lower of interval_end and timestamp_end.
        If none of the borders for the interval are set, that limit is not applied.
        """
        #self.channel_container.resetBuffers()
        start_at_zero = True
        if (interval_start is None and timestamp_start is None):
            interval_start = 0
            timestamp_start = -np.inf
        elif interval_start is None:
            interval_start = -np.inf
        elif timestamp_start is None:
            timestamp_start = -np.inf
            start_at_zero = False
        else:
            start_at_zero = False
        
        if (interval_end is None and timestamp_end is None):
            interval_end = np.inf
            timestamp_end = np.inf
        elif interval_end is None:
            interval_end = np.inf
        elif timestamp_end is None:
            timestamp_end = np.inf

        if start_at_zero:
            print("Start reading segment at 0")
            index = 0
        else:
            index = interval_start

        if self.validate_start(index):
            reading = True
            storing = False
            while reading:
                
                if not storing:
                    self.interval_indices[0] = index
                else:
                    self.interval_indices[1] = index


                channel = self.file_pointer.read(1)
                if channel == b'':  # EOF
                    print("Stop reading, EOF encountered")
                    reading = False
                    self.loading_done = True
                else:
                    channel = int.from_bytes(channel)

                    if channel==17:
                        channel = 28

                    if channel == 100:
                        channel = 29

                    data = self.file_pointer.read(2)
                    nr_of_values = self.bytes_to_int(data,0)
                    index += 3
                        
                    timestamp = int.from_bytes(self.file_pointer.read(4), byteorder='little', signed=False)
                    index += 4

                    if channel <= 16 or channel == 28:
                        nr_of_bytes = nr_of_values * 2  # float values instead of int
                    else:
                        nr_of_bytes = nr_of_values
                    
                    if channel <= 16 or channel in [28, 29]:
                        channel_data = self.file_pointer.read(nr_of_bytes)

                    if channel == 0:
                        if relative_time and timestamp_start <= 0:
                            timestamp_end = timestamp_end + timestamp
                            relative_time = False
                        if interval_start <= index <= interval_end and timestamp_start <= timestamp <= timestamp_end:
                            storing = True
                            sync_timestamp = timestamp
                        else:
                            if index > interval_end or timestamp > timestamp_end:
                                storing = False
                                reading = False

                    if storing:
                        if channel == 29:
                            spectrum_data = parse_spectrum(channel_data)
                            self.channel_container.channels[channel].appendData(spectrum_data['spectrum'])
                            self.channel_container.channels[channel].appendTimestamp(spectrum_data['timestamp'])
                            self.channel_container.channels[channel].appendSyncTimestamp(sync_timestamp)
                            self.channel_container.channel_num_values[channel] = nr_of_values

                        elif channel < 16:
                            self.channel_container.channels[channel].appendData(self.parseArray(channel_data, nr_of_values))
                            self.channel_container.channels[channel].appendTimestamp(timestamp)
                            self.channel_container.timestamps[channel].append(timestamp)
                            self.channel_container.channel_num_values[channel] = nr_of_values

                        elif channel == 16:
                            for i in range(16,16+12):
                                self.channel_container.channels[i].appendTimestamp(timestamp)
                                self.channel_container.timestamps[i].append(timestamp)
                                self.channel_container.channel_num_values[i]=nr_of_values
                            # parse digital data
                            data_reshaped = np.zeros((12, nr_of_values))
                            for i in range(nr_of_values):
                                lower_byte = channel_data[2*i]
                                upper_byte = channel_data[1]
                                for j in range(16,16+12):
                                    if ((j-16)<8):
                                        data_reshaped[j-16][i] = (lower_byte>>(j-16))&0b1
                                    else:
                                        data_reshaped[j-16][i] = (upper_byte>>(j-16-8))&0b1
                            for j in range(16,16+12):
                                self.channel_container.channels[j].appendData(data_reshaped[j-16])
                            
                        elif channel == 28:
                            result=self.parseArray(channel_data, nr_of_values)
                            self.channel_container.channels[channel].appendData(result)
                            self.channel_container.channels[channel].appendTimestamp(timestamp)
                            self.channel_container.channel_num_values[channel] = nr_of_values

                    index += nr_of_bytes
        else:
            print("validation failed")
        return self.interval_indices



    def validate_start(self, file_index: int):
        try:
            self.file_pointer.seek(file_index)
            channel = self.file_pointer.read(1)

            if channel == b'':  # EOF
                print("Empty segment")
                return False
            else:
                channel = int.from_bytes(channel)

            if channel in range(len(self.channel_container.channels) - 1) or channel == 100:
                data = self.file_pointer.read(2)
                nr_of_values = self.bytes_to_int(data,0)

                if nr_of_values > 0:
                    self.file_pointer.seek(file_index)
                    return True
            else:
                print(f"Failed validation, channel {channel} is unknown.")
            
            print("starting value")
            return False
        except Exception as e:
            print("Exception in parsing row: ", e)
            return False


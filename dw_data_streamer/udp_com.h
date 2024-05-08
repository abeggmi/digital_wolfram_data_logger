// udp_com.h
#ifndef UDP_COM_H
#define UDP_COM_H

void *udpThread(void *arg);
extern uint8_t udp_thread_running;
extern uint8_t serial_thread_running;
extern uint8_t file_thread_running;

extern int16_t current_data[NR_OF_BLOCKS*VALUES_PER_BLOCK];
extern int16_t voltage_data[NR_OF_BLOCKS*VALUES_PER_BLOCK];
extern uint32_t timestamp_data[NR_OF_BLOCKS*VALUES_PER_BLOCK];

extern uint32_t block_index_0;
extern uint32_t block_index_1;
extern struct channelData* channelDataArray[17];

#endif
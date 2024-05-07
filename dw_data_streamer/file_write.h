// serial_com.h
#ifndef FILE_WRITE_H
#define FILE_WRITE_H

#include "struct_def.h"
void *fileThread(void *argument);
extern uint8_t ring_buffer_0[RING_BUFFER_SIZE_0];
extern uint32_t write_index_0;
extern uint32_t read_index_0;
extern pthread_mutex_t index_mutex_0;

extern uint8_t ring_buffer_1[RING_BUFFER_SIZE_1];
extern uint32_t write_index_1;
extern uint32_t read_index_1;
extern pthread_mutex_t index_mutex_1;

extern uint8_t file_thread_running;
extern uint8_t serial_thread_running;


extern int16_t current_data[NR_OF_BLOCKS*VALUES_PER_BLOCK];
extern int16_t voltage_data[NR_OF_BLOCKS*VALUES_PER_BLOCK];
extern uint32_t timestamp_data[NR_OF_BLOCKS*VALUES_PER_BLOCK];
extern uint32_t block_index_0;
extern uint32_t block_index_1;

extern struct channelData* channelDataArray[16];

#endif
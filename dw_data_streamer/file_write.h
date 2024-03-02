// serial_com.h
#ifndef FILE_WRITE_H
#define FILE_WRITE_H

#include "struct_def.h"
void *fileThread(void *argument);
extern uint8_t ring_buffer[RING_BUFFER_SIZE];
extern uint32_t write_index;
extern uint32_t read_index;
extern uint8_t file_thread_running;
extern uint8_t serial_thread_running;
extern pthread_mutex_t index_mutex;

extern int16_t current_data[NR_OF_BLOCKS*VALUES_PER_BLOCK];
extern int16_t voltage_data[NR_OF_BLOCKS*VALUES_PER_BLOCK];
extern uint32_t timestamp_data[NR_OF_BLOCKS*VALUES_PER_BLOCK];
extern uint32_t block_index;

extern struct channelData* channelDataArray[8];

#endif
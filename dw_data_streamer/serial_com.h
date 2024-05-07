// serial_com.h
#ifndef SERIAL_COM_H
#define SERIAL_COM_H

void *serialThread(void *arguments);
extern uint8_t ring_buffer_0[RING_BUFFER_SIZE_0];
extern uint32_t write_index_0;
extern uint32_t read_index_0;
extern pthread_mutex_t index_mutex_0;
extern uint8_t serial_thread_running;
extern uint8_t file_thread_running;

extern uint8_t ring_buffer_1[RING_BUFFER_SIZE_1];
extern uint32_t write_index_1;
extern uint32_t read_index_1;
extern pthread_mutex_t index_mutex_1;

#endif
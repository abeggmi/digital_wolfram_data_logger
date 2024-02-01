// serial_com.h
#ifndef SERIAL_COM_H
#define SERIAL_COM_H

void *serialThread(void *arg);
extern uint8_t ring_buffer[RING_BUFFER_SIZE];
extern uint32_t write_index;
extern uint32_t read_index;
extern uint8_t serial_thread_running;
extern uint8_t file_thread_running;
extern pthread_mutex_t index_mutex;

#endif
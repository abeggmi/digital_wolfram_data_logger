#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <fcntl.h>
#include <unistd.h>
#include <termios.h>
#include <stdio.h>
#include <stdint.h>
#include <pthread.h>
#include <sys/time.h>
#include <signal.h>

#include "config.h"
#include "serial_com.h"
#include "file_write.h"

// global buffers
uint8_t ring_buffer[RING_BUFFER_SIZE];
uint32_t write_index = 0;
uint32_t read_index = 0;

// serial thread global variables
uint8_t serial_thread_running = 0;
pthread_t serial_thread;

// file thread global variables
uint8_t file_thread_running = 0;
pthread_t file_thread;

// pthread mutext for read write index 
pthread_mutex_t index_mutex;
pthread_mutex_t index_mutex_st;

// measurement container
int16_t current_data[NR_OF_BLOCKS*VALUES_PER_BLOCK];
int16_t voltage_data[NR_OF_BLOCKS*VALUES_PER_BLOCK];
uint32_t timestamp_data[NR_OF_BLOCKS*VALUES_PER_BLOCK];
uint32_t block_index = 0;


// flag to exit main function
uint8_t exit_requested=0;

void signal_handler(int signo){
    if (signo ==SIGINT){
        exit_requested = 1;
    }
}

void startSerialCommunication(){
    serial_thread_running = 1;
    if (pthread_create(&serial_thread,NULL,serialThread,NULL)!=0){
        perror("Error creating serial thread");
        exit(EXIT_FAILURE);
    }
}

void stopSerialCommunication(){
    serial_thread_running = 0;
    if (pthread_join(serial_thread,NULL)!=0){
        perror("Error joingin serial thread");
        exit(EXIT_FAILURE);
    }
}

void startFileWrite(char *filename){
    file_thread_running = 1;
    if (pthread_create(&file_thread,NULL,fileThread,(void*)filename)!=0){
        perror("Error creating serial thread");
        exit(EXIT_FAILURE);
    }
}

void stopFileWrite(){
    file_thread_running = 0;
    if (pthread_join(file_thread,NULL)!=0){
        perror("Error joingin serial thread");
        exit(EXIT_FAILURE);
    }
}

int main(){



    // start file write
    startFileWrite("mirjama");

    // start serial thread
    startSerialCommunication();

    // configure exit of main programm
    signal(SIGINT,signal_handler);

    while(!exit_requested){
        //printf("Hello from main thread.\n");
    }

    //stop serial Communication
    stopSerialCommunication();

    // stop file write
    stopFileWrite();

    printf("bye from main programm\n");

    return 0;

}

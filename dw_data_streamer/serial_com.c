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
#include "struct_def.h"

#include"config.h"
#include "serial_com.h"

/* Function: open_serial_port
* ---------------------------------------------------------------
* - opens and configures serial port /dev/ttyACM0
* - is called in serialThread initially
*/
int open_serial_port(char* device){
    int fd;

   

    fd = open(device,O_RDWR|O_NOCTTY|O_NDELAY);

    if (fd ==-1){
        perror("open port: Unable to open port\n");
        serial_thread_running=0;
    }else{
        fcntl(fd, F_SETFL, FNDELAY);
        struct termios options;
        tcgetattr(fd,&options);

        // set baud rate to 38400
        cfsetispeed(&options, B38400);
        cfsetospeed(&options,B38400);

        // Configure Port
        options.c_cflag |= (CLOCAL|CREAD);
        options.c_cflag &= ~PARENB;
        options.c_cflag &= ~CSTOPB;
        options.c_cflag &= ~CSIZE;
        options.c_cflag |=CS8;
        options.c_cflag &= ~CRTSCTS;
        options.c_iflag = 0;
        options.c_lflag &= ~(ICANON|ECHO|ECHOE|ISIG);
        options.c_oflag&=~OPOST;
        tcsetattr(fd, TCSAFLUSH, &options);
    }

    return fd;
}
/* Function: *serialThread
* ---------------------------------------------------------------
* - reads bytes from serial port and writes data to global ring buffer
* - this thread should have highest priority
*/
void *serialThread(void *arguments){

    

    char* device = ((struct argsSerialThread*)arguments)->device;
    int device_nr = ((struct argsSerialThread*)arguments)->device_nr;

    // printf("Start Serial Thread device %i\n",device_nr);

    uint8_t* ring_buffer;
    pthread_mutex_t* index_mutex;
    int* write_index;
    uint32_t ring_buffer_size;
    uint32_t u_sleep = 0;

    if (device_nr ==0){
        ring_buffer = ring_buffer_0;
        index_mutex = &index_mutex_0;
        write_index = &write_index_0;
        ring_buffer_size = RING_BUFFER_SIZE_0;
        u_sleep = 5000;
    }else if (device_nr ==1){
        ring_buffer = ring_buffer_1;
        index_mutex = &index_mutex_1;
        write_index = &write_index_1;
        ring_buffer_size = RING_BUFFER_SIZE_1;
        u_sleep = 5000;
    }


    // char* device = "/dev/ttyACM0";

    // open serial port
    int serial_fd = open_serial_port(device);

    // local receive buffer
    uint8_t serial_buffer[512];

    // while serial thread running --> receive data
    while(serial_thread_running){
        
        //printf("hello from serial thread.\n");
        pthread_mutex_lock(index_mutex);
        int n = read(serial_fd,serial_buffer,sizeof(serial_buffer));
        if (n==-1){
            // printf("leerer lauf serial com device %i\n", device_nr);
        }
        // printf("serial thread device %i, bytes received: %i\n", device_nr, n);
        for (int i = 0;i<n;i++){
            if (!((*write_index)<ring_buffer_size)){
                *write_index = 0;
                //serial_thread_running = 0;
                //file_thread_running = 0;
            }
            ring_buffer[*write_index]=serial_buffer[i];
            *write_index+=1;
        }
    
        //printf("st: bytes received: %d, write_index: %u\n",n,write_index);
        if (!(*write_index<ring_buffer_size))*write_index=0; // safety first

        pthread_mutex_unlock(index_mutex);
        if (n==-1){
            usleep(u_sleep);
        }

        usleep(1000);
        
    }

    // close serial port
    close(serial_fd);

    printf("bye from serial thread device: %i.\n",device_nr);
    // thread exit
    pthread_exit(NULL);
}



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

#include"config.h"
#include "serial_com.h"

/* Function: open_serial_port
* ---------------------------------------------------------------
* - opens and configures serial port /dev/ttyACM0
* - is called in serialThread initially
*/
int open_serial_port(void){
    int fd;

    fd = open("/dev/ttyACM0",O_RDWR|O_NOCTTY|O_NDELAY);

    if (fd ==-1){
        perror("open port: Unable to open port /dev/ttyACM0");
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
void *serialThread(void *arg){

    // open serial port
    int serial_fd = open_serial_port();

    // local receive buffer
    uint8_t serial_buffer[512];

    // while serial thread running --> receive data
    while(serial_thread_running){
        //printf("hello from serial thread.\n");
        pthread_mutex_lock(&index_mutex);
        int n = read(serial_fd,serial_buffer,sizeof(serial_buffer));
        
        for (int i = 0;i<n;i++){
            if (!(write_index<RING_BUFFER_SIZE)){
                write_index = 0;
                //serial_thread_running = 0;
                //file_thread_running = 0;
            }
            ring_buffer[write_index]=serial_buffer[i];
            write_index+=1;
        }
    
        //printf("st: bytes received: %d, write_index: %u\n",n,write_index);
        if (!(write_index<RING_BUFFER_SIZE))write_index=0; // safety first

        pthread_mutex_unlock(&index_mutex);
        usleep(1000);
    }

    // close serial port
    close(serial_fd);

    printf("bye from serial thread.\n");
    // thread exit
    pthread_exit(NULL);
}



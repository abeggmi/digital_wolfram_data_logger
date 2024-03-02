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
#include <sys/socket.h>
#include <arpa/inet.h>

#include "config.h"
#include "serial_com.h"
#include "file_write.h"
#include "udp_com.h"
#include "struct_def.h"

struct channelData* createChannelData(void){
    struct channelData* chData = (struct channelData*)malloc(sizeof(struct channelData));

    if (chData!=NULL){
        chData->write_index=0;
        chData->read_index=0;
    }

    return chData;

}

void destroyChannelData(struct channelData* obj){
    if (obj!=NULL){
        free(obj);
    }
}



// global buffers
uint8_t ring_buffer[RING_BUFFER_SIZE];
uint32_t write_index = 0;
uint32_t read_index = 0;


// global structs for channel data
struct channelData* dataCH0;
struct channelData* dataCH1;
struct channelData* dataCH2;
struct channelData* dataCH3;
struct channelData* dataCH4;
struct channelData* dataCH5;
struct channelData* dataCH6;
struct channelData* dataCH7;

struct channelData* channelDataArray[8];


// serial thread global variables
uint8_t serial_thread_running = 0;
pthread_t serial_thread;

// file thread global variables
uint8_t file_thread_running = 0;
pthread_t file_thread;

// udp thread global variables
uint8_t udp_thread_running = 0;
pthread_t udp_thread;

// udp receive thread global variables
uint8_t udp_receive_thread_running = 0;
pthread_t udp_receive_thread;

// pthread mutext for read write index 
pthread_mutex_t index_mutex;
pthread_mutex_t index_mutex_st;

// measurement container
int16_t current_data[NR_OF_BLOCKS*VALUES_PER_BLOCK];
int16_t voltage_data[NR_OF_BLOCKS*VALUES_PER_BLOCK];
uint32_t timestamp_data[NR_OF_BLOCKS*VALUES_PER_BLOCK];
uint32_t block_index = 0;


// flag to exit main function and main control variable measurement running
uint8_t exit_requested=0;
uint8_t measurement_running = 0;

// function declaration
void *udpReceiveThread(void *arg);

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

void startUDPCommunication(){
    udp_thread_running=1;
    if (pthread_create(&udp_thread,NULL,udpThread,NULL)!=0){
        perror("Error creating udp thread");
        exit(EXIT_FAILURE);
    }
}

void stopUDPCommunication(){
    udp_thread_running=0;
    if (pthread_join(udp_thread,NULL)!=0){
        perror("Error joingin udp thread");
        exit(EXIT_FAILURE);
    }
}


void startUDPReceiveCommunication(){
    udp_receive_thread_running=1;
    if (pthread_create(&udp_receive_thread,NULL,udpReceiveThread,NULL)!=0){
        perror("Error creating udp thread");
        exit(EXIT_FAILURE);
    }
}

void stopUDPReceiveCommunication(){
    udp_receive_thread_running=0;
    if (pthread_join(udp_receive_thread,NULL)!=0){
        perror("Error joingin udp thread");
        exit(EXIT_FAILURE);
    }
}




void *udpReceiveThread(void *arg){

    // setup communication
    int sockfd;
    struct sockaddr_in server_addr, client_addr;
    socklen_t addr_len = sizeof(server_addr);
    measurement_running = 0;
    char *filename;

    

    char buffer[BUFFER_SIZE_UDP_RECEIVE];

    if ((sockfd=socket(AF_INET,SOCK_DGRAM,0))==-1){
        perror("Sockjet creation failed.");
        exit(EXIT_FAILURE);

    }

     // non blocking reception option for socket
    int flags = fcntl(sockfd, F_GETFL);
    flags |= O_NONBLOCK;
    fcntl(sockfd, F_SETFL, flags);




    memset(&server_addr,0, sizeof(server_addr));
    server_addr.sin_family = AF_INET;
    server_addr.sin_addr.s_addr = INADDR_ANY;
    server_addr.sin_port = htons(PORT_UDP_RECEIVE);

   



    if (bind(sockfd, (const struct sockaddr*) &server_addr, sizeof(server_addr))==-1){
        perror("Bind failed.\n");
        close(sockfd);
        exit(EXIT_FAILURE);
        udp_receive_thread_running = 0;
    }


    printf("Hello from UDP receive thread.\n");

    while(udp_receive_thread_running){

        ssize_t received_bytes = recvfrom(sockfd, buffer, BUFFER_SIZE_UDP_RECEIVE,0,(struct sockaddr*)&client_addr,&addr_len);
        // if (received_bytes ==-1){
        //     perror("Receive failed.");
        //     udp_receive_thread_running = 0;
        //     close(sockfd);
        //     exit(EXIT_FAILURE);
        // }


        

        if (received_bytes>0){
            if (buffer[0]=='s' && buffer[1]=='t' && buffer[2]=='a' && buffer[3]=='r' && buffer[4]=='t'){
                if (measurement_running ==0){
                    printf("===================================================\n");
                    printf("start measurement\n");

                    // extract filename and add timestamp to it
                    filename = buffer+5;

                    // start file write
                    startFileWrite(filename);

                    // start serial thread
                    startSerialCommunication();

                    // start udp thread
                    startUDPCommunication();

                    measurement_running = 1;
                }else{
                    printf("measurement already running\n");
                }
            }else if (buffer[0]=='s' && buffer[1]=='t' && buffer[2]=='o' && buffer[3]=='p'){
                if (measurement_running ==1){
                    
                    // stop udp thread
                    stopUDPCommunication();

                    //stop serial Communication
                    stopSerialCommunication();

                    // stop file write
                    stopFileWrite();


                    measurement_running = 0;
                    block_index = 0;
                    write_index = 0;
                    read_index = 0;
                    

                    printf("stop measurement\n");
                    printf("===================================================\n");

                }else{
                    printf("no measurement running to stop.\n");
                }

            }
        }

        usleep(50000);
    }// while(udp_receive_thread_running)

    if (measurement_running ==1){
                
        // stop udp thread
        stopUDPCommunication();

        //stop serial Communication
        stopSerialCommunication();

        // stop file write
        stopFileWrite();


        measurement_running = 0;
        

        printf("stop measurement\n");
        printf("===================================================\n");
    }

    close(sockfd);
    printf("Bye from udp receive thread.\n");
    pthread_exit(NULL);



}

int main(){

    dataCH0 = createChannelData();
    dataCH1 = createChannelData();
    dataCH2 = createChannelData();
    dataCH3 = createChannelData();
    dataCH4 = createChannelData();
    dataCH5 = createChannelData();
    dataCH6 = createChannelData();
    dataCH7 = createChannelData();

    channelDataArray[0]=dataCH0;
    channelDataArray[1]=dataCH1;
    channelDataArray[2]=dataCH2;
    channelDataArray[3]=dataCH3;
    channelDataArray[4]=dataCH4;
    channelDataArray[5]=dataCH5;
    channelDataArray[6]=dataCH6;
    channelDataArray[7]=dataCH7;


    



    

    // configure exit of main programm
    signal(SIGINT,signal_handler);

    // start UDP Receive
    //startUDPReceiveCommunication();

    // DEBUG
    printf("===================================================\n");
    printf("start measurement\n");

    // extract filename and add timestamp to it
    char* filename = "dummy";

    // start file write
    startFileWrite(filename);

    // start serial thread
    startSerialCommunication();

    // start udp thread
    //startUDPCommunication();



    while(!exit_requested){
        //printf("Hello from main thread.\n");
    }

    // stop udp thread
    //stopUDPCommunication();

    //stop serial Communication
    stopSerialCommunication();

    // stop file write
    stopFileWrite();

    // stop UDP Receive
    //stopUDPReceiveCommunication();

    destroyChannelData(dataCH0);
    destroyChannelData(dataCH1);
    destroyChannelData(dataCH2);
    destroyChannelData(dataCH3);
    destroyChannelData(dataCH4);
    destroyChannelData(dataCH5);
    destroyChannelData(dataCH6);
    destroyChannelData(dataCH7);



    printf("Bye from main programm\n");

    return 0;

}

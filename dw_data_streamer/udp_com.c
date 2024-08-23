#include <stdio.h>
#include <stdlib.h>
#include <fcntl.h>
#include <unistd.h>
#include <stdint.h>
#include <pthread.h>
#include <sys/socket.h>
#include <arpa/inet.h>
#include <string.h>

#include "config.h"
#include "udp_com.h"
#include "struct_def.h"

/* Function: sendDataDevice()
* ---------------------------------------------------------------
* - as soon as new data is ready (block index > block index udp) 
*   data is send via udp (downsampled by factor 4)
*/

void writeSendBuffer(uint8_t device,uint32_t* block_index_udp,uint32_t* block_index, uint8_t* buffer, uint32_t* buffer_index){
    int distance = 0;
    uint8_t channel_offset = 0;
    uint8_t nr_of_channels_per_device = 9;
    if (device ==1){
        channel_offset=8;
        nr_of_channels_per_device=9;
    }
    

    for (uint8_t i = 0+channel_offset;i<(nr_of_channels_per_device+channel_offset);i++){

        if (device ==0 && i==8){ // oxygen channel 
            i =17;
        }

        uint32_t write_index_channel = channelDataArray[i]->write_index;
        uint32_t read_index_channel = channelDataArray[i]->read_index;
        uint16_t values_per_block_channel = channelDataArray[i]->values_per_block;
        uint16_t distance_channel_index;
        if (write_index_channel>=read_index_channel){
            distance_channel_index = write_index_channel-read_index_channel;
        }else{
            distance_channel_index = NR_OF_BLOCKS*VALUES_PER_BLOCK-read_index_channel+write_index_channel;
        }

        if (distance_channel_index>=values_per_block_channel && distance_channel_index>0){

            // printf("channel index %d\n: ",i);
            // fill buffer with channel information
            memcpy(&buffer[*buffer_index],&i,sizeof(uint8_t));
            *buffer_index+=1;
            // number of values that follow
            memcpy(&buffer[*buffer_index],&values_per_block_channel,sizeof(uint16_t));
            *buffer_index+=2;
            // printf("values per block %d\n: ",values_per_block_channel);

            // timestamp
            if (!(read_index_channel<(NR_OF_BLOCKS*VALUES_PER_BLOCK)))read_index_channel=0;
            memcpy(&buffer[*buffer_index], &(channelDataArray[i]->timestamps[read_index_channel]), sizeof(uint32_t));
            *buffer_index+=4;
            // printf("channel %d, timestamp %d\n: ",i,channelDataArray[i]->timestamps[read_index_channel]);

            // write values
            for (int k = 0;k<values_per_block_channel;k++){
                if (!(read_index_channel<(NR_OF_BLOCKS*VALUES_PER_BLOCK)))read_index_channel=0;
                memcpy(&buffer[*buffer_index],&(channelDataArray[i]->data[read_index_channel]),sizeof(int16_t));
                read_index_channel+=1;
                *buffer_index+=2;
            }
            // printf("buffer index %u \n", *buffer_index);
        }

        if (!(read_index_channel<(NR_OF_BLOCKS*VALUES_PER_BLOCK)))read_index_channel=0;
        channelDataArray[i]->read_index = read_index_channel;
        

    }



    *block_index_udp+=1;


}

/* Function: *udpThread
* ---------------------------------------------------------------
* - as soon as new data is ready (block index > block index udp) 
*   data is send via udp (downsampled by factor 4)
*/

void *udpThread(void* arg){

    printf("Hello from UDP thread\n");


    // local variables
    uint32_t block_index_udp_0 = 0;
    uint32_t block_index_udp_1 = 0;
    pthread_mutex_t udp_mutex;
    int distance_0 = 0;
    int distance_1 = 0;
    struct sockaddr_in server_addr;
    int distance = 0; 

     // initialize udp communication
    int socket_desc_udp_send = socket(AF_INET,SOCK_DGRAM,IPPROTO_UDP);

    if (socket_desc_udp_send<0){
        printf("Error while creating udp socket\n");
        exit(EXIT_FAILURE);
    }


    // Set port and IP
    server_addr.sin_family = AF_INET;
    server_addr.sin_port = htons(5006);
    server_addr.sin_addr.s_addr = INADDR_ANY;

    float floatArray[UDP_SEND_BLOCK];
    char send_buffer[9000]; //8271+11 = 8282 
    uint32_t buffer_index;
    float float_value = 0.0f;
    while (udp_thread_running){

        // clock_t start = clock();
        uint32_t buffer_index = 0;

        for (int i = 0;i<12000;i++){
            send_buffer[i]=0;
        }

        // pthread_mutex_lock(&udp_mutex);
        // check if both devices have one block ready --> if yes --> send data

        // check if both udp block indices are smaller than nr_of_blocks
        if (!(block_index_udp_0<NR_OF_BLOCKS))block_index_udp_0= 0;
        if (!(block_index_udp_1<NR_OF_BLOCKS))block_index_udp_1= 0;

        // get distance of device 0
        if (block_index_0>=block_index_udp_0){ 
            distance_0 = block_index_0-block_index_udp_0;
        }else{
            distance_0 = NR_OF_BLOCKS-block_index_udp_0+block_index_0;
        }

        // get distance of device 1
        if (block_index_1>=block_index_udp_1){ 
            distance_1 = block_index_1-block_index_udp_1;
        }else{
            distance_1 = NR_OF_BLOCKS-block_index_udp_1+block_index_1;
        }

        // pthread_mutex_unlock(&udp_mutex);

        if (distance_1>=1 && distance_1<NR_OF_BLOCKS/2 && distance_0>=1 && distance_0<NR_OF_BLOCKS/2){
            // printf("========Start write Send Buffer================\n");
            // write send Buffer device 0
            writeSendBuffer(0,&block_index_udp_0, &block_index_0, send_buffer, &buffer_index);
            // printf("buffer index after first write %i\n", buffer_index);

            // write send Buffer device 1
            writeSendBuffer(1,&block_index_udp_1, &block_index_1, send_buffer, &buffer_index);

            // printf("buffer index after second write %i\n", buffer_index);
            // send data
            if (sendto(socket_desc_udp_send,send_buffer, 8282,0,(struct sockaddr*)&server_addr,sizeof(server_addr))==-1){
                perror("Error in sending data.");
                close(socket_desc_udp_send);
                udp_thread_running = 0;
            }

            // printf("========Start write Send Buffer================\n");

        }else if (distance_1>=2 || distance_0>=2){
            printf("UDP is overwhelmed distance device 0: %d ,distance device 1; %d.\n", distance_0, distance_1);
        }

        

        if (distance_0==0 && distance_1){
            // printf("UDP leerlauf\n");
            // usleep(10000);
        }

        usleep(10000);

        

        // clock_t end = clock();
        // double time_taken = ((double)(end - start)) / CLOCKS_PER_SEC;
        // printf("time taken udp thread: %f\n", time_taken);

        // // send device 0
        // sendDataDevice(0,&block_index_udp_0,&block_index_0,buffer,socket_desc_udp_send,&server_addr, &buffer_index);

        // // reset buffer
        // for (int i = 0;i<6000;i++){
        //     buffer[i]=0;
        // }


        // // send device 1
        // sendDataDevice(1,&block_index_udp_1,&block_index_1,buffer,socket_desc_udp_send,&server_addr, &buffer_index);
        
        // for (int i = 0;i<6000;i++){
        //     buffer[i]=0;
        // }

        // printf("buffer_index %i", buffer_index);

        

    }// while(1)
    close(socket_desc_udp_send);
    printf("bye from udp send thread.\n");
    pthread_exit(NULL);
}


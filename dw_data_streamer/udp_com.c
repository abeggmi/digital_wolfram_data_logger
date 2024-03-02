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

/* Function: *udpThread
* ---------------------------------------------------------------
* - as soon as new data is ready (block index > block index udp) 
*   data is send via udp (downsampled by factor 4)
*/

void *udpThread(void* arg){

    printf("Hello from UDP thread\n");


    // local variables
    uint32_t block_index_udp = 0;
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
    char buffer[12000];
    uint32_t buffer_index;
    float float_value = 0.0f;
    while (udp_thread_running){
        
        buffer_index = 0;
        if (!(block_index_udp<NR_OF_BLOCKS))block_index_udp = 0;

        // for debug purpose and to adjust usleep
        //printf("block_index %u , block_index_udp %u\n", block_index, block_index_udp);

        if (block_index>=block_index_udp){ 
            distance = block_index-block_index_udp;
        }else{
            distance = NR_OF_BLOCKS-block_index_udp+block_index;
        }
        
        if (distance>=1 && distance<NR_OF_BLOCKS/2){

            for (uint8_t i = 0;i<8;i++){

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
                    memcpy(&buffer[buffer_index],&i,sizeof(uint8_t));
                    buffer_index+=1;
                    // number of values that follow
                    memcpy(&buffer[buffer_index],&values_per_block_channel,sizeof(uint16_t));
                    buffer_index+=2;
                    // printf("values per block %d\n: ",values_per_block_channel);

                    // timestamp
                    if (!(read_index_channel<(NR_OF_BLOCKS*VALUES_PER_BLOCK)))read_index_channel=0;
                    memcpy(&buffer[buffer_index], &(channelDataArray[i]->timestamps[read_index_channel]), sizeof(uint32_t));
                    buffer_index+=4;
                    // printf("timestamp %d\n: ",channelDataArray[i]->timestamps[read_index_channel]);

                    // write values
                    for (int k = 0;k<values_per_block_channel;k++){
                        if (!(read_index_channel<(NR_OF_BLOCKS*VALUES_PER_BLOCK)))read_index_channel=0;
                        memcpy(&buffer[buffer_index],&(channelDataArray[i]->data[read_index_channel]),sizeof(int16_t));
                        read_index_channel+=1;
                        buffer_index+=2;
                    }
                    // printf("buffer index %d \n", buffer_index);
                }

                if (!(read_index_channel<(NR_OF_BLOCKS*VALUES_PER_BLOCK)))read_index_channel=0;
                channelDataArray[i]->read_index = read_index_channel;
                

            }
            // uint32_t offset = UDP_SEND_BLOCK * block_index_udp;
            // // send two downsampled blocks via udp readout @ block_index_udp
            // for (int i = 0;i<UDP_SEND_BLOCK/2;i++){
            //     floatArray[i]=(float)voltage_data[offset+4*i];
            //     floatArray[i+UDP_SEND_BLOCK/2]=(float)current_data[offset+4*i];
            // }

            
            // printf("number of udp bytes %d\n", buffer_index);
            if (sendto(socket_desc_udp_send,buffer, buffer_index,0,(struct sockaddr*)&server_addr,sizeof(server_addr))==-1){
                perror("Error in sending data.");
                close(socket_desc_udp_send);
                udp_thread_running = 0;
            }

            block_index_udp+=1;




        }else if (distance>=2){
            printf("UDP is overwhelmed %d.\n", distance);
        }

        usleep(20000);

    }// while(1)
    close(socket_desc_udp_send);
    printf("bye from udp send thread.\n");
    pthread_exit(NULL);
}


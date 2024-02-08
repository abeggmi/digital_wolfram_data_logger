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
    char buffer[UDP_SEND_BLOCK*4];
    float float_value = 0.0f;
    while (udp_thread_running){

        if (!(block_index_udp<NR_OF_BLOCKS))block_index_udp = 0;

        // for debug purpose and to adjust usleep
        //printf("block_index %u , block_index_udp %u\n", block_index, block_index_udp);

        if (block_index>=block_index_udp){ 
            distance = block_index-block_index_udp;
        }else{
            distance = NR_OF_BLOCKS-block_index_udp+block_index;
        }

        if (distance>=2 && distance<NR_OF_BLOCKS/2){

            uint32_t offset = UDP_SEND_BLOCK * block_index_udp;
            // send two downsampled blocks via udp readout @ block_index_udp
            for (int i = 0;i<UDP_SEND_BLOCK/2;i++){
                floatArray[i]=(float)voltage_data[offset+4*i];
                floatArray[i+UDP_SEND_BLOCK/2]=(float)current_data[offset+4*i];
            }

            memcpy(buffer,floatArray,sizeof(floatArray));

            if (sendto(socket_desc_udp_send,buffer, sizeof(buffer),0,(struct sockaddr*)&server_addr,sizeof(server_addr))==-1){
                perror("Error in sending data.");
                close(socket_desc_udp_send);
                udp_thread_running = 0;
            }

            block_index_udp+=2;




        }else if (distance>=2){
            printf("UDP is overwhelmed.\n");
        }

        usleep(20000);

    }// while(1)
    close(socket_desc_udp_send);
    printf("bye from udp send thread.\n");
    pthread_exit(NULL);
}


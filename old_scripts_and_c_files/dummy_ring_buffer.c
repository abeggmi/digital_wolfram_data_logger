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


#define READ_BLOCK 8
#define RING_BUFFER_SIZE READ_BLOCK*4
uint8_t ring_buffer[RING_BUFFER_SIZE];
uint32_t write_index;
uint32_t read_index;

int main(){
    srand(time(NULL));

    write_index = rand()%31+1;
    read_index = rand()%31+1;

    for (int i = 0;i<0;i++){
        printf("hello world\n");
    }


    // fill buffer with 0s
    for (uint8_t i = 0;i<RING_BUFFER_SIZE;i++){
        ring_buffer[i]=0;
    }
   
    uint8_t nr_of_bytes_to_write = rand()%7+1;

    printf("Write IN: \n");
    printf("nr_of_bytes_to_write: %u\n",nr_of_bytes_to_write);
    printf("write index: %u\n",write_index);

    // write 4 values at input index
    for (int i = 0;i<nr_of_bytes_to_write;i++){
        

        ring_buffer[write_index]=255;
        write_index+=1;
        if (!(write_index<RING_BUFFER_SIZE))write_index=0;
    }


    printf("buffer: \n");

    for (int i = 0;i<RING_BUFFER_SIZE;i++){
        printf("%u ",ring_buffer[i]);
    }

    
    printf("\n");

    printf("Read OUT:\n");
    printf("write index: %u\n",write_index);
    printf("read_index:%u\n",read_index);

    uint32_t distance;
    if (read_index>write_index){
        distance = RING_BUFFER_SIZE+1-read_index+write_index;
        printf("distance %d\n",RING_BUFFER_SIZE-read_index+write_index);
    }else{
        distance = write_index-read_index;
        printf("distance %d\n",write_index-read_index);
    }

    if (distance>=READ_BLOCK){
        printf("READ BLOCK\n");
        // from output index read out 4 elements
        for (int i = 0;i<READ_BLOCK;i++){
            if (!(read_index<RING_BUFFER_SIZE))read_index=0;
            printf("%u ", ring_buffer[read_index]);
            read_index+=1;
        }
    }else{
        printf("NO READ BLOCK\n");
    }
    printf("\n");
    printf("input index: %u\n",write_index);
    printf("read_index:%u\n",read_index);





    return 0;


}
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <stdio.h>
#include <stdint.h>
#include <time.h>
#include <sys/time.h>
#include <pthread.h>


#include "config.h"
#include "file_write.h"

/* Function: Syncrhonize Reception
* ---------------------------------------------------------------
* - in recepte BLOCK find sequence 0xFF 0x00 0xFF 0x00 0xFF
* - get new read_index = read_block -(READ_BLOCK-(N+5)) where N is
*   the start index of the control sequence
*/

int synchronize_reception(uint8_t* buffer){


    int control_sequence_found = 0;
    int N = 0;

    while (control_sequence_found == 0 && N<(READ_BLOCK-4)){
        if (buffer[N]==0xFF && buffer[N+1]==0x00 && buffer[N+2]==0xFF && buffer[N+3]==0 && buffer[N+4]==0xFF){
            control_sequence_found=1;
            break;
        }
        N+=1;
    }

    printf("control sequence found @ %d\n", N);

    // if control sequence was found adjust read_index
    if (control_sequence_found==1){
        int32_t offset = READ_BLOCK-(N+5);
        if (offset<=read_index){
            read_index = read_index-(READ_BLOCK-(N+5));
        }else{
            read_index = RING_BUFFER_SIZE-offset+read_index;
        }
    }

    return control_sequence_found;
}

/* Function: extractData
* ---------------------------------------------------------------
* - extractData from legal buffer (control sequence must be checked before)
* - bytes 0-2000 correspond to 1000 in16_t values for voltage
* - bytes 2000-4000 correspond to 1000 int16_t values for current
* - bytes READ_BLOCK-7:READ_BLOCK-10 correspond to the timestamp
*/

void extractData(uint8_t* buffer){


    uint32_t tmpstmp = 0;

    tmpstmp |= (uint32_t)buffer[READ_BLOCK-7]<<24;
    tmpstmp |= (uint32_t)buffer[READ_BLOCK-8]<<16;
    tmpstmp |= (uint32_t)buffer[READ_BLOCK-9]<<8;
    tmpstmp |= (uint32_t)buffer[READ_BLOCK-10];

    uint32_t offset_reception = VALUES_PER_BLOCK*block_index;

     // extract current data 
    for (int t=0;t<VALUES_PER_BLOCK;t++){
        voltage_data[offset_reception+t]= (int16_t)((buffer[2*t+1]<<8) | buffer[2*t] );
        current_data[offset_reception+t]=(int16_t)((buffer[2*VALUES_PER_BLOCK+2*t+1]<<8)|buffer[2*VALUES_PER_BLOCK+2*t]);
        timestamp_data[offset_reception+t]=tmpstmp;

    }

}


/* Function: writeBlockToFile
* ---------------------------------------------------------------
* - write Data to the prepared file
* 
*/
void writeBlockToFile(FILE *file){

    uint32_t offset_reception = VALUES_PER_BLOCK*block_index;

     // extract current data 
    for (int t=0;t<VALUES_PER_BLOCK;t++){
        fwrite(&timestamp_data[offset_reception+t],sizeof(uint32_t),1,file);
        fwrite(&voltage_data[offset_reception+t],sizeof(int16_t),1,file);
        fwrite(&current_data[offset_reception+t],sizeof(int16_t),1,file);
    }

}


/* Function: *fileThread
* ---------------------------------------------------------------
* - reads from global ringbuffer (that is filled by serialThread)
* - synchronizes reception (initially and if needed also later)
* - extracts data : ectract measurement values (int16) from ring buffer (uint8)
* - writes to file
* - saves and reopens file
*/

void *fileThread(void *argument){

    // local variables
    uint8_t tmp_buffer[READ_BLOCK];
    int32_t distance=0;
    uint8_t synchronized = 0;
    uint32_t nr_of_resyncs=0;
    uint32_t tmpstmp = 0;

    printf("Hello from fileThread\n");
    char* filename = (char*)argument;
    
    printf("filename: %s\n", filename);

    char file_name[50];
    char file_path[50];

    // Create File with timestamp
    time_t t = time(NULL);
    struct tm *time_info = localtime(&t);
    char timestamp[15];

    strftime(timestamp,sizeof(timestamp),"%y%m%d%H%M%S",time_info);
    snprintf(file_name,sizeof(file_name),"%s_%s.bin",timestamp,filename);
    snprintf(file_path, sizeof(file_path),"/home/isc/temp/%s", file_name);
    
    FILE *file = fopen(file_path, "ab");


    if (file==NULL){
        perror("Error opening current file.");
        file_thread_running=0;
    }

    while(file_thread_running){

        //printf("ft: write_index %u ", write_index);
        //printf("ft: read_index %u ",read_index);
        pthread_mutex_lock(&index_mutex);
        // check if a block is ready for read
        if (write_index>=read_index){
            distance = write_index-read_index;
        }else {
            distance = RING_BUFFER_SIZE-read_index+write_index;
        }

        

        //printf("ft: distance %d\n", distance);

        // if distance of write index to read index is bigger than block size
        // we can read one block of data
        if (distance>=READ_BLOCK){
            for (int i = 0;i<READ_BLOCK;i++){
                if (!(read_index<RING_BUFFER_SIZE))read_index=0;
                tmp_buffer[i]=ring_buffer[read_index];
                read_index+=1;
            }
        }

        if (!(read_index<RING_BUFFER_SIZE))read_index = 0;
        pthread_mutex_unlock(&index_mutex);

        // process temporary buffer but only if a new block was read
        if (distance>=READ_BLOCK){
            if (synchronized){
                // check if control sequence is stil alright
                if (tmp_buffer[READ_BLOCK-5]==0xFF && tmp_buffer[READ_BLOCK-4]==0x00 && tmp_buffer[READ_BLOCK-3]==0xFF && tmp_buffer[READ_BLOCK-2]==0x00 && tmp_buffer[READ_BLOCK-1]==0xFF){
                    // extract data
                    
                    if (!(block_index<NR_OF_BLOCKS))block_index=0;
                    
                    extractData(tmp_buffer);
                    
                    // write data to file
                    writeBlockToFile(file);

                    block_index +=1;
                    if (!(block_index<NR_OF_BLOCKS)){
                        block_index=0;

                        // file close and open again to save data
                        fclose(file);
                        file = fopen(file_path, "ab");

                        if (file==NULL){
                            perror("Error opening file for write");
                            file_thread_running=0;
                        }



                    }
                    

                }else{
                    synchronized = 0;
                    synchronized=synchronize_reception(tmp_buffer);
                    nr_of_resyncs +=1;

                }
                // extract data or resyncrhonize
            }else{
                synchronized=synchronize_reception(tmp_buffer);
            }
        }

        usleep(10000);
    }

    printf("Final Save: %s\n", file_name);
    // save file
    fclose(file);


    printf("Nr of resyncs: %u\n", nr_of_resyncs);
    printf("Bye from file Thread\n");
    pthread_exit(NULL);
}
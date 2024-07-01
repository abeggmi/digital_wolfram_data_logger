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
* arguments: 
* - buffer: temporary buffer contains nr_of_filter blocks that contain filter information
* - readblock : usb_block_size 2048 * nr_of_filters (3-4: depending on device nr)
* - ring_buffer_size: read_block * 256 --> one ringbuffer can contain 256 read blocks. 
*/

int synchronize_reception(uint8_t* buffer, uint32_t read_block, uint32_t ring_buffer_size, uint32_t* read_index){


    int control_sequence_found = 0;
    int N = 0;

    while (control_sequence_found == 0 && N<(read_block-4)){
        if (buffer[N]==0xFF && buffer[N+1]==0x00 && buffer[N+2]==0xFF && buffer[N+3]==0 && buffer[N+4]==0xFF){
            control_sequence_found=1;
            break;
        }
        N+=1;
    }

    // printf("control sequence found @ %d\n", N);

    // if control sequence was found adjust read_index
    if (control_sequence_found==1){
        int32_t offset = read_block-(N+5);
        if (offset<=*read_index){
            *read_index = *read_index-(read_block-(N+5));
        }else{
            *read_index = ring_buffer_size-offset+*read_index;
        }
    }

    return control_sequence_found;
}

/* Function: extractFilter
* ---------------------------------------------------------------
* - extractData from one Filter (2048) bytes
* - read header and check which channel data is included
* - extract channel Data
*/

void extractAndWriteDataFilter(uint8_t* buffer,FILE *file){

    uint32_t tmpstmp = 0;

    tmpstmp |= (uint32_t)buffer[FILTER_BLOCK-45]<<24;
    tmpstmp |= (uint32_t)buffer[FILTER_BLOCK-46]<<16;
    tmpstmp |= (uint32_t)buffer[FILTER_BLOCK-47]<<8;
    tmpstmp |= (uint32_t)buffer[FILTER_BLOCK-48];

    uint8_t header_channel_offset=20;
    uint32_t read_index = 0;
    uint16_t number_of_values_to_read = 0;
    // check which device it is: device 0 written to channelDataArray0-7, device 1 is written to chanenlDataArray 8-15
    uint8_t offset = 0;
    uint8_t device_nr = buffer[FILTER_BLOCK-12];
    uint8_t digital_offset = 80; // HARDCODED --> offset to other channels need to be adjusted
    uint8_t oxygen_offset = 80; // HARDCODED --> offset to other channels need to be adjusted
    // check control sequence again
    if (buffer[FILTER_BLOCK-5]==0xFF && buffer[FILTER_BLOCK-4]==0x00 && buffer[FILTER_BLOCK-3]==0xFF && buffer[FILTER_BLOCK-2]==0x00 && buffer[FILTER_BLOCK-1]==0xFF){
    
        // check if digital data is avaiable
        if (buffer[FILTER_BLOCK-13]==0x1 && device_nr ==1){
            // channel nr 
            uint8_t channel_nr = 16; // channel nr 16 corresponds to digital generally
            // digital Input
            number_of_values_to_read = (buffer[FILTER_BLOCK-14]<<8)|(buffer[FILTER_BLOCK-15]);
            channelDataArray[channel_nr]->values_per_block=number_of_values_to_read;

            // write info to file
            fwrite(&channel_nr,sizeof(uint8_t),1,file);                         // write channel number
            fwrite(&number_of_values_to_read,sizeof(uint16_t),1,file);         // write number of bytes for this channel
            fwrite(&tmpstmp,sizeof(uint32_t),1,file);                          // write timestmp
            
            // define read and write index
            uint32_t write_index_channel = channelDataArray[channel_nr]->write_index;
            read_index = digital_offset;
            for(int k = 0; k<number_of_values_to_read;k++){

                // reset channel index if necessary
                if (!(write_index_channel < (NR_OF_BLOCKS*VALUES_PER_BLOCK))) write_index_channel=0;

                // get channel value
                channelDataArray[channel_nr]->data[write_index_channel]=(int16_t)((buffer[read_index+1]<<8) | buffer[read_index] );

                // get channel timestamp
                channelDataArray[channel_nr]->timestamps[write_index_channel]=tmpstmp;

                // write to file
                fwrite(&(channelDataArray[channel_nr]->data[write_index_channel]),sizeof(int16_t), 1, file);

                // incrrement indices
                write_index_channel+=1; 
                read_index+=2;          // since read buffer is uint8
            }

            // reset channel index if necessary
            if (!(write_index_channel < (NR_OF_BLOCKS*VALUES_PER_BLOCK))) write_index_channel=0;

            // update write index again
            channelDataArray[channel_nr]->write_index = write_index_channel;

        }

        // Extract Oxygen Data
        if (buffer[FILTER_BLOCK-17]==1 && device_nr==0){
            uint8_t nr_of_oxygen_values = buffer[FILTER_BLOCK-18]*2; // unfortunately oxygen sensor hands out 32 bit value --> needs to be stored in two int16 therefore the nr of oxygen values is multiplied by two, to be compliant to struct
            if (nr_of_oxygen_values>0){

                uint8_t channel_nr = 17; // channel nr 17 corresponds to oxygen values

                // get write channel index
                uint32_t write_index_channel = channelDataArray[channel_nr]->write_index;

                 // reset channel index if necessary
                if (!(write_index_channel < (NR_OF_BLOCKS*VALUES_PER_BLOCK))) write_index_channel=0;
                 
                uint32_t timestamp_oxygen = 0;
                timestamp_oxygen |= (uint32_t)buffer[oxygen_offset+7]<<24;
                timestamp_oxygen |= (uint32_t)buffer[oxygen_offset+6]<<16;
                timestamp_oxygen |= (uint32_t)buffer[oxygen_offset+5]<<8;
                timestamp_oxygen |= (uint32_t)buffer[oxygen_offset+4];

                fwrite(&channel_nr,sizeof(uint8_t),1,file);                  // write channel number
                fwrite(&nr_of_oxygen_values,sizeof(uint16_t),1,file);       // write number of bytes for this channel
                fwrite(&timestamp_oxygen,sizeof(uint32_t),1,file);          // write timestmp

                uint32_t value = 0;
                value |= (uint32_t)buffer[oxygen_offset+3]<<24;
                value |= (uint32_t)buffer[oxygen_offset+2]<<16;
                value |= (uint32_t)buffer[oxygen_offset+1]<<8;
                value |= (uint32_t)buffer[oxygen_offset];

                // write channel value (upper) to channelDataArray
                channelDataArray[channel_nr]->data[write_index_channel]=(int16_t)(value>>16&0xFFFF); // write upper bits from value to channel

                // wrote channel timestamp to channelDataArray
                channelDataArray[channel_nr]->timestamps[write_index_channel]=timestamp_oxygen;//timestamp_oxygen;

                // write upper to file
                fwrite(&(channelDataArray[channel_nr]->data[write_index_channel]),sizeof(int16_t), 1, file);

                // increment write_index_channel by one
                write_index_channel+=1;
                 // reset channel index if necessary
                if (!(write_index_channel < (NR_OF_BLOCKS*VALUES_PER_BLOCK))) write_index_channel=0;

                // get channel value (lower)
                channelDataArray[channel_nr]->data[write_index_channel]=(int16_t)(value&0xFFFF); // write upper bits from value to channel

                // get channel timestamp
                channelDataArray[channel_nr]->timestamps[write_index_channel]=timestamp_oxygen;

                // write lower to file
                fwrite(&(channelDataArray[channel_nr]->data[write_index_channel]),sizeof(int16_t), 1, file);

                // increment write_index_channel by one
                write_index_channel+=1;
                 // reset channel index if necessary
                if (!(write_index_channel < (NR_OF_BLOCKS*VALUES_PER_BLOCK))) write_index_channel=0;

                // update write index again
                channelDataArray[channel_nr]->write_index = write_index_channel;

                printf("nr of oxygen values available: %d \n",nr_of_oxygen_values);

            } else{
                uint8_t channel_nr = 17;

                // get write channel index
                uint32_t write_index_channel = channelDataArray[channel_nr]->write_index;

                 // reset channel index if necessary
                if (!(write_index_channel < (NR_OF_BLOCKS*VALUES_PER_BLOCK))) write_index_channel=0;

                // write empty information
                channelDataArray[channel_nr]->values_per_block=2;

                
                // write channel value (upper) to channelDataArray
                channelDataArray[channel_nr]->data[write_index_channel]=(int16_t)(-1); // write upper bits from value to channel

                // wrote channel timestamp to channelDataArray
                channelDataArray[channel_nr]->timestamps[write_index_channel]=0;//timestamp_oxygen;

                write_index_channel+=1;
                // reset channel index if necessary
                if (!(write_index_channel < (NR_OF_BLOCKS*VALUES_PER_BLOCK))) write_index_channel=0;
                  
                // write channel value (upper) to channelDataArray
                channelDataArray[channel_nr]->data[write_index_channel]=(int16_t)(-1); // write upper bits from value to channel

                // wrote channel timestamp to channelDataArray
                channelDataArray[channel_nr]->timestamps[write_index_channel]=0;//timestamp_oxygen;

                
                write_index_channel+=1;
                // reset channel index if necessary
                if (!(write_index_channel < (NR_OF_BLOCKS*VALUES_PER_BLOCK))) write_index_channel=0;

                // update write index again
                channelDataArray[channel_nr]->write_index = write_index_channel;

            }
        }

        // Extract Analog values
        if (device_nr==1){
            offset = 8;
        }
        read_index = 0;
        for (uint8_t i = 0;i<8;i++){
            if (buffer[FILTER_BLOCK-(header_channel_offset+3*i)]==1){ // channel is set
                // printf("channel %d set.\n", i);
                
                // extract number of bytes to read for this channel
                number_of_values_to_read = (buffer[FILTER_BLOCK-(header_channel_offset+3*i+1)]<<8)|(buffer[FILTER_BLOCK-(header_channel_offset+3*i+2)]);
                // printf("number_of_bytes to read %d\n",number_of_values_to_read);
                channelDataArray[i+offset]->values_per_block=number_of_values_to_read; // write the values

                // write to file
                uint8_t channel_nr = i+offset;
                fwrite(&channel_nr,sizeof(uint8_t),1,file);                         // write channel number
                fwrite(&number_of_values_to_read,sizeof(uint16_t),1,file); // write number of bytes for this channel
                fwrite(&tmpstmp,sizeof(uint32_t),1,file);                 // write timestmp

                uint32_t write_index_channel = channelDataArray[i+offset]->write_index;
                for (int k = 0;k<number_of_values_to_read; k++){

                    // check if read index is legal
                    if (!(read_index<READ_BLOCK_0))read_index = 0;

                    // reset channel index if necessary
                    if (!(write_index_channel < (NR_OF_BLOCKS*VALUES_PER_BLOCK))) write_index_channel=0;

                    channelDataArray[i+offset]->data[write_index_channel]=(int16_t)((buffer[read_index+1]<<8) | buffer[read_index] );

                    channelDataArray[i+offset]->timestamps[write_index_channel]=tmpstmp;

                    // write to file
                    fwrite(&(channelDataArray[i+offset]->data[write_index_channel]),sizeof(int16_t), 1, file);

                    // incrrement indices
                    write_index_channel+=1; 
                    read_index+=2;          // since read buffer is uint8

                }

                // check if read index is legal
                if (!(read_index<READ_BLOCK_0))read_index = 0;

                // reset channel index if necessary
                if (!(write_index_channel < (NR_OF_BLOCKS*VALUES_PER_BLOCK))) write_index_channel=0;

                // update write index again
                channelDataArray[i+offset]->write_index = write_index_channel;

                

            }
            

        }
        
    }

}

/* Function: extractData
* ---------------------------------------------------------------
* - extractData from legal buffer (control sequence must be checked before)
* - the buffer contains READ_BLOCK bytes, this inturn consists of NR_OF_DFSDM_FILTER*BUFFER_LENGTH_USB
* - which means for each Filter on the Microcontroller we have a Block of BUFFER_LENGTH_USB (2048)
* - we have to 
*/

void extractData(uint8_t* buffer, FILE *file, uint8_t nr_of_filters){

    for (int i = 0;i<nr_of_filters;i++){
        extractAndWriteDataFilter(&buffer[i*FILTER_BLOCK], file);
    }

}


/* Function: writeBlockToFile
* ---------------------------------------------------------------
* - write Data to the prepared file
* 
*/
void writeBlockToFile(FILE *file, uint32_t* block_index){

    uint32_t offset_reception = VALUES_PER_BLOCK* (*block_index);

     // extract current data 
    for (int t=0;t<VALUES_PER_BLOCK;t++){
        fwrite(&timestamp_data[offset_reception+t],sizeof(uint32_t),1,file);
        fwrite(&voltage_data[offset_reception+t],sizeof(int16_t),1,file);
        fwrite(&current_data[offset_reception+t],sizeof(int16_t),1,file);
    }

}

/* Function: evaluateDevice
* ---------------------------------------------------------------
* - reads one block (size depends on device) from global ringbuffer (that is filled by serialThread)
* - synchronizes reception (initially and if needed also later)
* - extracts data : ectract measurement values (int16) from ring buffer (uint8)
* - writes to file
* - saves and reopens file
*/

uint8_t evaluateDevice(uint8_t* tmp_buffer,uint8_t* ring_buffer, uint32_t* read_index, uint32_t* write_index,uint32_t read_block, uint32_t ring_buffer_size, pthread_mutex_t* index_mutex, uint32_t* block_index,uint8_t* synchronized,FILE *file,char* file_path, uint8_t nr_of_filters){
    int32_t distance=0;
    uint8_t resync = 0;

  
    pthread_mutex_lock(index_mutex);
    // check if a block is ready for read
    if (*write_index>=*read_index){
        distance = *write_index-*read_index;
    }else {
        distance = ring_buffer_size-*read_index+*write_index;
    }

    

    //printf("ft: distance %d\n", distance);

    // if distance of write index to read index is bigger than block size
    // we can read one block of data
    if (distance>=read_block){
        for (int i = 0;i<read_block;i++){
            if (!(*read_index<ring_buffer_size))*read_index=0;
            tmp_buffer[i]=ring_buffer[*read_index];
            *read_index+=1;
        }
    }


    if (!(*read_index<ring_buffer_size))*read_index = 0;
    pthread_mutex_unlock(index_mutex);



    // process temporary buffer but only if a new block was read
    if (distance>=read_block){
        if (*synchronized){
            // check if control sequence is stil alright
            if (tmp_buffer[read_block-5]==0xFF && tmp_buffer[read_block-4]==0x00 && tmp_buffer[read_block-3]==0xFF && tmp_buffer[read_block-2]==0x00 && tmp_buffer[read_block-1]==0xFF){
                // extract data
                
                if (!(*block_index<NR_OF_BLOCKS))*block_index=0;
                
                extractData(tmp_buffer, file, nr_of_filters); // ToDo extract should have logic for different channels
                
                // write data to file
                //writeBlockToFile(file);
  

                *block_index +=1;
                if (!(*block_index<NR_OF_BLOCKS)){
                    *block_index=0;

                    printf("=========================\n");
                    printf("save data\n");
                    printf("=========================\n");

                    //file close and open again to save data
                    fclose(file);
                    file = fopen(file_path, "ab");

                    if (file==NULL){
                        perror("Error opening file for write");
                        file_thread_running=0;
                    }



                }
                

            }else{
                *synchronized = 0;
                *synchronized=synchronize_reception(tmp_buffer, read_block,ring_buffer_size, read_index);
                resync = 1;

            }
            // extract data or resyncrhonize
        }else{
            printf("synchronize \n");
            *synchronized=synchronize_reception(tmp_buffer, read_block,ring_buffer_size, read_index);
        }
    }else{

        // printf("leerer lauf evaluate Data device\n");
    } // if (distance>=READ_BLOCK_0){
    

    return resync;
    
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
    uint8_t tmp_buffer_0[READ_BLOCK_0];
    uint8_t tmp_buffer_1[READ_BLOCK_1];

    uint8_t synchronized_0 = 0;
    uint8_t synchronized_1 = 0;
    uint32_t nr_of_resyncs=0;
    uint32_t tmpstmp = 0;
    uint32_t read_block = 0;
    uint32_t ring_buffer_size = 0;
    pthread_mutex_t* index_mutex;
    uint32_t* read_index;
    uint32_t* write_index;
    uint32_t* block_index;
    uint8_t nr_of_filters;
    pthread_mutex_t mutex_file_thread;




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
        clock_t start = clock();

        // evaluate device 0

        // pthread_mutex_lock(&mutex_file_thread);

        index_mutex = &index_mutex_1;
        ring_buffer_size = RING_BUFFER_SIZE_1;
        read_block = READ_BLOCK_1;
        read_index = &read_index_1;
        write_index = &write_index_1;
        block_index = &block_index_1;
        nr_of_filters = NR_OF_DFSDM_FILTER_1;

        nr_of_resyncs+=evaluateDevice(tmp_buffer_1,ring_buffer_1,read_index,write_index,read_block, ring_buffer_size,index_mutex,block_index,&synchronized_1,file,file_path, nr_of_filters);

        // set all variables according to device 0
        index_mutex = &index_mutex_0;
        ring_buffer_size = RING_BUFFER_SIZE_0;
        read_block = READ_BLOCK_0;
        read_index = &read_index_0;
        write_index = &write_index_0;
        block_index = &block_index_0;
        nr_of_filters = NR_OF_DFSDM_FILTER_0;


        nr_of_resyncs+=evaluateDevice(tmp_buffer_0,ring_buffer_0,read_index,write_index,read_block, ring_buffer_size,index_mutex,block_index,&synchronized_0,file,file_path, nr_of_filters);



        // evaluate device 1
       

        // pthread_mutex_unlock(&mutex_file_thread);

        if (block_index_0!=block_index_1){
            // printf("block index 0: %i, block_index 1: %i\n", block_index_0, block_index_1);
        }

        //printf("ft: write_index %u ", write_index);
        //printf("ft: read_index %u ",read_index);
        
        clock_t end = clock();
        double time_taken = ((double)(end - start)) / CLOCKS_PER_SEC;
        // printf("time taken file thread: %f\n", time_taken);
        

        usleep(10000);
    } //while(file_thread_running){

    printf("Final Save: %s\n", file_name);
    // save file
    fclose(file);


    printf("Nr of resyncs: %u\n", nr_of_resyncs);
    printf("Bye from file Thread\n");
    pthread_exit(NULL);
}





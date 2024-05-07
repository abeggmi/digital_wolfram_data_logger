#ifndef STRUCT_DEF_H
#define  STRUCT_DEF_H

#include <stdio.h>
#include <unistd.h>
#include <stdio.h>
#include <stdint.h>
#include "config.h"



struct channelData{
    int16_t data[NR_OF_BLOCKS*VALUES_PER_BLOCK];
    uint32_t write_index;
    uint32_t read_index;
    uint32_t timestamps[NR_OF_BLOCKS*VALUES_PER_BLOCK];
    uint16_t values_per_block;
};

struct argsSerialThread{
    char* device;
    int device_nr;
};

#endif
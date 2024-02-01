

#define READ_BLOCK 4096                 // microcontroller sends blocks of 4096 bytes
#define RING_BUFFER_SIZE READ_BLOCK*256 // buffer shall contain 256 receptions from microcontroller
#define NR_OF_BLOCKS 256
#define VALUES_PER_BLOCK 1000
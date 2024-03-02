

#define READ_BLOCK_USB 2048                                      // microcontroller sends blocks of 2048 bytes
#define FILTER_BLOCK 2048
#define NR_OF_DFSDM_FILTER 3                                     // nr of DFSDM filter: for each filter reception of 2048 bytes
#define READ_BLOCK READ_BLOCK_USB*NR_OF_DFSDM_FILTER
#define NR_OF_BLOCKS 256
#define RING_BUFFER_SIZE READ_BLOCK*NR_OF_BLOCKS                 // buffer shall contain 256*3 receptions from microcontroller, 256 receptions per filter
#define VALUES_PER_BLOCK 1000
#define UDP_SEND_BLOCK 1000


#define PORT_UDP_RECEIVE 8585
#define BUFFER_SIZE_UDP_RECEIVE 32
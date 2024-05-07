

#define READ_BLOCK_USB 2048                                      // microcontroller sends blocks of 2048 bytes
#define FILTER_BLOCK 2048
#define NR_OF_BLOCKS 256
#define VALUES_PER_BLOCK 1000
#define UDP_SEND_BLOCK 1000

#define PORT_UDP_RECEIVE 8585
#define BUFFER_SIZE_UDP_RECEIVE 32

// defines for device 0
#define NR_OF_DFSDM_FILTER_0 3                                     // nr of DFSDM filter: for each filter reception of 2048 bytes
#define READ_BLOCK_0 READ_BLOCK_USB*NR_OF_DFSDM_FILTER_0
#define RING_BUFFER_SIZE_0 READ_BLOCK_0*NR_OF_BLOCKS                 // buffer shall contain 256*3 receptions from microcontroller, 256 receptions per filter

// defines for device 1
#define NR_OF_DFSDM_FILTER_1 3                                     // nr of DFSDM filter: for each filter reception of 2048 bytes
#define READ_BLOCK_1 READ_BLOCK_USB*NR_OF_DFSDM_FILTER_1
#define RING_BUFFER_SIZE_1 READ_BLOCK_1*NR_OF_BLOCKS                 // buffer shall contain 256*3 receptions from microcontroller, 256 receptions per filter


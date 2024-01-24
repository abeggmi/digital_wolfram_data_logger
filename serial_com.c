#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <fcntl.h>
#include <unistd.h>
#include <termios.h>
#include <stdio.h>
#include <stdint.h>
#include <time.h>


#define USB_BUFFER_SIZE 4096
#define NR_OF_RECEPTIONS 10
#define NR_OF_DATAPOINTS_PER_RECEPTION 1000

int read_paket(int serial_port, char* buffer, int bytes_to_read){

    int bytes_read = 0;
    int p = 0;

    // read from serial port until all bytes are recepted
    while (bytes_read<bytes_to_read){

        int n = read(serial_port, buffer+bytes_read,bytes_to_read-bytes_read);
        //printf("read nr %d bytes read %d \n", p,n);
        if (n<0){
            perror("Error reading from serial port");
            close(serial_port);
            return -1;
        }else if (n==0){
            // no more data to read, break out of the loop
            break;
        }else{
            // Increment the bytes_read counter
            bytes_read +=n;
            p+=1;
        }
    }
}

int open_serial_port(const char* portname,struct termios* tty){
    // Open the serial port
    int serial_port;
    serial_port = open(portname, O_RDWR | O_NOCTTY ); // O_NDELAY --> makes non blocking
    if (serial_port == -1) {
        perror("Error opening serial port");
        return 1;
    }


    if (tcgetattr(serial_port, tty) != 0) {
        perror("Error from tcgetattr");
        close(serial_port);
        return 1;
    }

    // Set the baud rate
    cfsetospeed(tty, B9600);
    cfsetispeed(tty, B9600);

    // Set the character size
    tty->c_cflag &= ~CSIZE;
    tty->c_cflag |= CS8;

    // Set parity to even
    tty->c_cflag |= PARENB;
    tty->c_cflag &= ~PARODD;

    // Set stop bits to 1
    tty->c_cflag &= ~CSTOPB;

    // Disable hardware flow control
    tty->c_cflag &= ~CRTSCTS;

    // Disable software flow control
    tty->c_iflag &= ~(IXON | IXOFF | IXANY);

    // Raw input mode
    tty->c_lflag &= ~(ICANON | ECHO | ECHOE | ISIG);

    // Disable parity checking for input
    tty->c_iflag &= ~(INPCK | ISTRIP);

    // Set timeout for read operations
    tty->c_cc[VTIME] = 10; // 1 second timeout
    tty->c_cc[VMIN] = 0;   // Minimum number of characters to read

    // Apply the configuration
    if (tcsetattr(serial_port, TCSANOW, tty) != 0) {
        perror("Error from tcsetattr");
        close(serial_port);
        return -1;
    }

    return serial_port;
}

int synchronize_reception(int serial_port, int buffer_size){

    // Read from the serial port
    char buffer[USB_BUFFER_SIZE];

    int bytes_to_read = sizeof(buffer);
    int status = read_paket(serial_port, buffer, bytes_to_read);

    if (status == -1){
        printf("Error in read.\n");
        close(serial_port);
        return 1;
    }

     // Print the received data
    printf("Received data (hex): ");
    for (int i = 0; i<USB_BUFFER_SIZE;i++){
        printf("%02X ", buffer[i]&0xFF);
    }
    printf("\n");

    // find control sequence
    int cntrlSequenceFound = 0;
    int index = 0;

    while (cntrlSequenceFound == 0 && index<(USB_BUFFER_SIZE-4)){
        if (buffer[index]==0xFF && buffer[index+1]==0x00 && buffer[index+2]==0xFF && buffer[index+3]==0 && buffer[index+4]==0xFF){
            cntrlSequenceFound=1;
        }
        index+=1;
    }

    if (cntrlSequenceFound){
        printf("yay %i\n",index);
    }else{
        printf("not found\n");
    }

    // synchronize reception if needed
    if (index<(USB_BUFFER_SIZE-4)){
        status = read_paket(serial_port,buffer,USB_BUFFER_SIZE-index-4);
        if (status==-1){
            printf("Error on synchronization.\n");
            close(serial_port);
            return 1;
        }
    }


    return 0;
}


int main() {
    // serial port
    const char *portname = "/dev/ttyACM0";
    struct termios tty;

    // file to save data
    time_t t = time(NULL);
    struct tm *tm_info = localtime(&t);
    char timestamp[15];
    strftime(timestamp,sizeof(timestamp),"%Y%m%d%H%M%S",tm_info);

    char file_name_current[50];
    snprintf(file_name_current, sizeof(file_name_current),"./result/current_%s.bin", timestamp);

    char file_name_voltage[50];
    snprintf(file_name_voltage, sizeof(file_name_voltage),"./result/voltage_%s.bin", timestamp);

    char file_name_timestamps[50];
    snprintf(file_name_timestamps, sizeof(file_name_timestamps),"./result/timestamps_%s.bin", timestamp);

    FILE *file_current = fopen(file_name_current, "ab");
    FILE *file_voltage = fopen(file_name_voltage, "ab");
    FILE *file_timestamps = fopen(file_name_timestamps, "ab");
    
    
    if (file_current == NULL){
        perror("Error opening current file.\n");
        return 1;
    }

    if (file_voltage == NULL){
        perror("Error opening voltage file.\n");
        return 1;
    }

    // open and configure serial port
    int serial_port = open_serial_port(portname, &tty);

    
    // synchronize reception
    if (synchronize_reception(serial_port, USB_BUFFER_SIZE)!=0){
        printf("Error in Synchronization.\n");
        return 1;
    }

    // receive nr of pakets
    char buffer[USB_BUFFER_SIZE];
    uint32_t tmpstmp = 0;
    int status = 0;
    int offset_reception = 0;

    // define data container for current and voltage data
    int16_t current_data[NR_OF_DATAPOINTS_PER_RECEPTION*NR_OF_RECEPTIONS];
    int16_t voltage_data[NR_OF_DATAPOINTS_PER_RECEPTION*NR_OF_RECEPTIONS];
    uint32_t timestamp_data[NR_OF_DATAPOINTS_PER_RECEPTION*NR_OF_RECEPTIONS];


    // read 10 pakets
    for (int k = 0; k<NR_OF_RECEPTIONS;k++){
        printf("==================================\n");
        printf("Reception nr %d \n", k);
        printf("==================================\n");


        status = read_paket(serial_port,buffer,USB_BUFFER_SIZE);

        if (status==-1){
            printf("Read error.\n");
            close(serial_port);
            return 1;
        }

        // extract timestamp
        tmpstmp = 0;
        tmpstmp |= (uint32_t)buffer[USB_BUFFER_SIZE-7]<<24;
        tmpstmp |= (uint32_t)buffer[USB_BUFFER_SIZE-8]<<16;
        tmpstmp |= (uint32_t)buffer[USB_BUFFER_SIZE-9]<<8;
        tmpstmp |= (uint32_t)buffer[USB_BUFFER_SIZE-10];

        printf("timestamp %u: \n",tmpstmp);


        offset_reception = NR_OF_DATAPOINTS_PER_RECEPTION*k;

        // extract current data 
        for (int t=0;t<NR_OF_DATAPOINTS_PER_RECEPTION;t++){
            current_data[offset_reception+t]= (int16_t)((buffer[2*t+1]<<8) | buffer[2*t] );
            voltage_data[offset_reception+t]=(int16_t)((buffer[2*NR_OF_DATAPOINTS_PER_RECEPTION+2*t+1]<<8)|buffer[2*NR_OF_DATAPOINTS_PER_RECEPTION+2*t]);
            timestamp_data[offset_reception+t]=tmpstmp;
        }

        // print last 8 bytes
        for (int i = USB_BUFFER_SIZE-10; i<USB_BUFFER_SIZE;i++){
            printf("%02X ", buffer[i]&0xFF);
        }
        printf("\n");


    }

    // Close the serial port
    close(serial_port);

    // write result to file
    for (int t = 0;t<NR_OF_DATAPOINTS_PER_RECEPTION*NR_OF_RECEPTIONS;t++){
        fwrite(&current_data[t],sizeof(int16_t),1,file_current);
        fwrite(&voltage_data[t],sizeof(int16_t),1,file_voltage);
        fwrite(&timestamp_data[t],sizeof(uint32_t),1,file_timestamps);
    }

    // Close the file
    fclose(file_current);
    fclose(file_voltage);
    fclose(file_timestamps);

    printf("USB_BUFFER_SIZE %d : ", USB_BUFFER_SIZE);

    return 0;
}

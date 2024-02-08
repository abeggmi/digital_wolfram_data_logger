#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <fcntl.h>
#include <termios.h>
#include <signal.h>
#include <stdint.h>

#define SERIAL_PORT "/dev/ttyACM0"
int serial_port;
volatile int exit_requested = 0;
uint8_t serial_buffer[4096];
uint8_t serial_index = 0;


void signal_handler(int signo){
    if (signo==SIGINT){
        exit_requested = 1;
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

    // flush the serial port
    tcflush(serial_port,TCIOFLUSH);

    return serial_port;
}

void serial_interrupt_handler(int signo){
    printf("signo %d\n", signo);
    if (signo==SIGIO){
        printf("signo.\n");
    }

    // if(signo==SIGIO){
        
    //     //int nbytes = read(serial_port,serial_buffer,sizeof(serial_buffer));
    //     int nbytes = 0;
    //     printf("bytes received: %d.\n",nbytes);
    // }
}

int main(){

    const char *portname = "/dev/ttyACM0";
    struct termios tty;
    double stream_time = 3; // seconds


    // open and configure serial port
    serial_port = open_serial_port(portname, &tty);

    // flush the serial port
    tcflush(serial_port,TCIOFLUSH);


    

    signal(SIGINT,signal_handler);
    signal(SIGIO,serial_interrupt_handler);

    fcntl(serial_port, F_SETOWN, getpid());
    fcntl(serial_port, F_SETFL, O_ASYNC|O_NONBLOCK);



    while(!exit_requested){
        printf("while\n");
    }

    close(serial_port);

    printf("Byebye.\n");

    return 0;
}


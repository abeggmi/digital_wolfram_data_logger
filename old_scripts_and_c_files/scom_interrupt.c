#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <fcntl.h>
#include <termios.h>
#include <signal.h>

#define SERIAL_PORT "/dev/ttyACM0"  // Change this to your serial port device
int serial_fd;
volatile int received_bytes = 0;
volatile int exit_requested = 0;

void signal_handler(int signo) {
    if (signo == SIGINT) {
        exit_requested = 1;
    }
}

void serial_interrupt_handler(int signo) {
    if (signo == SIGIO) {
        printf("hello from bytes received\n");
        char buffer[4096];
        int nbytes = read(serial_fd, buffer, sizeof(buffer));
        if (nbytes > 0) {
            received_bytes += nbytes;
            // Process the received data as needed
            // Add your code here
        }
    }
}

int main() {
    

    // Open serial port
    serial_fd = open(SERIAL_PORT, O_RDWR | O_NOCTTY | O_NONBLOCK);
    if (serial_fd == -1) {
        perror("Error opening serial port");
        exit(EXIT_FAILURE);
    }

    // Set serial port options
    struct termios options;
    tcgetattr(serial_fd, &options);
    cfsetispeed(&options, B9600);  // Set baud rate to 9600
    cfsetospeed(&options, B9600);
    options.c_cflag |= (CLOCAL | CREAD);
    options.c_cflag &= ~PARENB;
    options.c_cflag &= ~CSTOPB;
    options.c_cflag &= ~CSIZE;
    options.c_cflag |= CS8;
    options.c_lflag &= ~(ICANON | ECHO | ECHOE | ISIG);
    options.c_iflag &= ~(IXON | IXOFF | IXANY);
    options.c_oflag &= ~OPOST;
    tcsetattr(serial_fd, TCSANOW, &options);

    // Set up signal handler for SIGINT using sigaction
    struct sigaction sa_int;
    sa_int.sa_handler = signal_handler;
    sigemptyset(&sa_int.sa_mask);
    sa_int.sa_flags = 0;
    sigaction(SIGINT, &sa_int, NULL);

    // Set up signal handler for SIGIO using sigaction
    struct sigaction sa_io;
    sa_io.sa_handler = serial_interrupt_handler;
    sigemptyset(&sa_io.sa_mask);
    sa_io.sa_flags = 0;
    sigaction(SIGIO, &sa_io, NULL);

    // Set up asynchronous I/O for the serial port
    fcntl(serial_fd, F_SETOWN, getpid());
    fcntl(serial_fd, F_SETFL, O_ASYNC | O_NONBLOCK);

    while (!exit_requested) {
        // Your main program logic goes here
        // You can perform other tasks while waiting for serial data
        // Add your code here
        printf("hello from while\n.");
    }

    // 
    printf("bye from main\n");
    // Cleanup
    close(serial_fd);

    return 0;
}
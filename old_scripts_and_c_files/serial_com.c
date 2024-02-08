#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <fcntl.h>
#include <unistd.h>
#include <termios.h>
#include <stdio.h>
#include <stdint.h>
#include <time.h>
#include <pthread.h>
#include <sys/socket.h>
#include <arpa/inet.h>
#include <sys/time.h>

#define PORT_UDP_RECEIVE 8585
#define BUFFER_SIZE_UDP_RECEIVE 32


#define USB_BUFFER_SIZE 4096
#define NR_OF_RECEPTIONS 200
#define NR_OF_DATAPOINTS_PER_RECEPTION 1000
#define ARRAY_SIZE 1000 // array size for UDP

// global variables
int serial_port;
pthread_t serial_thread;
pthread_t udpThread;
pthread_t udpReceiveThread;
int serial_thread_running = 0;

// buffers for serial reception
int16_t current_data[NR_OF_DATAPOINTS_PER_RECEPTION*NR_OF_RECEPTIONS];
int16_t voltage_data[NR_OF_DATAPOINTS_PER_RECEPTION*NR_OF_RECEPTIONS];
uint32_t timestamp_data[NR_OF_DATAPOINTS_PER_RECEPTION*NR_OF_RECEPTIONS];


int socket_desc;
struct sockaddr_in server_addr; 
int send_udp = 0;
int udp_thread_running = 0;
int udp_readout_index = 0;
int udp_receive_thread_running = 0;


// file operations
char* filename;
char file_name_current[50];
char file_name_voltage[50];
char file_name_timestamps[50];

char folder_path;
char file_path_current[75];
char file_path_voltage[75];
char file_path_timestamps[75];

// measurement mode & state machine
uint8_t autotrigger_mode = 0;
uint8_t continuous_autotr_mode =0;
typedef enum{
    IDLE_STATE,
    SAVE_STATE,
    STOP_STATE,
    SAVE_REST_STATE
}State;

typedef struct{
    State current_state;
    float start_time;
    int counter;
}StateMachine;

StateMachine machine = {IDLE_STATE,0.0f,0};
uint8_t software_stop = 0;
uint8_t measurement_running = 0;

void prepareFiles(char* filename){
     time_t t = time(NULL);
    struct tm *time_info = localtime(&t);
    char timestamp[15];

    strftime(timestamp,sizeof(timestamp),"%y%m%d%H%M%S",time_info);

    snprintf(file_name_current,sizeof(file_name_current),"%s_%s_current.bin",timestamp,filename);
    snprintf(file_name_voltage,sizeof(file_name_voltage),"%s_%s_voltage.bin",timestamp,filename);
    snprintf(file_name_timestamps,sizeof(file_name_timestamps),"%s_%s_timestamps.bin",timestamp,filename);


    snprintf(file_path_current, sizeof(file_path_current),"/media/isc/KINGSTON/%s", file_name_current);
    snprintf(file_path_voltage, sizeof(file_path_voltage),"/media/isc/KINGSTON/%s", file_name_voltage);
    snprintf(file_path_timestamps, sizeof(file_path_timestamps),"/media/isc/KINGSTON/%s", file_name_timestamps);

    printf("file path current %s\n", file_path_current);

}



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

    // flush the serial port
    tcflush(serial_port,TCIOFLUSH);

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
    // printf("Received data (hex): ");
    // for (int i = 0; i<USB_BUFFER_SIZE;i++){
    //     printf("%02X ", buffer[i]&0xFF);
    // }
    // printf("\n");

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
        //printf("yay %i\n",index);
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

void *serialThread(void *arg){

     // serial port
    const char *portname = "/dev/ttyACM0";
    struct termios tty;
    double stream_time = 3; // seconds


    // open and configure serial port
    serial_port = open_serial_port(portname, &tty);

    // flush the serial port
    tcflush(serial_port,TCIOFLUSH);

   
    FILE *file_current = fopen(file_path_current, "ab");
    FILE *file_voltage = fopen(file_path_voltage, "ab");
    FILE *file_timestamps = fopen(file_path_timestamps, "ab");

    
    
    if (file_current == NULL){
        perror("Error opening current file.\n");
        serial_thread_running=0;
    }

    if (file_voltage == NULL){
        perror("Error opening voltage file.\n");
        serial_thread_running = 0;
    }

    // local variables
    char buffer[USB_BUFFER_SIZE];
    uint32_t tmpstmp = 0;
    uint32_t tmpstmp_prev = 0;
    int status = 0;
    int offset_reception = 0;

     // define data container for current and voltage data
   
    int k = 0;
    char sentence;
    struct timeval tv;
    

    // flush the serial port
    tcflush(serial_port,TCIOFLUSH);

    // synchronize reception

    for (int j = 0;j<5;j++){
        if (synchronize_reception(serial_port, USB_BUFFER_SIZE)!=0){
            printf("Error in Synchronization.\n");
            serial_thread_running = 0;
        }
    }
    int nr_of_resyncs = 0;


    while (serial_thread_running){

        
        if (k<NR_OF_RECEPTIONS){

            if (k%2==0 && k>0){
                udp_readout_index = (k-2)*NR_OF_DATAPOINTS_PER_RECEPTION;
                send_udp = 1;
            }

            // receive paket
            //printf("Reception nr %d : ", k);

            status = read_paket(serial_port,buffer,USB_BUFFER_SIZE);

            if (status==-1){
                printf("Read error.\n");
                close(serial_port);
                break;
            }

            // check control sequence
            if (buffer[USB_BUFFER_SIZE-5]==0xFF && buffer[USB_BUFFER_SIZE-4]==0x00 && buffer[USB_BUFFER_SIZE-3]==0xFF && buffer[USB_BUFFER_SIZE-2]==0x00 && buffer[USB_BUFFER_SIZE-1]==0xFF){
                //printf("success.\n");
            }else{
                // synchronize reception
                if (synchronize_reception(serial_port, USB_BUFFER_SIZE)!=0){
                    printf("Error in Synchronization.\n");
                    serial_thread_running = 0;
                }
		        nr_of_resyncs +=1;
		        //printf("Resync nr: %d\n", nr_of_resyncs);
                
            }



            // extract timestamp
            tmpstmp = 0;
            tmpstmp |= (uint32_t)buffer[USB_BUFFER_SIZE-7]<<24;
            tmpstmp |= (uint32_t)buffer[USB_BUFFER_SIZE-8]<<16;
            tmpstmp |= (uint32_t)buffer[USB_BUFFER_SIZE-9]<<8;
            tmpstmp |= (uint32_t)buffer[USB_BUFFER_SIZE-10];

            //printf("timestamp %u: \n",tmpstmp);

          
            if ((tmpstmp-tmpstmp_prev)>500){
                printf("timestamp > 500: diff = %u\n",(tmpstmp-tmpstmp_prev));
            }
            tmpstmp_prev = tmpstmp;

            offset_reception = NR_OF_DATAPOINTS_PER_RECEPTION*k;
            
            // extract current data 
            for (int t=0;t<NR_OF_DATAPOINTS_PER_RECEPTION;t++){
                current_data[offset_reception+t]= (int16_t)((buffer[2*t+1]<<8) | buffer[2*t] );
                voltage_data[offset_reception+t]=(int16_t)((buffer[2*NR_OF_DATAPOINTS_PER_RECEPTION+2*t+1]<<8)|buffer[2*NR_OF_DATAPOINTS_PER_RECEPTION+2*t]);
                timestamp_data[offset_reception+t]=tmpstmp;

            }


            int16_t max_voltage_value = 0;
            uint8_t keep_state = 0;
            // autotrigger statemachine
            if (autotrigger_mode==1){

                switch(machine.current_state){
                    case IDLE_STATE:
                        
                        // if max voltage value of last 1000 value is above 5 V --> start saving 5V = 12500
                        
                        for (int t = 0;t<NR_OF_DATAPOINTS_PER_RECEPTION;t++){
                            if (voltage_data[offset_reception+t]>max_voltage_value){
                                max_voltage_value= voltage_data[offset_reception+t];
                            }
                        }
                        if (max_voltage_value>12500){
                            machine.current_state = SAVE_STATE;
                            printf("SAVE STATE\n");
                        }
                        break;
                    case SAVE_STATE:
                        
                        // find stop condition: if all values are lower than 1250
                        
                        for (int t=0;t<NR_OF_DATAPOINTS_PER_RECEPTION;t++){
                            if (voltage_data[offset_reception+t]>1250){
                                keep_state = 1;
                                break;
                            }
                        }

                        if (keep_state==0){
                            machine.current_state = STOP_STATE;
                            printf("STOP STATE\n");
                            machine.counter = 0;
                        }
                        
                        break;
                        
                    case STOP_STATE:
                       
                        // if max voltage value of last 1000 value is above 5 V --> start saving 5V = 12500
                        
                        for (int t = 0;t<NR_OF_DATAPOINTS_PER_RECEPTION;t++){
                            if (voltage_data[offset_reception+t]>max_voltage_value){
                                max_voltage_value= voltage_data[offset_reception+t];
                            }
                        }

                        // check time elapsed since stop condition was detected
                        if (max_voltage_value>12500){
                            machine.current_state = SAVE_STATE;

                            printf("SAVE STATE\n");
                        }else if (machine.counter>80){
                            machine.current_state = SAVE_REST_STATE;
                            machine.start_time = 0.0f;
                            machine.counter = 0;
                            printf("SAVE_RESET_STATE\n");
                        }

                        machine.counter+=1;

                        break;
                    case SAVE_REST_STATE:
                        
                        break;

                }
                // if idle_mode --> if max voltage value of last 1000 values is above 3.5 V --> start saving

                // if save mode --> if mean voltage of last 1000 values is lower than 0.5 V --> stop condition detected
                // --> if max voltage value of last 1000 values is above 3.5V --> go to saving mode again. 
                // if timer value is above 2 s set flag for final_save


            }
            // // print last 8 bytes
            // for (int i = USB_BUFFER_SIZE-10; i<USB_BUFFER_SIZE;i++){
            //     printf("%02X ", buffer[i]&0xFF);
            // }
            // printf("\n");

            // increment k
            
            k+=1;
        }else{ 

            udp_readout_index = (NR_OF_RECEPTIONS-2)*NR_OF_DATAPOINTS_PER_RECEPTION;
            send_udp=1;

            // reset variable
            k=0;

            //printf("Write and Save File.\n");
            if (autotrigger_mode==0 || machine.current_state==SAVE_STATE || machine.current_state==STOP_STATE || (machine.current_state==SAVE_REST_STATE&&continuous_autotr_mode==1)){
                // write buffers to file
                for (int t = 0;t<NR_OF_DATAPOINTS_PER_RECEPTION*NR_OF_RECEPTIONS;t++){
                    fwrite(&current_data[t],sizeof(int16_t),1,file_current);
                    fwrite(&voltage_data[t],sizeof(int16_t),1,file_voltage);
                    fwrite(&timestamp_data[t],sizeof(uint32_t),1,file_timestamps);
                }

                // // save file
                // fclose(file_current);
                // fclose(file_voltage);
                // fclose(file_timestamps);

                

                // if (autotrigger_mode==1 && machine.current_state==SAVE_REST_STATE){
                //     prepareFiles(filename);
                //     machine.current_state = IDLE_STATE;
                //     printf("IDLE STATE\n");
                // }

                // file_current = fopen(file_path_current, "ab");
                // file_voltage = fopen(file_path_voltage, "ab");
                // file_timestamps = fopen(file_path_timestamps, "ab");

                    // if autotrigger mode && final save
                    // generate new filename and open afterwards
                    // go to idel state in auto trigger mode


                if (file_current==NULL | file_voltage==NULL | file_timestamps ==NULL){
                    perror("Error opening file for write");
                    serial_thread_running=0;
                }
               
            }else if (autotrigger_mode==1 && continuous_autotr_mode==0 && machine.current_state==SAVE_REST_STATE){

                // write buffers to file
                for (int t = 0;t<NR_OF_DATAPOINTS_PER_RECEPTION*NR_OF_RECEPTIONS;t++){
                    fwrite(&current_data[t],sizeof(int16_t),1,file_current);
                    fwrite(&voltage_data[t],sizeof(int16_t),1,file_voltage);
                    fwrite(&timestamp_data[t],sizeof(uint32_t),1,file_timestamps);
                }

                software_stop=1;
                machine.current_state = IDLE_STATE;
                machine.counter = 0;
                autotrigger_mode =0;
                continuous_autotr_mode = 0;
                serial_thread_running = 0;
                udp_thread_running=0;
                measurement_running = 0;
                printf("software stop\n");

            }
            

        }


    }

    printf("Nr of resyncs: %d \n", nr_of_resyncs);
    printf("Final save.\n");
    printf("File path current: %s\n",file_path_current);
    printf("File path voltage: %s\n",file_path_voltage);
    printf("File path timestamps: %s\n",file_path_timestamps);

    if (software_stop==1){
        software_stop = 0;
        printf("===============================================\n");
    }

    printf("k %d\n",k);
    for (int t = 0;t<k*NR_OF_RECEPTIONS;t++){
        fwrite(&current_data[t],sizeof(int16_t),1,file_current);
        fwrite(&voltage_data[t],sizeof(int16_t),1,file_voltage);
        fwrite(&timestamp_data[t],sizeof(uint32_t),1,file_timestamps);
    }


    // Close the file
    fclose(file_current);
    fclose(file_voltage);
    fclose(file_timestamps);
    close(serial_port);
   
    printf("bye from serial thread.\n");
    pthread_exit(NULL);
}

void *udpSend(void* arg){

     // initialize udp communication
    int socket_desc_udp_send = socket(AF_INET,SOCK_DGRAM,IPPROTO_UDP);

    if (socket_desc_udp_send<0){
        printf("Error while creating udp socket\n");
        close(serial_port);
        exit(EXIT_FAILURE);
    }


    // Set port and IP
    server_addr.sin_family = AF_INET;
    server_addr.sin_port = htons(5006);
    server_addr.sin_addr.s_addr = INADDR_ANY;

    float floatArray[ARRAY_SIZE];
    char buffer[4000];
    float float_value = 0.0f;
    while (udp_thread_running){

        if (send_udp ==1){

	        send_udp = 0;
            // send udp data

            // extract data
            for (int i = 0;i<ARRAY_SIZE/2;i++){
                
                if (udp_readout_index+4*i<(NR_OF_DATAPOINTS_PER_RECEPTION*NR_OF_RECEPTIONS)){
                    // extract current data
                    floatArray[i]=((float)current_data[udp_readout_index+4*i])/1;///2429.4f;
                

                    // extract voltage data
                    floatArray[i+ARRAY_SIZE/2]=((float)voltage_data[udp_readout_index+4*i])/1;//2429.4f;
                }else{
                    printf("Error in UDP data preparation.\n");
                    printf("udp_readout_index %i",udp_readout_index);
                    udp_thread_running = 0;
                    serial_thread_running=0;
                }

                
            }
        

            memcpy(buffer,floatArray,sizeof(floatArray));

            if (sendto(socket_desc_udp_send,buffer, sizeof(buffer),0,(struct sockaddr*)&server_addr,sizeof(server_addr))==-1){
                perror("Error in sending data.");
                close(socket_desc);
                udp_thread_running = 0;
            }

        }

    }// while(1)
    close(socket_desc_udp_send);
    //printf("bye from udp send thread.\n");
    pthread_exit(NULL);
}



void startUDPCommunication(){
    udp_thread_running=1;
    if (pthread_create(&udpThread,NULL,udpSend,NULL)!=0){
        perror("Error creating udp thread");
        exit(EXIT_FAILURE);
    }
}

void stopUDPCommunication(){
    udp_thread_running=0;
    if (pthread_join(udpThread,NULL)!=0){
        perror("Error joingin udp thread");
        exit(EXIT_FAILURE);
    }
}

void startSerialCommunication(){
    serial_thread_running = 1;
    if (pthread_create(&serial_thread,NULL,serialThread,NULL)!=0){
        perror("Error creating serial thread");
        exit(EXIT_FAILURE);
    }
}

void stopSerialCommunication(){
    serial_thread_running = 0;
    if (pthread_join(serial_thread,NULL)!=0){
        perror("Error joingin serial thread");
        exit(EXIT_FAILURE);
    }
}



void udpReceive(){

    // setup communication
    int sockfd;
    struct sockaddr_in server_addr, client_addr;
    socklen_t addr_len = sizeof(server_addr);
    measurement_running = 0;

    char buffer[BUFFER_SIZE_UDP_RECEIVE];

    if ((sockfd=socket(AF_INET,SOCK_DGRAM,0))==-1){
        perror("Sockjet creation failed.");
        exit(EXIT_FAILURE);

    }

    printf("socket createn success.\n");

    memset(&server_addr,0, sizeof(server_addr));
    server_addr.sin_family = AF_INET;
    server_addr.sin_addr.s_addr = INADDR_ANY;
    server_addr.sin_port = htons(PORT_UDP_RECEIVE);

    if (bind(sockfd, (const struct sockaddr*) &server_addr, sizeof(server_addr))==-1){
        perror("Bind failed.\n");
        close(sockfd);
        exit(EXIT_FAILURE);
        udp_receive_thread_running = 0;
    }

    printf("bind success\n");

    while(1){

        ssize_t received_bytes = recvfrom(sockfd, buffer, BUFFER_SIZE_UDP_RECEIVE,0,(struct sockaddr*)&client_addr,&addr_len);
        if (received_bytes ==-1){
            perror("Receive failed.");
            udp_receive_thread_running = 0;
            close(sockfd);
            exit(EXIT_FAILURE);
        }
        


        if (buffer[0]=='s' && buffer[1]=='t' && buffer[2]=='a' && buffer[3]=='r' && buffer[4]=='t'){
            if (measurement_running ==0){
		        printf("===================================================\n");
                printf("start measurement\n");

                // extract filename and add timestamp to it
                filename = buffer+5;
                prepareFiles(filename);

                // start reception
                startSerialCommunication();

                // start udp thread
                startUDPCommunication();

                measurement_running = 1;
            }else{
                printf("measurement already running\n");
            }
        }else if (buffer[0]=='s' && buffer[1]=='t' && buffer[2]=='o' && buffer[3]=='p'){
            if (measurement_running ==1){
                

                //printf("stop serial communication.\n");
                // stop serial reception
                stopSerialCommunication();
                //stop udp communication
                //printf("stop udp communication.\n");
                stopUDPCommunication();

                measurement_running = 0;
                autotrigger_mode = 0;
                continuous_autotr_mode = 0;
                machine.current_state = IDLE_STATE;
                machine.counter =0;

		printf("stop measurement\n");
		printf("===================================================\n");

            }else{
                printf("no measurement running to stop.\n");
            }

        }else if (buffer[0]=='a' && buffer[1]=='u' && buffer[2]=='t' && buffer[3]=='o'){
            if (measurement_running ==0){
                printf("===================================================\n");
                printf("auto trigger measurement\n");

                // set mode to autotrig
                autotrigger_mode=1;

                if (buffer[4]=='c'){
                    continuous_autotr_mode=1;
                    printf("continuous_mode activated\n");
                }

                // set state to idle state
                //machine.current_state = IDLE_STATE;

                // extract filename and add timestamp to it
                filename = buffer+5;
                prepareFiles(filename);
                printf("hello world\n");
                printf("filename %s\n", filename);

                // start reception
                startSerialCommunication();

                // start udp thread
                startUDPCommunication();

                measurement_running = 1;
            }else{
                printf("measurement already running\n");
            }


        }

    }

    close(sockfd);


}



int main() {
   


    udpReceive();

    // wait until user inputs q
    //while(1){
      //  char userInput = getchar();
        //if (userInput =='q'){
          //  break;
        //}
    //}


    return 0;
}

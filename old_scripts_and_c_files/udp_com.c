#include <stdio.h>
#include <string.h>
#include <sys/socket.h>
#include <arpa/inet.h>
#include <stdlib.h>
#include <unistd.h>


#define ARRAY_SIZE 1000



int main(void){
    
    int socket_desc;
    struct sockaddr_in server_addr;
    char server_message[32], client_message[32];
    int server_struct_length = sizeof(server_addr);

    memset(server_message,'\0',sizeof(server_message));
    memset(client_message,'\0',sizeof(client_message));

    socket_desc = socket(AF_INET,SOCK_DGRAM,IPPROTO_UDP);

    if (socket_desc<0){
        printf("Error while creating socket\n");
        return -1;
    }

    printf("Socket created successfully\n");

    // Set port and IP
    server_addr.sin_family = AF_INET;
    server_addr.sin_port = htons(5006);
    server_addr.sin_addr.s_addr = INADDR_ANY;



    // Transmit 1000 float values via UDP
    float floatArray[ARRAY_SIZE];


    printf("asrray size: %ld \n", sizeof(floatArray));
    char buffer[ARRAY_SIZE*4];
    

    float float_value = 0.0f;
    // send data via UDP
    while(1){

        // write ne float
        for (int i = 0;i<ARRAY_SIZE/2;i++){
            floatArray[i]=float_value;
        }
        for (int i = ARRAY_SIZE/2;i<ARRAY_SIZE;i++){
            floatArray[i]=2.0f-float_value;
        }
        float_value+=0.25f;

	if (float_value>2){
	float_value = 0;
	}

        memcpy(buffer,floatArray,sizeof(floatArray));

        if (sendto(socket_desc,buffer, sizeof(buffer),0,(struct sockaddr*)&server_addr,sizeof(server_addr))==-1){
            perror("Error in sending data.");
            close(socket_desc);
            return -1;
        }
        usleep(50000);
    }

     printf("asrray size: %ld \n", sizeof(buffer));

    // Receive something from server
    //ssize_t bytesRead = recvfrom(socket_desc,server_message,sizeof(server_message),0,(struct sockaddr*)&server_addr,&server_struct_length);
    //if (bytesRead<0){
      //  perror("Error receiving message.\n");
       // close(socket_desc);
        //return -1;
   // }

    //printf("Server's response: \n%s \n",server_message);

    return 0;
}

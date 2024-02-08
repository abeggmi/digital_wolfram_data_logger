#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <arpa/inet.h>
#include <time.h>

#define PORT 8585
#define BUFFER_SIZE 32

int main(){
    int sockfd;
    struct sockaddr_in server_addr, client_addr;
    socklen_t addr_len = sizeof(server_addr);

    char buffer[BUFFER_SIZE];

    if ((sockfd=socket(AF_INET,SOCK_DGRAM,0))==-1){
        perror("Sockjet creation failed.");
        exit(EXIT_FAILURE);

    }

    printf("socket createn success.\n");

    memset(&server_addr,0, sizeof(server_addr));
    server_addr.sin_family = AF_INET;
    server_addr.sin_addr.s_addr = INADDR_ANY;
    server_addr.sin_port = htons(PORT);

    if (bind(sockfd, (const struct sockaddr*) &server_addr, sizeof(server_addr))==-1){
        perror("Bind failed.\n");
        close(sockfd);
        exit(EXIT_FAILURE);
    }



    printf("bind success\n");

    char file_name_current[50];
    char file_name_voltage[50];
    char file_name_timestamps[50];

    time_t t = time(NULL);
    struct tm *time_info = localtime(&t);
    char timestamp[15];

    strftime(timestamp,sizeof(timestamp),"%y%m%d%H%M%S",time_info);


    char* filename;

    while(1){
        ssize_t received_bytes = recvfrom(sockfd, buffer, BUFFER_SIZE,0,(struct sockaddr*)&client_addr,&addr_len);
        if (received_bytes ==-1){
            perror("Receive failed.");
            close(sockfd);
            exit(EXIT_FAILURE);
        }


        if (buffer[0]=='s' && buffer[1]=='t' && buffer[2]=='a' && buffer[3]=='r' && buffer[4]=='t'){
             //printf("start process\n");
             printf("nr of characters for filename %u\n",(uint8_t)buffer[5]);
            char* filename = buffer+5;
            snprintf(file_name_current,sizeof(file_name_current),"%s_%s_current.bin",timestamp,filename);
            printf("File name current %s\n",file_name_current);
            printf("Filename: %s\n",filename);
        }else if (buffer[0]=='s' && buffer[1]=='t' && buffer[2]=='o' && buffer[3]=='p'){
            printf("stop process\n");
        }

    }




    close(sockfd);

    return 0;
}
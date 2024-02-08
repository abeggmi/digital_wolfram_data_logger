#include <stdio.h>
#include <time.h>
#include <unistd.h>
#include <sys/time.h>

int main(){
    struct timeval tv1,tv2;

    gettimeofday(&tv1,NULL);

    usleep(2000000);

    gettimeofday(&tv2,NULL);

    printf("Total time = %f seconds\n",(double)(tv2.tv_usec-tv1.tv_usec)/1000000+(double)(tv2.tv_sec-tv1.tv_sec));
    printf("Start time: %f seconds\n",(double)(tv1.tv_usec)/1000000+(double)(tv1.tv_sec));
    printf("Stop time: %f seconds\n",(double)(tv2.tv_usec)/1000000+(double)(tv2.tv_sec));


}
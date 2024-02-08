#include <stdio.h>
#include <time.h>
#include <unistd.h>
#include <sys/time.h>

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



int main(){
    StateMachine machine = {IDLE_STATE,0.0f,0};

    machine.start_time = 0.25f;

    printf("%f", machine.start_time);

    return 0;


}
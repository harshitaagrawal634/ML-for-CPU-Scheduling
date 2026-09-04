// Linear Search - O(n)

#include <stdio.h>
#include <inttypes.h>
#include <stdlib.h>
#include <sys/time.h>
#include <unistd.h>

#define INPUT_SIZE 96683
#define NICE_VALUE 0

#define METHOD_1 15, 17
#define METHOD_2 18, 20
#define METHOD_3 21, 23, 25, 27
/*
static long long a[INPUT_SIZE];
*/
/*
long long a[INPUT_SIZE];
*/
long long *a;
long long target;

void allocate(){
 a = malloc(INPUT_SIZE * sizeof(long long));
}

struct timeval time;
int64_t start,end;

int linear_search(long long arr[], long long n, long long target) {
    for (long long i = 0; i < n; i++) {
        if (arr[i] == target) {
            return i;  // Found at index i
        }
    }
    return -1;  // Not found
}

int64_t getTime() {
    gettimeofday(&time, NULL);
    return time.tv_sec * 1000000 + time.tv_usec;
}

void main() {
    nice(NICE_VALUE);
    allocate();
    
    // Fill array with random values
    for (long long i = 0; i < INPUT_SIZE; i++)
        a[i] = rand() % 1000000;
    
    // Set a random target (could be in the array or not)
    target = rand() % 1000000;
    
    start = getTime();
    int result = linear_search(a, INPUT_SIZE, target);
    end = getTime();
    
    printf("ls,%"PRId64",%"PRId64",%"PRId64"\n", start, end, end - start);
    
    // Free allocated memory
    free(a);
}
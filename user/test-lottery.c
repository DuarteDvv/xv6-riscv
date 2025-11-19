#include "kernel/types.h"
#include "kernel/stat.h"
#include "user/user.h"
#include "user/pstat.h"

#define NCHILD 3
#define SAMPLES 10
#define SAMPLE_INTERVAL 10  // ticks between samples

// Store previous ticks to calculate increments
int prev_ticks[NCHILD];

void
spin(void)
{
  // Infinite CPU-bound loop
  volatile long counter = 0;
  while(1) {
    counter++;
    // Prevent compiler from optimizing away the loop
    if(counter < 0) counter = 0;
  }
  
  exit(0);
}

int
main(int argc, char *argv[])
{
  int pids[NCHILD];
  int tickets[NCHILD] = {30, 20, 10}; // 3:2:1 ratio
  
  printf("Lottery Scheduler Test - 3:2:1 Ticket Ratio\n");
  printf("Process A: %d tickets (expected 50%% CPU)\n", tickets[0]);
  printf("Process B: %d tickets (expected 33%% CPU)\n", tickets[1]);
  printf("Process C: %d tickets (expected 17%% CPU)\n", tickets[2]);
  printf("============================================\n\n");
  
  // Initialize previous ticks
  for(int i = 0; i < NCHILD; i++) {
    prev_ticks[i] = 0;
  }
  
  // Create three child processes with different ticket counts
  for(int i = 0; i < NCHILD; i++) {
    pids[i] = fork();
    if(pids[i] == 0) {
      // Child process - set tickets IMMEDIATELY before spinning
      if(settickets(tickets[i]) != 0) {
        printf("ERROR: settickets failed for process %d\n", i);
        exit(1);
      }
      spin();  // Never returns
    } else if(pids[i] < 0) {
      printf("ERROR: fork failed\n");
      exit(1);
    }
  }
  
  // Give processes time to set tickets and start running
  pause(5);
  
  // Parent process: periodically sample process info
  struct pstat ps;
  int total_ticks_delta[NCHILD];
  
  // Initialize totals
  for(int i = 0; i < NCHILD; i++) {
    total_ticks_delta[i] = 0;
  }
  
  // Print CSV header for plotting
  printf("\n# CSV Data for Plotting (Time,ProcessA,ProcessB,ProcessC)\n");
  printf("# Time is in sample number, values are cumulative ticks\n");
  printf("Time,ProcessA_ticks,ProcessB_ticks,ProcessC_ticks\n");
  
  for(int s = 0; s < SAMPLES; s++) {
    pause(SAMPLE_INTERVAL);
    
    if(getpinfo(&ps) == 0) {
      int current_ticks[NCHILD];
      int found[NCHILD] = {0, 0, 0};
      
      // Collect current ticks for all children
      for(int i = 0; i < NCHILD; i++) {
        current_ticks[i] = 0;
        for(int j = 0; j < NPROC; j++) {
          if(ps.inuse[j] && ps.pid[j] == pids[i]) {
            current_ticks[i] = ps.ticks[j];
            found[i] = 1;
            break;
          }
        }
      }
      
      // Check if all processes found
      int all_found = 1;
      for(int i = 0; i < NCHILD; i++) {
        if(!found[i]) {
          all_found = 0;
          break;
        }
      }
      
      if(all_found) {
        // Calculate deltas
        for(int i = 0; i < NCHILD; i++) {
          int delta = current_ticks[i] - prev_ticks[i];
          total_ticks_delta[i] += delta;
          prev_ticks[i] = current_ticks[i];
        }
        
        // Print CSV data: sample_number, ticks_A, ticks_B, ticks_C
        printf("%d,%d,%d,%d\n", s, current_ticks[0], current_ticks[1], current_ticks[2]);
      }
    }
  }
  
  // Kill all children
  for(int i = 0; i < NCHILD; i++) {
    kill(pids[i]);
    wait(0);
  }
  
  // Print final statistics
  printf("\n============================================\n");
  printf("Final CPU Distribution:\n");
  printf("============================================\n");
  
  int grand_total = 0;
  for(int i = 0; i < NCHILD; i++) {
    grand_total += total_ticks_delta[i];
  }
  
  if(grand_total > 0) {
    for(int i = 0; i < NCHILD; i++) {
      int cpu_percent = (total_ticks_delta[i] * 100) / grand_total;
      int expected_percent = (tickets[i] * 100) / (tickets[0] + tickets[1] + tickets[2]);
      printf("Process %c: %d tickets\n", 'A' + i, tickets[i]);
      printf("  Total ticks: %d\n", total_ticks_delta[i]);
      printf("  CPU share: %d%% (expected: %d%%)\n", cpu_percent, expected_percent);
      
      // Check if within reasonable range (±10%)
      int diff = cpu_percent - expected_percent;
      if(diff < 0) diff = -diff;
      if(diff <= 10) {
        printf("  Status: PASS\n");
      } else {
        printf("  Status: FAIL (difference: %d%%)\n", diff);
      }
      printf("\n");
    }
  }
  
  printf("Test completed!\n");
  printf("\nTo plot the results, extract CSV data and use plot_lottery.py\n");
  exit(0);
}

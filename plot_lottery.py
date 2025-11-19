#!/usr/bin/env python3
"""
Plot lottery scheduler results
Usage: 
  1. Run test-lottery in xv6 and save output: test-lottery > results.txt
  2. Run this script: python3 plot_lottery.py results.txt
"""

import sys
import matplotlib.pyplot as plt
import numpy as np

def parse_data(filename):
    """Parse CSV data from test output"""
    time = []
    process_a = []
    process_b = []
    process_c = []
    
    with open(filename, 'r') as f:
        in_csv = False
        for line in f:
            line = line.strip()
            
            # Look for CSV header
            if line.startswith('Time,ProcessA'):
                in_csv = True
                continue
            
            # Stop at final statistics
            if line.startswith('=====') and in_csv:
                break
            
            # Parse CSV data
            if in_csv and line and not line.startswith('#'):
                try:
                    parts = line.split(',')
                    if len(parts) == 4:
                        time.append(int(parts[0]))
                        process_a.append(int(parts[1]))
                        process_b.append(int(parts[2]))
                        process_c.append(int(parts[3]))
                except ValueError:
                    continue
    
    return time, process_a, process_b, process_c

def plot_results(time, process_a, process_b, process_c):
    """Create plots showing lottery scheduler behavior"""
    
    # Create figure with two subplots
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10))
    
    # Plot 1: Cumulative ticks over time
    ax1.plot(time, process_a, 'b-', linewidth=2, label='Process A (30 tickets)', marker='o', markersize=4)
    ax1.plot(time, process_b, 'g-', linewidth=2, label='Process B (20 tickets)', marker='s', markersize=4)
    ax1.plot(time, process_c, 'r-', linewidth=2, label='Process C (10 tickets)', marker='^', markersize=4)
    
    ax1.set_xlabel('Sample Number', fontsize=12)
    ax1.set_ylabel('Cumulative Ticks', fontsize=12)
    ax1.set_title('Lottery Scheduler: Cumulative CPU Time Over Time\n(3:2:1 Ticket Ratio)', fontsize=14, fontweight='bold')
    ax1.legend(loc='upper left', fontsize=11)
    ax1.grid(True, alpha=0.3)
    
    # Plot 2: CPU share percentages over time
    if len(time) > 0:
        total = np.array(process_a) + np.array(process_b) + np.array(process_c)
        # Avoid division by zero
        total = np.where(total == 0, 1, total)
        
        pct_a = (np.array(process_a) / total) * 100
        pct_b = (np.array(process_b) / total) * 100
        pct_c = (np.array(process_c) / total) * 100
        
        ax2.plot(time, pct_a, 'b-', linewidth=2, label='Process A', marker='o', markersize=4)
        ax2.plot(time, pct_b, 'g-', linewidth=2, label='Process B', marker='s', markersize=4)
        ax2.plot(time, pct_c, 'r-', linewidth=2, label='Process C', marker='^', markersize=4)
        
        # Add expected value lines
        ax2.axhline(y=50, color='b', linestyle='--', alpha=0.5, label='Expected A: 50%')
        ax2.axhline(y=33, color='g', linestyle='--', alpha=0.5, label='Expected B: 33%')
        ax2.axhline(y=17, color='r', linestyle='--', alpha=0.5, label='Expected C: 17%')
        
        ax2.set_xlabel('Sample Number', fontsize=12)
        ax2.set_ylabel('CPU Share (%)', fontsize=12)
        ax2.set_title('CPU Share Percentage Over Time', fontsize=14, fontweight='bold')
        ax2.legend(loc='right', fontsize=10)
        ax2.grid(True, alpha=0.3)
        ax2.set_ylim([0, 100])
    
    plt.tight_layout()
    plt.savefig('lottery_scheduler_results.png', dpi=300, bbox_inches='tight')
    print(f"Plot saved as 'lottery_scheduler_results.png'")
    
    # Print statistics
    if len(time) > 0 and len(process_a) > 0:
        total_a = process_a[-1]
        total_b = process_b[-1]
        total_c = process_c[-1]
        total_all = total_a + total_b + total_c
        
        if total_all > 0:
            print("\nFinal Statistics:")
            print(f"Process A: {total_a} ticks ({(total_a/total_all)*100:.1f}%)")
            print(f"Process B: {total_b} ticks ({(total_b/total_all)*100:.1f}%)")
            print(f"Process C: {total_c} ticks ({(total_c/total_all)*100:.1f}%)")
            
            # Calculate ratio
            if total_c > 0:
                ratio_a = total_a / total_c
                ratio_b = total_b / total_c
                print(f"\nActual ratio A:B:C = {ratio_a:.2f}:{ratio_b:.2f}:1.00")
                print(f"Expected ratio    = 3.00:2.00:1.00")
    
    plt.show()

if __name__ == '__main__':
    if len(sys.argv) != 2:
        print("Usage: python3 plot_lottery.py <results_file>")
        print("\nExample:")
        print("  1. In xv6: test-lottery > /path/to/results.txt")
        print("  2. On host: python3 plot_lottery.py results.txt")
        sys.exit(1)
    
    filename = sys.argv[1]
    
    try:
        time, process_a, process_b, process_c = parse_data(filename)
        
        if len(time) == 0:
            print("Error: No data found in file")
            print("Make sure the file contains CSV output from test-lottery")
            sys.exit(1)
        
        print(f"Loaded {len(time)} samples")
        plot_results(time, process_a, process_b, process_c)
        
    except FileNotFoundError:
        print(f"Error: File '{filename}' not found")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

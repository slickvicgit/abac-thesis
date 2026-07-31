#!/usr/bin/env python3
"""
Resource Monitor Script
Captures Docker stats every second during a test run.
"""

import subprocess
import time
import csv
import sys
from datetime import datetime

def get_stats():
    """Run docker stats and return the output."""
    try:
        result = subprocess.run(
            ['docker', 'stats', '--no-stream', '--format', 'table {{.Container}},{{.CPUPerc}},{{.MemUsage}}'],
            capture_output=True,
            text=True,
            check=True
        )
        lines = result.stdout.strip().split('\n')
        # Skip header line
        data_lines = [line for line in lines if line and not line.startswith('CONTAINER')]
        parsed = []
        for line in data_lines:
            parts = line.split(',')
            if len(parts) >= 3:
                # Clean CPU percentage
                cpu = parts[1].strip().replace('%', '')
                # Clean memory usage (extract just the number)
                mem_raw = parts[2].strip()
                mem_parts = mem_raw.split('/')
                mem_used = mem_parts[0].strip().replace('MiB', '').replace('GiB', '')
                parsed.append({
                    'container': parts[0].strip(),
                    'cpu_percent': float(cpu),
                    'mem_used_mb': float(mem_used)
                })
        return parsed
    except Exception as e:
        print(f"Error getting stats: {e}", file=sys.stderr)
        return []

def main(duration_seconds=120):
    """Run stats collection for the specified duration."""
    print(f"Collecting stats every second for {duration_seconds} seconds...")
    print(f"Start time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    with open('resource_data/resource_stats.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['timestamp', 'container', 'cpu_percent', 'mem_used_mb'])
        
        for i in range(duration_seconds):
            stats = get_stats()
            timestamp = datetime.now().isoformat()
            for stat in stats:
                writer.writerow([
                    timestamp,
                    stat['container'],
                    stat['cpu_percent'],
                    stat['mem_used_mb']
                ])
            if (i + 1) % 10 == 0:
                print(f"  Captured {i + 1}/{duration_seconds} samples")
            time.sleep(1)
    
    print(f"\nStats collection complete: {duration_seconds} samples")
    print(f"Data saved to: resource_data/resource_stats.csv")

if __name__ == "__main__":
    # Default to 5 minutes (300 seconds)
    duration = 300
    if len(sys.argv) > 1:
        duration = int(sys.argv[1])
    main(duration)

#!/usr/bin/env python3
"""
Resource Monitor for ABAC Performance Testing
Captures CPU, Memory, and Latency metrics during test runs
"""

import psutil
import time
import csv
import json
import argparse
import subprocess
import docker
from datetime import datetime
import os
import threading
import requests

class ResourceMonitor:
    def __init__(self, output_dir="resource_logs", interval=0.5, container_names=None):
        self.output_dir = output_dir
        self.interval = interval
        self.running = False
        self.metrics = []
        self.start_time = None
        self.end_time = None
        
        # Container names to monitor
        self.container_names = container_names or [
            "balana-engine",
            "authzforce-engine", 
            "opa-engine",
            "keypass-db"
        ]
        
        # Try to connect to Docker
        try:
            self.docker_client = docker.from_env()
            print(f"✅ Docker client connected. Monitoring: {', '.join(self.container_names)}")
        except Exception as e:
            print(f"⚠️ Docker client not available: {e}")
            print("   Will monitor host only.")
            self.docker_client = None
        
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        
        # Track test start time
        self.test_start_time = None
        self.request_count = 0
        self.total_latency = 0.0
        self.latencies = []

    def get_docker_container_stats(self):
        """Get CPU and memory stats for each container."""
        container_stats = {}
        
        if self.docker_client is None:
            return container_stats
        
        try:
            for container_name in self.container_names:
                try:
                    container = self.docker_client.containers.get(container_name)
                    stats = container.stats(stream=False)
                    
                    # CPU calculation
                    cpu_delta = stats['cpu_stats']['cpu_usage']['total_usage'] - stats['precpu_stats']['cpu_usage']['total_usage']
                    system_delta = stats['cpu_stats']['system_cpu_usage'] - stats['precpu_stats']['system_cpu_usage']
                    
                    if system_delta > 0 and cpu_delta > 0:
                        cpu_percent = (cpu_delta / system_delta) * 100.0 * len(stats['cpu_stats']['cpu_usage'].get('percpu_usage', [1]))
                    else:
                        cpu_percent = 0.0
                    
                    # Memory
                    mem_usage = stats['memory_stats']['usage']
                    mem_limit = stats['memory_stats']['limit']
                    mem_percent = (mem_usage / mem_limit) * 100.0 if mem_limit > 0 else 0
                    
                    # Network (optional)
                    net_rx = stats.get('networks', {}).get('eth0', {}).get('rx_bytes', 0)
                    net_tx = stats.get('networks', {}).get('eth0', {}).get('tx_bytes', 0)
                    
                    container_stats[container_name] = {
                        'cpu_percent': cpu_percent,
                        'mem_usage_mb': mem_usage / (1024 * 1024),
                        'mem_limit_mb': mem_limit / (1024 * 1024),
                        'mem_percent': mem_percent,
                        'net_rx_mb': net_rx / (1024 * 1024),
                        'net_tx_mb': net_tx / (1024 * 1024),
                    }
                except Exception as e:
                    # Container might not be running
                    pass
        except Exception as e:
            pass
        
        return container_stats

    def get_host_stats(self):
        """Get host-level CPU and memory stats."""
        cpu_percent = psutil.cpu_percent(interval=None)
        cpu_per_core = psutil.cpu_percent(interval=None, percpu=True)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        net_io = psutil.net_io_counters()
        
        return {
            'timestamp': datetime.now().isoformat(),
            'host_cpu_percent': cpu_percent,
            'host_cpu_per_core': cpu_per_core,
            'host_mem_total_mb': memory.total / (1024 * 1024),
            'host_mem_available_mb': memory.available / (1024 * 1024),
            'host_mem_used_mb': memory.used / (1024 * 1024),
            'host_mem_percent': memory.percent,
            'host_disk_used_mb': disk.used / (1024 * 1024),
            'host_disk_free_mb': disk.free / (1024 * 1024),
            'host_disk_percent': disk.percent,
            'host_net_rx_mb': net_io.bytes_recv / (1024 * 1024),
            'host_net_tx_mb': net_io.bytes_sent / (1024 * 1024),
        }

    def record_latency(self, latency_ms):
        """Record a single latency measurement."""
        self.request_count += 1
        self.total_latency += latency_ms
        self.latencies.append(latency_ms)

    def collect_snapshot(self):
        """Collect a single snapshot of all metrics."""
        snapshot = self.get_host_stats()
        
        # Add container stats
        container_stats = self.get_docker_container_stats()
        for container_name, stats in container_stats.items():
            for key, value in stats.items():
                snapshot[f"{container_name}_{key}"] = value
        
        # Add latency stats if available
        if self.latencies:
            snapshot['request_count'] = self.request_count
            snapshot['avg_latency_ms'] = sum(self.latencies) / len(self.latencies) if self.latencies else 0
            snapshot['min_latency_ms'] = min(self.latencies) if self.latencies else 0
            snapshot['max_latency_ms'] = max(self.latencies) if self.latencies else 0
            if len(self.latencies) > 0:
                sorted_lat = sorted(self.latencies)
                snapshot['p95_latency_ms'] = sorted_lat[int(0.95 * len(sorted_lat))]
                snapshot['p99_latency_ms'] = sorted_lat[int(0.99 * len(sorted_lat))]
        
        return snapshot

    def start_monitoring(self, duration_seconds=None):
        """Start continuous monitoring until stopped or duration reached."""
        self.running = True
        self.start_time = time.time()
        sample_count = 0
        
        print(f"🔄 Starting resource monitoring (interval: {self.interval}s)...")
        if duration_seconds:
            print(f"   Duration: {duration_seconds}s")
        print("   Press Ctrl+C to stop early\n")
        
        try:
            while self.running:
                if duration_seconds:
                    elapsed = time.time() - self.start_time
                    if elapsed >= duration_seconds:
                        break
                
                snapshot = self.collect_snapshot()
                self.metrics.append(snapshot)
                sample_count += 1
                
                if sample_count % 20 == 0:
                    print(f"   Collected {sample_count} samples...")
                
                time.sleep(self.interval)
        except KeyboardInterrupt:
            print("\n⚠️ Monitoring stopped by user.")
        
        self.running = False
        self.end_time = time.time()
        print(f"✅ Monitoring stopped. Collected {len(self.metrics)} samples over {self.end_time - self.start_time:.1f}s.")
        return self.metrics

    def stop_monitoring(self):
        """Signal the monitoring loop to stop."""
        self.running = False

    def save_to_csv(self, filename=None):
        """Save collected metrics to a CSV file."""
        if not self.metrics:
            print("⚠️ No metrics to save.")
            return None
        
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{self.output_dir}/metrics_{timestamp}.csv"
        
        # Get all unique keys
        all_keys = set()
        for m in self.metrics:
            all_keys.update(m.keys())
        all_keys = sorted(all_keys)
        
        with open(filename, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=all_keys)
            writer.writeheader()
            for m in self.metrics:
                writer.writerow(m)
        
        print(f"✅ Metrics saved to: {filename}")
        return filename

    def save_summary(self, filename=None):
        """Save a summary of the collected metrics."""
        if not self.metrics:
            print("⚠️ No metrics to summarize.")
            return None
        
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{self.output_dir}/summary_{timestamp}.txt"
        
        with open(filename, 'w') as f:
            f.write("=" * 70 + "\n")
            f.write("RESOURCE MONITORING SUMMARY\n")
            f.write("=" * 70 + "\n")
            f.write(f"Samples: {len(self.metrics)}\n")
            f.write(f"Interval: {self.interval}s\n")
            f.write(f"Duration: {self.end_time - self.start_time:.1f}s\n")
            f.write("=" * 70 + "\n\n")
            
            # Host CPU
            host_cpu_values = [m['host_cpu_percent'] for m in self.metrics if 'host_cpu_percent' in m]
            if host_cpu_values:
                f.write("--- HOST CPU ---\n")
                f.write(f"  Min:  {min(host_cpu_values):.2f}%\n")
                f.write(f"  Max:  {max(host_cpu_values):.2f}%\n")
                f.write(f"  Mean: {sum(host_cpu_values)/len(host_cpu_values):.2f}%\n")
                f.write(f"  P95:  {sorted(host_cpu_values)[int(0.95*len(host_cpu_values))]:.2f}%\n\n")
            
            # Host Memory
            host_mem_values = [m['host_mem_percent'] for m in self.metrics if 'host_mem_percent' in m]
            if host_mem_values:
                f.write("--- HOST MEMORY ---\n")
                f.write(f"  Min:  {min(host_mem_values):.2f}%\n")
                f.write(f"  Max:  {max(host_mem_values):.2f}%\n")
                f.write(f"  Mean: {sum(host_mem_values)/len(host_mem_values):.2f}%\n\n")
            
            # Balana
            balana_cpu = [m.get('balana-engine_cpu_percent', 0) for m in self.metrics if 'balana-engine_cpu_percent' in m]
            balana_mem = [m.get('balana-engine_mem_percent', 0) for m in self.metrics if 'balana-engine_mem_percent' in m]
            if balana_cpu:
                f.write("--- BALANA ENGINE ---\n")
                f.write(f"  CPU - Mean: {sum(balana_cpu)/len(balana_cpu):.2f}%\n")
                f.write(f"  CPU - Max:  {max(balana_cpu):.2f}%\n")
                f.write(f"  Mem - Mean: {sum(balana_mem)/len(balana_mem):.2f}%\n")
                f.write(f"  Mem - Max:  {max(balana_mem):.2f}%\n\n")
            
            # AuthZForce
            authz_cpu = [m.get('authzforce-engine_cpu_percent', 0) for m in self.metrics if 'authzforce-engine_cpu_percent' in m]
            authz_mem = [m.get('authzforce-engine_mem_percent', 0) for m in self.metrics if 'authzforce-engine_mem_percent' in m]
            if authz_cpu:
                f.write("--- AUTHZFORCE ENGINE ---\n")
                f.write(f"  CPU - Mean: {sum(authz_cpu)/len(authz_cpu):.2f}%\n")
                f.write(f"  CPU - Max:  {max(authz_cpu):.2f}%\n")
                f.write(f"  Mem - Mean: {sum(authz_mem)/len(authz_mem):.2f}%\n")
                f.write(f"  Mem - Max:  {max(authz_mem):.2f}%\n\n")
            
            # OPA
            opa_cpu = [m.get('opa-engine_cpu_percent', 0) for m in self.metrics if 'opa-engine_cpu_percent' in m]
            opa_mem = [m.get('opa-engine_mem_percent', 0) for m in self.metrics if 'opa-engine_mem_percent' in m]
            if opa_cpu:
                f.write("--- OPA ENGINE ---\n")
                f.write(f"  CPU - Mean: {sum(opa_cpu)/len(opa_cpu):.2f}%\n")
                f.write(f"  CPU - Max:  {max(opa_cpu):.2f}%\n")
                f.write(f"  Mem - Mean: {sum(opa_mem)/len(opa_mem):.2f}%\n")
                f.write(f"  Mem - Max:  {max(opa_mem):.2f}%\n\n")
            
            # Latency stats
            avg_lat = [m.get('avg_latency_ms', 0) for m in self.metrics if 'avg_latency_ms' in m and m.get('avg_latency_ms', 0) > 0]
            if avg_lat:
                f.write("--- LATENCY STATISTICS ---\n")
                f.write(f"  Avg Latency: {sum(avg_lat)/len(avg_lat):.2f} ms\n")
                f.write(f"  Max Avg:     {max(avg_lat):.2f} ms\n\n")
        
        print(f"✅ Summary saved to: {filename}")
        return filename

    def run(self, duration=60):
        """Run monitoring for a specified duration."""
        print(f"\n🚀 Starting Resource Monitor for {duration}s...")
        self.start_monitoring(duration_seconds=duration)
        
        csv_file = self.save_to_csv()
        summary_file = self.save_summary()
        
        return csv_file, summary_file


def main():
    parser = argparse.ArgumentParser(description='Resource monitor for ABAC performance testing')
    parser.add_argument('--duration', '-d', type=int, default=120, 
                        help='Monitoring duration in seconds (default: 120)')
    parser.add_argument('--interval', '-i', type=float, default=0.5,
                        help='Sampling interval in seconds (default: 0.5)')
    parser.add_argument('--output', '-o', type=str, default='resource_logs',
                        help='Output directory (default: resource_logs)')
    
    args = parser.parse_args()
    
    print(f"\n🚀 Starting Resource Monitor...")
    print(f"   Duration: {args.duration}s")
    print(f"   Interval: {args.interval}s")
    print(f"   Output:   {args.output}\n")
    
    monitor = ResourceMonitor(
        output_dir=args.output,
        interval=args.interval
    )
    
    monitor.run(duration=args.duration)


if __name__ == "__main__":
    main()

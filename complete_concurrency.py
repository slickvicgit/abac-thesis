#!/usr/bin/env python3
"""
ABAC Concurrency Performance Test
Tests Balana under concurrent workloads using asyncio + aiohttp
Concurrency levels: 1, 10, 50, 200
"""

import asyncio
import aiohttp
import time
import csv
import json
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
from datetime import datetime

# --- Configuration ---
BALANA_URL = "http://localhost:8080/pdp/v3"
HEADERS = {
    "Content-Type": "application/xml",
    "Accept": "application/xml",
    "Fiware-Service": "keypass"
}

# Load the XACML request
with open("request.xml", "r") as f:
    REQUEST_XML = f.read()

# Concurrency levels to test (from methodology Section 3.5.4)
CONCURRENCY_LEVELS = [1, 10, 50, 200]
REQUESTS_PER_LEVEL = 1000  # 1000 requests per concurrency level
TEST_DURATION_SECONDS = 60  # Each test runs for 60 seconds

# --- Test Functions ---

async def send_request(session, url, data, headers):
    """Send a single XACML request and return latency in milliseconds."""
    start_time = time.perf_counter()
    try:
        async with session.post(url, data=data, headers=headers) as response:
            await response.text()
            end_time = time.perf_counter()
            return (end_time - start_time) * 1000, response.status
    except Exception as e:
        return None, None

async def run_concurrency_test(concurrency_level, num_requests, url, data, headers):
    """
    Run a concurrency test with specified number of concurrent workers.
    Returns list of latencies and status codes.
    """
    print(f"\n--- Testing concurrency: {concurrency_level} concurrent workers ---")
    print(f"  Sending {num_requests} total requests...")
    
    latencies = []
    statuses = []
    errors = 0
    
    # Semaphore to limit concurrent requests
    semaphore = asyncio.Semaphore(concurrency_level)
    
    async def limited_request(session):
        nonlocal errors
        async with semaphore:
            latency, status = await send_request(session, url, data, headers)
            if latency is not None:
                latencies.append(latency)
                statuses.append(status)
            else:
                errors += 1
            return latency, status
    
    # Create a single session for all requests
    connector = aiohttp.TCPConnector(limit=concurrency_level * 2)
    async with aiohttp.ClientSession(connector=connector) as session:
        # Create all tasks
        tasks = [limited_request(session) for _ in range(num_requests)]
        
        # Start timing
        start_time = time.perf_counter()
        
        # Wait for all tasks to complete
        await asyncio.gather(*tasks)
        
        # End timing
        end_time = time.perf_counter()
        total_time = end_time - start_time
    
    # Calculate statistics
    if latencies:
        mean_latency = sum(latencies) / len(latencies)
        sorted_latencies = sorted(latencies)
        p95 = sorted_latencies[int(0.95 * len(sorted_latencies))]
        p99 = sorted_latencies[int(0.99 * len(sorted_latencies))]
        min_latency = min(latencies)
        max_latency = max(latencies)
        std_dev = (sum((x - mean_latency) ** 2 for x in latencies) / len(latencies)) ** 0.5
        
        # Throughput = total successful requests / total time
        throughput = len(latencies) / total_time
        
        print(f"\n  Results for concurrency {concurrency_level}:")
        print(f"    Total requests: {len(latencies)}")
        print(f"    Errors: {errors}")
        print(f"    Total time: {total_time:.2f} seconds")
        print(f"    Mean latency: {mean_latency:.2f} ms")
        print(f"    Median latency: {sorted_latencies[len(sorted_latencies)//2]:.2f} ms")
        print(f"    95th percentile: {p95:.2f} ms")
        print(f"    99th percentile: {p99:.2f} ms")
        print(f"    Min latency: {min_latency:.2f} ms")
        print(f"    Max latency: {max_latency:.2f} ms")
        print(f"    Std deviation: {std_dev:.2f} ms")
        print(f"    Throughput: {throughput:.2f} requests/second")
        
        return {
            "concurrency": concurrency_level,
            "latencies": latencies,
            "mean_latency_ms": mean_latency,
            "median_latency_ms": sorted_latencies[len(sorted_latencies)//2],
            "p95_latency_ms": p95,
            "p99_latency_ms": p99,
            "min_latency_ms": min_latency,
            "max_latency_ms": max_latency,
            "std_dev_ms": std_dev,
            "throughput_req_per_sec": throughput,
            "total_requests": len(latencies),
            "errors": errors,
            "total_time_seconds": total_time
        }
    else:
        print(f"  ⚠️ No successful requests for concurrency {concurrency_level}")
        return None

async def main():
    """Run all concurrency tests and save results."""
    print("=" * 60)
    print("ABAC CONCURRENCY PERFORMANCE TEST")
    print(f"Testing concurrency levels: {CONCURRENCY_LEVELS}")
    print(f"Requests per level: {REQUESTS_PER_LEVEL}")
    print("=" * 60)
    
    all_results = []
    all_latencies = []
    
    for level in CONCURRENCY_LEVELS:
        result = await run_concurrency_test(
            level,
            REQUESTS_PER_LEVEL,
            BALANA_URL,
            REQUEST_XML,
            HEADERS
        )
        if result:
            all_results.append(result)
            # Store latencies for combined analysis
            for lat in result["latencies"]:
                all_latencies.append({
                    "concurrency": level,
                    "latency_ms": lat
                })
    
    # --- Save Results ---
    
    # 1. Save summary statistics to CSV
    summary_file = "concurrency_summary.csv"
    with open(summary_file, "w", newline="") as f:
        fieldnames = [
            "concurrency",
            "mean_latency_ms",
            "median_latency_ms",
            "p95_latency_ms",
            "p99_latency_ms",
            "min_latency_ms",
            "max_latency_ms",
            "std_dev_ms",
            "throughput_req_per_sec",
            "total_requests",
            "errors",
            "total_time_seconds"
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for result in all_results:
            # Remove latencies list from the data
            row = {k: v for k, v in result.items() if k != "latencies"}
            writer.writerow(row)
    
    print(f"\n✅ Summary saved to: {summary_file}")
    
    # 2. Save all individual latencies to CSV
    individual_file = "concurrency_latencies.csv"
    with open(individual_file, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["concurrency", "latency_ms"])
        writer.writeheader()
        for entry in all_latencies:
            writer.writerow(entry)
    
    print(f"✅ Individual latencies saved to: {individual_file}")
    
    # 3. Save to JSON for easy loading later
    json_file = "concurrency_results.json"
    with open(json_file, "w") as f:
        json.dump(all_results, f, indent=2)
    
    print(f"✅ Results saved to: {json_file}")
    
    # --- Generate Figures ---
    generate_figures(all_results)
    
    print("\n" + "=" * 60)
    print("CONCURRENCY TESTING COMPLETE!")
    print("=" * 60)

def generate_figures(results):
    """Generate Figures 4.2 and 4.3 from real data."""
    
    # Create DataFrame
    df = pd.DataFrame(results)
    
    # ---- Figure 4.2: Latency by Concurrency Level ----
    plt.figure(figsize=(10, 6))
    bars = plt.bar(df['concurrency'], df['mean_latency_ms'], color='skyblue', alpha=0.7)
    
    # Add value labels on top of bars
    for bar, val in zip(bars, df['mean_latency_ms']):
        plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1, 
                 f"{val:.1f} ms", ha='center', va='bottom', fontsize=11)
    
    plt.title('ABAC Policy Evaluation Latency by Concurrency Level', fontsize=14)
    plt.xlabel('Concurrency Level (requests/second)', fontsize=12)
    plt.ylabel('Mean Latency (ms)', fontsize=12)
    plt.xticks(df['concurrency'], df['concurrency'])
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig('figure_4.2_latency_by_concurrency.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("✅ Figure 4.2 saved: figure_4.2_latency_by_concurrency.png")
    
    # ---- Figure 4.3: Throughput vs. Concurrency Level ----
    plt.figure(figsize=(10, 6))
    plt.plot(df['concurrency'], df['throughput_req_per_sec'], 
             marker='o', linewidth=2, markersize=8, color='green')
    
    # Add value labels on points
    for i, row in df.iterrows():
        plt.text(row['concurrency'], row['throughput_req_per_sec'] + 2, 
                 f"{row['throughput_req_per_sec']:.0f} req/s", 
                 ha='center', va='bottom', fontsize=11)
    
    plt.title('ABAC Throughput vs. Concurrency Level', fontsize=14)
    plt.xlabel('Concurrency Level (requests/second)', fontsize=12)
    plt.ylabel('Throughput (requests/second)', fontsize=12)
    plt.xticks(df['concurrency'], df['concurrency'])
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig('figure_4.3_throughput_by_concurrency.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("✅ Figure 4.3 saved: figure_4.3_throughput_by_concurrency.png")
    
    # ---- Combined Figure (for reference) ----
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
    
    # Subplot 1: Latency
    bars = ax1.bar(df['concurrency'], df['mean_latency_ms'], color='skyblue', alpha=0.7)
    for bar, val in zip(bars, df['mean_latency_ms']):
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1, 
                 f"{val:.1f} ms", ha='center', va='bottom', fontsize=10)
    ax1.set_title('Latency by Concurrency Level')
    ax1.set_xlabel('Concurrency (req/s)')
    ax1.set_ylabel('Mean Latency (ms)')
    ax1.grid(True, alpha=0.3)
    ax1.set_xticks(df['concurrency'])
    ax1.set_xticklabels(df['concurrency'])
    
    # Subplot 2: Throughput
    ax2.plot(df['concurrency'], df['throughput_req_per_sec'], 
             marker='o', linewidth=2, markersize=8, color='green')
    for i, row in df.iterrows():
        ax2.text(row['concurrency'], row['throughput_req_per_sec'] + 2, 
                 f"{row['throughput_req_per_sec']:.0f}", 
                 ha='center', va='bottom', fontsize=10)
    ax2.set_title('Throughput vs. Concurrency Level')
    ax2.set_xlabel('Concurrency (req/s)')
    ax2.set_ylabel('Throughput (req/s)')
    ax2.grid(True, alpha=0.3)
    ax2.set_xticks(df['concurrency'])
    ax2.set_xticklabels(df['concurrency'])
    
    plt.tight_layout()
    plt.savefig('figure_4.2_4.3_combined.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("✅ Combined figure saved: figure_4.2_4.3_combined.png")
    
    # ---- Summary Statistics Table (for your thesis) ----
    print("\n" + "=" * 60)
    print("CONCURRENCY TEST SUMMARY STATISTICS")
    print("=" * 60)
    print(df[['concurrency', 'mean_latency_ms', 'p95_latency_ms', 
              'throughput_req_per_sec']].to_string(index=False))
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(main())

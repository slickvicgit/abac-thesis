#!/usr/bin/env python3
"""
ABAC Policy Performance Tester
Sends XACML requests to Balana or AuthZForce PDP and measures response time.
"""

import time
import csv
import argparse
import requests
from pathlib import Path

# Configuration
ENGINES = {
    "balana": {
        "url": "http://localhost:8080/pdp/v3",
        "headers": {
            "Content-Type": "application/xml",
            "Accept": "application/xml",
            "Fiware-Service": "keypass"
        }
    },
    "authzforce": {
        "url": "http://localhost:8081/authzforce-ce/domains/V5mdbIrYEfGulH4hLW__4g/pdp",
        "headers": {
            "Content-Type": "application/xml",
            "Accept": "application/xml"
        }
    }
}

def send_request(url, headers, request_xml):
    """Send a single XACML request and return the response time."""
    start_time = time.perf_counter()
    response = requests.post(url, data=request_xml, headers=headers, timeout=5)
    end_time = time.perf_counter()
    return end_time - start_time, response.status_code, response.text

def run_test(engine="balana", request_file="xacml-policies/request.xml", iterations=100, warmup=10):
    """Run multiple iterations and save results to CSV."""
    
    # Get engine config
    if engine not in ENGINES:
        print(f"❌ Unknown engine: {engine}. Available: {', '.join(ENGINES.keys())}")
        return
    
    config = ENGINES[engine]
    url = config["url"]
    headers = config["headers"]
    
    # Load the XACML request template
    try:
        with open(request_file, "r") as f:
            request_xml = f.read()
    except FileNotFoundError:
        print(f"❌ Request file not found: {request_file}")
        return
    
    print(f"🧪 Testing {engine.upper()}...")
    print(f"   URL: {url}")
    print(f"   Requests: {iterations}")
    print(f"   Warmup: {warmup}")
    print(f"   Request file: {request_file}")
    print("-" * 50)
    
    # Warmup phase
    if warmup > 0:
        print(f"🔄 Warmup phase ({warmup} requests)...")
        for i in range(warmup):
            try:
                send_request(url, headers, request_xml)
            except:
                pass
            if (i + 1) % 10 == 0:
                print(f"   Warmup: {i+1}/{warmup}")
    
    # Actual test
    print(f"📊 Starting test ({iterations} requests)...")
    results = []
    successes = 0
    failures = 0
    
    for i in range(iterations):
        try:
            latency, status, response = send_request(url, headers, request_xml)
            latency_ms = latency * 1000
            
            results.append({
                "iteration": i + 1,
                "latency_ms": latency_ms,
                "status": status,
                "response_length": len(response)
            })
            
            if status == 200:
                successes += 1
            else:
                failures += 1
                
        except Exception as e:
            failures += 1
            results.append({
                "iteration": i + 1,
                "latency_ms": 0,
                "status": 0,
                "response_length": 0
            })
            continue
        
        # Progress indicator
        if (i + 1) % 100 == 0:
            print(f"   Progress: {i+1}/{iterations} requests completed")
    
    # Summary
    print("-" * 50)
    print("📊 RESULTS:")
    print(f"   Total requests: {iterations}")
    print(f"   Successful: {successes}")
    print(f"   Failed: {failures}")
    
    # Calculate latency stats
    latencies = [r["latency_ms"] for r in results if r["latency_ms"] > 0]
    if latencies:
        sorted_lat = sorted(latencies)
        print(f"   --- Latency (ms) ---")
        print(f"   Mean:  {sum(latencies)/len(latencies):.4f}")
        print(f"   Min:   {min(latencies):.4f}")
        print(f"   Max:   {max(latencies):.4f}")
        print(f"   P95:   {sorted_lat[int(0.95 * len(sorted_lat))]:.4f}")
        print(f"   P99:   {sorted_lat[int(0.99 * len(sorted_lat))]:.4f}")
        if len(latencies) > 1:
            import statistics
            print(f"   Std:   {statistics.stdev(latencies):.4f}")
    
    # Save to CSV
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    output_file = f"{engine}_results_{timestamp}.csv"
    with open(output_file, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["iteration", "latency_ms", "status", "response_length"])
        writer.writeheader()
        writer.writerows(results)
    
    print(f"\n✅ Results saved to {output_file}")
    return results

def main():
    parser = argparse.ArgumentParser(description='ABAC policy engine performance test')
    parser.add_argument('--engine', '-e', type=str, default="balana",
                        choices=['balana', 'authzforce'],
                        help='Policy engine to test (balana or authzforce)')
    parser.add_argument('--requests', '-n', type=int, default=100,
                        help='Number of requests to send (default: 100)')
    parser.add_argument('--warmup', '-w', type=int, default=10,
                        help='Number of warmup requests (default: 10)')
    parser.add_argument('--request-file', '-f', type=str, 
                        default="xacml-policies/request.xml",
                        help='XACML request file (default: xacml-policies/request.xml)')
    
    args = parser.parse_args()
    
    run_test(
        engine=args.engine,
        request_file=args.request_file,
        iterations=args.requests,
        warmup=args.warmup
    )

if __name__ == "__main__":
    main()

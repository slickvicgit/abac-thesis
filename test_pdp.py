#!/usr/bin/env python3
"""
ABAC Policy Performance Tester
Sends XACML requests to Balana PDP and measures response time.
"""

import time
import csv
import requests
from pathlib import Path

# Configuration
PDP_URL = "http://localhost:8080/pdp/v3"
HEADERS = {
    "Content-Type": "application/xml",
    "Accept": "application/xml",
    "Fiware-Service": "keypass"
}

# Load the XACML request template
with open("request.xml", "r") as f:
    REQUEST_XML = f.read()

def send_request():
    """Send a single XACML request and return the response time."""
    start_time = time.perf_counter()
    response = requests.post(PDP_URL, data=REQUEST_XML, headers=HEADERS)
    end_time = time.perf_counter()
    return end_time - start_time, response.status_code, response.text

def run_test(iterations=100):
    """Run multiple iterations and save results to CSV."""
    results = []
    print(f"Running {iterations} iterations...")
    
    for i in range(iterations):
        latency, status, response = send_request()
        results.append({
            "iteration": i + 1,
            "latency_ms": latency * 1000,  # convert to milliseconds
            "status": status,
            "response_length": len(response)
        })
        print(f"Iteration {i+1}: {latency*1000:.2f} ms")
    
    # Save to CSV
    output_file = "test_results.csv"
    with open(output_file, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["iteration", "latency_ms", "status", "response_length"])
        writer.writeheader()
        writer.writerows(results)
    
    print(f"\nResults saved to {output_file}")
    return results

if __name__ == "__main__":
    run_test(iterations=100)  # Start with 10 iterations to test

#!/usr/bin/env python3
"""
OPA Performance Tester
Sends authorization requests to OPA and measures response time.
"""

import time
import csv
import json
import requests

# Configuration
OPA_URL = "http://localhost:8181/v1/data/authz/allow"
HEADERS = {"Content-Type": "application/json"}

# Load the request template
REQUEST = {"subject": "manager", "action": "read", "resource": "doc123"}

def send_request():
    """Send a single OPA request and return the response time."""
    start_time = time.perf_counter()
    response = requests.post(OPA_URL, json=REQUEST, headers=HEADERS)
    end_time = time.perf_counter()
    return end_time - start_time, response.status_code, response.json()

def run_test(iterations=100):
    """Run multiple iterations and save results to CSV."""
    results = []
    print(f"Running {iterations} iterations...")
    
    for i in range(iterations):
        latency, status, response = send_request()
        results.append({
            "iteration": i + 1,
            "latency_ms": latency * 1000,
            "status": status,
            "decision": response.get("result", False)
        })
        print(f"Iteration {i+1}: {latency*1000:.2f} ms")
    
    # Save to CSV
    output_file = "opa_results.csv"
    with open(output_file, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["iteration", "latency_ms", "status", "decision"])
        writer.writeheader()
        writer.writerows(results)
    
    print(f"\nResults saved to {output_file}")
    return results

if __name__ == "__main__":
    run_test(iterations=10)  # Start with 10 to test

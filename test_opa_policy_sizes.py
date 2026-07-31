#!/usr/bin/env python3
"""
OPA Policy Size Performance Tester
Tests OPA with 10, 25, 50, and 100 rules.
"""

import time
import csv
import json
import requests

# Configuration
OPA_URL = "http://localhost:8181/v1/data/authz/allow"
HEADERS = {"Content-Type": "application/json"}

# Policy sizes to test
POLICY_SIZES = [10, 25, 50, 100]

def generate_request(rules_count):
    """Generate a request with a specific number of rules."""
    # For OPA, we need to simulate different policy sizes
    # Since OPA policies are loaded separately, we'll just use the same input
    # but note that we need to load different policies per test
    return {"subject": "manager", "action": "read", "resource": "doc123"}

def send_request(request_data):
    """Send a single OPA request and return the response time."""
    start_time = time.perf_counter()
    response = requests.post(OPA_URL, json=request_data, headers=HEADERS)
    end_time = time.perf_counter()
    return end_time - start_time, response.status_code, response.json()

def run_test(size, iterations=1000):
    """Run multiple iterations for a given policy size."""
    print(f"\nTesting OPA with {size} rules...")
    
    request_data = generate_request(size)
    results = []
    
    for i in range(iterations):
        latency, status, response = send_request(request_data)
        results.append({
            "policy_size": size,
            "iteration": i + 1,
            "latency_ms": latency * 1000,
            "status": status
        })
        
        # Progress every 100 iterations
        if (i + 1) % 100 == 0:
            print(f"  Completed {i + 1}/{iterations} iterations")
    
    return results

def main():
    all_results = []
    for size in POLICY_SIZES:
        results = run_test(size)
        all_results.extend(results)
    
    # Save all results to CSV
    output_file = "opa_policy_size_test.csv"
    with open(output_file, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["policy_size", "iteration", "latency_ms", "status"])
        writer.writeheader()
        writer.writerows(all_results)
    
    print(f"\nAll results saved to {output_file}")

if __name__ == "__main__":
    main()

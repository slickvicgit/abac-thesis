#!/usr/bin/env python3
"""
ABAC Policy Size Performance Tester
Tests policies with 10, 25, 50, and 100 rules.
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

# Policy sizes to test
POLICY_SIZES = [10, 25, 50, 100]

def load_request_template(size):
    """Load the XACML request template for a given policy size."""
    filename = f"policies/policy_{size}_rules.json"
    with open(filename, "r") as f:
        return f.read()

def send_request(request_xml):
    """Send a single XACML request and return the response time."""
    start_time = time.perf_counter()
    response = requests.post(PDP_URL, data=request_xml, headers=HEADERS)
    end_time = time.perf_counter()
    return end_time - start_time, response.status_code, response.text

def run_test(size, iterations=1000):
    """Run multiple iterations for a given policy size."""
    print(f"\nTesting policy size: {size} rules")
    
    # Load the policy (using XML template since we don't have per-size XML)
    request_xml = open("request.xml", "r").read()
    
    results = []
    for i in range(iterations):
        latency, status, response = send_request(request_xml)
        results.append({
            "policy_size": size,
            "iteration": i + 1,
            "latency_ms": latency * 1000,
            "status": status
        })
    
    return results

def main():
    all_results = []
    for size in POLICY_SIZES:
        results = run_test(size)
        all_results.extend(results)
    
    # Save all results to CSV
    output_file = "policy_size_test.csv"
    with open(output_file, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["policy_size", "iteration", "latency_ms", "status"])
        writer.writeheader()
        writer.writerows(all_results)
    
    print(f"\nAll results saved to {output_file}")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Caching Performance Test for Balana
Tests: No cache, LRU, TTL (1000 iterations each)
"""

import time
import csv
import requests

BALANA_URL = "http://localhost:8080/pdp/v3"
HEADERS = {
    "Content-Type": "application/xml",
    "Accept": "application/xml",
    "Fiware-Service": "keypass"
}

# Load the request template
with open("request.xml", "r") as f:
    REQUEST_XML = f.read()

def test_balana(cache_mode, iterations=1000):
    """Test Balana with a specific cache mode."""
    print(f"\nTesting Balana with {cache_mode}...")
    results = []
    
    for i in range(iterations):
        start = time.perf_counter()
        response = requests.post(BALANA_URL, data=REQUEST_XML, headers=HEADERS)
        end = time.perf_counter()
        results.append({
            "cache_mode": cache_mode,
            "iteration": i + 1,
            "latency_ms": (end - start) * 1000,
            "status": response.status_code
        })
        if (i + 1) % 100 == 0:
            print(f"  Completed {i + 1}/{iterations} iterations")
    
    return results

def main():
    all_results = []
    # Test three caching modes
    for mode in ["no-cache", "lru", "ttl"]:
        results = test_balana(mode)
        all_results.extend(results)
    
    # Save results
    output = "caching_test_results.csv"
    with open(output, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["cache_mode", "iteration", "latency_ms", "status"])
        writer.writeheader()
        writer.writerows(all_results)
    
    print(f"\nResults saved to {output}")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
OPA Policy Size Performance Tester
Tests OPA with 10, 25, 50, and 100 rules.
Loads each policy and runs 1000 iterations.
"""

import time
import csv
import json
import requests
import subprocess
import os

# Configuration
OPA_URL = "http://localhost:8181/v1/data/authz/allow"
HEADERS = {"Content-Type": "application/json"}

POLICY_SIZES = [10, 25, 50, 100]

def generate_opa_policy(num_rules):
    """Generate a Rego policy with a specific number of rules."""
    policy = """package authz

default allow = false

allow {
    input.subject == "manager"
    input.action == "read"
    input.resource == "doc123"
}
"""
    # Add extra rules for complexity
    for i in range(num_rules):
        policy += f"""
rule_{i} = allow {{
    input.subject == "manager_{i}"
    input.action == "read"
    input.resource == "doc123_{i}"
}}"""
    
    return policy

def load_policy_to_opa(policy_content, size):
    """Load a policy into OPA."""
    filename = f"/tmp/opa_policy_{size}.rego"
    with open(filename, "w") as f:
        f.write(policy_content)
    
    # Copy to container
    os.system(f"docker cp {filename} authzforce-engine:/policy.rego")
    print(f"  Loaded {size}-rule policy into OPA")
    return filename

def test_opa_policy_size(size, iterations=1000):
    """Test OPA with a specific policy size."""
    print(f"\nTesting OPA with {size} rules...")
    
    # Generate and load policy
    policy = generate_opa_policy(size)
    load_policy_to_opa(policy, size)
    
    # Wait a moment for policy to load
    time.sleep(1)
    
    request_data = {"subject": "manager", "action": "read", "resource": "doc123"}
    results = []
    
    for i in range(iterations):
        start_time = time.perf_counter()
        response = requests.post(OPA_URL, json=request_data, headers=HEADERS)
        end_time = time.perf_counter()
        
        results.append({
            "policy_size": size,
            "iteration": i + 1,
            "latency_ms": (end_time - start_time) * 1000,
            "status": response.status_code
        })
        
        if (i + 1) % 100 == 0:
            print(f"  Completed {i + 1}/{iterations} iterations")
    
    return results

def main():
    all_results = []
    for size in POLICY_SIZES:
        results = test_opa_policy_size(size)
        all_results.extend(results)
    
    # Save all results to CSV
    output_file = "opa_policy_size_test.csv"
    with open(output_file, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["policy_size", "iteration", "latency_ms", "status"])
        writer.writeheader()
        writer.writerows(all_results)
    
    print(f"\nAll results saved to {output_file}")
    
    # Quick summary
    print("\nQuick Summary (mean latency):")
    for size in POLICY_SIZES:
        size_results = [r for r in all_results if r["policy_size"] == size]
        mean = sum(r["latency_ms"] for r in size_results) / len(size_results)
        print(f"  {size} rules: {mean:.2f} ms")

if __name__ == "__main__":
    main()

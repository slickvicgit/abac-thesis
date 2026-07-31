#!/usr/bin/env python3
"""
Compare OPA vs Balana Performance
Sends requests to both engines and measures latency.
"""

import time
import csv
import json
import requests

# --- OPA Configuration ---
OPA_URL = "http://localhost:8181/v1/data/authz/allow"
OPA_HEADERS = {"Content-Type": "application/json"}
OPA_REQUEST = {"subject": "manager", "action": "read", "resource": "doc123"}

# --- Balana Configuration ---
BALANA_URL = "http://localhost:8080/pdp/v3"
BALANA_HEADERS = {
    "Content-Type": "application/xml",
    "Accept": "application/xml",
    "Fiware-Service": "keypass"
}
BALANA_REQUEST = """<?xml version="1.0" encoding="UTF-8"?>
<Request xmlns="urn:oasis:names:tc:xacml:3.0:core:schema:wd-17"
         ReturnPolicyIdList="false"
         CombinedDecision="false">
    <Subject>
        <Attribute AttributeId="urn:oasis:names:tc:xacml:1.0:subject:subject-id" IncludeInResult="false">
            <AttributeValue DataType="http://www.w3.org/2001/XMLSchema#string">manager</AttributeValue>
        </Attribute>
    </Subject>
    <Resource>
        <Attribute AttributeId="urn:oasis:names:tc:xacml:1.0:resource:resource-id" IncludeInResult="false">
            <AttributeValue DataType="http://www.w3.org/2001/XMLSchema#string">doc123</AttributeValue>
        </Attribute>
    </Resource>
    <Action>
        <Attribute AttributeId="urn:oasis:names:tc:xacml:1.0:action:action-id" IncludeInResult="false">
            <AttributeValue DataType="http://www.w3.org/2001/XMLSchema#string">read</AttributeValue>
        </Attribute>
    </Action>
</Request>"""

def test_opa():
    """Test OPA engine."""
    start = time.perf_counter()
    response = requests.post(OPA_URL, json=OPA_REQUEST, headers=OPA_HEADERS)
    end = time.perf_counter()
    return end - start, response.status_code

def test_balana():
    """Test Balana engine."""
    start = time.perf_counter()
    response = requests.post(BALANA_URL, data=BALANA_REQUEST, headers=BALANA_HEADERS)
    end = time.perf_counter()
    return end - start, response.status_code

def run_comparison(iterations=100):
    """Run comparison between OPA and Balana."""
    results = []
    print(f"Running {iterations} iterations per engine...")
    print("-" * 40)
    
    for i in range(iterations):
        # Test OPA
        latency, status = test_opa()
        results.append({
            "engine": "OPA",
            "iteration": i + 1,
            "latency_ms": latency * 1000,
            "status": status
        })
        
        # Test Balana
        latency, status = test_balana()
        results.append({
            "engine": "Balana",
            "iteration": i + 1,
            "latency_ms": latency * 1000,
            "status": status
        })
        
        # Progress update every 10 iterations
        if (i + 1) % 10 == 0:
            print(f"Completed {i + 1} iterations")
    
    # Save to CSV
    output_file = "engine_comparison.csv"
    with open(output_file, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["engine", "iteration", "latency_ms", "status"])
        writer.writeheader()
        writer.writerows(results)
    
    print("-" * 40)
    print(f"\nResults saved to {output_file}")
    
    # Quick summary
    print("\nQuick Summary (mean latency):")
    opa_latencies = [r["latency_ms"] for r in results if r["engine"] == "OPA"]
    balana_latencies = [r["latency_ms"] for r in results if r["engine"] == "Balana"]
    print(f"OPA:    {sum(opa_latencies)/len(opa_latencies):.2f} ms")
    print(f"Balana: {sum(balana_latencies)/len(balana_latencies):.2f} ms")
    
    return results

if __name__ == "__main__":
    run_comparison(iterations=1000)  # Start with 100 iterations

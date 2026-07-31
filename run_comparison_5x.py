#!/usr/bin/env python3
"""
Run 5 separate comparison runs between OPA and Balana
Each run: 1000 iterations per engine
Saves individual run results and a combined summary.
"""

import time
import csv
import json
import requests
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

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

def run_single_comparison(run_number, iterations=1000):
    """Run one comparison and save results."""
    print(f"\n{'='*60}")
    print(f"RUN {run_number}: Starting {iterations} iterations per engine...")
    print(f"{'='*60}")
    
    results = []
    
    for i in range(iterations):
        # Test OPA
        latency, status = test_opa()
        results.append({
            "engine": "OPA",
            "run": run_number,
            "iteration": i + 1,
            "latency_ms": latency * 1000,
            "status": status
        })
        
        # Test Balana
        latency, status = test_balana()
        results.append({
            "engine": "Balana",
            "run": run_number,
            "iteration": i + 1,
            "latency_ms": latency * 1000,
            "status": status
        })
        
        # Progress every 100 iterations
        if (i + 1) % 100 == 0:
            print(f"  Run {run_number}: Completed {i + 1}/{iterations} iterations")
    
    # Save individual run results
    output_file = f"engine_comparison_run_{run_number}.csv"
    with open(output_file, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["engine", "run", "iteration", "latency_ms", "status"])
        writer.writeheader()
        writer.writerows(results)
    
    print(f"  Run {run_number} completed. Results saved to {output_file}")
    return results

def run_all_comparisons(num_runs=5, iterations=1000):
    """Run multiple comparisons."""
    all_results = []
    
    print("\n" + "="*60)
    print(f"RUNNING {num_runs} COMPARISON RUNS")
    print(f"{num_runs} runs × {iterations} iterations × 2 engines = {num_runs * iterations * 2:,} total requests")
    print("="*60 + "\n")
    
    for run in range(1, num_runs + 1):
        results = run_single_comparison(run, iterations)
        all_results.extend(results)
    
    # Save combined results
    combined_file = "engine_comparison_all_runs.csv"
    with open(combined_file, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["engine", "run", "iteration", "latency_ms", "status"])
        writer.writeheader()
        writer.writerows(all_results)
    
    print(f"\n{'='*60}")
    print(f"ALL RUNS COMPLETE! Combined results saved to {combined_file}")
    print(f"Total requests: {len(all_results):,}")
    print(f"{'='*60}")
    
    return all_results

if __name__ == "__main__":
    run_all_comparisons(num_runs=5, iterations=1000)

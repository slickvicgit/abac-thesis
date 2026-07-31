#!/usr/bin/env python3
"""
ABAC Concurrency Performance Test
Sends concurrent XACML requests to Balana or AuthZForce
"""

import asyncio
import aiohttp
import time
import csv
import argparse
from datetime import datetime
import statistics

# Engine configurations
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

async def send_request(session, url, headers, request_xml, request_id):
    """Send a single XACML request and return latency."""
    start_time = time.perf_counter()
    try:
        async with session.post(url, data=request_xml, headers=headers, timeout=aiohttp.ClientTimeout(total=10)) as response:
            end_time = time.perf_counter()
            latency_ms = (end_time - start_time) * 1000
            status = response.status
            response_text = await response.text()
            return {
                "id": request_id,
                "latency_ms": latency_ms,
                "status": status,
                "response_length": len(response_text)
            }
    except Exception as e:
        end_time = time.perf_counter()
        latency_ms = (end_time - start_time) * 1000
        return {
            "id": request_id,
            "latency_ms": latency_ms,
            "status": 0,
            "response_length": 0,
            "error": str(e)
        }

async def run_concurrency_test(engine, request_file, concurrency, total_requests, warmup=0):
    """Run concurrent requests to the specified engine."""
    
    # Get engine config
    config = ENGINES.get(engine)
    if not config:
        print(f"❌ Unknown engine: {engine}")
        return
    
    url = config["url"]
    headers = config["headers"]
    
    # Load request XML
    try:
        with open(request_file, 'r') as f:
            request_xml = f.read()
    except FileNotFoundError:
        print(f"❌ Request file not found: {request_file}")
        return
    
    print(f"\n🧪 Testing {engine.upper()} with concurrency={concurrency}")
    print(f"   URL: {url}")
    print(f"   Total requests: {total_requests}")
    print(f"   Concurrency: {concurrency}")
    print(f"   Warmup: {warmup}")
    print("-" * 50)
    
    # Warmup phase
    if warmup > 0:
        print(f"🔄 Warmup phase ({warmup} requests)...")
        async with aiohttp.ClientSession() as session:
            warmup_tasks = []
            for i in range(warmup):
                task = send_request(session, url, headers, request_xml, f"warmup-{i}")
                warmup_tasks.append(task)
            await asyncio.gather(*warmup_tasks)
        print(f"   Warmup complete")
    
    # Actual test
    print(f"📊 Starting test ({total_requests} requests, {concurrency} concurrent)...")
    
    results = []
    start_time = time.time()
    
    async with aiohttp.ClientSession() as session:
        # Create all tasks
        tasks = []
        for i in range(total_requests):
            task = send_request(session, url, headers, request_xml, f"req-{i}")
            tasks.append(task)
        
        # Execute with concurrency limit using semaphore
        semaphore = asyncio.Semaphore(concurrency)
        
        async def limited_task(task):
            async with semaphore:
                return await task
        
        # Run all tasks with concurrency limit
        results = await asyncio.gather(*[limited_task(t) for t in tasks])
    
    end_time = time.time()
    total_duration = end_time - start_time
    
    # Calculate statistics
    latencies = [r["latency_ms"] for r in results if r.get("status") == 200]
    errors = len([r for r in results if r.get("status") != 200])
    
    print("-" * 50)
    print("📊 RESULTS:")
    print(f"   Total requests: {total_requests}")
    print(f"   Successful: {len(latencies)}")
    print(f"   Failed: {errors}")
    print(f"   Total duration: {total_duration:.2f}s")
    print(f"   Throughput: {len(latencies)/total_duration:.2f} req/s")
    
    if latencies:
        sorted_lat = sorted(latencies)
        print(f"   --- Latency (ms) ---")
        print(f"   Mean:  {statistics.mean(latencies):.4f}")
        print(f"   Min:   {min(latencies):.4f}")
        print(f"   Max:   {max(latencies):.4f}")
        print(f"   P50:   {sorted_lat[int(0.50 * len(sorted_lat))]:.4f}")
        print(f"   P95:   {sorted_lat[int(0.95 * len(sorted_lat))]:.4f}")
        print(f"   P99:   {sorted_lat[int(0.99 * len(sorted_lat))]:.4f}")
        print(f"   Std:   {statistics.stdev(latencies):.4f}")
    
    # Save results
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    results_file = f"concurrency_{engine}_{concurrency}_{timestamp}.csv"
    
    with open(results_file, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=["id", "latency_ms", "status", "response_length"])
        writer.writeheader()
        for r in results:
            writer.writerow({
                "id": r["id"],
                "latency_ms": r["latency_ms"],
                "status": r.get("status", 0),
                "response_length": r.get("response_length", 0)
            })
    
    print(f"\n✅ Results saved to: {results_file}")
    return results

async def main():
    parser = argparse.ArgumentParser(description='ABAC concurrency performance test')
    parser.add_argument('--engine', '-e', type=str, required=True,
                        choices=['balana', 'authzforce'],
                        help='Policy engine to test')
    parser.add_argument('--concurrency', '-c', type=int, default=10,
                        help='Number of concurrent requests (default: 10)')
    parser.add_argument('--requests', '-n', type=int, default=100,
                        help='Total number of requests (default: 100)')
    parser.add_argument('--warmup', '-w', type=int, default=10,
                        help='Number of warmup requests (default: 10)')
    parser.add_argument('--request-file', '-f', type=str,
                        default="xacml-policies/request.xml",
                        help='XACML request file')
    
    args = parser.parse_args()
    
    await run_concurrency_test(
        engine=args.engine,
        request_file=args.request_file,
        concurrency=args.concurrency,
        total_requests=args.requests,
        warmup=args.warmup
    )

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())

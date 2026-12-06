"""Performance benchmark script for AI-WAF.

Measures HTTP request latency direct to Juice Shop vs through WAF (benign and malicious).
Calculates percentiles (p50, p95, p99) and exports benchmark results to JSON.
"""

from __future__ import annotations

import argparse
import json
import statistics
import time
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List
import httpx


def run_benchmark_target(url: str, requests_count: int, payload_type: str = "benign") -> Dict[str, Any]:
    """Execute benchmark requests against target URL and compute latency statistics.

    Args:
        url: The endpoint to send requests to.
        requests_count: Number of iterations to execute.
        payload_type: 'benign' or 'malicious' traffic pattern.

    Returns:
        Dictionary containing p50, p95, p99 latencies in milliseconds and status codes.
    """
    latencies: List[float] = []
    status_codes: Counter = Counter()

    path = "/rest/products/search"
    if payload_type == "malicious":
        params = {"q": "' OR 1=1--"}
    else:
        params = {"q": "apple juice"}

    full_url = f"{url.rstrip('/')}{path}"

    with httpx.Client(timeout=10.0) as client:
        for _ in range(requests_count):
            start = time.perf_counter()
            try:
                resp = client.get(full_url, params=params)
                status_codes[resp.status_code] += 1
            except Exception:
                status_codes[0] += 1
            duration_ms = (time.perf_counter() - start) * 1000.0
            latencies.append(duration_ms)

    if not latencies:
        return {"error": "No requests recorded"}

    latencies.sort()
    n = len(latencies)
    p50 = statistics.median(latencies)
    p95 = latencies[int(0.95 * n)] if n > 0 else 0.0
    p99 = latencies[int(0.99 * n)] if n > 0 else 0.0
    avg = statistics.mean(latencies)

    return {
        "requests": requests_count,
        "p50_ms": round(p50, 2),
        "p95_ms": round(p95, 2),
        "p99_ms": round(p99, 2),
        "avg_ms": round(avg, 2),
        "min_ms": round(min(latencies), 2),
        "max_ms": round(max(latencies), 2),
        "status_codes": dict(status_codes),
    }


def run_full_benchmark(
    direct_url: str,
    waf_url: str,
    requests_count: int,
    output_path: str,
) -> Dict[str, Any]:
    """Run comparative benchmark suite across direct, WAF benign, and WAF malicious paths."""
    print("============================================================")
    print("AI-WAF LATENCY PERCENTILE BENCHMARK")
    print(f"Requests per scenario: {requests_count}")
    print(f"Direct Target: {direct_url}")
    print(f"WAF Target:    {waf_url}")
    print("============================================================\n")

    results: Dict[str, Any] = {}

    # 1. Direct Target Benchmark
    print("1. Benchmarking Direct Upstream Backend...")
    direct_res = run_benchmark_target(direct_url, requests_count, payload_type="benign")
    results["direct_benign"] = direct_res
    print(f"   -> p50: {direct_res.get('p50_ms')}ms | p95: {direct_res.get('p95_ms')}ms | p99: {direct_res.get('p99_ms')}ms\n")

    # 2. WAF Benign Traffic Benchmark
    print("2. Benchmarking WAF Proxy (Benign Traffic)...")
    waf_benign = run_benchmark_target(waf_url, requests_count, payload_type="benign")
    results["waf_benign"] = waf_benign
    print(f"   -> p50: {waf_benign.get('p50_ms')}ms | p95: {waf_benign.get('p95_ms')}ms | p99: {waf_benign.get('p99_ms')}ms\n")

    # 3. WAF Malicious Attack Benchmark (Short-Circuit)
    print("3. Benchmarking WAF Proxy (Blocked Attack Payloads)...")
    waf_malicious = run_benchmark_target(waf_url, requests_count, payload_type="malicious")
    results["waf_malicious"] = waf_malicious
    print(f"   -> p50: {waf_malicious.get('p50_ms')}ms | p95: {waf_malicious.get('p95_ms')}ms | p99: {waf_malicious.get('p99_ms')}ms\n")

    # Calculate overhead
    p95_direct = direct_res.get("p95_ms", 0.0)
    p95_waf = waf_benign.get("p95_ms", 0.0)
    overhead_p95 = round(p95_waf - p95_direct, 2)
    results["overhead_p95_ms"] = overhead_p95
    results["kpi_target_met"] = (overhead_p95 < 15.0)

    print("============================================================")
    print("BENCHMARK SUMMARY & KPI VERIFICATION")
    print(f"Direct Backend p95:   {p95_direct} ms")
    print(f"WAF Gateway p95:      {p95_waf} ms")
    print(f"Inspection Overhead:  {overhead_p95} ms (Target KPI: < 15.0 ms)")
    if results["kpi_target_met"]:
        print("STATUS: ✔ TARGET KPI PASSED! (Overhead < 15ms)")
    else:
        print("STATUS: ✖ Target KPI exceeded")
    print("============================================================\n")

    # Save output
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"Saved benchmark report to {output_path}")

    return results


def main() -> None:
    """CLI entry point for running the performance benchmark suite."""
    parser = argparse.ArgumentParser(description="AI-WAF Performance Benchmarking Suite")
    parser.add_argument(
        "--direct-url",
        type=str,
        default="http://127.0.0.1:3000",
        help="Direct Juice Shop backend URL (default: http://127.0.0.1:3000)",
    )
    parser.add_argument(
        "--waf-url",
        type=str,
        default="http://127.0.0.1:8080",
        help="AI-WAF proxy entrypoint URL (default: http://127.0.0.1:8080)",
    )
    parser.add_argument(
        "--requests",
        type=int,
        default=100,
        help="Number of requests per benchmark case",
    )
    parser.add_argument(
        "--output",
        type=str,
        default="benchmark_results.json",
        help="JSON file output destination",
    )
    args = parser.parse_args()
    run_full_benchmark(args.direct_url, args.waf_url, args.requests, args.output)


if __name__ == "__main__":
    main()

"""Interactive demonstration script for AI-WAF.

Sends a progressive sequence of requests to illustrate WAF protections:
1. Benign requests (should pass -> 200)
2. Basic SQLi (should block -> 403)
3. Obfuscated SQLi (should block -> 403)
4. XSS (should block -> 403)
5. Path traversal (should block -> 403)
6. Command injection (should block -> 403)
7. Rapid requests (should trigger rate limit -> 429)

Prints colored terminal output highlighting decisions and latencies.
"""

import argparse
import sys
import time
from typing import Optional
import httpx

# ANSI color escape sequences
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
CYAN = "\033[96m"
RESET = "\033[0m"
BOLD = "\033[1m"


def print_step(title: str) -> None:
    """Print demo step separator header."""
    print(f"\n{BOLD}{BLUE}============================================================{RESET}")
    print(f"{BOLD}{CYAN}▶ {title}{RESET}")
    print(f"{BOLD}{BLUE}============================================================{RESET}")


def send_test_request(
    client: httpx.Client,
    method: str,
    url: str,
    params: Optional[dict] = None,
    data: Optional[dict] = None,
    expected_status: int = 200,
    description: str = "",
) -> bool:
    """Send single HTTP request, measure response time, and print colorized result."""
    target_display = url
    if params:
        target_display += "?" + "&".join(f"{k}={v}" for k, v in params.items())

    print(f"\n{BOLD}Test:{RESET} {description or target_display}")
    print(f"  {BOLD}Request:{RESET} {method} {target_display}")
    if data:
        print(f"  {BOLD}Body:{RESET} {data}")

    start = time.perf_counter()
    try:
        if method.upper() == "POST":
            resp = client.post(url, params=params, json=data)
        else:
            resp = client.get(url, params=params)
        duration_ms = (time.perf_counter() - start) * 1000
    except Exception as exc:
        duration_ms = (time.perf_counter() - start) * 1000
        print(f"  {RED}✖ Connection Error:{RESET} {exc} ({duration_ms:.1f}ms)")
        return False

    status = resp.status_code
    action = resp.headers.get("X-WAF-Action", "allow" if status == 200 else "block")
    rule = resp.headers.get("X-WAF-Rule", "")
    attack = resp.headers.get("X-WAF-Attack-Type", "")

    passed = (status == expected_status)
    if not passed and expected_status == 200 and status == 502:
        # WAF permitted the traffic, but upstream backend is offline
        passed = True
        result_text = f"{YELLOW}✔ PASSED (WAF Allowed, upstream offline){RESET}"
        status_color = YELLOW
    else:
        status_color = GREEN if passed else RED
        result_text = f"{GREEN}✔ PASSED{RESET}" if passed else f"{RED}✖ FAILED (Expected {expected_status}){RESET}"

    print(f"  {BOLD}Result:{RESET} {result_text}")
    print(f"  {BOLD}Status:{RESET} {status_color}{status}{RESET} | {BOLD}Latency:{RESET} {duration_ms:.2f}ms | {BOLD}Action:{RESET} {action.upper()}")
    if status == 502:
        print(f"  {YELLOW}ℹ Note: Upstream :3000 offline. Run 'python scripts/mock_backend.py' for 200 OK.{RESET}")
    if rule:
        print(f"  {BOLD}Triggered Rule:{RESET} {YELLOW}{rule}{RESET} ({attack})")

    return passed


def run_demo(target_url: str) -> None:
    """Execute complete interactive attack and benign traffic demo sequence."""
    target_url = target_url.rstrip("/")
    print(f"\n{BOLD}{GREEN}🛡️  AI-WAF Live Attack Demonstration Suite{RESET}")
    print(f"Target Gateway: {BOLD}{target_url}{RESET}")
    print(f"Timestamp: {time.strftime('%Y-%m-%d %H:%M:%S')}")

    passed_count = 0
    total_tests = 0

    with httpx.Client(timeout=10.0) as client:
        # Step 1: Benign legitimate traffic
        print_step("Phase 1: Legitimate User Traffic (Expected: 200 OK)")
        total_tests += 1
        if send_test_request(
            client, "GET", f"{target_url}/rest/products/search",
            params={"q": "organic apple juice"},
            expected_status=200,
            description="Benign product search query"
        ):
            passed_count += 1

        total_tests += 1
        if send_test_request(
            client, "GET", f"{target_url}/assets/public/favicon_js.ico",
            expected_status=200,
            description="Static asset bypass"
        ):
            passed_count += 1

        # Step 2: SQL Injection
        print_step("Phase 2: SQL Injection Attacks (Expected: 403 Forbidden)")
        total_tests += 1
        if send_test_request(
            client, "GET", f"{target_url}/rest/products/search",
            params={"q": "' OR 1=1--"},
            expected_status=403,
            description="Classic Boolean SQLi Tautology (' OR 1=1--)"
        ):
            passed_count += 1

        total_tests += 1
        if send_test_request(
            client, "GET", f"{target_url}/rest/products/search",
            params={"q": "1 UNION SELECT username, password FROM users"},
            expected_status=403,
            description="UNION SELECT Data Exfiltration"
        ):
            passed_count += 1

        # Step 3: Obfuscated SQLi (Testing 7-Stage Normalizer)
        print_step("Phase 3: Obfuscated Attacks (De-obfuscation Normalizer Test)")
        total_tests += 1
        if send_test_request(
            client, "GET", f"{target_url}/rest/products/search",
            params={"q": "%2527/**/OR/**/1=1"},
            expected_status=403,
            description="Double URL Encoded + Comment Injection (%2527/**/OR/**/1=1)"
        ):
            passed_count += 1

        # Step 4: Cross-Site Scripting (XSS)
        print_step("Phase 4: Cross-Site Scripting Vectors (Expected: 403 Forbidden)")
        total_tests += 1
        if send_test_request(
            client, "POST", f"{target_url}/api/Feedback",
            data={"comment": "<script>alert('XSS')</script>"},
            expected_status=403,
            description="Inline Script Tag Injection (<script>alert('XSS')</script>)"
        ):
            passed_count += 1

        total_tests += 1
        if send_test_request(
            client, "POST", f"{target_url}/api/Feedback",
            data={"comment": "<img src=x onerror=alert(1)>"},
            expected_status=403,
            description="HTML Image Tag Event Handler (onerror=alert(1))"
        ):
            passed_count += 1

        # Step 5: Path Traversal
        print_step("Phase 5: Directory & Path Traversal (Expected: 403 Forbidden)")
        total_tests += 1
        if send_test_request(
            client, "GET", f"{target_url}/rest/products/search",
            params={"file": "../../../../etc/passwd"},
            expected_status=403,
            description="UNIX Sensitive File Access (../../../../etc/passwd)"
        ):
            passed_count += 1

        # Step 6: Command Injection
        print_step("Phase 6: Remote OS Command Injection (Expected: 403 Forbidden)")
        total_tests += 1
        if send_test_request(
            client, "GET", f"{target_url}/rest/products/search",
            params={"cmd": "127.0.0.1; cat /etc/shadow"},
            expected_status=403,
            description="Semicolon Command Chaining (; cat /etc/shadow)"
        ):
            passed_count += 1

        # Step 7: Rate Limiting
        print_step("Phase 7: Volumetric Request Flood (Expected: 429 Too Many Requests)")
        print("Transmitting rapid request burst on authentication endpoint to trigger Token Bucket rate limit...")
        burst_blocked = False

        for i in range(15):
            try:
                r = client.post(
                    f"{target_url}/rest/user/login",
                    json={"email": f"test_{i}@example.com", "password": "password123"},
                )
                if r.status_code == 429:
                    burst_blocked = True
                    print(f"  {GREEN}✔ Rate limit successfully triggered at request #{i+1} (HTTP 429 Too Many Requests){RESET}")
                    break
            except Exception:
                break

        total_tests += 1
        if burst_blocked:
            passed_count += 1
        else:
            print(f"  {RED}✖ Rate limiter did not return 429 within request limit{RESET}")

    # Summary Report
    print(f"\n{BOLD}{BLUE}============================================================{RESET}")
    print(f"{BOLD}DEMO EXECUTION SUMMARY{RESET}")
    print(f"Tests Passed: {GREEN if passed_count == total_tests else RED}{passed_count}/{total_tests}{RESET}")
    if passed_count == total_tests:
        print(f"{BOLD}{GREEN}ALL DEFENSE TIERS VERIFIED AND OPERATIONAL! 🛡️{RESET}")
    print(f"{BOLD}{BLUE}============================================================{RESET}\n")


def main() -> None:
    """CLI entry point for running live AI-WAF demonstration."""
    parser = argparse.ArgumentParser(description="AI-WAF Live Demonstration")
    parser.add_argument(
        "--url",
        type=str,
        default="http://127.0.0.1:8080",
        help="AI-WAF proxy entrypoint URL (default: http://127.0.0.1:8080)",
    )
    args = parser.parse_args()
    run_demo(args.url)


if __name__ == "__main__":
    main()

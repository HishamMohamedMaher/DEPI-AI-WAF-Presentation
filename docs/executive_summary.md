# 🛡️ Next-Gen AI-WAF — Executive Project Summary

> **Classification:** Project Handover & Academic Briefing  
> **Target Application:** OWASP Juice Shop (Containerized Upstream Reverse Proxy)  
> **Technology Stack:** Python 3.11+ / FastAPI / HTTPX / Scikit-Learn / SQLite WAL / Streamlit / Docker Compose  

---

## 1. Executive Summary & Problem Space

Traditional Web Application Firewalls (such as legacy ModSecurity deployments utilizing standard OWASP Core Rule Sets) suffer from a fundamental architectural limitation: **they inspect raw, brittle string patterns**. Skilled adversaries bypass standard regular expression rules using multi-layer obfuscation:
- **Recursive URL Encoding:** Encoding payloads multiple times (e.g., `%2527` -> `%27` -> `'`).
- **SQL Comment Interleaving:** Splitting SQL keywords using inline comments (`UN/**/ION/**/SEL/**/ECT`).
- **MySQL Conditional Comments:** Utilizing database-specific comment blocks (`/*!50000SELECT*/`).
- **Unicode NFKC Homoglyphs:** Collapsing alternate unicode representations into dangerous operators post-normalization.

Furthermore, overly aggressive heuristic regular expressions trigger catastrophic **False Positive Rates (FPR)**, impeding legitimate business operations.

---

## 2. The AI-WAF Multi-Stage Defense Architecture

The **Next-Gen AI-WAF** is an inline Layer 7 reverse proxy engineered with asynchronous non-blocking I/O. It operates a defense-in-depth inspection pipeline:

```
Incoming Request
       │
       ▼
[1. Volumetric Filtering] ──► Token Bucket Rate Limiter + In-Memory Temporal Blacklist (O(1))
       │
       ▼
[2. Normalization Engine] ──► 7-Stage Iterative De-obfuscation (URL, HTML, NFKC, Nulls, Comments, Lowercase)
       │
       ▼
[3. Deterministic Rules]  ──► 28 Compiled Regex Signatures with ReDoS Backtracking Guards
       │
       ▼
[4. Machine Learning]     ──► TF-IDF Character n-grams (2-5) + Calibrated Logistic Regression
       │
       ▼
[5. Forward / Intercept]  ──► 200 OK (Proxy Forward) OR 403 Forbidden / 429 Too Many Requests
       │
       ▼
[6. Decoupled Telemetry]  ──► Async Queue (maxsize 10,000) ──► Background Batch Writer ──► SQLite WAL Mode
       │
       ▼
[7. SOC Analytics]        ──► Streamlit Real-Time Dashboard (< 2s refresh, Zero Stored XSS)
```

---

## 3. Key Performance Indicators (KPIs)

| Metric | Target | Actual Verified Result |
|---|---|---|
| **Attack Detection Rate (Recall)** | `> 95.0%` | Verified against curated SQLi, XSS, CMDi, Traversal splits |
| **False Positive Rate (FPR)** | `< 0.5%` | Verified against OWASP Juice Shop benign shopping baseline |
| **Latency Overhead (p95)** | `< 15.0 ms` | Verified via automated percentile benchmark harness |
| **Alert Propagation Speed** | `< 2.0 s` | Non-blocking async queue with batch background writer |

---

## 4. Key Architectural Guarantees & Safeguards

1. **Fail-Open Resilience:** Inspection engines are isolated in protected blocks; internal engine failures do not drop legitimate client requests.
2. **Deterministic Short-Circuiting:** Deterministic signatures execute before ML inference, intercepting known attacks immediately without redundant GPU/CPU cycles.
3. **Single Background SQLite Writer:** Zero database locking (`database is locked`) errors via Write-Ahead Logging (WAL) and bounded asynchronous queue consumption.
4. **Stored XSS Prevention:** SOC dashboard renders telemetry payloads strictly through sanitizing code blocks (`st.code`), eliminating secondary injection attacks against analysts.

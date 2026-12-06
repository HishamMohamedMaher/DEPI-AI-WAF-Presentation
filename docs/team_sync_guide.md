# 🤝 AI-WAF Team Integration & Daily Sync Protocol

> **Document Type:** Operational Interface & Engineering Alignment Guide  
> **Team Scope:** 5 Engineering Members (Core Gateway, Signatures, AI/ML, Telemetry, QA/Dashboard)  

---

## 1. The 15-Minute Daily Sync Rule

To prevent interface drift and siloed development across the 5 sub-engines:
1. **Producer-Consumer Verification:** A task is deemed complete ONLY after the producer and consumer hold a 15-minute verification session demonstrating that the producer's output runs as input on the consumer's environment.
2. **Escalation SLA (4-Hour Boundary):** If any engineer is blocked on a bug or missing interface contract for > 4 continuous hours, they must document the stack trace and escalate immediately to Tech Lead (Member 1).
3. **Data Contract Freeze:** Modifications to attributes, types, or enums in `waf/models.py` require all-hands review.

---

## 2. Master Ownership & Interfaces

| Component | Owner | Dependent Roles | Contract Handover |
|---|---|---|---|
| **Universal Models (`waf/models.py`)** | Member 2 | Members 1, 3, 4, 5 | `RequestContext`, `DetectionResult`, `WAFEvent`, `Alert` |
| **Normalizer Core (`waf/normalizer.py`)** | Member 2 | Member 1 (Gateway), Member 3 (ML Training) | `normalize_context()`, `normalize_text()` |
| **Reverse Proxy & Gateway (`waf/main.py`, `proxy.py`)** | Member 1 | All Members | Port 8080 Ingress, HTTPX connection pool, Fail-open router |
| **Deterministic Signatures (`rules.json`, `signatures.py`)** | Member 2 | Member 1, Member 5 | 28 Regex patterns, ReDoS validation |
| **ML Training & Inference (`ai_engine.py`, `train_lr.py`)** | Member 3 | Member 1 | Serialized artifacts (`vectorizer.pkl`, `model_lr.pkl`, `calibrator.pkl`) |
| **Telemetry & Async Queue (`db.py`, `event_queue.py`)** | Member 4 | Member 1, Member 5 | SQLite WAL mode, Non-blocking queue (10k items), Batch inserts |
| **SOC Dashboard & QA (`dashboard/`, `tests/`)** | Member 5 | Member 4 | Read-only SQLite URI (`mode=ro`), Streamlit real-time UI, Pytest suite |

---

## 3. Git Hygeine & Branching Workflow

```
main (Production locked)
 └── dev (Integration staging)
      ├── feat/m1-gateway-proxy
      ├── feat/m2-normalizer-signatures
      ├── feat/m3-ml-training-pipeline
      ├── feat/m4-async-sqlite-wal
      └── feat/m5-soc-dashboard-qa
```

1. Always branch from updated `dev`.
2. Run test suite locally prior to opening pull request:
   ```bash
   pytest tests/ -v
   ```
3. Never commit `.env`, SQLite databases (`*.db`, `*.db-wal`), or unverified serialized models.

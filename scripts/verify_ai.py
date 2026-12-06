"""Verification script for trained AI model."""
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from waf.ai_engine import load_models, warmup, predict
from waf.models import RequestContext
from waf.normalizer import normalize_context

print("1. Testing load_models()...")
loaded = load_models()
print("   Loaded:", loaded)
assert loaded is True, "Failed to load models!"

print("2. Testing warmup()...")
warmup()
print("   Warmup successful!")

print("3. Testing inference on sample contexts...")
ctx_benign = normalize_context(RequestContext(
    client_ip="127.0.0.1",
    method="GET",
    path="/api/Products",
    query_string="q=apple",
    headers={"host": "localhost"}
))
score_benign = predict(ctx_benign)
print(f"   Benign query score: {score_benign:.4f}")

ctx_sqli = normalize_context(RequestContext(
    client_ip="127.0.0.1",
    method="GET",
    path="/api/Products",
    query_string="q=' UNION SELECT 1,2,3--",
    headers={"host": "localhost"}
))
score_sqli = predict(ctx_sqli)
print(f"   SQLi query score:   {score_sqli:.4f}")

ctx_xss = normalize_context(RequestContext(
    client_ip="127.0.0.1",
    method="GET",
    path="/api/Products",
    query_string="q=%3Cscript%3Ealert(1)%3C/script%3E",
    headers={"host": "localhost"}
))
score_xss = predict(ctx_xss)
print(f"   XSS query score:    {score_xss:.4f}")

assert score_benign < 0.5, f"Benign score {score_benign} unexpectedly high!"
assert score_sqli > 0.7, f"SQLi score {score_sqli} unexpectedly low!"
assert score_xss > 0.7, f"XSS score {score_xss} unexpectedly low!"
print("ALL AI VERIFICATIONS PASSED!")

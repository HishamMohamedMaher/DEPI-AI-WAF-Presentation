"""Generate printable, high-fidelity PDF manual for AI-WAF project."""

import os
import subprocess
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
HTML_PATH = PROJECT_ROOT / "manual_styled.html"
PDF_PATH = PROJECT_ROOT / "AI_WAF_Verification_and_Testing_Manual.pdf"

EDGE_PATH = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

def generate():
    if not HTML_PATH.exists():
        print(f"✖ HTML source file not found: {HTML_PATH}")
        sys.exit(1)

    print(f"[1] Source HTML located: {HTML_PATH} ({HTML_PATH.stat().st_size:,} bytes)")
    print(f"[2] Invoking Headless Edge to render PDF: {PDF_PATH}...")
    
    file_url = HTML_PATH.as_uri()
    cmd = [
        EDGE_PATH,
        "--headless=new",
        "--disable-gpu",
        "--run-all-compositor-stages-before-draw",
        "--no-pdf-header-footer",
        f"--print-to-pdf={str(PDF_PATH)}",
        file_url
    ]
    
    res = subprocess.run(cmd, capture_output=True, text=True)
    time.sleep(2)
    
    if PDF_PATH.exists() and PDF_PATH.stat().st_size > 5000:
        size_kb = PDF_PATH.stat().st_size / 1024
        print(f"✔ PDF generated successfully: {PDF_PATH} ({size_kb:.1f} KB)")
    else:
        print(f"✖ Failed to generate PDF. Exit code: {res.returncode}")
        print(f"Output: {res.stdout}")
        print(f"Error: {res.stderr}")
        sys.exit(1)

if __name__ == "__main__":
    generate()

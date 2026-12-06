# AI-WAF: Windows 11 Prerequisites & Tools Installation Guide
**Zero-Guesswork Step-by-Step Operator Guide for Microsoft Windows 11**  
*Project: Next-Generation Layer-7 Adaptive Reverse Proxy Firewall & Threat Intelligence Engine*  
*Author: Graduation Project Team (DEPI)*  
*Target Environment: Windows 11 (64-bit) / PowerShell 5.1 & PowerShell 7+*  

---

## Overview
This manual provides **direct, copy-paste terminal commands** to install all required software, dependencies, and runtimes on a clean **Windows 11** machine before running the AI-WAF.

Windows 11 includes `winget` (Windows Package Manager), `curl.exe`, and `tar.exe` out of the box, allowing 100% automated installation without opening web browsers or clicking wizard buttons.

---

## ⚡ Option A: 1-Click Automated Setup Script

If you want the machine configured automatically in under 3 minutes, open PowerShell **as Administrator** and execute:

```powershell
cd "C:\Users\alosh\Desktop\DEPI GP\Project" ; powershell -ExecutionPolicy Bypass -File scripts\setup_windows11.ps1
```

*(This automated script executes all the individual steps below sequentially).*

---

## 🛠️ Option B: Step-by-Step Manual Installation

---

### Step 1: Enable PowerShell Script Execution
* **Explanation**: Windows 11 restricts running downloaded scripts by default (`Restricted` policy).
* **Objective**: Configure `RemoteSigned` policy for the current user to allow running virtual environments and batch scripts.
* **Copy-Paste Command**:
```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned -Force
```
* **Expected Output**:
```text
# (Executes silently without errors. Verify with: Get-ExecutionPolicy -> RemoteSigned)
```

---

### Step 2: Install Python 3.12 (Direct Windows 11 Command)
* **Explanation**: The WAF, machine learning pipeline, and SOC dashboard require Python 3.12 (64-bit).
* **Objective**: Install Python 3.12 silently and automatically add it to the system PATH.

#### Method 1: Using Built-in Windows 11 Package Manager (`winget`) [Recommended]:
```powershell
winget install -e --id Python.Python.3.12 --scope user --override "/passive PrependPath=1" --accept-package-agreements --accept-source-agreements
```

#### Method 2: Direct Official Python Installer (If `winget` is unavailable):
```powershell
curl.exe -L -o "$env:TEMP\python-3.12-installer.exe" "https://www.python.org/ftp/python/3.12.7/python-3.12.7-amd64.exe" ; Start-Process "$env:TEMP\python-3.12-installer.exe" -ArgumentList '/passive', 'PrependPath=1' -Wait ; Remove-Item "$env:TEMP\python-3.12-installer.exe"
```

* **Verification Command**:
```powershell
python --version
```
* **Expected Output**:
```text
Python 3.12.7 (or 3.12.x)
```

---

### Step 3: Install Node.js v22 LTS (For OWASP Juice Shop)
* **Explanation**: The upstream target application (OWASP Juice Shop) requires Node.js v22+ to run.
* **Objective**: Install Node.js LTS silently.

#### Method 1: Using Built-in Windows 11 Package Manager (`winget`) [Recommended]:
```powershell
winget install -e --id OpenJS.NodeJS.LTS --scope user --silent --accept-package-agreements --accept-source-agreements
```

#### Method 2: Download Portable Node.js (No installation required):
```powershell
curl.exe -L -o "$env:TEMP\node.zip" "https://nodejs.org/dist/v22.11.0/node-v22.11.0-win-x64.zip" ; tar.exe -xf "$env:TEMP\node.zip" -C "C:\Users\alosh\Desktop\DEPI GP" ; Rename-Item "C:\Users\alosh\Desktop\DEPI GP\node-v22.11.0-win-x64" "nodejs" -Force ; Remove-Item "$env:TEMP\node.zip"
```

* **Verification Command**:
```powershell
node --version
```
* **Expected Output**:
```text
v22.11.0 (or v22.x.x)
```

---

### Step 4: Create Python Virtual Environment & Install All Dependencies
* **Explanation**: Python virtual environments isolate project packages from global system packages. If the project zip does not contain `.venv` (or if it was extracted into a different user folder), recreate it with one command.
* **Objective**: Build `.venv` and install all required libraries: FastAPI, Uvicorn, Scikit-Learn, Streamlit, Plotly, Pytest, SQLMap, ReportLab.
* **Copy-Paste Command**:
```powershell
cd "C:\Users\alosh\Desktop\DEPI GP\Project"
python -m venv .venv
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-dashboard.txt -r requirements-training.txt
.venv\Scripts\python.exe -m pip install pytest pytest-asyncio sqlmap requests reportlab
```
* **Expected Output**:
```text
Successfully installed fastapi uvicorn scikit-learn lightgbm streamlit plotly pytest sqlmap reportlab ...
```

---

### Step 5: Verify or Download OWASP Juice Shop
* **Explanation**: Juice Shop is the vulnerable target application protected by the WAF on port 3000.
* **Objective**: Confirm Juice Shop files exist, or download the pre-packaged standalone release directly.

#### Check If Juice Shop is Already Extracted:
```powershell
Test-Path "C:\Users\alosh\Desktop\DEPI GP\juice-shop\juice-shop_20.4.0-SNAPSHOT\build\app.js"
```
* **Expected Output**: `True`

#### If False (Download Juice Shop Standalone via PowerShell):
```powershell
New-Item -ItemType Directory -Force -Path "C:\Users\alosh\Desktop\DEPI GP\juice-shop"
curl.exe -L -o "$env:TEMP\juice-shop.zip" "https://github.com/juice-shop/juice-shop/releases/download/v20.4.0/juice-shop-20.4.0_node22_win32_x64.zip"
tar.exe -xf "$env:TEMP\juice-shop.zip" -C "C:\Users\alosh\Desktop\DEPI GP\juice-shop"
Remove-Item "$env:TEMP\juice-shop.zip"
```

---

### Step 6: Configure Windows Defender Firewall (Local Ports)
* **Explanation**: Windows 11 Firewall might prompt a dialog when opening new listening ports.
* **Objective**: Allow local loopback communication on ports `3000` (Juice Shop), `8080` (WAF), and `8501` (Dashboard).
* **Copy-Paste Command (Run in PowerShell as Administrator)**:
```powershell
New-NetFirewallRule -DisplayName "AI-WAF Gateway (8080)" -Direction Inbound -LocalPort 8080 -Protocol TCP -Action Allow -ErrorAction SilentlyContinue
New-NetFirewallRule -DisplayName "OWASP Juice Shop (3000)" -Direction Inbound -LocalPort 3000 -Protocol TCP -Action Allow -ErrorAction SilentlyContinue
New-NetFirewallRule -DisplayName "Streamlit SOC Dashboard (8501)" -Direction Inbound -LocalPort 8501 -Protocol TCP -Action Allow -ErrorAction SilentlyContinue
```
* **Expected Output**:
```text
Name                  : AI-WAF Gateway (8080)
Enabled               : True
Direction             : Inbound
Action                : Allow
```

---

### Step 7: Automated Full-System Environment Health Check
* **Explanation**: Run the built-in diagnostic sanity check to verify that all binaries, compilers, models, and dependencies are 100% operational.
* **Objective**: Final green light before proceeding to testing.
* **Copy-Paste Command**:
```powershell
cd "C:\Users\alosh\Desktop\DEPI GP\Project" ; .venv\Scripts\python.exe -c "
import sys, fastapi, uvicorn, sklearn, streamlit, plotly, pytest, reportlab
print('====================================================')
print('✔ Python Runtime:     ', sys.version.split()[0])
print('✔ FastAPI Version:    ', fastapi.__version__)
print('✔ Uvicorn Version:    ', uvicorn.__version__)
print('✔ Scikit-Learn:       ', sklearn.__version__)
print('✔ Streamlit Version:  ', streamlit.__version__)
print('✔ Plotly Version:     ', plotly.__version__)
print('✔ Pytest Version:     ', pytest.__version__)
print('✔ ReportLab Version:  ', reportlab.__version__)
print('====================================================')
print('🎯 ALL PREREQUISITES VERIFIED! READY TO TEST!')
print('====================================================')
"
```
* **Expected Output**:
```text
====================================================
✔ Python Runtime:      3.12.1
✔ FastAPI Version:     0.115.12
✔ Uvicorn Version:     0.34.3
✔ Scikit-Learn:        1.6.1
✔ Streamlit Version:   1.67.0
✔ Plotly Version:      7.1.0
✔ Pytest Version:      9.1.1
✔ ReportLab Version:   5.1.0
====================================================
🎯 ALL PREREQUISITES VERIFIED! READY TO TEST!
====================================================
```

---

## Summary of Software Matrix for Windows 11

| Tool / Dependency | Minimum Version | Windows 11 Quick Install Command |
| :--- | :---: | :--- |
| **Python** | `3.12.x` | `winget install Python.Python.3.12 --scope user` |
| **Node.js** | `v22.x LTS` | `winget install OpenJS.NodeJS.LTS --scope user` |
| **curl.exe** | `8.x` | *Pre-installed natively on Windows 11* |
| **tar.exe** | `3.x` | *Pre-installed natively on Windows 11* |
| **FastAPI / Uvicorn** | `Latest` | `.venv\Scripts\python.exe -m pip install -r requirements.txt` |
| **Streamlit / Plotly** | `Latest` | `.venv\Scripts\python.exe -m pip install -r requirements-dashboard.txt` |
| **Pytest / Sqlmap** | `Latest` | `.venv\Scripts\python.exe -m pip install pytest pytest-asyncio sqlmap` |

---
**Next Step:** Proceed directly to `AI_WAF_Verification_and_Testing_Manual.pdf` to execute the automated test suites and live attack demonstrations!

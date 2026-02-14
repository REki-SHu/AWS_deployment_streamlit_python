# AWS_deployment_streamlit_python
AWS practical experiment no. 5  Introduction to  AWS Elastic Beanstalk


# AWS Elastic Beanstalk Configuration Guide - Streamlit Python App

This guide explains your specific Procfile and configuration files line by line, common errors, and where things can go wrong.

---

## Table of Contents

1. [Procfile Breakdown](#procfile-breakdown)
2. [Configuration Files Breakdown](#configuration-files-breakdown)
3. [How It All Works Together](#how-it-all-works-together)
4. [Common Errors & Solutions](#common-errors--solutions)
5. [ZIP File Creation Guide](#zip-file-creation-guide)
6. [File Structure Validation](#file-structure-validation)

---

## Procfile Breakdown

Your Procfile contains:

```
web: streamlit run app.py --server.port=$PORT --server.headless=true
```

### Line-by-Line Explanation

| Component | What It Does | Why It's Needed |
|-----------|-------------|-----------------|
| `web:` | Tells EB this is a web process | Required - EB needs to know this runs a web server |
| `streamlit run` | Command to start Streamlit | Executes your app.py file |
| `app.py` | Your main application file | This file contains your Streamlit code |
| `--server.port=$PORT` | Uses environment variable PORT | Dynamically assigns port from config |
| `$PORT` | Variable reference (not hardcoded) | Gets value from configuration (8501) |
| `--server.headless=true` | Runs without browser GUI | Required for server/production mode |

### What Each Parameter Means

**`--server.port=$PORT`**
- `$PORT` is a **variable placeholder**
- EB reads the PORT from your configuration file
- In your config: `PORT: 8501`
- So this becomes: `streamlit run app.py --server.port=8501 --server.headless=true`
- **Why use $PORT instead of hardcoding 8501?**
  - Flexibility - change port in one place (config file)
  - EB can reassign if port is busy
  - Production standard practice

**`--server.headless=true`**
- Streamlit runs without trying to open a browser
- **Essential for server environments**
- Without this, Streamlit waits for user interaction and times out
- Always set to `true` for EB deployment

---

## Configuration Files Breakdown

Your configuration is in `.ebextensions/` folder with a `.config` file:

```yaml
option_settings:
  aws:elasticbeanstalk:container:python:
    WSGIPath: app:main
  aws:elasticbeanstalk:application:environment:
    PORT: 8501
```

### Section 1: WSGI Path Configuration

```yaml
aws:elasticbeanstalk:container:python:
  WSGIPath: app:main
```

#### What is WSGI?

- **WSGI** = Web Server Gateway Interface
- A standard way web servers talk to Python applications
- **BUT: You don't need this for Streamlit!**

#### What This Line Does

```
WSGIPath: app:main
```

- Tells EB to look for a WSGI application
- `app` = module name (should be `app.py`)
- `main` = function/variable name containing the WSGI app
- **Format:** `module_name:variable_name`

#### ⚠️ ERROR RISK - WSGIPath Issue

**Problem:** You're using Streamlit, NOT Flask/Django with WSGI
- Streamlit has its own built-in server
- WSGI path is ignored when using Procfile
- BUT if there's no Procfile, EB tries to use WSGI and fails

**When This Causes Error:**
1. Procfile is missing or corrupted
2. Procfile filename is wrong (case-sensitive: `Procfile` not `procfile`)
3. Procfile has wrong permissions
4. Procfile is in wrong folder (should be in root, not in a subfolder)

**Error Message You'd See:**
```
502 Bad Gateway
or
Module has no attribute 'main'
or
Failed to find application callable
```

**How to Fix:**
- Ensure Procfile exists in repository ROOT
- Procfile should be case-sensitive: exactly `Procfile`
- Procfile should have no file extension
- Check Procfile is in root folder, NOT inside `.ebextensions/`

---

### Section 2: Environment Variables

```yaml
aws:elasticbeanstalk:application:environment:
  PORT: 8501
```

#### What This Does

- Creates an **environment variable** named `PORT`
- Sets its value to `8501`
- EB injects this into your running application
- Your Procfile reads it with `$PORT`

#### Why Port 8501?

- **8501** is Streamlit's default port
- **Standard ports:**
  - 80 = HTTP (requires root/admin)
  - 443 = HTTPS (requires root/admin)
  - 8000-8999 = Development/Custom ports (safe to use)
  - 8501 = Streamlit default

#### ⚠️ ERROR RISK - Port Problems

**Scenario 1: Port Already in Use**
```
Error: Address already in use
Port 8501 is already allocated
```
- **Why:** Another process using port 8501
- **Fix:** Change PORT value in config to: `8000`, `8080`, or `9000`

**Scenario 2: Port Number Doesn't Match Procfile**
```
Connection refused
or
Application not responding
```
- **Why:** Procfile says use `$PORT` but config not set
- **Check:** Make sure `PORT: 8501` exists in config file
- **Verify:** $PORT in Procfile matches config variable name

**Scenario 3: Firewall Blocking Port**
```
Connection timeout
```
- **Why:** EB security group not allowing port 8501
- **Fix:** Update security group inbound rules for port 8501

#### How Environment Variables Work

```
┌─────────────────────────────────────┐
│  .ebextensions config file          │
│  PORT: 8501                         │
└────────────┬────────────────────────┘
             │ EB reads this
             ▼
┌─────────────────────────────────────┐
│  Environment Variable Created       │
│  PORT=8501                          │
└────────────┬────────────────────────┘
             │ Procfile references this
             ▼
┌─────────────────────────────────────┐
│  Procfile Execution                 │
│  streamlit run app.py               │
│  --server.port=$PORT                │
│  --server.port=8501  (after substitution)
└─────────────────────────────────────┘
```

---

## How It All Works Together

### Complete Flow

```
1. EB reads .ebextensions/*.config files
   ↓
2. Sets environment variable: PORT=8501
   ↓
3. EB reads Procfile
   ↓
4. Substitutes $PORT with value 8501
   ↓
5. Executes: streamlit run app.py --server.port=8501 --server.headless=true
   ↓
6. Streamlit starts on port 8501 in headless mode
   ↓
7. Application accessible at: http://your-app.elasticbeanstalk.com:8501
   (Note: Port 8501 usually hidden from URL, traffic routed through load balancer)
```

### File Dependency Chain

```
app.py (your Streamlit code)
       ↑ referenced by
    Procfile
       ↑ uses variable from
.ebextensions/*.config (PORT=8501)
       ↑ deployment package
requirements.txt (dependencies)
```

**If any link breaks, deployment fails.**

---

## Common Errors & Solutions

### Error 1: "502 Bad Gateway"

**Most Common Causes:**

1. **Procfile missing or in wrong location**
   - Check: File should be in ROOT folder
   - Check: Name must be exactly `Procfile` (capital P)
   - Check: No file extension (not `Procfile.txt`)
   ```bash
   # Correct structure:
   AWS_deployment_streamlit_python/
   ├── Procfile              ✓ Correct
   ├── app.py
   └── requirements.txt
   
   # Wrong structure:
   AWS_deployment_streamlit_python/
   ├── .ebextensions/
   │   └── Procfile          ✗ Wrong location
   ```

2. **PORT environment variable not defined**
   - Check: Config file has `PORT: 8501`
   - Check: Variable name matches in Procfile `$PORT`
   - Check: Value is a valid port number (1-65535)

3. **Streamlit not installed**
   - Check: requirements.txt includes `streamlit`
   - Example:
   ```
   streamlit==1.28.0
   ```

**How to Debug:**
- In EB Console: Environment → Logs → Request last 100 lines
- Look for: `streamlit: command not found` or `ModuleNotFoundError`

---

### Error 2: "Address Already in Use" or "Port in Use"

**Cause:** Port 8501 already occupied

**Solution:**
1. Change PORT in config file:
   ```yaml
   aws:elasticbeanstalk:application:environment:
     PORT: 8080  # Change from 8501 to 8080
   ```

2. Update Procfile (if hardcoded):
   ```
   web: streamlit run app.py --server.port=8080 --server.headless=true
   ```

3. Redeploy to EB

**Why This Happens:**
- Port 8501 is popular (Streamlit default)
- Multiple processes trying to use same port
- Previous EB deployment not fully terminated

---

### Error 3: "Connection Refused" or "Connection Timeout"

**Causes:**

1. **Headless mode not enabled**
   - Streamlit waiting for browser interaction
   - Application hangs and times out
   
   **Fix:**
   ```
   --server.headless=true  ✓ Must have this
   ```

2. **Streamlit takes too long to start**
   - Large data processing at startup
   - Slow environment
   
   **Fix:**
   - Move heavy processing to callbacks
   - Increase EB health check grace period
   - Check app.py for blocking operations

3. **Security group not allowing traffic**
   - Port blocked by firewall
   
   **Fix:**
   - EB Console → Configuration → Network settings
   - Allow inbound traffic on port 8501

---

### Error 4: "Module Not Found" or "Import Error"

**Cause:** Dependencies missing from requirements.txt

**Example Error:**
```
ModuleNotFoundError: No module named 'pandas'
```

**Fix:**
1. Open requirements.txt
2. Add missing package:
   ```
   pandas==1.5.0
   ```
3. Redeploy

**Common Missing Packages for Streamlit:**
```
streamlit==1.28.0
numpy==1.24.0
pandas==2.0.0
plotly==5.14.0
requests==2.31.0
```

---

### Error 5: "WSGIPath Not Found" or WSGI-Related Errors

**Cause:** EB trying to use WSGI instead of Procfile

**Why This Happens:**
1. Procfile doesn't exist or is corrupted
2. EB falls back to WSGI mode
3. Tries to find `app:main` function
4. Fails because Streamlit doesn't have a WSGI app

**Fix:**
- Ensure Procfile is present and valid
- Procfile takes priority over WSGIPath
- If you see WSGI errors, Procfile is missing

**Verify Procfile:**
```bash
# Content should be exactly:
web: streamlit run app.py --server.port=$PORT --server.headless=true
```

---

### Error 6: "Environment Variable Not Found"

**Error Message:**
```
$PORT: command not found
or
-server.port=$PORT: No such file or directory
```

**Cause:** Config file not being read

**Why:**
1. Config file not in `.ebextensions/` folder
2. Config file has wrong extension (not `.config`)
3. YAML formatting incorrect (spacing/indentation)
4. Variable name in Procfile doesn't match config

**Fix:**
1. Check file location:
   ```
   .ebextensions/
   ├── python.config         ✓ Correct
   └── *.config              ✓ Any name ending .config
   
   NOT:
   ├── python.yml            ✗ Wrong extension
   ├── config.txt            ✗ Wrong extension
   ```

2. Check YAML indentation (spaces, not tabs):
   ```yaml
   option_settings:           # No spaces before
     aws:elasticbeanstalk:   # 2 spaces indent
       container:python:     # 2 more spaces (4 total)
         WSGIPath: app:main  # 2 more spaces (6 total)
   ```

3. Verify variable names match:
   - Config: `PORT: 8501`
   - Procfile: `$PORT` ✓ (same name)
   - NOT: `$PORTNUM` ✗ (different name)

---

## ZIP File Creation Guide

### ⚠️ Critical: ZIP Structure

**CORRECT Structure:**
```
deploy.zip
├── Procfile              (root level)
├── app.py               (root level)
├── requirements.txt     (root level)
├── .ebextensions/       (root level folder)
│   └── python.config
└── .gitignore
```

**WRONG Structure (nested folder inside):**
```
deploy.zip
└── AWS_deployment_streamlit_python/  ✗ EXTRA FOLDER
    ├── Procfile
    ├── app.py
    ├── requirements.txt
    └── .ebextensions/
```

**ERROR YOU'LL GET:**
```
Procfile not found
Application failed to start
Cannot find executable
```

### How to Create ZIP Correctly

**Method 1: Command Line (macOS/Linux)**
```bash
# Navigate to your repository
cd AWS_deployment_streamlit_python

# Create zip with correct structure (no parent folder)
zip -r ../deploy.zip . -x "*.git*" "__pycache__/*" "*.pyc"
```

**Method 2: Command Line (Windows PowerShell)**
```powershell
# Navigate to your repository
cd AWS_deployment_streamlit_python

# Create zip (PowerShell compress)
Compress-Archive -Path * -DestinationPath deploy.zip -Force
```

**Method 3: Git Archive (Best Practice)**
```bash
# From repository directory
git archive -o deploy.zip HEAD
```
- Includes only tracked files
- Excludes `.gitignore` items automatically
- Perfect structure guaranteed

**Method 4: Manual (GUI)**
1. Open file explorer
2. Select files and folders at ROOT:
   - app.py
   - requirements.txt
   - Procfile
   - .ebextensions/ (folder)
3. Right-click → Compress/Create Archive
4. Name it `deploy.zip`

### Verify ZIP Contents Before Uploading

**Command to check:**
```bash
unzip -l deploy.zip
```

**Output should show:**
```
Archive: deploy.zip
  Length      Date    Time    Name
---------  ---------- -----   ----
     1234  01-15-2026 10:30   Procfile
     5678  01-15-2026 10:30   app.py
     2345  01-15-2026 10:30   requirements.txt
        0  01-15-2026 10:30   .ebextensions/
     1890  01-15-2026 10:30   .ebextensions/python.config
```

**NOT like this (wrong structure):**
```
Archive: deploy.zip
  Length      Date    Time    Name
---------  ---------- -----   ----
        0  01-15-2026 10:30   AWS_deployment_streamlit_python/
     1234  01-15-2026 10:30   AWS_deployment_streamlit_python/Procfile
     ...
```

### Common ZIP Creation Mistakes

**Mistake 1: Zipping the Folder Instead of Contents**
```bash
# WRONG - creates nested structure
zip -r deploy.zip AWS_deployment_streamlit_python/

# CORRECT - zips contents of folder
cd AWS_deployment_streamlit_python
zip -r ../deploy.zip .
```

**Mistake 2: Including Python Virtual Environment**
```bash
# WRONG - huge file, not needed
zip -r deploy.zip .  # includes venv/

# CORRECT - exclude venv
zip -r deploy.zip . -x "venv/*" ".venv/*" "__pycache__/*"
```

**Mistake 3: Missing Critical Files**
Before zipping, verify these exist:
- [ ] Procfile (exact case, no extension)
- [ ] app.py
- [ ] requirements.txt
- [ ] .ebextensions/ folder with *.config file

---

## File Structure Validation

### Before Creating ZIP - Checklist

```
AWS_deployment_streamlit_python/
├── Procfile                          ✓ Must exist
│   └── Content: web: streamlit run app.py --server.port=$PORT --server.headless=true
├── app.py                            ✓ Must exist
│   └── Your Streamlit code
├── requirements.txt                  ✓ Must exist
│   └── streamlit and dependencies
├── .ebextensions/                    ✓ Folder must exist
│   └── python.config                 ✓ Config file (or any .config name)
│       └── Content: PORT and WSGIPath settings
├── .gitignore                        Optional but recommended
└── README.md                         Optional
```

### Validate Your Files

**Check Procfile Format:**
```bash
# Should print exactly one line:
cat Procfile
# Output should be:
# web: streamlit run app.py --server.port=$PORT --server.headless=true
```

**Check requirements.txt:**
```bash
# Should have streamlit listed:
cat requirements.txt
# Should contain:
# streamlit==X.X.X
```

**Check config file syntax (YAML):**
```bash
# Python can validate YAML:
python3 -c "import yaml; yaml.safe_load(open('.ebextensions/python.config'))"
# If no error, YAML is valid
```

**Check .ebextensions folder:**
```bash
# List files:
ls -la .ebextensions/
# Should show:
# python.config  (or similar .config file)
```

---

## Reference Table: Port Numbers

| Port | Service | Use Case | Safe for EB? |
|------|---------|----------|--------------|
| 80 | HTTP | Web traffic | ✓ Yes (but port 8501 better) |
| 443 | HTTPS | Secure web | ✓ Yes (requires certificate) |
| 8000 | Development | Testing | ✓ Yes |
| 8080 | Development/Proxy | Alternative | ✓ Yes |
| 8501 | Streamlit | Your choice | ✓ Yes (**Default**) |
| 3000 | Development | Node.js | ✓ Yes |
| 5000 | Flask | Flask apps | ✓ Yes |
| 27017 | MongoDB | Database | ✗ No (backend only) |

---

## Environment Variable Reference

### Variables You Set

```yaml
aws:elasticbeanstalk:application:environment:
  PORT: 8501
```

### How to Access in Python

**In app.py or any Python file:**
```python
import os

port = os.getenv('PORT', '8501')  # Gets PORT, default to 8501
print(f"Running on port: {port}")
```

### Add More Variables

**In config file:**
```yaml
aws:elasticbeanstalk:application:environment:
  PORT: 8501
  DEBUG: false
  LOG_LEVEL: INFO
  DATABASE_URL: your-db-url
```

**In Python:**
```python
import os

port = os.getenv('PORT')
debug = os.getenv('DEBUG') == 'true'
log_level = os.getenv('LOG_LEVEL')
db_url = os.getenv('DATABASE_URL')
```

---

## Summary: What Each File Does

| File | Purpose | Error if Missing |
|------|---------|-----------------|
| **Procfile** | Tells EB how to run app | 502 Bad Gateway, WSGI errors |
| **app.py** | Your Streamlit application | ModuleNotFoundError |
| **requirements.txt** | Python dependencies | Import errors, missing packages |
| **.ebextensions/*.config** | EB configuration & environment | Port issues, WSGI errors |
| **.ebextensions/python.config** | Sets PORT and WSGI path | $PORT not substituted |

---

## Troubleshooting Decision Tree

```
Is your app showing error?
│
├─ 502 Bad Gateway?
│  └─ Check: Procfile exists in ROOT, correct format
│  └─ Check: requirements.txt has streamlit
│  └─ Check: app.py exists and valid
│
├─ 504 Timeout?
│  └─ Check: --server.headless=true in Procfile
│  └─ Check: app.py not doing heavy processing at startup
│
├─ Connection Refused?
│  └─ Check: PORT in config matches Procfile $PORT
│  └─ Check: Security group allows inbound port 8501
│
├─ Module Not Found?
│  └─ Check: Package listed in requirements.txt
│  └─ Check: Correct spelling and version
│
└─ WSGI Path Error?
   └─ Check: Procfile exists (WSGI is fallback)
   └─ Check: Procfile is in ROOT, not in .ebextensions/
```

---

**Last Updated:** February 2026  
**Configuration Version:** Streamlit 1.28.0+  
**Python:** 3.9+
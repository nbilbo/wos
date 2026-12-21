# WOS - Warspear Online Scraping

A Python application that captures and analyzes Warspear Online network traffic, converting packet payloads into useful information.

## Requirements

- Python 3.12 or compatible version.
- Git (optional).
- Npcap (Windows only).

## Installation

### Linux

#### 1. Create the independent virtual environment

```bash
python3 -m venv --copies venv
```

#### 2. Activate the environment

```bash
source venv/bin/activate
```

#### 3. Update pip

```bash
python -m pip install --upgrade pip
```

#### 4. Install requirements

```bash
python -m pip install -r requirements.txt
```

#### 5. Grant packet capture permissions

Grant network capture capabilities only to the Python interpreter used by this environment:

```bash
sudo setcap cap_net_raw+eip "$(readlink -f venv/bin/python)"
```

Verify the permissions:

```bash
getcap "$(readlink -f venv/bin/python)"
```

Expected output:

```text
/path/to/venv/bin/python cap_net_raw=eip
```

**Note:** The `--copies` option creates a copy of the Python executable instead of using a symbolic link. This helps avoid modifying the system Python interpreter.

### Windows

#### 1. Install Python

Download and install Python from:

https://www.python.org/downloads/windows/

Make sure Python is available in your system PATH.

#### 2. Install Npcap

Download and install Npcap:

https://npcap.com/#download

During installation, leave **Restrict Npcap driver's access to Administrators only** unchecked if you want to capture packets without running WOS as Administrator.

#### 3. Create the virtual environment

```cmd
python -m venv venv
```

#### 4. Activate the environment

**Command Prompt (CMD):**

```cmd
venv\Scripts\activate.bat
```

**PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

#### 5. Update pip

```cmd
python -m pip install --upgrade pip
```

#### 6. Install requirements

```cmd
python -m pip install -r requirements.txt
```

## Run

Make sure the virtual environment is activated.

```bash
python main.py
```

## Notes
- Keep the virtual environment activated when running the application.

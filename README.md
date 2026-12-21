# WOS - Warspear Online Scraping

A Python application that captures and analyzes Warspear Online network traffic, converting packet payloads into useful information.

## Requirements

- Python 3.12.
- Git.
- Npcap (Windows only).

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/nbilbo/wos.git wos
```

### 2. Navigate to the project directory

```bash
cd wos
```

### Linux

#### 3. Create the virtual environment

```bash
python3.12 -m venv --copies venv
```

#### 4. Activate the environment

```bash
source venv/bin/activate
```

#### 5. Update pip

```bash
python -m pip install --upgrade pip
```

#### 6. Install requirements

```bash
python -m pip install -r requirements.txt
```

#### 7. Grant packet capture permissions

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

### Windows (PowerShell)

#### 3. Install Python 3.12

Download and install Python 3.12:

https://www.python.org/downloads/release/python-3120/

Make sure Python is available through the Windows Python Launcher (`py`).

#### 4. Install Npcap

Download and install Npcap:

https://npcap.com/#download

During installation, leave **Restrict Npcap driver's access to Administrators only** unchecked if you want to capture packets without running WOS as Administrator.

#### 5. Create the virtual environment

```powershell
py -3.12 -m venv venv
```

#### 6. Allow script execution

If PowerShell blocks the activation script, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

This setting applies only to the current PowerShell session.

#### 7. Activate the environment

```powershell
.\venv\Scripts\Activate.ps1
```

#### 8. Update pip

```powershell
python -m pip install --upgrade pip
```

#### 9. Install requirements

```powershell
python -m pip install -r requirements.txt
```

## Run

Make sure the virtual environment is activated.

```bash
python main.py
```

## Notes

- Python 3.12 is required.
- Keep the virtual environment activated when running the application.
- On Windows, make sure Npcap is installed correctly before starting packet capture.
- On Linux, packet capture permissions must be configured for the virtual environment's Python interpreter.

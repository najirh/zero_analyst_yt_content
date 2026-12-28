# Python Environment & Ollama Setup

This guide covers the basic setup required to build AI agents using Python and open-source LLMs.

## 1. Python Virtual Environment (venv)

A virtual environment keeps project dependencies isolated.

### Windows

Open the terminal inside your project folder:

```bash
# Create virtual environment
python -m venv .venv

# Activate environment
.venv\Scripts\activate

# Deactivate environment
deactivate
```

### macOS

```bash
# Create virtual environment
python3 -m venv .venv

# Activate environment
source .venv/bin/activate

# Deactivate environment
deactivate
```

## 2. Install Python Packages

Make sure your virtual environment is activated.

### Windows & macOS

```bash
# Upgrade pip
python -m pip install --upgrade pip

# Install Requests
pip install requests
```

Verify installation:

```bash
pip show requests
```

## 3. Ollama Setup

Ollama allows you to run open-source AI models locally.

### Windows

1. Visit https://ollama.com/download
2. Download the Windows installer.
3. Install Ollama.
4. Open Command Prompt or PowerShell.

```bash
# Verify installation
ollama --version

# Download Qwen model
ollama pull qwen2.5:3b

# Run model
ollama run qwen2.5:3b
```

### macOS

1. Visit https://ollama.com/download
2. Download the macOS version.
3. Install and open Ollama.
4. Open Terminal.

```bash
# Verify installation
ollama --version

# Download Qwen model
ollama pull qwen2.5:3b

# Run model
ollama run qwen2.5:3b
```

## 4. Verify Ollama Connection

Ollama runs a local API server, usually at:

```text
http://localhost:11434
```

Check whether Ollama is running:

```bash
ollama list
```

Test the API using Python:

```python
import requests

response = requests.get("http://localhost:11434/api/tags")

print(response.json())
```

If successful, you should see the list of locally installed models.

## 5. Recommended Project Structure

```text
agent_01_task_assistant/
│
├── .venv/
├── main.py
└── requirements.txt
```

Create a requirements file:

```bash
pip freeze > requirements.txt
```

Install dependencies later:

```bash
pip install -r requirements.txt
```

## 6. Quick Setup Checklist

- [ ] Python installed
- [ ] Virtual environment created
- [ ] Virtual environment activated
- [ ] Requests installed
- [ ] Ollama installed
- [ ] Qwen 2.5 3B model downloaded
- [ ] Ollama API connection tested

**You're ready to start building AI agents!**

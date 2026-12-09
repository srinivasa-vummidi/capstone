# Capstone API

A minimal FastAPI starter project.

## Setup (Windows PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

If PowerShell prevents activation, run commands using the virtual environment's interpreter directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

## Run the API

```powershell
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000` for the welcome response, or `http://127.0.0.1:8000/docs` for the interactive API documentation.

## Run tests

```powershell
python -m pytest
```

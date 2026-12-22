@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" goto install
for %%P in (python python3) do (
  %%P -c "import sys;sys.exit(not ((3,11) <= sys.version_info[:2] <= (3,12)))" >nul 2>&1 && (
    %%P -m venv .venv && goto install
  )
)
for %%V in (3.12 3.11) do (
  py -%%V -m venv .venv 2>nul && goto install
)
for %%P in ("%LocalAppData%\Programs\Python\Python312\python.exe" "%LocalAppData%\Programs\Python\Python311\python.exe" "G:\FML-Proiect\AI-Research\.venv\Scripts\python.exe") do (
  if exist "%%~P" (
    "%%~P" -c "import sys;sys.exit(not ((3,11) <= sys.version_info[:2] <= (3,12)))" && (
      "%%~P" -m venv .venv && goto install
    )
  )
)
echo Install Python 3.11 or 3.12 and add it to PATH.
goto fail
:install
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto fail
.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1 --browser.gatherUsageStats false
:fail
pause

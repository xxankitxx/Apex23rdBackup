@echo off
setlocal EnableExtensions DisableDelayedExpansion
pushd "%~dp0" || exit /b 1
set "PY=.venv\Scripts\python.exe"
set "PYTHONNOUSERSITE=1"
set "PYTHONPATH="
set "PYTHONUTF8=1"
set "APEX_WINDOWS_LAUNCHER=1"
if /i "%~1"=="setup" goto setup
if not exist "%PY%" goto missing
if /i "%~1"=="start" goto start
if /i "%~1"=="session" goto session
if /i "%~1"=="preflight" goto preflight
if /i "%~1"=="check" goto check
echo Usage: ApexOptions.cmd setup ^| check ^| session ^| preflight ^| start
echo First run setup. Each trading day run session, then start.
goto failed

:setup
if not exist "%PY%" (
    py -3.13 -m venv ".venv" || goto python_error
)
"%PY%" -c "import sys; sys.exit(0 if sys.version_info[:2] == (3, 13) and sys.maxsize > 2**32 and sys.prefix != sys.base_prefix else 1)" || goto python_error
"%PY%" -m pip install --disable-pip-version-check -r requirements.txt -c requirements-win313.txt || goto failed
:check
"%PY%" -m pip check || goto failed
"%PY%" run_apex.py check || goto failed
goto ok

:session
"%PY%" run_apex.py session || goto failed
goto ok

:preflight
"%PY%" run_apex.py preflight || goto failed
goto ok

:start
"%PY%" run_apex.py preflight || goto failed
"%PY%" run_apex.py live || goto failed
goto ok

:missing
echo Run ApexOptions.cmd setup first.
goto failed
:python_error
echo Install 64-bit Python 3.13 with the Windows py launcher.
echo If .venv uses another Python, use a fresh project folder.
:failed
popd
exit /b 1
:ok
popd
exit /b 0

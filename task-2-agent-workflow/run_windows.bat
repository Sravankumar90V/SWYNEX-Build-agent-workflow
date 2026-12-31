@echo off
setlocal
cd /d "%~dp0"
echo ==========================================
echo TASK 02 - SUPPORT TRIAGE AGENT WORKFLOW
echo ==========================================
python main.py
if errorlevel 1 goto failed
python run_validation.py
if errorlevel 1 goto failed
python -m unittest discover -s tests -v
if errorlevel 1 goto failed
echo.
echo All project runs and tests completed successfully.
pause
exit /b 0
:failed
echo.
echo A command failed. Read the message above.
pause
exit /b 1

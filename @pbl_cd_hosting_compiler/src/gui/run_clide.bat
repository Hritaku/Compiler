@echo off
REM Run script for CLIDE - Custom Language IDE with JIT Support

echo Checking dependencies...
pip install -r requirements.txt

echo Starting CLIDE...
python clide.py

exit /b %ERRORLEVEL% 
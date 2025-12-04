@echo off
if "%1"=="" (
    echo Usage: fullscan.bat ^<target^>
    exit /b 1
)

echo [1/2] Running Full Scan on %1...
python -m reconpilot.cli scan %1 --active --nuclei --output results.json

if %ERRORLEVEL% NEQ 0 (
    echo Scan failed.
    exit /b %ERRORLEVEL%
)

echo [2/2] Generating Report...
python -m reconpilot.cli report --input results.json --output report.html

echo.
echo Done! Report saved to report.html

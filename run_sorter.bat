@echo off
title AI Image Sorter
echo ---------------------------------------------------
echo            AI IMAGE SORTER v1.0
echo ---------------------------------------------------
echo.
echo Input Directory: %~dp0input
echo Output Directory: %~dp0output
echo.
echo Starting categorization process...
echo.

cd /d "%~dp0"
python sorter.py

echo.
echo ---------------------------------------------------
echo Process Completed!
echo You can check the 'output' folder now.
echo ---------------------------------------------------
pause

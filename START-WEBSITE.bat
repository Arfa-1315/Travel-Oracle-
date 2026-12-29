@echo off
title Travel Oracle - Yuora AI Voice Guide
cd /d "%~dp0"
echo Starting Travel Oracle - Yuora on http://127.0.0.1:3000 ...
start "" "http://127.0.0.1:3000"
python server.py
pause

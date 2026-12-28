@echo off
cd /d D:\ai-fairytale-engine\facefusion
D:\ai-fairytale-engine\venv\Scripts\python.exe facefusion.py run --execution-providers directml --video-memory-strategy strict --open-browser
pause

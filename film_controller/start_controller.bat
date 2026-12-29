@echo off
cd /d D:\ai-fairytale-engine\film_controller
D:\ai-fairytale-engine\venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8010 --reload
pause

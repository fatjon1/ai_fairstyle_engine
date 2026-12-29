@echo off
set /p EP="Numri i Episodit (1-10): "
set /p SH="Numri i Shot-it qe sapo shkarkove (1-5): "
D:\ai-fairytale-engine\venv\Scripts\python.exe D:\ai-fairytale-engine\film_controller\services\flow_packager.py last-frame --episode %EP% --shot %SH%
pause

@echo off
setlocal
call venv\Scripts\activate
python manage.py seed_demo_data
pause

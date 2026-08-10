@echo off
call myenv\Scripts\activate
python manage.py migrate
python manage.py seed_demo
pause

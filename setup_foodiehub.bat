@echo off
setlocal
if not exist myenv (
  echo Creating virtual environment...
  python -m venv myenv
)
call myenv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
if errorlevel 1 (
  echo.
  echo Setup failed. Check the error above.
  pause
  exit /b 1
)
echo.
echo FoodieHub setup complete.
echo Run: run_foodiehub.bat
pause

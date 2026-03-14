@echo off
echo Starting Urdu Desktop Commander...

:: Install Python dependencies if not installed
echo Ensuring dependencies are installed...
pip install -r requirements.txt

:: Start the Python backend
start cmd /k "cd bridge && python main.py"

:: Start the Vite frontend (hidden)
start /min cmd /c "cd frontend && npm run dev"

:: Wait a moment for Vite server to spin up, then launch electron app
timeout /t 5 /nobreak >nul
start /min cmd /c "cd frontend && npm run electron"

echo Urdu Desktop Commander is running in the background!

@echo off
REM Start Backend and Frontend for SKU Bundling App

echo Starting SKU Bundling Opportunity Finder...
echo.

REM Start backend in new window
echo Starting Backend (FastAPI)...
start "Backend - FastAPI" cmd /k "cd backend && python -m uvicorn main:app --reload"

REM Wait a few seconds for backend to start
timeout /t 5 /nobreak

REM Start frontend in new window
echo Starting Frontend (Streamlit)...
start "Frontend - Streamlit" cmd /k "cd frontend && streamlit run app.py"

echo.
echo ========================================
echo Backend: http://localhost:8000
echo Frontend: http://localhost:8501
echo API Docs: http://localhost:8000/docs
echo ========================================
echo.
echo Press any key to stop all services...
pause

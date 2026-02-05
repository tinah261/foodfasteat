@echo off
echo 🚀 Démarrage de Food Delivery App...
echo.

REM Vérifier que les environnements virtuels existent
if not exist "backend\venv\Scripts\activate.bat" (
    echo ❌ Environnement virtuel backend manquant
    echo Créez-le avec: cd backend ^&^& python -m venv venv ^&^& venv\Scripts\activate ^&^& pip install -r requirements.txt
    pause
    exit /b 1
)

if not exist "mobile\venv\Scripts\activate.bat" (
    echo ❌ Environnement virtuel mobile manquant
    echo Créez-le avec: cd mobile ^&^& python -m venv venv ^&^& venv\Scripts\activate ^&^& pip install -r requirements.txt
    pause
    exit /b 1
)

REM Terminal 1 : API Backend
echo 📡 Démarrage de l'API Backend...
start "API Backend" cmd /k "cd /d D:\HEST L3\frameworkPython\Fasteat\backend && venv\Scripts\activate && uvicorn app.main:app --reload"

REM Attendre 3 secondes
timeout /t 3 /nobreak > nul

REM Terminal 2 : WebSocket
echo 🔌 Démarrage du WebSocket...
start "WebSocket Server" cmd /k "cd /d D:\HEST L3\frameworkPython\Fasteat\backend && venv\Scripts\activate && python -m app.websocket.server"

REM Attendre 2 secondes
timeout /t 2 /nobreak > nul

REM Terminal 3 : Mobile App
echo 📱 Démarrage de l'application mobile...
start "Mobile App" cmd /k "cd /d D:\HEST L3\frameworkPython\Fasteat\mobile && venv\Scripts\activate && python main.py"

echo.
echo ✅ Tous les services sont démarrés dans des fenêtres séparées !
echo.
echo 📡 API Backend: http://localhost:8000
echo 📚 Documentation: http://localhost:8000/api/docs
echo 🔌 WebSocket: ws://localhost:8765
echo 📱 Mobile App: Fenêtre Kivy
echo.
echo Appuyez sur une touche pour fermer cette fenêtre...
pause > nul
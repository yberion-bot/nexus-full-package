https://chatgpt.com/share/69180c29-dd68-8013-94ab-b8222c702900

@echo off
:: ========================================================
:: Yberion WSL Local Server Launcher
:: Core Access Point for Local LLM & Dashboard
:: ========================================================

:: ---------- Config ----------
SET REPO_URL=<repo-url>
SET REPO_DIR=%~dp0yberion-dashboard
SET DASHBOARD_URL=http://localhost:5055/dashboard
SET WAIT_TIME=5
:: ---------------------------

:: 1️⃣ Prüfe WSL-Verfügbarkeit
echo Prüfe WSL-Verfügbarkeit...
wsl -l >nul 2>&1
IF ERRORLEVEL 1 (
    echo WSL ist nicht installiert oder aktiviert! Abbruch.
    pause
    exit /b 1
)

:: 2️⃣ Prüfe Docker-Verfügbarkeit
echo Prüfe Docker in WSL...
wsl docker --version >nul 2>&1
IF ERRORLEVEL 1 (
    echo Docker ist in WSL nicht verfügbar! Bitte installieren.
    pause
    exit /b 1
)

:: 3️⃣ Repository klonen oder pullen
IF NOT EXIST "%REPO_DIR%" (
    echo Klone Yberion-Repo...
    git clone "%REPO_URL%" "%REPO_DIR%"
) ELSE (
    echo Repository existiert, Pull aktueller Änderungen...
    cd /d "%REPO_DIR%"
    git reset --hard
    git pull
)

cd /d "%REPO_DIR%"

:: 4️⃣ Interaktives Menü
:MENU
echo.
echo ============================
echo Yberion WSL Server Launcher
echo ============================
echo 1. Deploy / Start Services
echo 2. Restart Services
echo 3. Stop Services
echo 4. Clean (Volumes + System Prune)
echo 5. Show Logs
echo 6. Open Dashboard
echo 7. Exit
echo ============================
set /p CHOICE=Waehle Option [1-7]:

IF "%CHOICE%"=="1" goto DEPLOY
IF "%CHOICE%"=="2" goto RESTART
IF "%CHOICE%"=="3" goto STOP
IF "%CHOICE%"=="4" goto CLEAN
IF "%CHOICE%"=="5" goto LOGS
IF "%CHOICE%"=="6" goto DASHBOARD
IF "%CHOICE%"=="7" exit /b 0

echo Ungültige Option!
goto MENU

:: ---------- Deploy ----------
:DEPLOY
echo Starte Docker Compose Deployment...
wsl docker-compose up -d --build
echo Warte %WAIT_TIME% Sekunden bis Services hochfahren...
timeout /t %WAIT_TIME% /nobreak >nul
echo Deployment abgeschlossen.
goto MENU

:: ---------- Restart ----------
:RESTART
echo Neustart aller Services...
wsl docker-compose restart
echo Fertig.
goto MENU

:: ---------- Stop ----------
:STOP
echo Stoppe alle Services...
wsl docker-compose stop
echo Fertig.
goto MENU

:: ---------- Clean ----------
:CLEAN
echo Stoppe und lösche Container + Volumes...
wsl docker-compose down -v --remove-orphans
echo Bereinige ungenutzte Ressourcen...
wsl docker system prune -f
echo Fertig.
goto MENU

:: ---------- Logs ----------
:LOGS
echo Live Logs von Nexus LLM...
wsl docker-compose logs -f
goto MENU

:: ---------- Open Dashboard ----------
:DASHBOARD
echo Öffne Dashboard im Standard-Browser...
start "" "%DASHBOARD_URL%"
goto MENU

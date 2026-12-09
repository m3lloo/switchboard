@echo off
REM Builds frontend, bundles everything into dist\Switchboard.exe, then the installer.
set /p VERSION=<VERSION
cd frontend
call npm install || exit /b 1
call npm run build || exit /b 1
cd ..
pip install -r backend\requirements.txt pyinstaller || exit /b 1
pyinstaller --noconfirm --onefile --noconsole --uac-admin --name Switchboard --add-data "frontend\dist;frontend\dist" backend\app.py || exit /b 1
iscc /DAppVersion=%VERSION% installer\switchboard.iss

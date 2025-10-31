@echo off
echo Installing Universal Secure Browser...

REM Check if running as administrator
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo Please run this script as administrator.
    pause
    exit /b
)

REM Create installation directory
mkdir "C:\Program Files\UniversalSecureBrowser" 2>nul

REM Copy files
copy UniversalSecureBrowser.exe "C:\Program Files\UniversalSecureBrowser\"
copy config.json "C:\Program Files\UniversalSecureBrowser\"

REM Create desktop shortcut
set shortcut=%userprofile%\Desktop\Universal Secure Browser.lnk
set target="C:\Program Files\UniversalSecureBrowser\UniversalSecureBrowser.exe"

echo Set oWS = WScript.CreateObject("WScript.Shell") > %temp%\shortcut.vbs
echo sLinkFile = "%shortcut%" >> %temp%\shortcut.vbs
echo Set oLink = oWS.CreateShortcut(sLinkFile) >> %temp%\shortcut.vbs
echo oLink.TargetPath = %target% >> %temp%\shortcut.vbs
echo oLink.Save >> %temp%\shortcut.vbs
cscript %temp%\shortcut.vbs
del %temp%\shortcut.vbs

echo Installation complete!
pause
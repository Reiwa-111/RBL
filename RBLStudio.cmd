@echo off
setlocal EnableExtensions
set "APP_ROOT=%~dp0"
if not "%APP_ROOT:~3%"=="" if "%APP_ROOT:~-1%"=="\" set "APP_ROOT=%APP_ROOT:~0,-1%"
set "GUI="
set "WORKER="

rem Developer checkout: prefer the last successful wx build and its matching worker.
set "BUILD_DIR="
set "POINTER=%APP_ROOT%\build\output\wx-ui-current-win.path"
if exist "%POINTER%" set /p BUILD_DIR=<"%POINTER%"
if defined BUILD_DIR if not "%BUILD_DIR:~0,2%"=="\\" if not "%BUILD_DIR:~1,1%"==":" set "BUILD_DIR=%APP_ROOT%\%BUILD_DIR%"
if defined BUILD_DIR if exist "%BUILD_DIR%\rbl-studio-wx.exe" if exist "%BUILD_DIR%\rbl-studio-worker.exe" (
  set "GUI=%BUILD_DIR%\rbl-studio-wx.exe"
  set "WORKER=%BUILD_DIR%\rbl-studio-worker.exe"
  goto :launch
)

rem Packaged/source-tree payload fallback: GUI, worker and wx DLLs live under bin\.
if exist "%APP_ROOT%\bin\win-x86_64\studio\rbl-studio-wx.exe" if exist "%APP_ROOT%\bin\win-x86_64\studio\rbl-studio-worker.exe" goto :portable

:no_gui

echo RBL Studio wxWidgets build was not found.
echo Build it with: powershell -NoProfile -ExecutionPolicy Bypass -File "%APP_ROOT%\tools\build_wx_ide.ps1"
exit /b 1

:portable
set "GUI=%APP_ROOT%\bin\win-x86_64\studio\rbl-studio-wx.exe"
set "WORKER=%APP_ROOT%\bin\win-x86_64\studio\rbl-studio-worker.exe"
:launch
set "RBL_STUDIO_ROOT=%APP_ROOT%"
set "RBL_STUDIO_WORKER=%WORKER%"
cd /d "%APP_ROOT%"
"%GUI%" %*
exit /b %errorlevel%

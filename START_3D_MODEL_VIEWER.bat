@echo off
title 3D Model Viewer Launcher
echo ====================================================
echo Starting 3D Model Viewer...
echo ====================================================

:: Kill any stuck background instances that hold single-instance lock
taskkill /F /IM "3D Model Viewer.exe" /T >nul 2>&1
taskkill /F /IM "ModelViewerBackend.exe" /T >nul 2>&1
taskkill /F /IM "3d-model-viewer-backend-x86_64-pc-windows-msvc.exe" /T >nul 2>&1

:: Clean up corrupted temp extraction directory if present
if exist "%LOCALAPPDATA%\Temp\3KiUx2YXrq4CfBL20hsVxhoCO2M" (
    rmdir /S /Q "%LOCALAPPDATA%\Temp\3KiUx2YXrq4CfBL20hsVxhoCO2M" >nul 2>&1
)
if exist "%LOCALAPPDATA%\Temp\3LGSK7f7Kmg1IpQc1MDS0sQnpU1" (
    rmdir /S /Q "%LOCALAPPDATA%\Temp\3LGSK7f7Kmg1IpQc1MDS0sQnpU1" >nul 2>&1
)


:: 1. Desktop Packager Win-Unpacked Application
if exist "%~dp0desktop-packager\dist\win-unpacked\3D Model Viewer.exe" (
    echo Launching 3D Model Viewer application...
    cd /d "%~dp0desktop-packager\dist\win-unpacked"
    start "" "3D Model Viewer.exe"
    exit /b 0
)

:: 2. Installed full application
if exist "%LOCALAPPDATA%\Programs\3D Model Viewer\3D Model Viewer.exe" (
    echo Launching installed application...
    cd /d "%LOCALAPPDATA%\Programs\3D Model Viewer"
    start "" "3D Model Viewer.exe"
    exit /b 0
)

:: 3. Portable package fallback
if exist "%~dp03D Model Viewer 1.0.0.exe" (
    echo Launching portable package...
    cd /d "%~dp0"
    start "" "3D Model Viewer 1.0.0.exe"
    exit /b 0
)

echo Error: 3D Model Viewer executable not found.
pause

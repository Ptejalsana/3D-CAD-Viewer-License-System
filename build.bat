@echo off
title Building 3D Model Viewer Single Executable Package
echo =======================================================
echo   Building 3D Model Viewer Executable Package
echo =======================================================

echo.
echo [Step 1/4] Building 3D Model Viewer Python Backend...
cd backend
call .\venv\Scripts\pyinstaller.exe --noconfirm 3d-model-viewer-backend-x86_64-pc-windows-msvc.spec
if %ERRORLEVEL% neq 0 (
    echo [ERROR] Backend compilation failed!
    cd ..
    exit /b %ERRORLEVEL%
)
cd ..

echo.
echo [Step 2/4] Building 3D Model Viewer Frontend Web Assets...
cd frontend
call npm run build
if %ERRORLEVEL% neq 0 (
    echo [ERROR] Frontend build failed!
    cd ..
    exit /b %ERRORLEVEL%
)
cd ..

echo.
echo [Step 3/4] Preparing Desktop Packaging Directory...
if not exist "desktop-packager\bin" mkdir "desktop-packager\bin"
copy /Y "backend\dist\3d-model-viewer-backend-x86_64-pc-windows-msvc.exe" "desktop-packager\bin\3d-model-viewer-backend.exe"
:: Ensure NO local license file is bundled into distribution packages!
if exist "desktop-packager\license.lic" del /F /Q "desktop-packager\license.lic"
if exist "desktop-packager\bin\license.lic" del /F /Q "desktop-packager\bin\license.lic"
:: Remove duplicate binary if present to save 150MB installer size
if exist "desktop-packager\bin\3d-model-viewer-backend-x86_64-pc-windows-msvc.exe" del /F /Q "desktop-packager\bin\3d-model-viewer-backend-x86_64-pc-windows-msvc.exe"
copy /Y ".env" "desktop-packager\.env"
if exist "desktop-packager\frontend" rmdir /S /Q "desktop-packager\frontend"
xcopy /E /I /Y "frontend\dist" "desktop-packager\frontend"

echo.
echo [Step 4/4] Creating 3D Model Viewer Executables...
cd desktop-packager
call npx electron-builder --win
cd ..

if exist "desktop-packager\dist\3D Model Viewer 1.0.0.exe" (
    copy /Y "desktop-packager\dist\3D Model Viewer 1.0.0.exe" "3D Model Viewer 1.0.0.exe"
    copy /Y "desktop-packager\dist\3D Model Viewer 1.0.0.exe" "3D_Model_Viewer.exe"
)
if exist "desktop-packager\dist\3D Model Viewer Setup 1.0.0.exe" (
    copy /Y "desktop-packager\dist\3D Model Viewer Setup 1.0.0.exe" "3D Model Viewer Setup 1.0.0.exe"
    copy /Y "desktop-packager\dist\3D Model Viewer Setup 1.0.0.exe" "3D_Model_Viewer_Setup.exe"
)

echo.
echo =======================================================
echo   3D MODEL VIEWER BUILD COMPLETED SUCCESSFULLY!
echo   Outputs:
echo   - 3D Model Viewer 1.0.0.exe (Portable standalone application)
echo   - 3D Model Viewer Setup 1.0.0.exe (Windows NSIS Setup Installer)
echo   - 3D_Model_Viewer.exe (Direct standalone executable)
echo   - 3D_Model_Viewer_Setup.exe (Installer)
echo =======================================================

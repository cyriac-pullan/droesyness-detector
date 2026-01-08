@echo off
color 0A
title Driver Drowsiness Detection System - Launcher
cls

echo.
echo  ===============================================================
echo   ___  ____   _____        ______  _   _  _____ ______  _____
echo  ^|   ^|^|  _ \ ^|_   _^|      / /  _ \^| \ ^| ^|^|  ___^|/ ___ \^| __  \
echo  ^| ^|\ ^|^| ^| ^| ^|  ^| ^|       / /^| ^| ^| ^|  \^| ^|^| ^|__  \   / /^| ^|  \ \
echo  ^| ^| ^|^|^| ^| ^| ^|  ^| ^|      / / ^| ^| ^| ^| . ` ^|^|  __^|  \ \ \ ^| ^|  ^| ^|
echo  ^| ^|^\^|^| ^|_^| ^| _^| ^|_    / /  ^| ^|_^| ^| ^|\  ^|^| ^|___  / / / ^| ^|__/ /
echo  \_^| \_/____/  \___/   /_/   \____/\_^| \_/\____/  /_/\_\^|_____/
echo                                                                  
echo                 DROWSINESS DETECTION SYSTEM
echo  ===============================================================
echo.

echo  [SYSTEM INFO]
echo  - Real-time driver drowsiness detection
echo  - AI-powered eye tracking using computer vision
echo  - Automatic alerts and brightness control
echo.
echo  ===============================================================
echo.

echo  Please select a version to run:
echo.
echo   [1] Simple Detector (RECOMMENDED)
echo       - Easy setup, no model download required
echo       - Uses MediaPipe for face tracking
echo       - Best for beginners
echo.
echo   [2] Advanced Detector (Console)
echo       - Uses dlib with 68-point landmarks
echo       - Requires model download
echo       - Includes yawn detection
echo.
echo   [3] GUI Version
echo       - Modern graphical interface
echo       - Adjustable settings
echo       - Real-time statistics
echo.
echo   [4] Test System
echo       - Verify all components
echo       - Check camera and dependencies
echo.
echo   [5] Exit
echo.
echo  ===============================================================
echo.

set /p choice="Enter your choice (1-5): "

if "%choice%"=="1" goto simple
if "%choice%"=="2" goto advanced
if "%choice%"=="3" goto gui
if "%choice%"=="4" goto test
if "%choice%"=="5" goto end
goto invalid

:simple
cls
echo.
echo  ===============================================================
echo   Starting Simple Detector...
echo  ===============================================================
echo.
echo  Controls:
echo    - Press 'q' to quit
echo    - Press 's' to save screenshot
echo    - Press 'r' to reset statistics
echo.
echo  ===============================================================
echo.
python simple_detector.py
goto end

:advanced
cls
echo.
echo  ===============================================================
echo   Starting Advanced Detector...
echo  ===============================================================
echo.
echo  NOTE: Requires shape_predictor_68_face_landmarks.dat
echo.
echo  Controls:
echo    - Press 'q' to quit
echo.
echo  ===============================================================
echo.
python drowsiness_detector.py
goto end

:gui
cls
echo.
echo  ===============================================================
echo   Starting GUI Version...
echo  ===============================================================
echo.
echo  NOTE: Requires shape_predictor_68_face_landmarks.dat
echo.
echo  GUI will open in a new window...
echo.
echo  ===============================================================
echo.
python drowsiness_gui.py
goto end

:test
cls
echo.
echo  ===============================================================
echo   Testing System Components...
echo  ===============================================================
echo.
python test_system.py
pause
goto menu

:invalid
cls
echo.
echo  ===============================================================
echo   Invalid choice! Please enter a number between 1-5.
echo  ===============================================================
echo.
pause
goto menu

:end
echo.
echo  ===============================================================
echo   Thank you for using the Drowsiness Detection System!
echo   Stay alert. Stay safe.
echo  ===============================================================
echo.
pause
exit

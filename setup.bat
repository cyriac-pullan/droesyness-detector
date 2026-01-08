@echo off
echo ========================================
echo Driver Drowsiness Detection System
echo Setup Script
echo ========================================
echo.

echo [1/3] Installing Python dependencies...
pip install -r requirements.txt

echo.
echo [2/3] Checking for facial landmark model...
if not exist "shape_predictor_68_face_landmarks.dat" (
    echo.
    echo WARNING: Facial landmark model not found!
    echo.
    echo Please download it manually:
    echo 1. Visit: http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2
    echo 2. Extract the .bz2 file
    echo 3. Place 'shape_predictor_68_face_landmarks.dat' in this directory
    echo.
    pause
) else (
    echo Facial landmark model found!
)

echo.
echo [3/3] Setup complete!
echo.
echo You can now run the system using:
echo   - python drowsiness_detector.py (Console version)
echo   - python drowsiness_gui.py (GUI version)
echo.
pause

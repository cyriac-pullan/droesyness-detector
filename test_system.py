"""
Test script to verify all components are working
"""
import sys

print("="*70)
print("🧪 Drowsiness Detection System - Component Test")
print("="*70)

# Test 1: Python version
print("\n[1/7] Checking Python version...")
if sys.version_info >= (3, 8):
    print(f"   ✓ Python {sys.version.split()[0]} (OK)")
else:
    print(f"   ✗ Python {sys.version.split()[0]} (Requires 3.8+)")

# Test 2: OpenCV
print("\n[2/7] Testing OpenCV...")
try:
    import cv2
    print(f"   ✓ OpenCV {cv2.__version__} installed")
except ImportError:
    print("   ✗ OpenCV not installed")
    print("   Run: pip install opencv-python")

# Test 3: NumPy
print("\n[3/7] Testing NumPy...")
try:
    import numpy as np
    print(f"   ✓ NumPy {np.__version__} installed")
except ImportError:
    print("   ✗ NumPy not installed")

# Test 4: SciPy
print("\n[4/7] Testing SciPy...")
try:
    import scipy
    print(f"   ✓ SciPy {scipy.__version__} installed")
except ImportError:
    print("   ✗ SciPy not installed")

# Test 5: MediaPipe
print("\n[5/7] Testing MediaPipe...")
try:
    import mediapipe as mp
    print(f"   ✓ MediaPipe {mp.__version__} installed")
except ImportError:
    print("   ✗ MediaPipe not installed")
    print("   Run: pip install mediapipe")

# Test 6: Camera
print("\n[6/7] Testing camera access...")
try:
    import cv2
    cap = cv2.VideoCapture(0)
    ret, frame = cap.read()
    if ret and frame is not None:
        print(f"   ✓ Camera working (Resolution: {frame.shape[1]}x{frame.shape[0]})")
    else:
        print("   ✗ Camera not accessible")
    cap.release()
except Exception as e:
    print(f"   ✗ Camera error: {e}")

# Test 7: Brightness control
print("\n[7/7] Testing brightness control...")
try:
    import screen_brightness_control as sbc
    current = sbc.get_brightness()
    if current:
        print(f"   ✓ Brightness control working (Current: {current[0]}%)")
    else:
        print("   ⚠ Brightness control may not work on this system")
except Exception as e:
    print(f"   ⚠ Brightness control not available: {e}")
    print("   (This is OK - detection will still work)")

print("\n" + "="*70)
print("🎯 Component Test Complete!")
print("="*70)

# Summary
print("\n📊 SUMMARY:")
print("   If all tests passed, you're ready to run the detector!")
print("\n🚀 NEXT STEPS:")
print("   1. Run simple detector: python simple_detector.py")
print("   2. Or run GUI version: python drowsiness_gui.py")
print("="*70)

input("\nPress Enter to exit...")

# 🚗 Driver Drowsiness Detection System - Complete Guide

## 📋 Table of Contents
1. [Overview](#overview)
2. [Quick Start](#quick-start)
3. [Installation](#installation)
4. [Usage](#usage)
5. [Features](#features)
6. [How It Works](#how-it-works)
7. [Configuration](#configuration)
8. [Troubleshooting](#troubleshooting)

---

## 🎯 Overview

An AI-powered real-time driver drowsiness detection system that uses computer vision to monitor driver alertness. When drowsiness is detected, the system:

- 🔊 Triggers audio buzzer alerts
- 💡 Automatically increases screen brightness
- 🔔 Shows desktop notifications
- 📊 Tracks and logs drowsy events

---

## ⚡ Quick Start

### Option 1: Simple Version (Recommended for Beginners)

```bash
# Install dependencies
pip install -r requirements_simple.txt

# Run the detector
python simple_detector.py
```

### Option 2: Advanced Version (Requires dlib model)

```bash
# Install dependencies
pip install -r requirements.txt

# Download facial landmark model (see Installation section)

# Run GUI version
python drowsiness_gui.py
```

---

## 🛠️ Installation

### Prerequisites
- Python 3.8 or higher
- Webcam (built-in or USB)
- Windows 10/11 (optimized for Windows)

### Step 1: Install Python Packages

**For Simple Version (MediaPipe-based):**
```bash
pip install -r requirements_simple.txt
```

**For Advanced Version (dlib-based):**
```bash
pip install -r requirements.txt
```

### Step 2: Download Facial Landmark Model (Advanced Version Only)

The advanced version requires the dlib facial landmark predictor:

1. **Download**: http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2
2. **Extract** the .bz2 file (use 7-Zip, WinRAR, or built-in extractor)
3. **Place** `shape_predictor_68_face_landmarks.dat` in the project directory

---

## 🚀 Usage

### Simple Detector (Console)
```bash
python simple_detector.py
```

**Controls:**
- `q` - Quit
- `s` - Save screenshot
- `r` - Reset statistics

### GUI Version
```bash
python drowsiness_gui.py
```

**Features:**
- Modern graphical interface
- Real-time statistics dashboard
- Adjustable sensitivity settings
- Event log viewer
- One-click start/stop

### Advanced Console Detector
```bash
python drowsiness_detector.py
```

---

## ✨ Features

### Real-Time Detection
- **Eye Aspect Ratio (EAR) Monitoring**: Detects when eyes are closed
- **Yawn Detection**: Monitors mouth opening
- **Face Tracking**: Uses AI to track facial landmarks

### Alert System
- **Audio Buzzer**: 2500Hz beep (3 repetitions)
- **Desktop Notification**: System tray alert
- **Visual Warning**: On-screen red banner

### Automatic Brightness Control
- **Normal Mode**: 50% brightness
- **Alert Mode**: 100% brightness (helps wake driver)

### Statistics & Logging
- Runtime tracking
- Event counter
- Real-time EAR/MAR values
- Event log with timestamps

---

## 🔬 How It Works

### 1. Eye Aspect Ratio (EAR)

The system calculates EAR using the formula:

```
EAR = (||p2 - p6|| + ||p3 - p5||) / (2 * ||p1 - p4||)
```

Where p1-p6 are eye landmark points.

- **EAR > 0.25**: Eyes open ✓
- **EAR < 0.25**: Eyes closing/closed ⚠️

### 2. Drowsiness Detection Logic

```
1. Calculate EAR for both eyes
2. Average the values
3. If EAR < threshold for 15-20 consecutive frames:
   → Trigger DROWSINESS ALERT
4. Activate:
   - Audio buzzer
   - Brightness increase
   - Visual warning
   - Desktop notification
```

### 3. Detection Pipeline

```
Camera → Frame Capture → Face Detection → Landmark Extraction
    ↓
EAR Calculation → Threshold Check → Alert System → Brightness Control
```

---

## ⚙️ Configuration

### Adjusting Sensitivity

Edit these values in the code:

```python
# Eye Aspect Ratio threshold
self.EAR_THRESHOLD = 0.22  # Lower = more sensitive

# Consecutive frames before alert
self.EAR_CONSEC_FRAMES = 15  # Higher = less false positives

# Brightness levels
self.normal_brightness = 50  # Normal driving (0-100)
self.alert_brightness = 100  # Alert mode (0-100)
```

### Recommended Settings

**For Sensitive Detection (shorter reaction time):**
```python
EAR_THRESHOLD = 0.20
EAR_CONSEC_FRAMES = 10
```

**For Reduced False Positives:**
```python
EAR_THRESHOLD = 0.25
EAR_CONSEC_FRAMES = 25
```

---

## 🔧 Troubleshooting

### Camera Issues

**Problem**: "Failed to grab frame"
**Solution**: 
- Ensure camera is connected
- Check if another app is using the camera
- Try changing camera index:
  ```python
  self.cap = cv2.VideoCapture(1)  # Try 1, 2, etc.
  ```

### Model Not Found (Advanced Version)

**Problem**: "shape_predictor_68_face_landmarks.dat not found"
**Solution**: 
- Download from: http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2
- Extract and place in project folder
- **OR** use `simple_detector.py` instead

### Brightness Control Not Working

**Problem**: Brightness doesn't change
**Solution**: 
- This is normal on some systems/laptops
- The detection will still work
- Disable brightness control in code:
  ```python
  # Comment out this line:
  # self.adjust_brightness(True)
  ```

### False Positives (Too Sensitive)

**Problem**: Alerts when eyes are open
**Solution**: 
- Adjust `EAR_THRESHOLD` to a higher value (e.g., 0.27)
- Increase `EAR_CONSEC_FRAMES` (e.g., 25)
- Ensure good lighting on face

### False Negatives (Not Detecting)

**Problem**: No alert when drowsy
**Solution**: 
- Lower `EAR_THRESHOLD` (e.g., 0.20)
- Reduce `EAR_CONSEC_FRAMES` (e.g., 10)
- Adjust camera position for better face visibility

---

## 📊 Performance Tips

1. **Good Lighting**: Ensure face is well-lit
2. **Camera Position**: Camera should directly face the driver
3. **Resolution**: Use 640x480 for better performance
4. **Background Apps**: Close unnecessary apps for better frame rate

---

## 🎨 Version Comparison

| Feature | Simple Detector | Advanced Detector | GUI Version |
|---------|----------------|-------------------|-------------|
| Easy Installation | ✅ | ⚠️ (requires dlib) | ⚠️ (requires dlib) |
| EAR Detection | ✅ | ✅ | ✅ |
| Yawn Detection | ❌ | ✅ | ✅ |
| GUI Interface | ❌ | ❌ | ✅ |
| Adjustable Settings | ⚠️ (code only) | ⚠️ (code only) | ✅ |
| Event Logging | ✅ | ✅ | ✅ |
| Brightness Control | ✅ | ✅ | ✅ |
| Desktop Notifications | ✅ | ❌ | ✅ |

**Recommendation**: Start with `simple_detector.py` for easiest setup!

---

## 📁 Project Structure

```
drowsy/
├── simple_detector.py           # MediaPipe-based (recommended)
├── drowsiness_detector.py       # dlib-based console version
├── drowsiness_gui.py            # dlib-based GUI version
├── requirements_simple.txt      # Dependencies for simple version
├── requirements.txt             # Dependencies for advanced version
├── setup.bat                    # Automated setup script
├── README.md                    # Full documentation
├── QUICKSTART.md               # Quick start guide
└── COMPLETE_GUIDE.md           # This file
```

---

## 🔐 Safety Notice

⚠️ **IMPORTANT**: This system is a **supplementary safety tool** and should NOT replace:
- Proper rest before driving
- Taking breaks during long drives
- Professional alertness
- Safe driving practices

**Never rely solely on this system for driver safety!**

---

## 📝 System Requirements

- **OS**: Windows 10/11 (primary), Linux/Mac (limited brightness control)
- **Python**: 3.8+
- **RAM**: 4GB minimum, 8GB recommended
- **Processor**: Intel i3+ or equivalent
- **Camera**: Any USB or built-in webcam
- **Display**: For brightness control feature

---

## 🤝 Contributing

Feel free to improve this project:
1. Fork the repository
2. Create a feature branch
3. Make improvements
4. Submit a pull request

---

## 📄 License

Open-source for educational and personal use.

---

## 🆘 Support

For issues:
1. Check this guide's troubleshooting section
2. Review `README.md`
3. Check code comments for explanations

---

**Made with ❤️ for safer driving**

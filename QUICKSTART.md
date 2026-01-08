# 🚀 Quick Start Guide

## Installation (Step-by-Step)

### Option 1: Automated Setup (Recommended)
1. Open Command Prompt in this directory
2. Run: `setup.bat`
3. Download the facial landmark model when prompted

### Option 2: Manual Setup
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Download facial landmark model:
   - URL: http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2
   - Extract the file
   - Place `shape_predictor_68_face_landmarks.dat` in this directory

## Running the Application

### Console Version
```bash
python drowsiness_detector.py
```
Press 'q' to quit

### GUI Version (Recommended)
```bash
python drowsiness_gui.py
```
Click "START" to begin detection

## First Time Setup Tips

1. **Camera Permission**: Allow camera access when prompted
2. **Position Camera**: Ensure your face is clearly visible
3. **Lighting**: Good lighting improves detection accuracy
4. **Adjust Settings**: Use the GUI to fine-tune EAR threshold if needed

## Troubleshooting

### "Model file not found"
- Download the facial landmark model (see step 2 above)

### Camera not detected
- Check if camera is being used by another app
- Try changing camera index in code (line: `cv2.VideoCapture(0)` → `cv2.VideoCapture(1)`)

### Brightness control not working
- This is normal on some systems - the system will still work for detection

## System Features

✅ Real-time drowsiness detection  
✅ Eye closure monitoring (EAR)  
✅ Yawn detection (MAR)  
✅ Audio buzzer alerts  
✅ Desktop notifications  
✅ Automatic brightness adjustment  
✅ Event logging  
✅ Adjustable sensitivity  

## Default Thresholds

- **EAR Threshold**: 0.25 (eyes closed when below this)
- **Consecutive Frames**: 20 (frames before alert)
- **Yawn Threshold**: 30 (mouth opening ratio)
- **Normal Brightness**: 50%
- **Alert Brightness**: 100%

Adjust these in the GUI settings or in the code!

## Support

For issues or questions, check the README.md file for detailed information.

"""
Ultra-Simple Drowsiness Detector using OpenCV's Haar Cascades
No MediaPipe or dlib required - works with just OpenCV!
"""
import cv2
import numpy as np
import time
import winsound
import threading
from datetime import datetime

try:
    import screen_brightness_control as sbc
except:
    sbc = None
    print("⚠️ Brightness control not available")

try:
    from plyer import notification
except:
    notification = None
    print("⚠️ Notifications not available")


class OpenCVDrowsinessDetector:
    def __init__(self):
        # Detection parameters
        self.EYE_CLOSED_THRESHOLD = 0.15  # Ratio of eye height to face height
        self.CONSEC_FRAMES = 20
        
        # Counters
        self.frame_counter = 0
        self.total_drowsy_events = 0
        
        # Status
        self.is_drowsy = False
        self.alert_active = False
        
        # Load Haar Cascade classifiers
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        self.eye_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_eye.xml'
        )
        
        # Brightness
        self.normal_brightness = 50
        self.alert_brightness = 100
        self.current_brightness = self.normal_brightness
        
        # Camera
        self.cap = cv2.VideoCapture(0)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        # Statistics
        self.start_time = time.time()
        
        print("✓ OpenCV Drowsiness Detector initialized")
        print("✓ Using Haar Cascade classifiers")
        
    def trigger_alarm(self):
        """Trigger alarm"""
        if not self.alert_active:
            self.alert_active = True
            threading.Thread(target=self._play_alarm, daemon=True).start()
            if notification:
                threading.Thread(target=self._show_notification, daemon=True).start()
    
    def _play_alarm(self):
        """Play beep sound"""
        try:
            for _ in range(3):
                winsound.Beep(2500, 400)
                time.sleep(0.1)
        except:
            print("🔊 ALARM! WAKE UP!")
        finally:
            self.alert_active = False
    
    def _show_notification(self):
        """Show notification"""
        try:
            notification.notify(
                title="⚠️ DROWSINESS ALERT!",
                message="Wake up! Drowsiness detected.",
                app_name="Drowsiness Detector",
                timeout=5
            )
        except:
            pass
    
    def adjust_brightness(self, drowsy):
        """Adjust brightness"""
        if not sbc:
            return
        try:
            target = self.alert_brightness if drowsy else self.normal_brightness
            if abs(self.current_brightness - target) > 5:
                sbc.set_brightness(target)
                self.current_brightness = target
        except:
            pass
    
    def draw_overlay(self, frame, eyes_detected, face_count):
        """Draw overlay"""
        height, width = frame.shape[:2]
        overlay = frame.copy()
        
        # Status bar
        if self.is_drowsy:
            cv2.rectangle(overlay, (0, 0), (width, 100), (0, 0, 255), -1)
            status_text = "DROWSINESS ALERT!"
            text_color = (255, 255, 255)
        else:
            cv2.rectangle(overlay, (0, 0), (width, 100), (0, 200, 0), -1)
            status_text = "ALERT & ACTIVE"
            text_color = (255, 255, 255)
        
        cv2.addWeighted(overlay, 0.4, frame, 0.6, 0, frame)
        cv2.putText(frame, status_text, (30, 60), 
                    cv2.FONT_HERSHEY_SIMPLEX, 1.5, text_color, 3)
        
        # Info
        info_y = 120
        cv2.putText(frame, f"Eyes Detected: {eyes_detected}", (20, info_y), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        cv2.putText(frame, f"Faces: {face_count}", (20, info_y + 35), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        cv2.putText(frame, f"Brightness: {self.current_brightness}%", (20, info_y + 70), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
        
        # Stats
        elapsed = int(time.time() - self.start_time)
        minutes = elapsed // 60
        seconds = elapsed % 60
        cv2.putText(frame, f"Runtime: {minutes:02d}:{seconds:02d}", 
                    (width - 300, height - 60), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(frame, f"Events: {self.total_drowsy_events}", 
                    (width - 300, height - 25), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        return frame
    
    def run(self):
        """Main loop"""
        print("\n" + "="*70)
        print("🚗 Driver Drowsiness Detection System Started")
        print("="*70)
        print("Controls:")
        print("  - Press 'q' to quit")
        print("  - Press 's' to save screenshot")
        print("  - Press 'r' to reset statistics")
        print("="*70 + "\n")
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                print("❌ Failed to grab frame")
                break
            
            # Flip for mirror view
            frame = cv2.flip(frame, 1)
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Detect faces
            faces = self.face_cascade.detectMultiScale(
                gray, scaleFactor=1.1, minNeighbors=5, minSize=(100, 100)
            )
            
            eyes_detected = 0
            
            for (x, y, w, h) in faces:
                # Draw face rectangle
                cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
                
                # Region of interest for eyes (upper half of face)
                roi_gray = gray[y:y+int(h*0.6), x:x+w]
                roi_color = frame[y:y+int(h*0.6), x:x+w]
                
                # Detect eyes
                eyes = self.eye_cascade.detectMultiScale(
                    roi_gray, scaleFactor=1.1, minNeighbors=10, minSize=(20, 20)
                )
                
                eyes_detected = len(eyes)
                
                # Draw eyes
                for (ex, ey, ew, eh) in eyes:
                    cv2.rectangle(roi_color, (ex, ey), (ex+ew, ey+eh), (0, 255, 0), 2)
                
                # Check drowsiness - if less than 2 eyes detected
                if eyes_detected < 2:
                    self.frame_counter += 1
                    
                    if self.frame_counter >= self.CONSEC_FRAMES:
                        if not self.is_drowsy:
                            self.is_drowsy = True
                            self.total_drowsy_events += 1
                            print(f"\n⚠️  DROWSINESS DETECTED! (Event #{self.total_drowsy_events})")
                            print(f"    Eyes detected: {eyes_detected}/2")
                        
                        # Trigger alerts
                        self.trigger_alarm()
                        self.adjust_brightness(True)
                        
                        # Warning text
                        cv2.putText(frame, "EYES CLOSED!", (200, 250),
                                   cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 255), 4)
                else:
                    self.frame_counter = 0
                    if self.is_drowsy:
                        self.is_drowsy = False
                        self.adjust_brightness(False)
                        print("✓ Driver alert again\n")
            
            # Draw overlay
            frame = self.draw_overlay(frame, eyes_detected, len(faces))
            
            # Display
            cv2.imshow("Driver Drowsiness Detection (OpenCV)", frame)
            
            # Handle keys
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('s'):
                filename = f"screenshot_{int(time.time())}.jpg"
                cv2.imwrite(filename, frame)
                print(f"📸 Screenshot saved: {filename}")
            elif key == ord('r'):
                self.total_drowsy_events = 0
                self.start_time = time.time()
                print("🔄 Statistics reset")
        
        self.cleanup()
    
    def cleanup(self):
        """Cleanup"""
        print("\n" + "="*70)
        print("🛑 Shutting down...")
        print(f"Total drowsy events: {self.total_drowsy_events}")
        print("="*70)
        
        self.cap.release()
        cv2.destroyAllWindows()
        
        if sbc:
            try:
                sbc.set_brightness(self.normal_brightness)
            except:
                pass


if __name__ == "__main__":
    try:
        detector = OpenCVDrowsinessDetector()
        detector.run()
    except KeyboardInterrupt:
        print("\n\n⚠️ Interrupted by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

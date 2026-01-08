import cv2
import numpy as np
import time
from scipy.spatial import distance
import winsound
import threading
from datetime import datetime
import screen_brightness_control as sbc
from plyer import notification
try:
    import mediapipe as mp
except ImportError:
    print("Installing mediapipe...")
    import os
    os.system("pip install mediapipe")
    import mediapipe as mp

class SimpleDrowsinessDetector:
    """
    Simplified drowsiness detector using MediaPipe (easier to install than dlib)
    """
    def __init__(self):
        # Eye Aspect Ratio (EAR) threshold
        self.EAR_THRESHOLD = 0.22
        self.EAR_CONSEC_FRAMES = 15
        
        # Counters
        self.frame_counter = 0
        self.drowsy_count = 0
        
        # Status flags
        self.is_drowsy = False
        self.alert_active = False
        
        # Initialize MediaPipe Face Mesh
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        # Eye landmark indices for MediaPipe
        self.LEFT_EYE = [362, 385, 387, 263, 373, 380]
        self.RIGHT_EYE = [33, 160, 158, 133, 153, 144]
        
        # Brightness control
        self.normal_brightness = 50
        self.alert_brightness = 100
        self.current_brightness = self.normal_brightness
        
        # Initialize video capture
        self.cap = cv2.VideoCapture(0)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        # Statistics
        self.start_time = time.time()
        self.total_drowsy_events = 0
        
        print("✓ Simplified Drowsiness Detector initialized (using MediaPipe)")
        
    def calculate_ear(self, eye_points):
        """Calculate Eye Aspect Ratio (EAR)"""
        # Vertical distances
        A = distance.euclidean(eye_points[1], eye_points[5])
        B = distance.euclidean(eye_points[2], eye_points[4])
        
        # Horizontal distance
        C = distance.euclidean(eye_points[0], eye_points[3])
        
        # EAR formula
        ear = (A + B) / (2.0 * C)
        return ear
    
    def get_eye_points(self, landmarks, eye_indices, frame_shape):
        """Extract eye points from landmarks"""
        points = []
        for idx in eye_indices:
            landmark = landmarks[idx]
            x = int(landmark.x * frame_shape[1])
            y = int(landmark.y * frame_shape[0])
            points.append((x, y))
        return np.array(points)
    
    def trigger_alarm(self):
        """Trigger buzzer alarm and notification"""
        if not self.alert_active:
            self.alert_active = True
            threading.Thread(target=self._play_alarm, daemon=True).start()
            threading.Thread(target=self._show_notification, daemon=True).start()
    
    def _play_alarm(self):
        """Play alarm sound"""
        try:
            for _ in range(3):
                winsound.Beep(2500, 400)
                time.sleep(0.1)
        except:
            print("▶ ALARM!")
        finally:
            self.alert_active = False
    
    def _show_notification(self):
        """Show system notification"""
        try:
            notification.notify(
                title="⚠️ DROWSINESS ALERT!",
                message="Wake up! Drowsiness detected. Please take a break.",
                app_name="Drowsiness Detector",
                timeout=5
            )
        except Exception as e:
            print(f"Notification: {e}")
    
    def adjust_brightness(self, drowsy):
        """Adjust screen brightness based on drowsiness state"""
        try:
            target_brightness = self.alert_brightness if drowsy else self.normal_brightness
            if abs(self.current_brightness - target_brightness) > 5:
                sbc.set_brightness(target_brightness)
                self.current_brightness = target_brightness
        except Exception as e:
            print(f"Brightness control: {e}")
    
    def draw_overlay(self, frame, ear_left, ear_right, status):
        """Draw informative overlay on frame"""
        height, width = frame.shape[:2]
        ear_avg = (ear_left + ear_right) / 2.0
        
        # Create semi-transparent overlay for top bar
        overlay = frame.copy()
        
        # Status bar
        if self.is_drowsy:
            cv2.rectangle(overlay, (0, 0), (width, 100), (0, 0, 255), -1)
            status_text = "⚠️ DROWSINESS ALERT!"
            text_color = (255, 255, 255)
        else:
            cv2.rectangle(overlay, (0, 0), (width, 100), (0, 200, 0), -1)
            status_text = "✓ ALERT & ACTIVE"
            text_color = (255, 255, 255)
        
        cv2.addWeighted(overlay, 0.4, frame, 0.6, 0, frame)
        
        # Draw status text
        cv2.putText(frame, status_text, (30, 60), 
                    cv2.FONT_HERSHEY_SIMPLEX, 1.5, text_color, 3)
        
        # Info panel
        info_y = 120
        cv2.putText(frame, f"EAR: {ear_avg:.3f}", (20, info_y), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
        cv2.putText(frame, f"Threshold: {self.EAR_THRESHOLD:.3f}", (20, info_y + 35), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        cv2.putText(frame, f"Brightness: {self.current_brightness}%", (20, info_y + 70), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
        
        # Statistics (bottom)
        elapsed_time = int(time.time() - self.start_time)
        minutes = elapsed_time // 60
        seconds = elapsed_time % 60
        
        cv2.putText(frame, f"Runtime: {minutes:02d}:{seconds:02d}", (width - 300, height - 60), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(frame, f"Drowsy Events: {self.total_drowsy_events}", (width - 300, height - 25), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        return frame
    
    def run(self):
        """Main detection loop"""
        print("\n" + "="*60)
        print("🚗 Driver Drowsiness Detection System Started")
        print("="*60)
        print("Press 'q' to quit")
        print("Press 's' to take screenshot")
        print("Press 'r' to reset statistics")
        print("="*60 + "\n")
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                print("Failed to grab frame")
                break
            
            # Flip frame horizontally for mirror view
            frame = cv2.flip(frame, 1)
            
            # Convert to RGB for MediaPipe
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Process with MediaPipe
            results = self.face_mesh.process(rgb_frame)
            
            ear_left = 0.0
            ear_right = 0.0
            
            if results.multi_face_landmarks:
                for face_landmarks in results.multi_face_landmarks:
                    # Get eye points
                    left_eye_points = self.get_eye_points(
                        face_landmarks.landmark, self.LEFT_EYE, frame.shape
                    )
                    right_eye_points = self.get_eye_points(
                        face_landmarks.landmark, self.RIGHT_EYE, frame.shape
                    )
                    
                    # Calculate EAR for both eyes
                    ear_left = self.calculate_ear(left_eye_points)
                    ear_right = self.calculate_ear(right_eye_points)
                    ear_avg = (ear_left + ear_right) / 2.0
                    
                    # Draw eye contours
                    cv2.polylines(frame, [left_eye_points], True, (0, 255, 0), 2)
                    cv2.polylines(frame, [right_eye_points], True, (0, 255, 0), 2)
                    
                    # Check for drowsiness
                    if ear_avg < self.EAR_THRESHOLD:
                        self.frame_counter += 1
                        
                        if self.frame_counter >= self.EAR_CONSEC_FRAMES:
                            if not self.is_drowsy:
                                self.is_drowsy = True
                                self.total_drowsy_events += 1
                                print(f"\n⚠️  DROWSINESS DETECTED! (Event #{self.total_drowsy_events})")
                                print(f"    EAR: {ear_avg:.3f} (Threshold: {self.EAR_THRESHOLD:.3f})")
                            
                            # Trigger alarm and adjust brightness
                            self.trigger_alarm()
                            self.adjust_brightness(True)
                            
                            # Display warning
                            cv2.putText(frame, "EYES CLOSED!", (200, 250),
                                       cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 255), 4)
                    else:
                        self.frame_counter = 0
                        if self.is_drowsy:
                            self.is_drowsy = False
                            self.adjust_brightness(False)
                            print("✓ Driver alert again\n")
            
            # Draw overlay with statistics
            status = "DROWSY" if self.is_drowsy else "ALERT"
            frame = self.draw_overlay(frame, ear_left, ear_right, status)
            
            # Display frame
            cv2.imshow("Driver Drowsiness Detection (MediaPipe)", frame)
            
            # Handle key presses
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
        
        # Cleanup
        self.cleanup()
    
    def cleanup(self):
        """Release resources"""
        print("\n" + "="*60)
        print("🛑 Shutting down...")
        print(f"Total drowsy events detected: {self.total_drowsy_events}")
        print("="*60)
        
        self.cap.release()
        cv2.destroyAllWindows()
        
        # Restore normal brightness
        try:
            sbc.set_brightness(self.normal_brightness)
        except:
            pass

if __name__ == "__main__":
    try:
        detector = SimpleDrowsinessDetector()
        detector.run()
    except KeyboardInterrupt:
        print("\n\n⚠️ Interrupted by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

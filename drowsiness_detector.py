import cv2
import numpy as np
import time
from scipy.spatial import distance
from imutils import face_utils
import dlib
import winsound
import threading
from datetime import datetime
import screen_brightness_control as sbc

class DrowsinessDetector:
    def __init__(self):
        # Eye Aspect Ratio (EAR) threshold
        self.EAR_THRESHOLD = 0.25
        self.EAR_CONSEC_FRAMES = 20
        self.YAWN_THRESHOLD = 30
        
        # Counters
        self.frame_counter = 0
        self.yawn_counter = 0
        self.drowsy_count = 0
        
        # Status flags
        self.is_drowsy = False
        self.alert_active = False
        
        # Load facial landmark detector
        try:
            self.detector = dlib.get_frontal_face_detector()
            self.predictor = dlib.shape_predictor("shape_predictor_68_face_landmarks.dat")
        except:
            print("ERROR: shape_predictor_68_face_landmarks.dat not found!")
            print("Download from: http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2")
            raise
        
        # Get facial landmark indices for eyes and mouth
        (self.lStart, self.lEnd) = face_utils.FACIAL_LANDMARKS_IDXS["left_eye"]
        (self.rStart, self.rEnd) = face_utils.FACIAL_LANDMARKS_IDXS["right_eye"]
        (self.mStart, self.mEnd) = face_utils.FACIAL_LANDMARKS_IDXS["mouth"]
        
        # Brightness control
        self.normal_brightness = 50
        self.alert_brightness = 100
        self.current_brightness = self.normal_brightness
        
        # Initialize video capture
        self.cap = cv2.VideoCapture(0)
        
        # Statistics
        self.start_time = time.time()
        self.total_drowsy_events = 0
        
    def calculate_ear(self, eye):
        """Calculate Eye Aspect Ratio (EAR)"""
        # Compute vertical distances
        A = distance.euclidean(eye[1], eye[5])
        B = distance.euclidean(eye[2], eye[4])
        
        # Compute horizontal distance
        C = distance.euclidean(eye[0], eye[3])
        
        # Calculate EAR
        ear = (A + B) / (2.0 * C)
        return ear
    
    def calculate_mar(self, mouth):
        """Calculate Mouth Aspect Ratio (MAR) for yawn detection"""
        # Compute vertical distances
        A = distance.euclidean(mouth[2], mouth[10])  # 51, 59
        B = distance.euclidean(mouth[4], mouth[8])   # 53, 57
        
        # Compute horizontal distance
        C = distance.euclidean(mouth[0], mouth[6])   # 49, 55
        
        # Calculate MAR
        mar = (A + B) / (2.0 * C)
        return mar
    
    def trigger_alarm(self):
        """Trigger buzzer alarm in separate thread"""
        if not self.alert_active:
            self.alert_active = True
            threading.Thread(target=self._play_alarm, daemon=True).start()
    
    def _play_alarm(self):
        """Play alarm sound"""
        for _ in range(3):
            winsound.Beep(2500, 500)  # Frequency: 2500Hz, Duration: 500ms
            time.sleep(0.1)
        self.alert_active = False
    
    def adjust_brightness(self, drowsy):
        """Adjust screen brightness based on drowsiness state"""
        try:
            target_brightness = self.alert_brightness if drowsy else self.normal_brightness
            if abs(self.current_brightness - target_brightness) > 5:
                sbc.set_brightness(target_brightness)
                self.current_brightness = target_brightness
        except Exception as e:
            print(f"Brightness control error: {e}")
    
    def draw_overlay(self, frame, ear, mar, status):
        """Draw informative overlay on frame"""
        height, width = frame.shape[:2]
        
        # Create semi-transparent overlay
        overlay = frame.copy()
        
        # Top bar with status
        if self.is_drowsy:
            cv2.rectangle(overlay, (0, 0), (width, 80), (0, 0, 255), -1)
            status_text = "⚠️ DROWSINESS ALERT!"
            status_color = (255, 255, 255)
        else:
            cv2.rectangle(overlay, (0, 0), (width, 80), (0, 255, 0), -1)
            status_text = "✓ ALERT & ACTIVE"
            status_color = (255, 255, 255)
        
        cv2.addWeighted(overlay, 0.3, frame, 0.7, 0, frame)
        cv2.putText(frame, status_text, (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 
                    1.2, status_color, 3)
        
        # Info panel
        info_y = 100
        cv2.putText(frame, f"EAR: {ear:.3f}", (20, info_y), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        cv2.putText(frame, f"MAR: {mar:.3f}", (20, info_y + 30), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        cv2.putText(frame, f"Brightness: {self.current_brightness}%", (20, info_y + 60), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
        
        # Statistics panel (bottom right)
        elapsed_time = int(time.time() - self.start_time)
        cv2.putText(frame, f"Runtime: {elapsed_time}s", (width - 250, height - 60), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        cv2.putText(frame, f"Drowsy Events: {self.total_drowsy_events}", (width - 250, height - 30), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        return frame
    
    def run(self):
        """Main detection loop"""
        print("🚗 Driver Drowsiness Detection System Started")
        print("Press 'q' to quit\n")
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                break
            
            frame = cv2.flip(frame, 1)
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Detect faces
            faces = self.detector(gray, 0)
            
            ear = 0.0
            mar = 0.0
            
            for face in faces:
                # Get facial landmarks
                shape = self.predictor(gray, face)
                shape = face_utils.shape_to_np(shape)
                
                # Extract eye and mouth coordinates
                leftEye = shape[self.lStart:self.lEnd]
                rightEye = shape[self.rStart:self.rEnd]
                mouth = shape[self.mStart:self.mEnd]
                
                # Calculate EAR and MAR
                leftEAR = self.calculate_ear(leftEye)
                rightEAR = self.calculate_ear(rightEye)
                ear = (leftEAR + rightEAR) / 2.0
                
                mar = self.calculate_mar(mouth)
                
                # Draw eye and mouth contours
                leftEyeHull = cv2.convexHull(leftEye)
                rightEyeHull = cv2.convexHull(rightEye)
                mouthHull = cv2.convexHull(mouth)
                
                cv2.drawContours(frame, [leftEyeHull], -1, (0, 255, 0), 1)
                cv2.drawContours(frame, [rightEyeHull], -1, (0, 255, 0), 1)
                cv2.drawContours(frame, [mouthHull], -1, (0, 255, 255), 1)
                
                # Check for drowsiness
                if ear < self.EAR_THRESHOLD:
                    self.frame_counter += 1
                    
                    if self.frame_counter >= self.EAR_CONSEC_FRAMES:
                        if not self.is_drowsy:
                            self.is_drowsy = True
                            self.total_drowsy_events += 1
                            
                        # Trigger alarm and increase brightness
                        self.trigger_alarm()
                        self.adjust_brightness(True)
                        
                        cv2.putText(frame, "⚠️ EYES CLOSED!", (300, 50),
                                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)
                else:
                    self.frame_counter = 0
                    if self.is_drowsy:
                        self.is_drowsy = False
                        self.adjust_brightness(False)
                
                # Check for yawning
                if mar > self.YAWN_THRESHOLD:
                    cv2.putText(frame, "⚠️ YAWNING DETECTED!", (300, 100),
                                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 165, 255), 3)
            
            # Draw overlay with statistics
            status = "DROWSY" if self.is_drowsy else "ALERT"
            frame = self.draw_overlay(frame, ear, mar, status)
            
            # Display frame
            cv2.imshow("Driver Drowsiness Detection System", frame)
            
            # Check for quit
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        # Cleanup
        self.cleanup()
    
    def cleanup(self):
        """Release resources"""
        print("\n🛑 Shutting down...")
        self.cap.release()
        cv2.destroyAllWindows()
        
        # Restore normal brightness
        try:
            sbc.set_brightness(self.normal_brightness)
        except:
            pass

if __name__ == "__main__":
    try:
        detector = DrowsinessDetector()
        detector.run()
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
    except Exception as e:
        print(f"\nError: {e}")

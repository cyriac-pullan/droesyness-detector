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
from plyer import notification
import tkinter as tk
from tkinter import ttk, scrolledtext
from PIL import Image, ImageTk

class DrowsinessDetectorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("🚗 AI Driver Drowsiness Detection System")
        self.root.geometry("1400x800")
        self.root.configure(bg="#1a1a2e")
        
        # Detection parameters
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
        self.is_running = False
        
        # Load facial landmark detector
        try:
            self.detector = dlib.get_frontal_face_detector()
            self.predictor = dlib.shape_predictor("shape_predictor_68_face_landmarks.dat")
        except Exception as e:
            print("ERROR: shape_predictor_68_face_landmarks.dat not found!")
            print("Download from: http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2")
            raise
        
        # Get facial landmark indices
        (self.lStart, self.lEnd) = face_utils.FACIAL_LANDMARKS_IDXS["left_eye"]
        (self.rStart, self.rEnd) = face_utils.FACIAL_LANDMARKS_IDXS["right_eye"]
        (self.mStart, self.mEnd) = face_utils.FACIAL_LANDMARKS_IDXS["mouth"]
        
        # Brightness control
        self.normal_brightness = 50
        self.alert_brightness = 100
        self.current_brightness = self.normal_brightness
        
        # Video capture
        self.cap = None
        
        # Statistics
        self.start_time = time.time()
        self.total_drowsy_events = 0
        self.event_log = []
        
        # Build GUI
        self.setup_gui()
        
    def setup_gui(self):
        """Setup the GUI interface"""
        # Main container
        main_frame = tk.Frame(self.root, bg="#1a1a2e")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left panel - Video feed
        left_panel = tk.Frame(main_frame, bg="#16213e", relief=tk.RAISED, borderwidth=2)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # Video label
        video_title = tk.Label(left_panel, text="📹 Live Camera Feed", 
                               font=("Arial", 16, "bold"), bg="#16213e", fg="#00ff41")
        video_title.pack(pady=10)
        
        self.video_label = tk.Label(left_panel, bg="#000000")
        self.video_label.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)
        
        # Control buttons
        control_frame = tk.Frame(left_panel, bg="#16213e")
        control_frame.pack(pady=10)
        
        self.start_btn = tk.Button(control_frame, text="▶ START", 
                                   command=self.start_detection,
                                   font=("Arial", 12, "bold"), 
                                   bg="#00ff41", fg="#000000",
                                   width=15, height=2)
        self.start_btn.pack(side=tk.LEFT, padx=5)
        
        self.stop_btn = tk.Button(control_frame, text="⏹ STOP", 
                                  command=self.stop_detection,
                                  font=("Arial", 12, "bold"), 
                                  bg="#ff0040", fg="#ffffff",
                                  width=15, height=2,
                                  state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT, padx=5)
        
        # Right panel - Statistics and controls
        right_panel = tk.Frame(main_frame, bg="#16213e", relief=tk.RAISED, borderwidth=2)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(0, 0))
        right_panel.configure(width=400)
        
        # Statistics section
        stats_title = tk.Label(right_panel, text="📊 Statistics", 
                               font=("Arial", 16, "bold"), bg="#16213e", fg="#00ff41")
        stats_title.pack(pady=10)
        
        # Status indicator
        self.status_frame = tk.Frame(right_panel, bg="#00ff00", height=60)
        self.status_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.status_label = tk.Label(self.status_frame, text="✓ SYSTEM READY", 
                                     font=("Arial", 18, "bold"), 
                                     bg="#00ff00", fg="#000000")
        self.status_label.pack(pady=15)
        
        # Metrics frame
        metrics_frame = tk.Frame(right_panel, bg="#16213e")
        metrics_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.ear_label = self.create_metric(metrics_frame, "Eye Aspect Ratio (EAR):", "0.000", 0)
        self.mar_label = self.create_metric(metrics_frame, "Mouth Aspect Ratio (MAR):", "0.000", 1)
        self.brightness_label = self.create_metric(metrics_frame, "Screen Brightness:", "50%", 2)
        self.runtime_label = self.create_metric(metrics_frame, "Runtime:", "0s", 3)
        self.events_label = self.create_metric(metrics_frame, "Drowsy Events:", "0", 4)
        
        # Settings section
        settings_title = tk.Label(right_panel, text="⚙️ Settings", 
                                 font=("Arial", 14, "bold"), bg="#16213e", fg="#00ff41")
        settings_title.pack(pady=(20, 10))
        
        settings_frame = tk.Frame(right_panel, bg="#16213e")
        settings_frame.pack(fill=tk.X, padx=10)
        
        # EAR Threshold slider
        tk.Label(settings_frame, text="EAR Threshold:", 
                bg="#16213e", fg="#ffffff", font=("Arial", 10)).pack(anchor=tk.W)
        self.ear_slider = tk.Scale(settings_frame, from_=0.15, to=0.35, resolution=0.01,
                                   orient=tk.HORIZONTAL, bg="#16213e", fg="#ffffff",
                                   troughcolor="#0f3460", highlightthickness=0,
                                   command=self.update_ear_threshold)
        self.ear_slider.set(self.EAR_THRESHOLD)
        self.ear_slider.pack(fill=tk.X, pady=5)
        
        # Alert brightness slider
        tk.Label(settings_frame, text="Alert Brightness:", 
                bg="#16213e", fg="#ffffff", font=("Arial", 10)).pack(anchor=tk.W, pady=(10, 0))
        self.brightness_slider = tk.Scale(settings_frame, from_=50, to=100, resolution=5,
                                          orient=tk.HORIZONTAL, bg="#16213e", fg="#ffffff",
                                          troughcolor="#0f3460", highlightthickness=0,
                                          command=self.update_brightness)
        self.brightness_slider.set(self.alert_brightness)
        self.brightness_slider.pack(fill=tk.X, pady=5)
        
        # Event log
        log_title = tk.Label(right_panel, text="📝 Event Log", 
                            font=("Arial", 14, "bold"), bg="#16213e", fg="#00ff41")
        log_title.pack(pady=(20, 10))
        
        self.log_text = scrolledtext.ScrolledText(right_panel, height=10, 
                                                  bg="#0f3460", fg="#00ff41",
                                                  font=("Consolas", 9))
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        self.log_event("System initialized")
        
    def create_metric(self, parent, label, value, row):
        """Create a metric display"""
        frame = tk.Frame(parent, bg="#0f3460", relief=tk.RIDGE, borderwidth=1)
        frame.pack(fill=tk.X, pady=5)
        
        tk.Label(frame, text=label, bg="#0f3460", fg="#ffffff", 
                font=("Arial", 10), anchor=tk.W).pack(side=tk.LEFT, padx=10, pady=8)
        
        value_label = tk.Label(frame, text=value, bg="#0f3460", fg="#00ff41",
                              font=("Arial", 12, "bold"), anchor=tk.E)
        value_label.pack(side=tk.RIGHT, padx=10, pady=8)
        
        return value_label
    
    def update_ear_threshold(self, val):
        """Update EAR threshold"""
        self.EAR_THRESHOLD = float(val)
        
    def update_brightness(self, val):
        """Update alert brightness"""
        self.alert_brightness = int(val)
        
    def log_event(self, message):
        """Log an event to the event log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        self.log_text.insert(tk.END, log_entry)
        self.log_text.see(tk.END)
        self.event_log.append(log_entry)
    
    def calculate_ear(self, eye):
        """Calculate Eye Aspect Ratio"""
        A = distance.euclidean(eye[1], eye[5])
        B = distance.euclidean(eye[2], eye[4])
        C = distance.euclidean(eye[0], eye[3])
        ear = (A + B) / (2.0 * C)
        return ear
    
    def calculate_mar(self, mouth):
        """Calculate Mouth Aspect Ratio"""
        A = distance.euclidean(mouth[2], mouth[10])
        B = distance.euclidean(mouth[4], mouth[8])
        C = distance.euclidean(mouth[0], mouth[6])
        mar = (A + B) / (2.0 * C)
        return mar
    
    def trigger_alarm(self):
        """Trigger alarm and notification"""
        if not self.alert_active:
            self.alert_active = True
            threading.Thread(target=self._play_alarm, daemon=True).start()
            threading.Thread(target=self._show_notification, daemon=True).start()
    
    def _play_alarm(self):
        """Play alarm sound"""
        for _ in range(3):
            winsound.Beep(2500, 500)
            time.sleep(0.1)
        self.alert_active = False
    
    def _show_notification(self):
        """Show system notification"""
        try:
            notification.notify(
                title="⚠️ DROWSINESS ALERT!",
                message="Driver drowsiness detected! Please take a break.",
                app_name="Drowsiness Detector",
                timeout=5
            )
        except Exception as e:
            print(f"Notification error: {e}")
    
    def adjust_brightness(self, drowsy):
        """Adjust screen brightness"""
        try:
            target = self.alert_brightness if drowsy else self.normal_brightness
            if abs(self.current_brightness - target) > 5:
                sbc.set_brightness(target)
                self.current_brightness = target
        except Exception as e:
            print(f"Brightness error: {e}")
    
    def start_detection(self):
        """Start drowsiness detection"""
        if not self.is_running:
            self.is_running = True
            self.start_btn.config(state=tk.DISABLED)
            self.stop_btn.config(state=tk.NORMAL)
            
            self.cap = cv2.VideoCapture(0)
            self.start_time = time.time()
            
            self.log_event("Detection started")
            self.update_frame()
    
    def stop_detection(self):
        """Stop drowsiness detection"""
        if self.is_running:
            self.is_running = False
            self.start_btn.config(state=tk.NORMAL)
            self.stop_btn.config(state=tk.DISABLED)
            
            if self.cap:
                self.cap.release()
            
            self.log_event("Detection stopped")
            
            # Clear video feed
            self.video_label.config(image='')
    
    def update_frame(self):
        """Update video frame"""
        if not self.is_running:
            return
        
        ret, frame = self.cap.read()
        if not ret:
            self.root.after(10, self.update_frame)
            return
        
        frame = cv2.flip(frame, 1)
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        faces = self.detector(gray, 0)
        
        ear = 0.0
        mar = 0.0
        
        for face in faces:
            shape = self.predictor(gray, face)
            shape = face_utils.shape_to_np(shape)
            
            leftEye = shape[self.lStart:self.lEnd]
            rightEye = shape[self.rStart:self.rEnd]
            mouth = shape[self.mStart:self.mEnd]
            
            leftEAR = self.calculate_ear(leftEye)
            rightEAR = self.calculate_ear(rightEye)
            ear = (leftEAR + rightEAR) / 2.0
            
            mar = self.calculate_mar(mouth)
            
            # Draw contours
            leftEyeHull = cv2.convexHull(leftEye)
            rightEyeHull = cv2.convexHull(rightEye)
            mouthHull = cv2.convexHull(mouth)
            
            cv2.drawContours(frame, [leftEyeHull], -1, (0, 255, 0), 2)
            cv2.drawContours(frame, [rightEyeHull], -1, (0, 255, 0), 2)
            cv2.drawContours(frame, [mouthHull], -1, (0, 255, 255), 2)
            
            # Check drowsiness
            if ear < self.EAR_THRESHOLD:
                self.frame_counter += 1
                
                if self.frame_counter >= self.EAR_CONSEC_FRAMES:
                    if not self.is_drowsy:
                        self.is_drowsy = True
                        self.total_drowsy_events += 1
                        self.log_event(f"⚠️ DROWSINESS DETECTED! (Event #{self.total_drowsy_events})")
                    
                    self.trigger_alarm()
                    self.adjust_brightness(True)
                    
                    # Update status
                    self.status_frame.config(bg="#ff0000")
                    self.status_label.config(bg="#ff0000", fg="#ffffff", 
                                           text="⚠️ DROWSINESS ALERT!")
                    
                    cv2.putText(frame, "EYES CLOSED!", (50, 50),
                               cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 255), 3)
            else:
                self.frame_counter = 0
                if self.is_drowsy:
                    self.is_drowsy = False
                    self.adjust_brightness(False)
                    self.log_event("✓ Driver alert again")
                    
                    # Update status
                    self.status_frame.config(bg="#00ff00")
                    self.status_label.config(bg="#00ff00", fg="#000000",
                                           text="✓ ALERT & ACTIVE")
            
            # Check yawning
            if mar > self.YAWN_THRESHOLD:
                cv2.putText(frame, "YAWNING!", (50, 100),
                           cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 165, 255), 3)
        
        # Update metrics
        self.ear_label.config(text=f"{ear:.3f}")
        self.mar_label.config(text=f"{mar:.3f}")
        self.brightness_label.config(text=f"{self.current_brightness}%")
        
        elapsed = int(time.time() - self.start_time)
        self.runtime_label.config(text=f"{elapsed}s")
        self.events_label.config(text=str(self.total_drowsy_events))
        
        # Convert frame to PhotoImage
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        frame_pil = Image.fromarray(frame_rgb)
        frame_pil = frame_pil.resize((800, 600))
        photo = ImageTk.PhotoImage(image=frame_pil)
        
        self.video_label.config(image=photo)
        self.video_label.image = photo
        
        # Schedule next update
        self.root.after(10, self.update_frame)
    
    def on_closing(self):
        """Handle window closing"""
        self.stop_detection()
        try:
            sbc.set_brightness(self.normal_brightness)
        except:
            pass
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = DrowsinessDetectorGUI(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()

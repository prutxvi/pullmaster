import sys
import os
import cv2
import mediapipe as mp
import numpy as np
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *
import sqlite3
from datetime import datetime
from collections import deque

class PushUpCounter:
    def __init__(self, history_len=15):
        self.rep_count = 0
        self.state = "up"   # "up" or "down"
        self.shoulder_history = deque(maxlen=history_len)
        self.angle_history = deque(maxlen=5)
        self.min_depth_reached = False
        self.last_rep_time = 0
        
    def process(self, landmarks):
        # Get keypoints
        l_shoulder = landmarks.landmark[11]
        l_elbow = landmarks.landmark[13]
        l_wrist = landmarks.landmark[15]
        r_shoulder = landmarks.landmark[12]
        r_elbow = landmarks.landmark[14]
        r_wrist = landmarks.landmark[16]
        l_hip = landmarks.landmark[23]
        r_hip = landmarks.landmark[24]
        
        # Calculate elbow angles
        def angle(a, b, c):
            a, b, c = np.array(a), np.array(b), np.array(c)
            radians = np.arctan2(c[1]-b[1], c[0]-b[0]) - np.arctan2(a[1]-b[1], a[0]-b[0])
            ang = np.abs(radians * 180.0 / np.pi)
            if ang > 180.0: 
                ang = 360.0 - ang
            return ang
        
        l_angle = angle([l_shoulder.x, l_shoulder.y], [l_elbow.x, l_elbow.y], [l_wrist.x, l_wrist.y])
        r_angle = angle([r_shoulder.x, r_shoulder.y], [r_elbow.x, r_elbow.y], [r_wrist.x, r_wrist.y])
        
        # Track body depth (shoulder and hip positions)
        avg_shoulder_y = (l_shoulder.y + r_shoulder.y) / 2
        avg_hip_y = (l_hip.y + r_hip.y) / 2
        avg_body_y = (avg_shoulder_y + avg_hip_y) / 2
        
        self.shoulder_history.append(avg_body_y)
        self.angle_history.append((l_angle + r_angle) / 2)
        
        # Calculate depth of movement
        if len(self.shoulder_history) > 5:
            depth = max(self.shoulder_history) - min(self.shoulder_history)
        else:
            depth = 0
            
        # Smoothed angle
        avg_angle = np.mean(self.angle_history) if self.angle_history else 0
        
        # Symmetry check
        angle_diff = abs(l_angle - r_angle)
        
        # Enhanced criteria for push-up detection
        # Down position: arms bent, significant depth, good symmetry
        down_criteria = (
            l_angle < 95 and r_angle < 95 and  # Arms bent
            angle_diff < 40 and                # Arms symmetric
            depth > 0.08                       # Significant vertical movement
        )
        
        # Up position: arms extended, maintained depth requirement
        up_criteria = (
            l_angle > 155 and r_angle > 155 and  # Arms extended
            angle_diff < 30 and                  # Good symmetry
            self.min_depth_reached and           # Must have gone down first
            avg_angle > 140                      # Smoothed confirmation
        )
        
        # State machine with anti-bounce
        current_time = cv2.getTickCount() / cv2.getTickFrequency()
        
        if down_criteria and self.state != "down":
            self.state = "down"
            self.min_depth_reached = True
            
        if up_criteria and self.state == "down":
            # Anti-bounce: minimum time between reps (0.5 seconds)
            if current_time - self.last_rep_time > 0.5:
                self.rep_count += 1
                self.state = "up"
                self.min_depth_reached = False
                self.last_rep_time = current_time
                print(f"🔥 Push-up #{self.rep_count} counted!")
        
        return self.rep_count, l_angle, r_angle, depth, angle_diff

class PullUpCounter:
    def __init__(self, history_len=15):
        self.rep_count = 0
        self.state = "down"  # Dead hang position
        self.shoulder_history = deque(maxlen=history_len)
        self.angle_history = deque(maxlen=5)
        self.min_height_reached = False
        self.last_rep_time = 0
        
    def process(self, landmarks):
        # Get keypoints
        l_shoulder = landmarks.landmark[11]
        r_shoulder = landmarks.landmark[12]
        l_elbow = landmarks.landmark[13]
        r_elbow = landmarks.landmark[14]
        l_wrist = landmarks.landmark[15]
        r_wrist = landmarks.landmark[16]
        nose = landmarks.landmark[0]
        
        def angle(a, b, c):
            a, b, c = np.array(a), np.array(b), np.array(c)
            radians = np.arctan2(c[1]-b[1], c[0]-b[0]) - np.arctan2(a[1]-b[1], a[0]-b[0])
            ang = np.abs(radians * 180.0 / np.pi)
            if ang > 180.0: 
                ang = 360.0 - ang
            return ang
        
        l_angle = angle([l_shoulder.x, l_shoulder.y], [l_elbow.x, l_elbow.y], [l_wrist.x, l_wrist.y])
        r_angle = angle([r_shoulder.x, r_shoulder.y], [r_elbow.x, r_elbow.y], [r_wrist.x, r_wrist.y])
        
        # Track vertical movement (shoulder height relative to nose/head)
        avg_shoulder_y = (l_shoulder.y + r_shoulder.y) / 2
        head_to_shoulder_dist = abs(nose.y - avg_shoulder_y)
        
        self.shoulder_history.append(avg_shoulder_y)
        self.angle_history.append((l_angle + r_angle) / 2)
        
        # Calculate height change
        if len(self.shoulder_history) > 5:
            height_change = max(self.shoulder_history) - min(self.shoulder_history)
        else:
            height_change = 0
            
        # Smoothed angle
        avg_angle = np.mean(self.angle_history) if self.angle_history else 0
        
        # Symmetry check
        angle_diff = abs(l_angle - r_angle)
        
        # Enhanced criteria for pull-up detection
        # Up position: arms bent, chin above bar level, good symmetry
        up_criteria = (
            l_angle < 110 and r_angle < 110 and    # Arms bent (pulled up)
            angle_diff < 35 and                    # Arms symmetric
            height_change > 0.12 and               # Significant vertical movement
            head_to_shoulder_dist < 0.25           # Head close to shoulders (chin up)
        )
        
        # Down position: arms extended, returned to hang
        down_criteria = (
            l_angle > 150 and r_angle > 150 and    # Arms extended
            angle_diff < 25 and                    # Good symmetry
            self.min_height_reached and            # Must have gone up first
            avg_angle > 140                        # Smoothed confirmation
        )
        
        # State machine with anti-bounce
        current_time = cv2.getTickCount() / cv2.getTickFrequency()
        
        if up_criteria and self.state != "up":
            self.state = "up"
            self.min_height_reached = True
            
        if down_criteria and self.state == "up":
            # Anti-bounce: minimum time between reps (0.8 seconds for pull-ups)
            if current_time - self.last_rep_time > 0.8:
                self.rep_count += 1
                self.state = "down"
                self.min_height_reached = False
                self.last_rep_time = current_time
                print(f"🔥 Pull-up #{self.rep_count} counted!")
        
        return self.rep_count, l_angle, r_angle, height_change, angle_diff

class ExerciseEngine:
    def __init__(self):
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(
            min_detection_confidence=0.8,
            min_tracking_confidence=0.8,
            model_complexity=2  # Higher accuracy
        )
        self.mp_drawing = mp.solutions.drawing_utils
        
        # Initialize counters
        self.pushup_counter = PushUpCounter()
        self.pullup_counter = PullUpCounter()
        
        self.current_exercise = None
        self.session_data = []
        
    def process_frame(self, frame):
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.pose.process(frame_rgb)
        
        data = {
            'exercise_type': 'unknown',
            'rep_count': 0,
            'form_score': 0,
            'stage': 'unknown',
            'feedback': 'Position yourself for exercise',
            'ai_suggestion': '',
            'angle_l': 0,
            'angle_r': 0,
            'movement_depth': 0
        }
        
        if results.pose_landmarks:
            # Enhanced pose drawing
            self.mp_drawing.draw_landmarks(
                frame, 
                results.pose_landmarks, 
                self.mp_pose.POSE_CONNECTIONS,
                self.mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=2),
                self.mp_drawing.DrawingSpec(color=(0, 255, 255), thickness=2)
            )
            
            # Detect exercise type with higher accuracy
            exercise_type = self._detect_exercise_type_advanced(results.pose_landmarks)
            
            # Process with appropriate counter
            if exercise_type == 'push_up':
                rep_count, angle_l, angle_r, depth, symmetry = self.pushup_counter.process(results.pose_landmarks)
                stage = self.pushup_counter.state
                movement_metric = depth
            elif exercise_type == 'pull_up':
                rep_count, angle_l, angle_r, height, symmetry = self.pullup_counter.process(results.pose_landmarks)
                stage = self.pullup_counter.state
                movement_metric = height
            else:
                rep_count, angle_l, angle_r, symmetry = 0, 0, 0, 0
                stage = 'unknown'
                movement_metric = 0
                
            # Calculate enhanced form score
            form_score = self._calculate_advanced_form_score(
                angle_l, angle_r, symmetry, movement_metric, exercise_type
            )
            
            # Generate feedback and suggestions
            feedback = self._generate_enhanced_feedback(form_score, symmetry, exercise_type)
            ai_suggestion = self._get_advanced_ai_suggestion(
                form_score, rep_count, exercise_type, symmetry
            )
            
            data.update({
                'exercise_type': exercise_type,
                'rep_count': rep_count,
                'form_score': form_score,
                'stage': stage,
                'feedback': feedback,
                'ai_suggestion': ai_suggestion,
                'angle_l': angle_l,
                'angle_r': angle_r,
                'movement_depth': movement_metric
            })
            
            self.session_data.append(data)
            
        return frame, data
    
    def _detect_exercise_type_advanced(self, landmarks):
        """Enhanced exercise detection"""
        # Get key body points
        nose = landmarks.landmark[0]
        l_shoulder = landmarks.landmark[11]
        r_shoulder = landmarks.landmark[12]
        l_hip = landmarks.landmark[23]
        r_hip = landmarks.landmark[24]
        l_wrist = landmarks.landmark[15]
        r_wrist = landmarks.landmark[16]
        
        # Calculate body orientation
        shoulder_y = (l_shoulder.y + r_shoulder.y) / 2
        hip_y = (l_hip.y + r_hip.y) / 2
        wrist_y = (l_wrist.y + r_wrist.y) / 2
        
        # Multiple criteria for exercise detection
        torso_angle = abs(shoulder_y - hip_y)
        head_position = nose.y
        arm_position = wrist_y
        
        # Pull-up: head above shoulders, arms extended upward
        if (head_position < shoulder_y - 0.1 and 
            arm_position < shoulder_y and 
            torso_angle < 0.3):
            return 'pull_up'
        # Push-up: horizontal body position
        elif (torso_angle < 0.2 and 
              abs(shoulder_y - hip_y) < 0.15):
            return 'push_up'
        else:
            return 'unknown'
    
    def _calculate_advanced_form_score(self, angle_l, angle_r, symmetry, movement, exercise_type):
        """Enhanced form scoring"""
        score = 100
        
        # Symmetry penalty
        if symmetry > 20:
            score -= 30
        elif symmetry > 15:
            score -= 20
        elif symmetry > 10:
            score -= 10
            
        # Movement depth penalty
        if exercise_type == 'push_up':
            if movement < 0.05:
                score -= 40  # Not going low enough
            elif movement < 0.08:
                score -= 20
        elif exercise_type == 'pull_up':
            if movement < 0.08:
                score -= 40  # Not pulling up enough
            elif movement < 0.12:
                score -= 20
                
        # Angle range penalties
        avg_angle = (angle_l + angle_r) / 2
        if exercise_type == 'push_up':
            if avg_angle > 170:  # Not bending enough
                score -= 25
            elif avg_angle < 60:  # Going too low
                score -= 15
        elif exercise_type == 'pull_up':
            if avg_angle > 170:  # Not pulling enough
                score -= 30
            elif avg_angle < 80:  # Over-pulling
                score -= 10
                
        return max(0, min(100, score))
    
    def _generate_enhanced_feedback(self, form_score, symmetry, exercise_type):
        """Enhanced feedback generation"""
        if form_score >= 95:
            return "Perfect form! 🏆"
        elif form_score >= 85:
            return "Excellent technique! 💪"
        elif form_score >= 75:
            return "Good form, keep it up! 👍"
        elif symmetry > 20:
            return "Keep arms symmetrical 🤝"
        elif exercise_type == 'push_up' and form_score < 70:
            return "Go deeper, chest to ground 📐"
        elif exercise_type == 'pull_up' and form_score < 70:
            return "Pull chin over bar 🎯"
        else:
            return "Focus on full range of motion ⚡"
    
    def _get_advanced_ai_suggestion(self, form_score, rep_count, exercise_type, symmetry):
        """Advanced AI suggestions"""
        if rep_count == 0:
            return "Get into position and start your first rep!"
        elif rep_count < 3:
            return "Great start! Focus on form over speed 🎯"
        elif form_score < 70:
            return "💡 Slow down - quality over quantity!"
        elif symmetry > 25:
            return "🤝 Keep both arms moving together"
        elif rep_count >= 10 and form_score > 85:
            return "🔥 Outstanding! You're in the zone!"
        elif rep_count >= 20:
            return "💪 Beast mode activated! Keep pushing!"
        else:
            return f"Great progress! {rep_count} perfect reps ⭐"
    
    def reset_session(self):
        """Reset current session"""
        self.pushup_counter = PushUpCounter()
        self.pullup_counter = PullUpCounter()
        self.session_data = []

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PullMaster Pro - Ultra Accurate AI Fitness Coach")
        self.setGeometry(100, 100, 1400, 900)
        
        # Apply modern styling
        self.setStyleSheet(self.get_stylesheet())
        
        # Initialize backend
        self.engine = ExerciseEngine()
        
        # Setup UI
        self.setup_ui()
        
        # Setup camera
        self.cap = cv2.VideoCapture(0)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        self.timer.start(33)  # 30 FPS
        
    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QHBoxLayout(central_widget)
        
        # Video panel
        video_panel = QFrame()
        video_panel.setObjectName("videoPanel")
        video_layout = QVBoxLayout(video_panel)
        
        self.video_label = QLabel()
        self.video_label.setMinimumSize(800, 600)
        self.video_label.setStyleSheet("border: 3px solid #333; border-radius: 15px; background-color: #0a0a0a;")
        self.video_label.setAlignment(Qt.AlignCenter)
        self.video_label.setText("🎥 Initializing Ultra-Accurate Camera...")
        self.video_label.setStyleSheet(self.video_label.styleSheet() + "color: #ffffff; font-size: 18px;")
        video_layout.addWidget(self.video_label)
        
        main_layout.addWidget(video_panel, 2)
        
        # Control panel
        control_panel = QFrame()
        control_panel.setObjectName("controlPanel")
        control_layout = QVBoxLayout(control_panel)
        
        # Title
        title = QLabel("PullMaster Pro")
        title.setObjectName("title")
        control_layout.addWidget(title)
        
        # Stats
        stats_group = QGroupBox("📊 Ultra-Accurate Stats")
        stats_layout = QVBoxLayout(stats_group)
        
        self.exercise_label = QLabel("Exercise: Detecting...")
        self.exercise_label.setObjectName("statLabel")
        
        self.rep_label = QLabel("Reps: 0")
        self.rep_label.setObjectName("statLabel")
        
        self.score_label = QLabel("Form Score: 0%")
        self.score_label.setObjectName("scoreLabel")
        
        self.stage_label = QLabel("Stage: Unknown")
        self.stage_label.setObjectName("statLabel")
        
        # Advanced metrics
        self.angle_label = QLabel("Arm Angles: L:0° R:0°")
        self.angle_label.setObjectName("statLabel")
        
        self.depth_label = QLabel("Movement: 0.00")
        self.depth_label.setObjectName("statLabel")
        
        for label in [self.exercise_label, self.rep_label, self.score_label, 
                     self.stage_label, self.angle_label, self.depth_label]:
            stats_layout.addWidget(label)
        
        control_layout.addWidget(stats_group)
        
        # Feedback
        feedback_group = QGroupBox("💬 AI Coaching")
        feedback_layout = QVBoxLayout(feedback_group)
        
        self.feedback_label = QLabel("Position yourself for exercise")
        self.feedback_label.setWordWrap(True)
        self.feedback_label.setObjectName("feedbackLabel")
        feedback_layout.addWidget(self.feedback_label)
        
        self.ai_suggestion_label = QLabel("")
        self.ai_suggestion_label.setWordWrap(True)
        self.ai_suggestion_label.setObjectName("aiSuggestionLabel")
        feedback_layout.addWidget(self.ai_suggestion_label)
        
        control_layout.addWidget(feedback_group)
        
        # Controls
        controls_group = QGroupBox("🎮 Controls")
        controls_layout = QVBoxLayout(controls_group)
        
        self.reset_button = QPushButton("🔄 Reset Session")
        self.reset_button.clicked.connect(self.reset_session)
        controls_layout.addWidget(self.reset_button)
        
        self.pause_button = QPushButton("⏸️ Pause")
        self.pause_button.clicked.connect(self.toggle_pause)
        controls_layout.addWidget(self.pause_button)
        
        control_layout.addWidget(controls_group)
        control_layout.addStretch()
        
        main_layout.addWidget(control_panel, 1)
        
    def get_stylesheet(self):
        return """
        QMainWindow {
            background-color: #0a0a0a;
            color: #ffffff;
        }
        
        #title {
            font-size: 28px;
            font-weight: bold;
            color: #ffffff;
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00d4ff, stop:1 #0099ff);
            -webkit-background-clip: text;
            padding: 20px;
            text-align: center;
            border-radius: 10px;
            margin: 10px;
        }
        
        QGroupBox {
            font-size: 16px;
            font-weight: bold;
            color: #00eaff;
            border: 2px solid #333;
            border-radius: 12px;
            margin: 15px 5px;
            padding-top: 15px;
            background-color: #1a1a1a;
        }
        
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 15px;
            padding: 0 8px 0 8px;
            color: #00eaff;
        }
        
        #statLabel {
            font-size: 16px;
            font-weight: bold;
            padding: 12px;
            background-color: #202020;
            border-radius: 8px;
            color: #ffffff;
            margin: 3px;
            border: 1px solid #333;
        }
        
        #scoreLabel {
            font-size: 20px;
            font-weight: bold;
            padding: 15px;
            background-color: #1a2f1a;
            border-radius: 10px;
            color: #00ff88;
            margin: 5px;
            border: 2px solid #00ff88;
        }
        
        #feedbackLabel {
            font-size: 16px;
            font-weight: bold;
            padding: 15px;
            background-color: #1a2f1a;
            border-radius: 10px;
            color: #ffffff;
            border: 1px solid #4CAF50;
        }
        
        #aiSuggestionLabel {
            font-size: 15px;
            font-weight: bold;
            padding: 15px;
            background-color: #2d1a35;
            border-radius: 10px;
            color: #ffffff;
            border: 1px solid #9C27B0;
        }
        
        QPushButton {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #00eaff, stop:1 #0099cc);
            color: #000000;
            border: none;
            padding: 16px;
            font-size: 16px;
            font-weight: bold;
            border-radius: 10px;
            margin: 8px;
        }
        
        QPushButton:hover {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #16caed, stop:1 #007acc);
        }
        
        QPushButton:pressed {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #0099cc, stop:1 #005599);
        }
        
        #videoPanel {
            background-color: #151515;
            border-radius: 15px;
            margin: 10px;
            border: 2px solid #333;
        }
        
        #controlPanel {
            background-color: #1a1a1a;
            border-radius: 15px;
            margin: 10px;
            border: 2px solid #333;
        }
        """
    
    def update_frame(self):
        ret, frame = self.cap.read()
        if not ret:
            return
        
        processed_frame, data = self.engine.process_frame(frame)
        self.update_stats(data)
        
        # Convert and display frame
        rgb_image = cv2.cvtColor(processed_frame, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb_image.shape
        bytes_per_line = ch * w
        qt_image = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format_RGB888)
        
        pixmap = QPixmap.fromImage(qt_image)
        scaled_pixmap = pixmap.scaled(self.video_label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.video_label.setPixmap(scaled_pixmap)
    
    def update_stats(self, data):
        self.exercise_label.setText(f"🏋️ Exercise: {data['exercise_type'].replace('_', ' ').title()}")
        self.rep_label.setText(f"🔢 Reps: {data['rep_count']}")
        
        # Dynamic color for form score
        score = data['form_score']
        if score >= 90:
            score_color = "#00ff88"
            score_bg = "#1a2f1a"
        elif score >= 70:
            score_color = "#ffaa00"
            score_bg = "#2f2a1a"
        else:
            score_color = "#ff4444"
            score_bg = "#2f1a1a"
        
        self.score_label.setStyleSheet(f"""
            font-size: 20px;
            font-weight: bold;
            padding: 15px;
            background-color: {score_bg};
            border-radius: 10px;
            color: {score_color};
            margin: 5px;
            border: 2px solid {score_color};
        """)
        
        self.score_label.setText(f"📊 Form Score: {score:.1f}%")
        self.stage_label.setText(f"🎯 Stage: {data['stage'].title()}")
        self.angle_label.setText(f"📐 Arms: L:{data['angle_l']:.1f}° R:{data['angle_r']:.1f}°")
        self.depth_label.setText(f"📏 Movement: {data['movement_depth']:.3f}")
        
        self.feedback_label.setText(data['feedback'])
        
        if data['ai_suggestion']:
            self.ai_suggestion_label.setText(f"💡 {data['ai_suggestion']}")
    
    def reset_session(self):
        self.engine.reset_session()
        
    def toggle_pause(self):
        if self.timer.isActive():
            self.timer.stop()
            self.pause_button.setText("▶️ Resume")
        else:
            self.timer.start(33)
            self.pause_button.setText("⏸️ Pause")
    
    def closeEvent(self, event):
        self.cap.release()
        event.accept()

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("PullMaster Pro - Ultra Accurate")
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()

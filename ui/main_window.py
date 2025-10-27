import sys
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *
import cv2
from backend.exercise_engine import ExerciseEngine
from .styles import get_stylesheet

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PullMaster Pro - AI Fitness Coach")
        self.setGeometry(100, 100, 1200, 800)
        
        # Apply modern styling
        self.setStyleSheet(get_stylesheet())
        
        # Initialize backend
        self.engine = ExerciseEngine()
        
        # Setup UI
        self.setup_ui()
        
        # Setup camera
        self.cap = cv2.VideoCapture(0)
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        self.timer.start(30)  # 30ms = ~33 FPS
        
    def setup_ui(self):
        """Setup the user interface"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QHBoxLayout(central_widget)
        
        # Left panel - Video feed
        video_panel = self.create_video_panel()
        main_layout.addWidget(video_panel, 2)
        
        # Right panel - Stats and controls
        control_panel = self.create_control_panel()
        main_layout.addWidget(control_panel, 1)
        
    def create_video_panel(self):
        """Create video display panel"""
        panel = QFrame()
        panel.setObjectName("videoPanel")
        layout = QVBoxLayout(panel)
        
        # Video display
        self.video_label = QLabel()
        self.video_label.setMinimumSize(640, 480)
        self.video_label.setStyleSheet("border: 2px solid #333; border-radius: 10px;")
        self.video_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.video_label)
        
        return panel
    
    def create_control_panel(self):
        """Create control and stats panel"""
        panel = QFrame()
        panel.setObjectName("controlPanel")
        layout = QVBoxLayout(panel)
        
        # Title
        title = QLabel("PullMaster Pro")
        title.setObjectName("title")
        layout.addWidget(title)
        
        # Stats section
        stats_group = QGroupBox("Live Stats")
        stats_layout = QVBoxLayout(stats_group)
        
        self.exercise_label = QLabel("Exercise: Detecting...")
        self.rep_label = QLabel("Reps: 0")
        self.score_label = QLabel("Form Score: 0%")
        self.stage_label = QLabel("Stage: Unknown")
        
        for label in [self.exercise_label, self.rep_label, self.score_label, self.stage_label]:
            label.setObjectName("statLabel")
            stats_layout.addWidget(label)
        
        layout.addWidget(stats_group)
        
        # Feedback section
        feedback_group = QGroupBox("Live Feedback")
        feedback_layout = QVBoxLayout(feedback_group)
        
        self.feedback_label = QLabel("Position yourself for exercise")
        self.feedback_label.setWordWrap(True)
        self.feedback_label.setObjectName("feedbackLabel")
        feedback_layout.addWidget(self.feedback_label)
        
        self.ai_suggestion_label = QLabel("")
        self.ai_suggestion_label.setWordWrap(True)
        self.ai_suggestion_label.setObjectName("aiSuggestionLabel")
        feedback_layout.addWidget(self.ai_suggestion_label)
        
        layout.addWidget(feedback_group)
        
        # Controls
        controls_group = QGroupBox("Controls")
        controls_layout = QVBoxLayout(controls_group)
        
        self.reset_button = QPushButton("Reset Session")
        self.reset_button.clicked.connect(self.reset_session)
        controls_layout.addWidget(self.reset_button)
        
        self.pause_button = QPushButton("Pause")
        self.pause_button.clicked.connect(self.toggle_pause)
        controls_layout.addWidget(self.pause_button)
        
        layout.addWidget(controls_group)
        
        layout.addStretch()
        
        return panel
    
    def update_frame(self):
        """Update video frame and process data"""
        ret, frame = self.cap.read()
        if not ret:
            return
        
        # Process frame through AI engine
        processed_frame, data = self.engine.process_frame(frame)
        
        # Update UI with data
        self.update_stats(data)
        
        # Convert frame for display
        rgb_image = cv2.cvtColor(processed_frame, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb_image.shape
        bytes_per_line = ch * w
        qt_image = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format_RGB888)
        
        pixmap = QPixmap.fromImage(qt_image)
        scaled_pixmap = pixmap.scaled(self.video_label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.video_label.setPixmap(scaled_pixmap)
    
    def update_stats(self, data):
        """Update UI stats with latest data"""
        self.exercise_label.setText(f"Exercise: {data['exercise_type'].replace('_', ' ').title()}")
        self.rep_label.setText(f"Reps: {data['rep_count']}")
        self.score_label.setText(f"Form Score: {data['form_score']:.1f}%")
        self.stage_label.setText(f"Stage: {data['stage'].title()}")
        self.feedback_label.setText(data['feedback'])
        
        if data['ai_suggestion']:
            self.ai_suggestion_label.setText(f"💡 {data['ai_suggestion']}")
    
    def reset_session(self):
        """Reset current session"""
        self.engine.reset_session()
    
    def toggle_pause(self):
        """Toggle video processing"""
        if self.timer.isActive():
            self.timer.stop()
            self.pause_button.setText("Resume")
        else:
            self.timer.start(30)
            self.pause_button.setText("Pause")
    
    def closeEvent(self, event):
        """Clean up when closing"""
        self.cap.release()
        event.accept()

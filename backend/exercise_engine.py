import cv2
import mediapipe as mp
import numpy as np
from .pose_analyzer import PoseAnalyzer
from .ai_coach import AICoach
from .data_manager import DataManager

class ExerciseEngine:
    def __init__(self):
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7
        )
        self.mp_drawing = mp.solutions.drawing_utils
        
        self.analyzer = PoseAnalyzer()
        self.coach = AICoach()
        self.data_manager = DataManager()
        
        # Session tracking
        self.current_exercise = None
        self.rep_count = 0
        self.session_data = []
        self.last_stage = None
        
    def process_frame(self, frame):
        """Main processing pipeline for each frame"""
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.pose.process(frame_rgb)
        
        data = {
            'exercise_type': 'unknown',
            'rep_count': self.rep_count,
            'form_score': 0,
            'stage': 'unknown',
            'feedback': 'Position yourself for exercise',
            'ai_suggestion': '',
            'landmarks': None
        }
        
        if results.pose_landmarks:
            # Draw pose landmarks
            self.mp_drawing.draw_landmarks(
                frame, results.pose_landmarks, self.mp_pose.POSE_CONNECTIONS
            )
            
            # Analyze pose
            analysis = self.analyzer.analyze_pose(results.pose_landmarks)
            
            # Update data
            data.update({
                'exercise_type': analysis['exercise_type'],
                'form_score': analysis['form_score'],
                'stage': analysis['stage'],
                'feedback': analysis['feedback'],
                'landmarks': results.pose_landmarks
            })
            
            # Count reps
            if self._should_count_rep(analysis):
                self.rep_count += 1
                self.data_manager.log_rep(analysis)
            
            # Get AI suggestions
            data['ai_suggestion'] = self.coach.get_suggestion(analysis, self.session_data)
            
            self.last_stage = analysis['stage']
            self.session_data.append(analysis)
            
        return frame, data
    
    def _should_count_rep(self, analysis):
        """Determine if a rep should be counted"""
        if analysis['form_score'] < 70:  # Minimum form threshold
            return False
        
        if self.last_stage != analysis['stage'] and analysis['stage'] == 'up':
            return True
        
        return False
    
    def reset_session(self):
        """Reset current session"""
        self.rep_count = 0
        self.session_data = []
        self.last_stage = None

import numpy as np

class PoseAnalyzer:
    def __init__(self):
        self.exercise_history = []
    
    def analyze_pose(self, landmarks):
        """Comprehensive pose analysis"""
        exercise_type = self._detect_exercise_type(landmarks)
        form_score = self._calculate_form_score(landmarks, exercise_type)
        stage = self._detect_stage(landmarks, exercise_type)
        feedback = self._generate_feedback(landmarks, exercise_type, form_score)
        
        return {
            'exercise_type': exercise_type,
            'form_score': form_score,
            'stage': stage,
            'feedback': feedback,
            'timestamp': np.datetime64('now')
        }
    
    def _detect_exercise_type(self, landmarks):
        """Detect if push-up or pull-up"""
        shoulder_y = (landmarks.landmark[11].y + landmarks.landmark[12].y) / 2
        hip_y = (landmarks.landmark[23].y + landmarks.landmark[24].y) / 2
        
        # If shoulders are above hips significantly = pull-up position
        if shoulder_y < hip_y - 0.15:
            return 'pull_up'
        else:
            return 'push_up'
    
    def _calculate_form_score(self, landmarks, exercise_type):
        """Calculate form score 0-100"""
        score = 100
        
        if exercise_type == 'push_up':
            score = self._score_pushup_form(landmarks)
        elif exercise_type == 'pull_up':
            score = self._score_pullup_form(landmarks)
        
        return max(0, min(100, score))
    
    def _score_pushup_form(self, landmarks):
        """Score push-up specific form"""
        score = 100
        
        # Get key points
        left_shoulder = np.array([landmarks.landmark[11].x, landmarks.landmark[11].y])
        left_elbow = np.array([landmarks.landmark[13].x, landmarks.landmark[13].y])
        left_wrist = np.array([landmarks.landmark[15].x, landmarks.landmark[15].y])
        
        right_shoulder = np.array([landmarks.landmark[12].x, landmarks.landmark[12].y])
        right_elbow = np.array([landmarks.landmark[14].x, landmarks.landmark[14].y])
        right_wrist = np.array([landmarks.landmark[16].x, landmarks.landmark[16].y])
        
        # Calculate angles
        left_angle = self._calculate_angle(left_shoulder, left_elbow, left_wrist)
        right_angle = self._calculate_angle(right_shoulder, right_elbow, right_wrist)
        
        # Symmetry check
        if abs(left_angle - right_angle) > 30:
            score -= 25
        
        # Depth check
        if left_angle > 140 or right_angle > 140:
            score -= 30  # Not going low enough
        
        # Over-extension check
        if left_angle < 45 or right_angle < 45:
            score -= 20  # Going too low
        
        return score
    
    def _score_pullup_form(self, landmarks):
        """Score pull-up specific form"""
        score = 100
        
        # Similar analysis for pull-ups
        left_shoulder = np.array([landmarks.landmark[11].x, landmarks.landmark[11].y])
        left_elbow = np.array([landmarks.landmark[13].x, landmarks.landmark[13].y])
        left_wrist = np.array([landmarks.landmark[15].x, landmarks.landmark[15].y])
        
        right_shoulder = np.array([landmarks.landmark[12].x, landmarks.landmark[12].y])
        right_elbow = np.array([landmarks.landmark[14].x, landmarks.landmark[14].y])
        right_wrist = np.array([landmarks.landmark[16].x, landmarks.landmark[16].y])
        
        left_angle = self._calculate_angle(left_shoulder, left_elbow, left_wrist)
        right_angle = self._calculate_angle(right_shoulder, right_elbow, right_wrist)
        
        # Symmetry
        if abs(left_angle - right_angle) > 25:
            score -= 20
        
        # Full extension check
        if left_angle < 140 or right_angle < 140:
            score -= 25  # Not fully extending
        
        return score
    
    def _calculate_angle(self, a, b, c):
        """Calculate angle between three points"""
        radians = np.arctan2(c[1] - b[1], c[0] - b[0]) - np.arctan2(a[1] - b[1], a[0] - b[0])
        angle = np.abs(radians * 180.0 / np.pi)
        if angle > 180.0:
            angle = 360 - angle
        return angle
    
    def _detect_stage(self, landmarks, exercise_type):
        """Detect current stage of movement"""
        left_elbow_angle = self._calculate_angle(
            np.array([landmarks.landmark[11].x, landmarks.landmark[11].y]),
            np.array([landmarks.landmark[13].x, landmarks.landmark[13].y]),
            np.array([landmarks.landmark[15].x, landmarks.landmark[15].y])
        )
        
        if exercise_type == 'push_up':
            return 'down' if left_elbow_angle < 100 else 'up'
        else:  # pull_up
            return 'up' if left_elbow_angle < 100 else 'down'
    
    def _generate_feedback(self, landmarks, exercise_type, form_score):
        """Generate real-time feedback"""
        if form_score >= 90:
            return "Excellent form! 💪"
        elif form_score >= 75:
            return "Good form, keep it up!"
        elif form_score >= 60:
            return "Watch your form"
        else:
            return "Focus on proper technique"

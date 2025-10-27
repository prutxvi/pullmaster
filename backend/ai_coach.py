import numpy as np

class AICoach:
    def __init__(self):
        self.suggestions_history = []
    
    def get_suggestion(self, current_analysis, session_data):
        """Generate AI-powered suggestions"""
        if len(session_data) < 3:
            return "Keep going! Focus on form."
        
        # Analyze trends
        recent_scores = [data['form_score'] for data in session_data[-5:]]
        avg_score = np.mean(recent_scores)
        score_trend = np.polyfit(range(len(recent_scores)), recent_scores, 1)[0]
        
        # Generate suggestions based on patterns
        if avg_score < 70:
            return "💡 Tip: Slow down and focus on perfect form"
        elif score_trend < -5:  # Declining performance
            return "⚡ Consider taking a short rest - form is declining"
        elif len(session_data) > 20 and avg_score > 85:
            return "🔥 You're crushing it! Try increasing pace slightly"
        elif current_analysis['exercise_type'] == 'push_up' and current_analysis['form_score'] < 80:
            return "📐 Keep your body in a straight line"
        elif current_analysis['exercise_type'] == 'pull_up' and current_analysis['form_score'] < 80:
            return "🎯 Pull your chin over the bar completely"
        else:
            return f"Great work! {len(session_data)} reps completed"

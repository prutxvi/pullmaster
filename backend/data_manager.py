import sqlite3
import json
from datetime import datetime

class DataManager:
    def __init__(self):
        self.init_database()
    
    def init_database(self):
        """Initialize SQLite database"""
        conn = sqlite3.connect('pullmaster_data.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT,
                exercise_type TEXT,
                total_reps INTEGER,
                avg_form_score REAL,
                session_data TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def log_rep(self, analysis):
        """Log a single rep"""
        # Implementation for logging individual reps
        pass
    
    def save_session(self, session_data):
        """Save complete session"""
        conn = sqlite3.connect('pullmaster_data.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO sessions (date, exercise_type, total_reps, avg_form_score, session_data)
            VALUES (?, ?, ?, ?, ?)
        ''', (
            datetime.now().isoformat(),
            session_data['exercise_type'],
            session_data['total_reps'],
            session_data['avg_form_score'],
            json.dumps(session_data)
        ))
        
        conn.commit()
        conn.close()

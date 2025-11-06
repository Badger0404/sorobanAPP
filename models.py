"""
Database models for Soroban mental arithmetic application.
Handles all database operations and data models.
"""

import sqlite3
import json
from datetime import datetime
from typing import Dict, List, Optional, Tuple


class DatabaseManager:
    """Manages database operations and connection."""
    
    def __init__(self, db_path: str = "soroban.db"):
        """Initialize database connection."""
        self.db_path = db_path
        self.init_database()
    
    def get_connection(self):
        """Get database connection."""
        return sqlite3.connect(self.db_path)
    
    def init_database(self):
        """Initialize database tables."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Create sessions table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_type TEXT NOT NULL,
                    difficulty_level INTEGER NOT NULL,
                    total_exercises INTEGER NOT NULL,
                    correct_answers INTEGER NOT NULL,
                    start_time TIMESTAMP NOT NULL,
                    end_time TIMESTAMP,
                    average_time REAL,
                    is_speed_mode BOOLEAN DEFAULT 0,
                    time_limit INTEGER
                )
            ''')
            
            # Create exercises table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS exercises (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id INTEGER NOT NULL,
                    exercise_type TEXT NOT NULL,
                    expression TEXT NOT NULL,
                    correct_answer TEXT NOT NULL,
                    user_answer TEXT,
                    is_correct BOOLEAN,
                    time_taken REAL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (session_id) REFERENCES sessions (id)
                )
            ''')
            
            # Create user settings table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS user_settings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    theme TEXT DEFAULT 'light',
                    default_exercise_count INTEGER DEFAULT 10,
                    default_difficulty_level INTEGER DEFAULT 1,
                    sound_enabled BOOLEAN DEFAULT 1
                )
            ''')
            
            conn.commit()


class Session:
    """Represents a training session."""
    
    def __init__(self, db_manager: DatabaseManager):
        """Initialize session manager."""
        self.db = db_manager
    
    def create_session(self, session_type: str, difficulty_level: int, 
                      exercise_count: int, is_speed_mode: bool = False, 
                      time_limit: int = None) -> int:
        """Create a new training session."""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO sessions 
                (session_type, difficulty_level, total_exercises, 
                 correct_answers, start_time, is_speed_mode, time_limit)
                VALUES (?, ?, ?, 0, ?, ?, ?)
            ''', (session_type, difficulty_level, exercise_count, 
                  datetime.now(), is_speed_mode, time_limit))
            conn.commit()
            return cursor.lastrowid
    
    def get_session(self, session_id: int) -> Optional[Dict]:
        """Get session details by ID."""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM sessions WHERE id = ?', (session_id,))
            row = cursor.fetchone()
            if row:
                return {
                    'id': row[0],
                    'session_type': row[1],
                    'difficulty_level': row[2],
                    'total_exercises': row[3],
                    'correct_answers': row[4],
                    'start_time': row[5],
                    'end_time': row[6],
                    'average_time': row[7],
                    'is_speed_mode': row[8],
                    'time_limit': row[9]
                }
            return None
    
    def update_session(self, session_id: int, **kwargs):
        """Update session with new values."""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            # Build dynamic update query
            fields = []
            values = []
            for key, value in kwargs.items():
                fields.append(f"{key} = ?")
                values.append(value)
            
            if not fields:
                return
            
            values.append(session_id)
            query = f"UPDATE sessions SET {', '.join(fields)} WHERE id = ?"
            cursor.execute(query, values)
            conn.commit()
    
    def complete_session(self, session_id: int, correct_answers: int, 
                        average_time: float):
        """Mark session as completed."""
        self.update_session(
            session_id,
            correct_answers=correct_answers,
            end_time=datetime.now(),
            average_time=average_time
        )


class Exercise:
    """Represents an individual exercise."""
    
    def __init__(self, db_manager: DatabaseManager):
        """Initialize exercise manager."""
        self.db = db_manager
    
    def create_exercise(self, session_id: int, exercise_type: str, 
                       expression: str, correct_answer: str) -> int:
        """Create a new exercise."""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO exercises 
                (session_id, exercise_type, expression, correct_answer)
                VALUES (?, ?, ?, ?)
            ''', (session_id, exercise_type, expression, correct_answer))
            conn.commit()
            return cursor.lastrowid
    
    def check_answer(self, exercise_id: int, user_answer: str, 
                    time_taken: float) -> bool:
        """Check user's answer and update exercise record."""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            
            # Get correct answer
            cursor.execute('SELECT correct_answer FROM exercises WHERE id = ?', 
                          (exercise_id,))
            row = cursor.fetchone()
            if not row:
                return False
            
            correct_answer = str(row[0])
            is_correct = self._compare_answers(user_answer, correct_answer)
            
            # Update exercise record
            cursor.execute('''
                UPDATE exercises 
                SET user_answer = ?, is_correct = ?, time_taken = ?
                WHERE id = ?
            ''', (user_answer, is_correct, time_taken, exercise_id))
            conn.commit()
            return is_correct
    
    def _compare_answers(self, user_answer: str, correct_answer: str) -> bool:
        """Compare user answer with correct answer."""
        try:
            # Convert to numbers for comparison (handle negative numbers)
            user_num = float(user_answer.strip())
            correct_num = float(correct_answer.strip())
            
            # Allow small floating point differences
            return abs(user_num - correct_num) < 0.0001
        except ValueError:
            # If conversion fails, compare as strings
            return user_answer.strip() == correct_answer.strip()
    
    def get_exercise_correct_answer(self, exercise_id: int) -> str:
        """Get the correct answer for a specific exercise."""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT correct_answer FROM exercises WHERE id = ?', 
                          (exercise_id,))
            row = cursor.fetchone()
            return row[0] if row else "0"
    
    def get_session_exercises(self, session_id: int) -> List[Dict]:
        """Get all exercises for a session."""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM exercises WHERE session_id = ?', 
                          (session_id,))
            rows = cursor.fetchall()
            
            exercises = []
            for row in rows:
                exercises.append({
                    'id': row[0],
                    'session_id': row[1],
                    'exercise_type': row[2],
                    'expression': row[3],
                    'correct_answer': row[4],
                    'user_answer': row[5],
                    'is_correct': row[6],
                    'time_taken': row[7],
                    'timestamp': row[8]
                })
            return exercises


class UserStats:
    """Manages user statistics and history."""
    
    def __init__(self, db_manager: DatabaseManager):
        """Initialize stats manager."""
        self.db = db_manager
    
    def get_session_stats(self, session_id: int) -> Dict:
        """Get statistics for a specific session."""
        session = Session(self.db).get_session(session_id)
        if not session:
            return {}
        
        exercises = Exercise(self.db).get_session_exercises(session_id)
        
        correct_count = sum(1 for ex in exercises if ex['is_correct'])
        total_count = len(exercises)
        accuracy = (correct_count / total_count * 100) if total_count > 0 else 0
        
        times = [ex['time_taken'] for ex in exercises if ex['time_taken']]
        avg_time = sum(times) / len(times) if times else 0
        
        return {
            'session_id': session_id,
            'accuracy': round(accuracy, 2),
            'correct_answers': correct_count,
            'total_answers': total_count,
            'average_time': round(avg_time, 2),
            'total_time': sum(times) if times else 0,
            'session_type': session['session_type'],
            'difficulty_level': session['difficulty_level'],
            'start_time': session['start_time']
        }
    
    def get_overall_stats(self) -> Dict:
        """Get overall user statistics."""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            
            # Get all completed sessions
            cursor.execute('''
                SELECT s.*, COUNT(e.id) as exercise_count,
                       SUM(CASE WHEN e.is_correct THEN 1 ELSE 0 END) as correct_count,
                       AVG(e.time_taken) as avg_time
                FROM sessions s
                LEFT JOIN exercises e ON s.id = e.session_id
                WHERE s.end_time IS NOT NULL
                GROUP BY s.id
            ''')
            
            sessions = cursor.fetchall()
            
            if not sessions:
                return {
                    'total_sessions': 0,
                    'total_exercises': 0,
                    'overall_accuracy': 0,
                    'average_session_time': 0,
                    'favorite_difficulty': 0
                }
            
            total_sessions = len(sessions)
            total_exercises = sum(row[4] for row in sessions)  # total_exercises column
            correct_answers = sum(row[12] for row in sessions)  # correct_count column
            overall_accuracy = (correct_answers / total_exercises * 100) if total_exercises > 0 else 0
            
            times = [row[13] for row in sessions if row[13]]  # avg_time column
            avg_session_time = sum(times) / len(times) if times else 0
            
            # Find most common difficulty level
            difficulty_counts = {}
            for row in sessions:
                level = row[2]  # difficulty_level column
                difficulty_counts[level] = difficulty_counts.get(level, 0) + 1
            favorite_difficulty = max(difficulty_counts.items(), key=lambda x: x[1])[0]
            
            return {
                'total_sessions': total_sessions,
                'total_exercises': total_exercises,
                'correct_answers': correct_answers,
                'overall_accuracy': round(overall_accuracy, 2),
                'average_session_time': round(avg_session_time, 2),
                'favorite_difficulty': favorite_difficulty
            }
    
    def get_recent_sessions(self, limit: int = 10) -> List[Dict]:
        """Get recent training sessions."""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT s.*, COUNT(e.id) as exercise_count,
                       SUM(CASE WHEN e.is_correct THEN 1 ELSE 0 END) as correct_count
                FROM sessions s
                LEFT JOIN exercises e ON s.id = e.session_id
                WHERE s.end_time IS NOT NULL
                GROUP BY s.id
                ORDER BY s.end_time DESC
                LIMIT ?
            ''', (limit,))
            
            rows = cursor.fetchall()
            sessions = []
            
            for row in rows:
                exercise_count = row[4]  # total_exercises
                correct_count = row[12] if len(row) > 12 else 0  # correct_count
                accuracy = (correct_count / exercise_count * 100) if exercise_count > 0 else 0
                
                sessions.append({
                    'id': row[0],
                    'session_type': row[1],
                    'difficulty_level': row[2],
                    'total_exercises': exercise_count,
                    'correct_answers': correct_count,
                    'accuracy': round(accuracy, 2),
                    'start_time': row[5],
                    'end_time': row[6],
                    'average_time': row[7]
                })
            
            return sessions
    
    def get_progress_by_difficulty(self) -> Dict[int, Dict]:
        """Get progress statistics by difficulty level."""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT s.difficulty_level,
                       COUNT(DISTINCT s.id) as session_count,
                       COUNT(e.id) as total_exercises,
                       SUM(CASE WHEN e.is_correct THEN 1 ELSE 0 END) as correct_answers,
                       AVG(e.time_taken) as avg_time
                FROM sessions s
                LEFT JOIN exercises e ON s.id = e.session_id
                WHERE s.end_time IS NOT NULL
                GROUP BY s.difficulty_level
            ''')
            
            rows = cursor.fetchall()
            progress = {}
            
            for row in rows:
                level = row[0]
                total_exercises = row[2]
                correct_answers = row[3]
                accuracy = (correct_answers / total_exercises * 100) if total_exercises > 0 else 0
                
                progress[level] = {
                    'session_count': row[1],
                    'total_exercises': total_exercises,
                    'correct_answers': correct_answers,
                    'accuracy': round(accuracy, 2),
                    'average_time': round(row[4], 2) if row[4] else 0
                }
            
            return progress


class UserSettings:
    """Manages user settings and preferences."""
    
    def __init__(self, db_manager: DatabaseManager):
        """Initialize settings manager."""
        self.db = db_manager
        self._ensure_default_settings()
    
    def _ensure_default_settings(self):
        """Ensure default settings exist."""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT COUNT(*) FROM user_settings')
            if cursor.fetchone()[0] == 0:
                cursor.execute('''
                    INSERT INTO user_settings 
                    (theme, default_exercise_count, default_difficulty_level, sound_enabled)
                    VALUES (?, ?, ?, ?)
                ''', ('light', 10, 1, True))
                conn.commit()
    
    def get_settings(self) -> Dict:
        """Get current user settings."""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM user_settings LIMIT 1')
            row = cursor.fetchone()
            
            if row:
                return {
                    'id': row[0],
                    'theme': row[1],
                    'default_exercise_count': row[2],
                    'default_difficulty_level': row[3],
                    'sound_enabled': bool(row[4])
                }
            return {}
    
    def update_settings(self, **settings):
        """Update user settings."""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            
            # Build dynamic update query
            fields = []
            values = []
            for key, value in settings.items():
                if key in ['theme', 'default_exercise_count', 'default_difficulty_level', 'sound_enabled']:
                    fields.append(f"{key} = ?")
                    values.append(value)
            
            if not fields:
                return
            
            values.append(1)  # WHERE id = 1 (always use first settings row)
            query = f"UPDATE user_settings SET {', '.join(fields)} WHERE id = 1"
            cursor.execute(query, values)
            conn.commit()
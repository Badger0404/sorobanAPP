"""
Utility functions for Soroban mental arithmetic application.
Provides helper functions for formatting, validation, and common operations.
"""

import re
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any


def validate_email(email: str) -> bool:
    """Validate email format."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_number(value: str, allow_decimal: bool = True, allow_negative: bool = False) -> bool:
    """Validate if string is a valid number."""
    if not value or not isinstance(value, str):
        return False
    
    value = value.strip()
    if not value:
        return False
    
    # Remove any whitespace
    value = value.replace(' ', '')
    
    # Check for valid number pattern
    if allow_decimal and allow_negative:
        pattern = r'^-?\d*\.?\d+$'
    elif allow_decimal and not allow_negative:
        pattern = r'^\d*\.?\d+$'
    elif not allow_decimal and allow_negative:
        pattern = r'^-?\d+$'
    else:
        pattern = r'^\d+$'
    
    return bool(re.match(pattern, value))


def format_time(seconds: float) -> str:
    """Format time in seconds to readable string."""
    if seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{minutes}m {secs}s"
    else:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        return f"{hours}h {minutes}m"


def format_percentage(value: float, decimals: int = 1) -> str:
    """Format number as percentage with specified decimals."""
    return f"{value:.{decimals}f}%"


def format_number_commas(value: int | float) -> str:
    """Format number with thousands separators."""
    if isinstance(value, float):
        return f"{value:,.2f}"
    return f"{value:,}"


def sanitize_html(text: str) -> str:
    """Sanitize HTML text to prevent XSS attacks."""
    # Simple HTML sanitization - replace potentially dangerous characters
    dangerous_chars = ['<', '>', '&', '"', "'"]
    safe_chars = ['<', '>', '&', '"', '&#x27;']
    
    result = text
    for dangerous, safe in zip(dangerous_chars, safe_chars):
        result = result.replace(dangerous, safe)
    
    return result


def generate_session_id() -> str:
    """Generate a unique session ID."""
    from uuid import uuid4
    return str(uuid4())


def parse_duration(duration_str: str) -> int:
    """Parse duration string (e.g., '30s', '5m', '1h') to seconds."""
    if not duration_str:
        return 0
    
    duration_str = duration_str.strip().lower()
    
    # Extract number and unit
    match = re.match(r'(\d+)([smh]?)$', duration_str)
    if not match:
        return 0
    
    number, unit = match.groups()
    number = int(number)
    
    if unit == 's':
        return number
    elif unit == 'm':
        return number * 60
    elif unit == 'h':
        return number * 3600
    else:
        return number  # Default to seconds


def calculate_grade(percentage: float) -> str:
    """Calculate letter grade from percentage."""
    if percentage >= 97:
        return 'A+'
    elif percentage >= 93:
        return 'A'
    elif percentage >= 90:
        return 'A-'
    elif percentage >= 87:
        return 'B+'
    elif percentage >= 83:
        return 'B'
    elif percentage >= 80:
        return 'B-'
    elif percentage >= 77:
        return 'C+'
    elif percentage >= 73:
        return 'C'
    elif percentage >= 70:
        return 'C-'
    elif percentage >= 67:
        return 'D+'
    elif percentage >= 65:
        return 'D'
    elif percentage >= 60:
        return 'D-'
    else:
        return 'F'


def get_performance_level(accuracy: float, avg_time: float) -> Dict[str, Any]:
    """Get performance level based on accuracy and timing."""
    level_info = {
        'level': 'Beginner',
        'color': 'var(--error-color)',
        'icon': '📚',
        'description': 'Keep practicing to improve'
    }
    
    if accuracy >= 95 and avg_time < 5:
        level_info = {
            'level': 'Expert',
            'color': 'var(--success-color)',
            'icon': '🏆',
            'description': 'Outstanding performance!'
        }
    elif accuracy >= 90 and avg_time < 8:
        level_info = {
            'level': 'Advanced',
            'color': 'var(--success-color)',
            'icon': '⭐',
            'description': 'Excellent skills!'
        }
    elif accuracy >= 80 and avg_time < 15:
        level_info = {
            'level': 'Intermediate',
            'color': 'var(--warning-color)',
            'icon': '👍',
            'description': 'Good progress, keep going!'
        }
    elif accuracy >= 70:
        level_info = {
            'level': 'Developing',
            'color': 'var(--warning-color)',
            'icon': '📈',
            'description': 'Making steady progress'
        }
    
    return level_info


def export_training_data(sessions: List[Dict], filename: str = None) -> str:
    """Export training data to JSON format."""
    if not filename:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"soroban_data_{timestamp}.json"
    
    export_data = {
        'export_date': datetime.now().isoformat(),
        'total_sessions': len(sessions),
        'sessions': sessions,
        'summary': {
            'total_exercises': sum(s.get('total_exercises', 0) for s in sessions),
            'total_correct': sum(s.get('correct_answers', 0) for s in sessions),
            'average_accuracy': sum(s.get('accuracy', 0) for s in sessions) / len(sessions) if sessions else 0
        }
    }
    
    return json.dumps(export_data, indent=2, default=str)


def generate_motivational_message(accuracy: float, improvement: float = 0) -> str:
    """Generate motivational message based on performance."""
    messages = []
    
    if accuracy >= 95:
        messages.append("🎉 Outstanding! You're a mental arithmetic master!")
    elif accuracy >= 90:
        messages.append("🌟 Excellent work! Your skills are impressive!")
    elif accuracy >= 80:
        messages.append("👍 Great job! You're doing really well!")
    elif accuracy >= 70:
        messages.append("💪 Good progress! Keep practicing!")
    elif accuracy >= 60:
        messages.append("📚 Not bad! More practice will help you improve!")
    else:
        messages.append("🎯 Every expert was once a beginner. Keep going!")
    
    if improvement > 10:
        messages.append("📈 Amazing improvement! You're getting better!")
    elif improvement > 5:
        messages.append("🚀 Nice improvement! You're on the right track!")
    
    return " ".join(messages)


def calculate_streak(current_date: datetime, last_practice_date: datetime) -> int:
    """Calculate practice streak in days."""
    if (current_date - last_practice_date).days > 1:
        return 0
    
    # This would need to be implemented with historical data
    # For now, return a placeholder
    return 1


def validate_difficulty_level(level: int) -> bool:
    """Validate if difficulty level is valid."""
    return 1 <= level <= 5


def get_difficulty_description(level: int) -> str:
    """Get description for difficulty level."""
    descriptions = {
        1: "Single digit numbers (0-9) - Perfect for beginners",
        2: "Two digit numbers (10-99) - Building confidence",
        3: "Three digit numbers (100-999) - Intermediate challenge",
        4: "Four digit numbers (1000-9999) - Advanced practice",
        5: "Five+ digit numbers (10000+) - Expert level"
    }
    return descriptions.get(level, "Unknown difficulty level")


def format_session_type(session_type: str) -> str:
    """Format session type for display."""
    types = {
        'addition': 'Addition',
        'subtraction': 'Subtraction',
        'multiplication': 'Multiplication',
        'mixed': 'Mixed Operations'
    }
    return types.get(session_type, session_type.capitalize())


def generate_insight_data(stats: Dict[str, Any]) -> Dict[str, List[str]]:
    """Generate personalized insights based on statistics."""
    insights = {
        'strengths': [],
        'improvements': [],
        'recommendations': []
    }
    
    overall_accuracy = stats.get('overall_accuracy', 0)
    total_sessions = stats.get('total_sessions', 0)
    favorite_difficulty = stats.get('favorite_difficulty', 1)
    
    # Analyze strengths
    if overall_accuracy >= 85:
        insights['strengths'].append(f"Excellent accuracy of {overall_accuracy}% across all sessions")
    
    if total_sessions >= 20:
        insights['strengths'].append(f"Great consistency with {total_sessions} training sessions")
    
    # Analyze areas for improvement
    if overall_accuracy < 70:
        insights['improvements'].append("Focus on accuracy before increasing speed")
    
    if favorite_difficulty < 3:
        insights['improvements'].append("Consider advancing to higher difficulty levels")
    
    # Generate recommendations
    if overall_accuracy >= 80 and favorite_difficulty < 5:
        insights['recommendations'].append("Ready to advance to the next difficulty level!")
    
    if total_sessions < 10:
        insights['recommendations'].append("Increase practice frequency for better progress")
    
    return insights


def create_progress_chart_data(sessions: List[Dict]) -> Dict[str, List]:
    """Create data for progress charts."""
    if not sessions:
        return {'accuracy': [], 'dates': [], 'levels': []}
    
    # Sort sessions by date
    sorted_sessions = sorted(sessions, key=lambda x: x.get('end_time', ''))
    
    accuracy_data = [session.get('accuracy', 0) for session in sorted_sessions]
    dates = [session.get('end_time', '')[:10] for session in sorted_sessions]  # Just the date part
    levels = [session.get('difficulty_level', 1) for session in sorted_sessions]
    
    return {
        'accuracy': accuracy_data,
        'dates': dates,
        'levels': levels
    }


class ProgressTracker:
    """Track and analyze user progress over time."""
    
    def __init__(self):
        self.milestones = {
            10: "Completed first 10 exercises! 🎯",
            50: "Halfway to 100 exercises! 💪",
            100: "Century club! 100 exercises completed! 🏆",
            500: "500 exercises! You're unstoppable! 🚀",
            1000: "1000 exercises! Mental arithmetic master! 👑"
        }
    
    def check_milestone(self, total_exercises: int) -> Optional[str]:
        """Check if user reached a new milestone."""
        if total_exercises in self.milestones:
            return self.milestones[total_exercises]
        return None
    
    def get_next_milestone(self, current_exercises: int) -> tuple[int, str]:
        """Get next milestone and remaining exercises."""
        sorted_milestones = sorted(self.milestones.keys())
        
        for milestone in sorted_milestones:
            if milestone > current_exercises:
                remaining = milestone - current_exercises
                return remaining, self.milestones[milestone]
        
        # If all milestones reached, create a new one
        next_target = current_exercises + 100
        return 100, f"Reach {next_target} exercises! 🌟"
"""
Flask application for Soroban mental arithmetic training.
Main application entry point with all routes and session management.
"""

from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from functools import wraps
import json
import time
from datetime import datetime
import logging

# Import our custom modules
from models import DatabaseManager, Session, Exercise, UserStats, UserSettings
from logic import ExerciseGenerator, AnswerChecker, StatsCalculator, SpeedTrainingManager, ExerciseType


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.secret_key = 'soroban_mental_arithmetic_2024_secret_key'

# Initialize database and managers
db_manager = DatabaseManager()
session_manager = Session(db_manager)
exercise_manager = Exercise(db_manager)
stats_manager = UserStats(db_manager)
settings_manager = UserSettings(db_manager)
generator = ExerciseGenerator()
answer_checker = AnswerChecker()
stats_calculator = StatsCalculator()
speed_manager = SpeedTrainingManager()


def login_required(f):
    """Decorator to ensure user is logged in."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            session['user_id'] = f"user_{int(time.time())}"  # Simple session management
        return f(*args, **kwargs)
    return decorated_function


@app.route('/')
@login_required
def index():
    """Home page with training options."""
    try:
        # Get user settings
        settings = settings_manager.get_settings()
        
        # Get recent statistics
        overall_stats = stats_manager.get_overall_stats()
        recent_sessions = stats_manager.get_recent_sessions(5)
        progress_by_difficulty = stats_manager.get_progress_by_difficulty()
        
        # Get difficulty info
        difficulty_info = {}
        for level in range(1, 6):
            difficulty_info[level] = generator.get_difficulty_info(level)
        
        return render_template('index.html',
                             settings=settings,
                             overall_stats=overall_stats,
                             recent_sessions=recent_sessions,
                             progress_by_difficulty=progress_by_difficulty,
                             difficulty_info=difficulty_info)
    except Exception as e:
        logger.error(f"Error loading index page: {str(e)}")
        return render_template('index.html', 
                             settings={},
                             overall_stats={},
                             recent_sessions=[],
                             progress_by_difficulty={},
                             difficulty_info={})


@app.route('/training')
@login_required
def training():
    """Training page."""
    try:
        settings = settings_manager.get_settings()
        return render_template('training.html', settings=settings)
    except Exception as e:
        logger.error(f"Error loading training page: {str(e)}")
        return render_template('training.html', settings={})


@app.route('/abacus')
@login_required
def abacus():
    """Abacus learning page."""
    try:
        settings = settings_manager.get_settings()
        return render_template('abacus.html', settings=settings)
    except Exception as e:
        logger.error(f"Error loading abacus page: {str(e)}")
        return render_template('abacus.html', settings={})


@app.route('/stats')
@login_required
def stats():
    """Statistics page."""
    try:
        overall_stats = stats_manager.get_overall_stats()
        recent_sessions = stats_manager.get_recent_sessions(10)
        progress_by_difficulty = stats_manager.get_progress_by_difficulty()
        settings = settings_manager.get_settings()
        
        return render_template('stats.html',
                             overall_stats=overall_stats,
                             recent_sessions=recent_sessions,
                             progress_by_difficulty=progress_by_difficulty,
                             settings=settings)
    except Exception as e:
        logger.error(f"Error loading stats page: {str(e)}")
        return render_template('stats.html', 
                             overall_stats={},
                             recent_sessions=[],
                             progress_by_difficulty={},
                             settings={})


@app.route('/api/start-session', methods=['POST'])
@login_required
def start_session():
    """Start a new training session."""
    try:
        data = request.get_json()
        
        # Validate input
        required_fields = ['session_type', 'difficulty_level', 'exercise_count']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing field: {field}'}), 400
        
        session_type = data['session_type']
        difficulty_level = int(data['difficulty_level'])
        exercise_count = int(data['exercise_count'])
        is_speed_mode = data.get('is_speed_mode', False)
        time_limit = data.get('time_limit')
        
        # Validate difficulty level
        if not 1 <= difficulty_level <= 5:
            return jsonify({'error': 'Invalid difficulty level'}), 400
        
        # Create session
        session_id = session_manager.create_session(
            session_type=session_type,
            difficulty_level=difficulty_level,
            exercise_count=exercise_count,
            is_speed_mode=is_speed_mode,
            time_limit=time_limit
        )
        
        # Store session ID in Flask session
        session['current_session_id'] = session_id
        
        # Generate exercises
        exercise_type = ExerciseType(session_type)
        exercises = generator.generate_exercise_set(
            exercise_type=exercise_type,
            difficulty_level=difficulty_level,
            count=exercise_count
        )
        
        # Store first exercise
        if exercises:
            first_exercise = exercises[0]
            exercise_record_id = exercise_manager.create_exercise(
                session_id=session_id,
                exercise_type=first_exercise['exercise_type'],
                expression=first_exercise['expression'],
                correct_answer=first_exercise['correct_answer']
            )
            
            # Add exercise info to session
            first_exercise['exercise_id'] = exercise_record_id
        
        logger.info(f"Started session {session_id} for user {session['user_id']}")
        
        return jsonify({
            'success': True,
            'session_id': session_id,
            'exercise': first_exercise,
            'time_limit': speed_manager.get_time_limit(difficulty_level, time_limit) if is_speed_mode else None
        })
        
    except ValueError as e:
        return jsonify({'error': f'Invalid input: {str(e)}'}), 400
    except Exception as e:
        logger.error(f"Error starting session: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500


@app.route('/api/next-exercise', methods=['POST'])
@login_required
def next_exercise():
    """Get next exercise in current session."""
    try:
        if 'current_session_id' not in session:
            return jsonify({'error': 'No active session'}), 400
        
        session_id = session['current_session_id']
        session_data = session_manager.get_session(session_id)
        
        if not session_data:
            return jsonify({'error': 'Session not found'}), 404
        
        # Get exercises from current session
        exercises = exercise_manager.get_session_exercises(session_id)
        answered_count = len(exercises)
        total_exercises = session_data['total_exercises']
        
        if answered_count >= total_exercises:
            return jsonify({'error': 'Session completed'}), 400
        
        # Generate new exercise
        exercise_type = ExerciseType(session_data['session_type'])
        new_exercise = generator.generate_exercise(
            exercise_type=exercise_type,
            difficulty_level=session_data['difficulty_level']
        )
        
        # Create exercise record
        exercise_record_id = exercise_manager.create_exercise(
            session_id=session_id,
            exercise_type=new_exercise['exercise_type'],
            expression=new_exercise['expression'],
            correct_answer=new_exercise['correct_answer']
        )
        
        new_exercise['exercise_id'] = exercise_record_id
        
        return jsonify({
            'success': True,
            'exercise': new_exercise,
            'progress': {
                'current': answered_count + 1,
                'total': total_exercises
            },
            'time_limit': speed_manager.get_time_limit(
                session_data['difficulty_level'], 
                session_data['time_limit']
            ) if session_data['is_speed_mode'] else None
        })
        
    except Exception as e:
        logger.error(f"Error getting next exercise: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500


@app.route('/api/check-answer', methods=['POST'])
@login_required
def check_answer():
    """Check user's answer and update session."""
    try:
        data = request.get_json()
        
        required_fields = ['exercise_id', 'user_answer', 'time_taken']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing field: {field}'}), 400
        
        exercise_id = data['exercise_id']
        user_answer = data['user_answer']
        time_taken = float(data['time_taken'])
        
        # Check answer
        is_correct, message = answer_checker.check_answer(
            user_answer, 
            exercise_manager.get_exercise_correct_answer(exercise_id)  # Get correct answer from DB
        )
        
        # Update exercise record
        answer_correct = exercise_manager.check_answer(
            exercise_id, user_answer, time_taken
        )
        
        # Get session data for speed training
        session_data = {}
        if 'current_session_id' in session:
            session_data = session_manager.get_session(session['current_session_id'])
        
        # Generate feedback
        feedback = {
            'correct': answer_correct,
            'message': message,
            'time_taken': time_taken
        }
        
        # Add speed training feedback if applicable
        if session_data and session_data.get('is_speed_mode'):
            time_limit = speed_manager.get_time_limit(
                session_data['difficulty_level'],
                session_data['time_limit']
            )
            speed_feedback = speed_manager.generate_speed_feedback(
                time_taken, time_limit, answer_correct
            )
            feedback.update(speed_feedback)
        
        # Update session stats if we have current session
        if 'current_session_id' in session:
            exercises = exercise_manager.get_session_exercises(session['current_session_id'])
            correct_count = sum(1 for ex in exercises if ex['is_correct'])
            session_manager.update_session(
                session['current_session_id'],
                correct_answers=correct_count
            )
        
        logger.info(f"Answer checked for exercise {exercise_id}: {'correct' if answer_correct else 'incorrect'}")
        
        return jsonify({
            'success': True,
            'feedback': feedback
        })
        
    except ValueError as e:
        return jsonify({'error': f'Invalid input: {str(e)}'}), 400
    except Exception as e:
        logger.error(f"Error checking answer: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500


@app.route('/api/complete-session', methods=['POST'])
@login_required
def complete_session():
    """Complete current session and calculate final statistics."""
    try:
        if 'current_session_id' not in session:
            return jsonify({'error': 'No active session'}), 400
        
        session_id = session['current_session_id']
        exercises = exercise_manager.get_session_exercises(session_id)
        
        if not exercises:
            return jsonify({'error': 'No exercises in session'}), 400
        
        # Calculate final statistics
        correct_count = sum(1 for ex in exercises if ex['is_correct'])
        total_count = len(exercises)
        times = [ex['time_taken'] for ex in exercises if ex['time_taken']]
        avg_time = sum(times) / len(times) if times else 0
        
        # Complete session
        session_manager.complete_session(session_id, correct_count, avg_time)
        
        # Calculate performance metrics
        performance = stats_calculator.calculate_session_performance(exercises)
        score = answer_checker.calculate_score(exercises)
        
        # Generate insights
        current_level = session_manager.get_session(session_id)['difficulty_level']
        insights = stats_calculator.generate_performance_insights(exercises, current_level)
        
        # Recommended next level
        next_level = stats_calculator.get_recommended_next_level({
            'accuracy': performance.get('accuracy', 0),
            'average_time': performance.get('average_time', 0),
            'current_level': current_level
        })
        
        # Clear current session
        session.pop('current_session_id', None)
        
        logger.info(f"Completed session {session_id} with {correct_count}/{total_count} correct answers")
        
        return jsonify({
            'success': True,
            'final_stats': {
                'correct_answers': correct_count,
                'total_answers': total_count,
                'accuracy': performance.get('accuracy', 0),
                'average_time': performance.get('average_time', 0),
                'score': score,
                'insights': insights,
                'recommended_next_level': next_level
            }
        })
        
    except Exception as e:
        logger.error(f"Error completing session: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500


@app.route('/api/stats', methods=['GET'])
@login_required
def get_stats():
    """Get user statistics."""
    try:
        overall_stats = stats_manager.get_overall_stats()
        progress_by_difficulty = stats_manager.get_progress_by_difficulty()
        
        return jsonify({
            'success': True,
            'overall_stats': overall_stats,
            'progress_by_difficulty': progress_by_difficulty
        })
        
    except Exception as e:
        logger.error(f"Error getting stats: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500


@app.route('/api/history', methods=['GET'])
@login_required
def get_history():
    """Get training history."""
    try:
        limit = request.args.get('limit', 10, type=int)
        sessions = stats_manager.get_recent_sessions(limit)
        
        return jsonify({
            'success': True,
            'sessions': sessions
        })
        
    except Exception as e:
        logger.error(f"Error getting history: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500


@app.route('/api/settings', methods=['GET'])
@login_required
def get_settings():
    """Get user settings."""
    try:
        settings = settings_manager.get_settings()
        return jsonify({
            'success': True,
            'settings': settings
        })
    except Exception as e:
        logger.error(f"Error getting settings: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500


@app.route('/api/settings', methods=['POST'])
@login_required
def update_settings():
    """Update user settings."""
    try:
        data = request.get_json()
        
        # Validate and update settings
        settings_to_update = {}
        if 'theme' in data and data['theme'] in ['light', 'dark']:
            settings_to_update['theme'] = data['theme']
        if 'default_exercise_count' in data:
            count = int(data['default_exercise_count'])
            if 1 <= count <= 50:
                settings_to_update['default_exercise_count'] = count
        if 'default_difficulty_level' in data:
            level = int(data['default_difficulty_level'])
            if 1 <= level <= 5:
                settings_to_update['default_difficulty_level'] = level
        if 'sound_enabled' in data:
            settings_to_update['sound_enabled'] = bool(data['sound_enabled'])
        
        if settings_to_update:
            settings_manager.update_settings(**settings_to_update)
        
        return jsonify({
            'success': True,
            'message': 'Settings updated successfully'
        })
        
    except ValueError as e:
        return jsonify({'error': f'Invalid input: {str(e)}'}), 400
    except Exception as e:
        logger.error(f"Error updating settings: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500


@app.route('/api/difficulty-info/<int:level>', methods=['GET'])
@login_required
def get_difficulty_info(level):
    """Get information about a specific difficulty level."""
    try:
        if not 1 <= level <= 5:
            return jsonify({'error': 'Invalid difficulty level'}), 400
        
        info = generator.get_difficulty_info(level)
        return jsonify({
            'success': True,
            'difficulty_info': info
        })
        
    except Exception as e:
        logger.error(f"Error getting difficulty info: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500


@app.errorhandler(404)
def not_found_error(error):
    """Handle 404 errors."""
    return jsonify({'error': 'Not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    logger.error(f"Internal server error: {str(error)}")
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    print("Starting Soroban Mental Arithmetic Training Application...")
    print("Database initialized and ready")
    print("Flask application running on http://localhost:5000")
    print("Visit http://localhost:5000 to start training!")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
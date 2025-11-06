"""
Core logic for Soroban mental arithmetic application.
Handles exercise generation, answer checking, and statistics calculation.
"""

import random
import time
import math
from typing import Dict, List, Tuple, Optional
from enum import Enum


class ExerciseType(Enum):
    """Types of arithmetic exercises."""
    ADDITION = "addition"
    SUBTRACTION = "subtraction"
    MULTIPLICATION = "multiplication"
    MIXED = "mixed"


class DifficultyLevel(Enum):
    """Difficulty levels for exercises."""
    LEVEL_1 = 1  # Single digit numbers
    LEVEL_2 = 2  # Two digit numbers
    LEVEL_3 = 3  # Three digit numbers
    LEVEL_4 = 4  # Four digit numbers
    LEVEL_5 = 5  # Five+ digit numbers


class ExerciseGenerator:
    """Generates mathematical exercises for Soroban training."""
    
    def __init__(self):
        """Initialize exercise generator."""
        self.operators = {
            ExerciseType.ADDITION: '+',
            ExerciseType.SUBTRACTION: '-',
            ExerciseType.MULTIPLICATION: '*'
        }
    
    def generate_exercise(self, exercise_type: ExerciseType,
                         difficulty_level: int, operation: str = None) -> Dict:
        """Generate a step-by-step mathematical exercise for Soroban training."""
        if exercise_type == ExerciseType.MIXED:
            exercise_type = random.choice([
                ExerciseType.ADDITION,
                ExerciseType.SUBTRACTION,
                ExerciseType.MULTIPLICATION
            ])
        
        if operation and operation in ['+', '-', '*']:
            exercise_type = self._get_type_from_operator(operation)
        
        # Generate step-by-step number chain
        numbers_chain = self._generate_numbers_chain(difficulty_level, exercise_type)
        operator = self.operators[exercise_type]
        
        # Calculate correct answer
        correct_answer = self._calculate_chain_answer(numbers_chain, operator)
        
        # Format step-by-step expression
        expression = self._format_chain_expression(numbers_chain, operator)
        
        return {
            'expression': expression,
            'numbers_chain': numbers_chain,
            'operator': operator,
            'correct_answer': str(correct_answer),
            'exercise_type': exercise_type.value,
            'steps_count': len(numbers_chain)
        }
    
    def _get_type_from_operator(self, operator: str) -> ExerciseType:
        """Get exercise type from operator."""
        mapping = {
            '+': ExerciseType.ADDITION,
            '-': ExerciseType.SUBTRACTION,
            '*': ExerciseType.MULTIPLICATION
        }
        return mapping.get(operator, ExerciseType.ADDITION)
    
    def _generate_numbers_chain(self, difficulty_level: int, 
                               exercise_type: ExerciseType) -> List[int]:
        """Generate a chain of numbers for step-by-step calculation."""
        # Number of steps varies by difficulty and type
        if exercise_type == ExerciseType.MULTIPLICATION:
            # Multiplication typically has fewer steps
            num_steps = random.randint(2, 3)
        else:
            # Addition/Subtraction can have more steps
            num_steps = random.randint(3, 5)
        
        # Get appropriate number range
        level = DifficultyLevel(difficulty_level)
        
        # Generate chain of numbers
        chain = []
        for _ in range(num_steps):
            if level == DifficultyLevel.LEVEL_1:
                num = random.randint(1, 9)
            elif level == DifficultyLevel.LEVEL_2:
                num = random.randint(10, 99)
            elif level == DifficultyLevel.LEVEL_3:
                num = random.randint(100, 999)
            elif level == DifficultyLevel.LEVEL_4:
                num = random.randint(1000, 9999)
            else:  # LEVEL_5 and above
                num = random.randint(10000, 99999)
            
            # For subtraction, avoid negative results when possible
            if exercise_type == ExerciseType.SUBTRACTION and chain:
                running_total = self._calculate_chain_answer(chain[:len(chain)], '-')
                if running_total < 1:
                    num = 1  # Ensure we don't get negative results
                elif running_total < num:
                    num = random.randint(1, running_total)
            
            chain.append(num)
        
        return chain
    
    def _calculate_chain_answer(self, numbers_chain: List[int], operator: str) -> int:
        """Calculate the final answer for a number chain."""
        if not numbers_chain:
            return 0
        
        result = numbers_chain[0]
        for num in numbers_chain[1:]:
            if operator == '+':
                result += num
            elif operator == '-':
                result -= num
            elif operator == '*':
                result *= num
        
        return result
    
    def _format_chain_expression(self, numbers_chain: List[int], operator: str) -> str:
        """Format the number chain as a step-by-step expression."""
        expression_parts = []
        
        for i, num in enumerate(numbers_chain):
            if i == 0:
                expression_parts.append(str(num))
            else:
                expression_parts.append(f"{operator} {num}")
        
        return " -> ".join(expression_parts)
    
    # Legacy methods for backward compatibility
    def _generate_numbers(self, difficulty_level: int, 
                         exercise_type: ExerciseType) -> Tuple[int, int]:
        """Legacy method - generates two numbers (backward compatibility)."""
        level = DifficultyLevel(difficulty_level)
        
        if level == DifficultyLevel.LEVEL_1:
            return self._generate_single_digit()
        elif level == DifficultyLevel.LEVEL_2:
            return self._generate_double_digit()
        elif level == DifficultyLevel.LEVEL_3:
            return self._generate_triple_digit()
        elif level == DifficultyLevel.LEVEL_4:
            return self._generate_quad_digit()
        else:  # LEVEL_5 and above
            return self._generate_multi_digit()
    
    def _generate_single_digit(self) -> Tuple[int, int]:
        """Generate single-digit numbers (0-9)."""
        # For subtraction, ensure positive results
        num1 = random.randint(0, 9)
        num2 = random.randint(0, 9)
        return num1, num2
    
    def _generate_double_digit(self) -> Tuple[int, int]:
        """Generate two-digit numbers (10-99)."""
        num1 = random.randint(10, 99)
        num2 = random.randint(10, 99)
        return num1, num2
    
    def _generate_triple_digit(self) -> Tuple[int, int]:
        """Generate three-digit numbers (100-999)."""
        num1 = random.randint(100, 999)
        num2 = random.randint(100, 999)
        return num1, num2
    
    def _generate_quad_digit(self) -> Tuple[int, int]:
        """Generate four-digit numbers (1000-9999)."""
        num1 = random.randint(1000, 9999)
        num2 = random.randint(1000, 9999)
        return num1, num2
    
    def _generate_multi_digit(self) -> Tuple[int, int]:
        """Generate five+ digit numbers (10000+)."""
        num1 = random.randint(10000, 99999)
        num2 = random.randint(10000, 99999)
        return num1, num2
    
    def _calculate_answer(self, num1: int, num2: int, operator: str) -> float:
        """Calculate the correct answer for an expression."""
        if operator == '+':
            return num1 + num2
        elif operator == '-':
            return num1 - num2
        elif operator == '*':
            return num1 * num2
        else:
            raise ValueError(f"Unknown operator: {operator}")
    
    def generate_exercise_set(self, exercise_type: ExerciseType,
                             difficulty_level: int, count: int,
                             operations: List[str] = None) -> List[Dict]:
        """Generate a set of exercises."""
        exercises = []
        used_expressions = set()
        
        for _ in range(count):
            # Try to generate unique exercise
            max_attempts = 10
            for _ in range(max_attempts):
                exercise = self.generate_exercise(
                    exercise_type, difficulty_level,
                    operation=(random.choice(operations) if operations else None)
                )
                expr = exercise['expression']
                
                if expr not in used_expressions:
                    used_expressions.add(expr)
                    exercises.append(exercise)
                    break
        
        return exercises
    
    def get_difficulty_info(self, level: int) -> Dict:
        """Get information about difficulty level."""
        info = {
            1: {
                'name': 'Однозначные числа',
                'description': 'Однозначные числа (0-9)',
                'number_range': '0-9',
                'examples': ['3 + 4 + 5', '8 - 2 - 3', '3 * 4 * 2']
            },
            2: {
                'name': 'Двузначные числа',
                'description': 'Двузначные числа (10-99)',
                'number_range': '10-99',
                'examples': ['23 + 45 + 34', '87 - 34 - 21', '12 * 8 * 3']
            },
            3: {
                'name': 'Трёхзначные числа',
                'description': 'Трёхзначные числа (100-999)',
                'number_range': '100-999',
                'examples': ['234 + 567 + 189', '890 - 123 - 234', '45 * 23 * 2']
            },
            4: {
                'name': 'Четырёхзначные числа',
                'description': 'Четырёхзначные числа (1000-9999)',
                'number_range': '1000-9999',
                'examples': ['1234 + 5678 + 2345', '9876 - 4321 - 1234', '67 * 89 * 2']
            },
            5: {
                'name': 'Пятизначные+ числа',
                'description': 'Пятизначные числа и более',
                'number_range': '10000+',
                'examples': ['12345 + 67890 + 23456', '98765 - 12345 - 23456', '123 * 456 * 3']
            }
        }
        return info.get(level, info[1])


class AnswerChecker:
    """Handles answer checking and validation."""
    
    @staticmethod
    def check_answer(user_answer: str, correct_answer: str) -> Tuple[bool, str]:
        """Check if user's answer is correct."""
        try:
            # Clean inputs
            user_answer = user_answer.strip()
            correct_answer = correct_answer.strip()
            
            # Handle empty answers
            if not user_answer:
                return False, "Ответ пуст"
            
            # Convert to numbers for comparison
            try:
                user_num = float(user_answer)
                correct_num = float(correct_answer)
                
                # Check for exact match or small floating point differences
                if abs(user_num - correct_num) < 0.0001:
                    return True, "Правильно!"
                else:
                    return False, f"Неправильно. Правильный ответ: {correct_answer}"
            
            except ValueError:
                # Fallback to string comparison
                if user_answer == correct_answer:
                    return True, "Правильно!"
                else:
                    return False, f"Неправильно. Правильный ответ: {correct_answer}"
        
        except Exception as e:
            return False, f"Ошибка проверки ответа: {str(e)}"
    
    @staticmethod
    def validate_answer_format(answer: str) -> Tuple[bool, str]:
        """Validate answer format."""
        if not answer or not answer.strip():
            return False, "Ответ не может быть пустым"
        
        answer = answer.strip()
        
        # Check for valid number format (allowing negative numbers and decimals)
        try:
            float(answer)
            return True, "Допустимый формат"
        except ValueError:
            # Allow some basic mathematical notation
            allowed_chars = set('0123456789.-+')
            if all(c in allowed_chars for c in answer):
                return True, "Допустимый формат"
            else:
                return False, "Неверные символы в ответе"
    
    @staticmethod
    def calculate_score(exercises: List[Dict]) -> Dict:
        """Calculate performance score from exercises."""
        if not exercises:
            return {'score': 0, 'percentage': 0, 'grade': 'N/A'}
        
        correct = sum(1 for ex in exercises if ex.get('is_correct', False))
        total = len(exercises)
        percentage = (correct / total) * 100 if total > 0 else 0
        
        # Assign grades
        if percentage >= 95:
            grade = 'A+'
        elif percentage >= 90:
            grade = 'A'
        elif percentage >= 80:
            grade = 'B'
        elif percentage >= 70:
            grade = 'C'
        elif percentage >= 60:
            grade = 'D'
        else:
            grade = 'F'
        
        return {
            'score': correct,
            'total': total,
            'percentage': round(percentage, 2),
            'grade': grade
        }


class StatsCalculator:
    """Calculates detailed statistics and performance metrics."""
    
    @staticmethod
    def calculate_session_performance(exercises: List[Dict]) -> Dict:
        """Calculate performance metrics for a session."""
        if not exercises:
            return {}
        
        correct_count = sum(1 for ex in exercises if ex.get('is_correct', False))
        total_count = len(exercises)
        accuracy = (correct_count / total_count) * 100
        
        # Calculate timing statistics
        times = [ex.get('time_taken', 0) for ex in exercises if ex.get('time_taken')]
        avg_time = sum(times) / len(times) if times else 0
        min_time = min(times) if times else 0
        max_time = max(times) if times else 0
        
        # Calculate improvement trends
        first_half = exercises[:len(exercises)//2]
        second_half = exercises[len(exercises)//2:]
        
        first_half_accuracy = sum(1 for ex in first_half if ex.get('is_correct', False)) / len(first_half) * 100 if first_half else 0
        second_half_accuracy = sum(1 for ex in second_half if ex.get('is_correct', False)) / len(second_half) * 100 if second_half else 0
        
        improvement = second_half_accuracy - first_half_accuracy
        
        return {
            'total_exercises': total_count,
            'correct_answers': correct_count,
            'accuracy': round(accuracy, 2),
            'average_time': round(avg_time, 2),
            'min_time': round(min_time, 2),
            'max_time': round(max_time, 2),
            'improvement': round(improvement, 2),
            'speed_category': StatsCalculator._get_speed_category(avg_time)
        }
    
    @staticmethod
    def _get_speed_category(average_time: float) -> str:
        """Categorize speed performance."""
        if average_time < 2:
            return 'Молниеносно'
        elif average_time < 5:
            return 'Быстро'
        elif average_time < 10:
            return 'Хорошо'
        elif average_time < 20:
            return 'Умеренно'
        else:
            return 'Нужна практика'
    
    @staticmethod
    def calculate_difficulty_progression(sessions: List[Dict]) -> Dict:
        """Calculate progression across difficulty levels."""
        level_stats = {}
        
        for session in sessions:
            level = session.get('difficulty_level', 1)
            if level not in level_stats:
                level_stats[level] = {
                    'sessions': 0,
                    'total_accuracy': 0,
                    'total_time': 0,
                    'exercise_count': 0
                }
            
            stats = level_stats[level]
            stats['sessions'] += 1
            stats['total_accuracy'] += session.get('accuracy', 0)
            stats['total_time'] += session.get('average_time', 0)
            stats['exercise_count'] += session.get('total_exercises', 0)
        
        # Calculate averages
        for level, stats in level_stats.items():
            if stats['sessions'] > 0:
                stats['average_accuracy'] = round(stats['total_accuracy'] / stats['sessions'], 2)
                stats['average_time'] = round(stats['total_time'] / stats['sessions'], 2)
        
        return level_stats
    
    @staticmethod
    def generate_performance_insights(exercises: List[Dict], 
                                    user_level: int) -> List[str]:
        """Generate personalized performance insights."""
        insights = []
        
        if not exercises:
            return ["Начните практиковаться, чтобы увидеть результаты!"]
        
        # Accuracy insights
        correct_count = sum(1 for ex in exercises if ex.get('is_correct', False))
        accuracy = correct_count / len(exercises) * 100
        
        if accuracy >= 90:
            insights.append("🎉 Отличная точность! Вы осваиваете этот навык!")
        elif accuracy >= 70:
            insights.append("👍 Хороший прогресс! Продолжайте практиковаться.")
        else:
            insights.append("💪 Нужно больше практики. Не сдавайтесь!")
        
        # Speed insights
        times = [ex.get('time_taken', 0) for ex in exercises if ex.get('time_taken')]
        avg_time = sum(times) / len(times) if times else 0
        
        if avg_time < 3:
            insights.append("⚡ Невероятная скорость! Вы чемпион ментальной арифметики!")
        elif avg_time < 8:
            insights.append("🚀 Хорошая скорость! Ваши навыки ментального счёта развиваются.")
        else:
            insights.append("⏰ Сосредоточьтесь на скорости, сохраняя точность.")
        
        # Difficulty progression
        if user_level < 5:
            next_level = user_level + 1
            if accuracy >= 80:
                insights.append(f"🎯 Готовы перейти на Уровень {next_level}!")
            else:
                insights.append(f"🎯 Попрактикуйтесь на Уровне {user_level} больше.")
        
        # Exercise type recommendations
        exercise_types = {}
        for ex in exercises:
            ex_type = ex.get('exercise_type', 'addition')
            if ex_type not in exercise_types:
                exercise_types[ex_type] = {'correct': 0, 'total': 0}
            exercise_types[ex_type]['total'] += 1
            if ex.get('is_correct', False):
                exercise_types[ex_type]['correct'] += 1
        
        for ex_type, stats in exercise_types.items():
            type_accuracy = stats['correct'] / stats['total'] * 100 if stats['total'] > 0 else 0
            if type_accuracy < 60:
                type_name = ex_type.capitalize()
                type_names = {
                    'addition': 'сложения',
                    'subtraction': 'вычитания', 
                    'multiplication': 'умножения'
                }
                russian_name = type_names.get(ex_type, type_name)
                insights.append(f"📝 Больше упражнений на {russian_name}.")
        
        return insights
    
    @staticmethod
    def get_recommended_next_level(current_performance: Dict) -> Optional[int]:
        """Recommend next difficulty level based on current performance."""
        accuracy = current_performance.get('accuracy', 0)
        average_time = current_performance.get('average_time', 0)
        current_level = current_performance.get('current_level', 1)
        
        # High accuracy and reasonable speed = advance
        if accuracy >= 85 and average_time < 15 and current_level < 5:
            return current_level + 1
        
        # Very high performance = advance even faster
        if accuracy >= 95 and average_time < 8 and current_level < 5:
            return current_level + 1
        
        # Lower performance = stay or regress
        if accuracy < 60:
            return max(1, current_level - 1) if current_level > 1 else 1
        
        # Moderate performance = stay at current level
        return current_level


class SpeedTrainingManager:
    """Manages speed training mode with timers and pressure."""
    
    def __init__(self):
        """Initialize speed training manager."""
        self.default_time_limits = {
            1: 8,   # 8 seconds for level 1
            2: 12,  # 12 seconds for level 2
            3: 18,  # 18 seconds for level 3
            4: 25,  # 25 seconds for level 4
            5: 35   # 35 seconds for level 5
        }
    
    def get_time_limit(self, difficulty_level: int, custom_limit: int = None) -> int:
        """Get appropriate time limit for difficulty level."""
        if custom_limit:
            return custom_limit
        return self.default_time_limits.get(difficulty_level, 10)
    
    def calculate_score_multiplier(self, time_used: float, time_limit: float) -> float:
        """Calculate score multiplier based on speed."""
        if time_used >= time_limit:
            return 0.5  # Penalty for overtime
        
        speed_ratio = time_limit / time_used
        if speed_ratio >= 2:
            return 2.0  # Bonus for very fast completion
        elif speed_ratio >= 1.5:
            return 1.5
        elif speed_ratio >= 1.2:
            return 1.2
        else:
            return 1.0
    
    def generate_speed_feedback(self, time_used: float, time_limit: float, 
                              is_correct: bool) -> Dict:
        """Generate feedback for speed training."""
        speed_ratio = time_limit / time_used if time_used > 0 else 0
        
        if not is_correct:
            feedback = "⏰ Время вышло! Сосредоточьтесь сначала на точности."
            rating = "❌"
        elif speed_ratio >= 2:
            feedback = "⚡ Молниеносно! Превосходно!"
            rating = "⭐⭐⭐"
        elif speed_ratio >= 1.5:
            feedback = "🚀 Отличная скорость!"
            rating = "⭐⭐"
        elif speed_ratio >= 1.2:
            feedback = "👍 Хороший темп!"
            rating = "⭐"
        else:
            feedback = "💪 Постарайтесь быть быстрее в следующий раз."
            rating = "⚡"
        
        return {
            'feedback': feedback,
            'rating': rating,
            'speed_ratio': round(speed_ratio, 2),
            'time_used': round(time_used, 2),
            'time_limit': time_limit
        }
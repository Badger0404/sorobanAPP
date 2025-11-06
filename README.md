# Soroban Mental Arithmetic Training Application

A comprehensive web application for training mental arithmetic using the ancient Japanese Soroban (abacus) method. Built with Flask, this application provides interactive exercises, progress tracking, and educational content to improve calculation speed and accuracy.

## 🌟 Features

### Training Modes
- **Addition Training**: Systematic practice from single digits to large numbers
- **Subtraction Training**: Progressive difficulty with varied exercises
- **Multiplication Training**: Master multiplication tables and complex calculations
- **Mixed Operations**: Challenge yourself with random combinations of operations
- **Speed Training Mode**: Timed exercises with pressure and scoring system

### Difficulty Levels
- **Level 1**: Single digit numbers (0-9) - Perfect for beginners
- **Level 2**: Two digit numbers (10-99) - Building confidence
- **Level 3**: Three digit numbers (100-999) - Intermediate challenge
- **Level 4**: Four digit numbers (1000-9999) - Advanced practice
- **Level 5**: Five+ digit numbers (10000+) - Expert level

### Educational Components
- **Interactive Abacus Visualization**: Learn the Soroban method with visual aid
- **Step-by-step Guides**: Detailed explanations of abacus operations
- **Mental Calculation Tips**: Beginner to advanced techniques
- **Practice Examples**: Interactive demonstrations

### Progress Tracking
- **Detailed Statistics**: Accuracy rates, completion times, session history
- **Performance Insights**: Personalized recommendations and improvements
- **Progress Charts**: Visual representation of learning progress
- **Achievement System**: Milestones and achievements to motivate practice
- **Data Export**: Download your training data in JSON format

### User Experience
- **Responsive Design**: Works on desktop, tablet, and mobile devices
- **Dark/Light Theme**: Customizable interface themes
- **Real-time Feedback**: Instant answer validation and explanations
- **Session Management**: Continue where you left off
- **Keyboard Shortcuts**: Efficient navigation and interaction

## 📋 Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Modern web browser (Chrome, Firefox, Safari, Edge)

## 🚀 Installation

1. **Clone or download the project**
   ```bash
   # If using git
   git clone <repository-url>
   cd soroban_app
   
   # Or extract the downloaded project folder
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment**
   ```bash
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Run the application**
   ```bash
   python app.py
   ```

6. **Access the application**
   Open your web browser and go to: `http://localhost:5000`

## 📁 Project Structure

```
soroban_app/
├── app.py                 # Main Flask application
├── models.py              # Database models and operations
├── logic.py               # Core business logic
├── utils.py               # Utility functions
├── requirements.txt       # Python dependencies
├── templates/             # HTML templates
│   ├── base.html         # Base template with common layout
│   ├── index.html        # Home page
│   ├── training.html     # Training interface
│   ├── stats.html        # Statistics and progress
│   └── abacus.html       # Abacus learning module
├── static/               # Static files (CSS, JS, images)
├── soroban.db           # SQLite database (created automatically)
└── venv/                # Virtual environment (not included in git)
```

## 🎯 Usage Guide

### Getting Started
1. **Visit the home page** to see your progress overview
2. **Choose a training mode** from the main options
3. **Select difficulty level** appropriate for your skill level
4. **Start training** and solve exercises in real-time
5. **Track your progress** in the statistics section

### Training Modes

#### Regular Training
- Choose operation type (addition, subtraction, multiplication, or mixed)
- Select difficulty level (1-5)
- Set number of exercises (5, 10, 15, 20, or 25)
- Answer questions at your own pace

#### Speed Training
- Same as regular training but with time limits
- Time limits: Level 1 (8s), Level 2 (12s), Level 3 (18s), Level 4 (25s), Level 5 (35s)
- Get speed-based feedback and scoring
- Encourages quick mental calculations

### Abacus Learning
1. **Visual Overview**: Understand the Soroban structure
2. **Practice Numbers**: Learn to represent digits visually
3. **Step-by-step Examples**: Watch calculations being performed
4. **Interactive Practice**: Try examples yourself

### Statistics Tracking
- **Overall Performance**: Total sessions, accuracy, average time
- **Progress by Level**: Performance breakdown by difficulty
- **Session History**: Detailed log of all training sessions
- **Performance Insights**: AI-generated recommendations
- **Data Export**: Download your progress data

## 🔧 API Documentation

### Authentication
All API endpoints require a session-based authentication system (handled automatically by the web interface).

### Endpoints

#### Training Session Management
- `POST /api/start-session` - Start new training session
- `POST /api/next-exercise` - Get next exercise in current session
- `POST /api/check-answer` - Submit answer for current exercise
- `POST /api/complete-session` - Finish training session

#### Statistics and Data
- `GET /api/stats` - Get overall user statistics
- `GET /api/history` - Get training session history
- `GET /api/settings` - Get user settings
- `POST /api/settings` - Update user settings
- `GET /api/difficulty-info/<level>` - Get difficulty level information

### Request/Response Examples

#### Start Training Session
```json
// Request
{
  "session_type": "addition",
  "difficulty_level": 2,
  "exercise_count": 10,
  "is_speed_mode": false
}

// Response
{
  "success": true,
  "session_id": 123,
  "exercise": {
    "expression": "25 + 37",
    "correct_answer": "62",
    "exercise_id": 456
  }
}
```

#### Submit Answer
```json
// Request
{
  "exercise_id": 456,
  "user_answer": "62",
  "time_taken": 5.3
}

// Response
{
  "success": true,
  "feedback": {
    "correct": true,
    "message": "Correct!",
    "time_taken": 5.3
  }
}
```

## 🚀 Deployment

### Development Deployment
For testing and development, simply run:
```bash
python app.py
```

### Production Deployment

#### Using Gunicorn (Recommended)
1. **Install Gunicorn**
   ```bash
   pip install gunicorn
   ```

2. **Run with Gunicorn**
   ```bash
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```

#### Using Docker (Optional)
1. **Create Dockerfile**
   ```dockerfile
   FROM python:3.9-slim
   
   WORKDIR /app
   COPY requirements.txt .
   RUN pip install -r requirements.txt
   
   COPY . .
   
   EXPOSE 5000
   CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
   ```

2. **Build and run**
   ```bash
   docker build -t soroban-app .
   docker run -p 5000:5000 soroban-app
   ```

#### Environment Variables
- `FLASK_ENV`: Set to 'production' for production mode
- `SECRET_KEY`: Change the secret key for sessions

### Database Backup
The application uses SQLite. Backup your database:
```bash
cp soroban.db soroban_backup_$(date +%Y%m%d).db
```

## 🎓 Educational Methodology

### Soroban Method
The application teaches the traditional Japanese abacus method:
- **Visual Representation**: Interactive abacus with beads
- **Mental Calculation**: Train your brain to perform calculations mentally
- **Progressive Difficulty**: Start simple, advance gradually
- **Speed Training**: Develop rapid calculation skills

### Learning Progression
1. **Foundation**: Learn abacus basics and number representation
2. **Basic Operations**: Master single-digit calculations
3. **Intermediate**: Multi-digit operations and mental visualization
4. **Advanced**: Complex calculations and speed challenges
5. **Expert**: Large numbers and rapid-fire exercises

## 🔍 Troubleshooting

### Common Issues

#### Database Errors
- **Problem**: SQLite database errors
- **Solution**: Delete `soroban.db` and restart the application

#### Module Import Errors
- **Problem**: "No module named 'flask'"
- **Solution**: Ensure virtual environment is activated and requirements are installed

#### Port Already in Use
- **Problem**: "Port 5000 is already in use"
- **Solution**: Use a different port: `python app.py --port 5001`

#### Template Rendering Errors
- **Problem**: HTML template errors
- **Solution**: Check template syntax and file paths

### Getting Help
1. Check the application logs for error messages
2. Ensure all dependencies are properly installed
3. Verify Python version compatibility (3.8+)
4. Check file permissions for database operations

## 🤝 Contributing

### Development Setup
1. Fork the repository
2. Create a virtual environment
3. Install dependencies: `pip install -r requirements.txt`
4. Make your changes
5. Test thoroughly before submitting

### Code Style
- Follow PEP 8 guidelines
- Add docstrings to all functions
- Use type hints where appropriate
- Write descriptive commit messages

### Testing
- Test all new features thoroughly
- Verify database operations work correctly
- Test on different browsers and devices
- Check responsive design functionality

## 📄 License

This project is open source. Feel free to use, modify, and distribute according to your needs.

## 🙏 Acknowledgments

- **Soroban Method**: Based on traditional Japanese mental arithmetic techniques
- **Flask**: Web framework for the application backend
- **SQLite**: Lightweight database for data storage
- **Contributors**: Thanks to all who helped improve this application

## 📞 Support

For questions, issues, or suggestions:
1. Check the troubleshooting section
2. Review the API documentation
3. Examine the source code for implementation details
4. Create an issue or discussion thread

---

**Happy Learning! 🧮 Start your mental arithmetic journey today!**
import sqlite3
import os
from datetime import datetime, date, timedelta
from typing import List, Dict, Optional, Tuple

# Get the base directory (parent of db folder)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATABASE = os.path.join(BASE_DIR, 'database.db')

def get_db_connection():
    """Create database connection with row factory for dict-like access"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize database with schema"""
    schema_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Schema.sql')
    conn = get_db_connection()
    with open(schema_path, 'r') as f:
        conn.executescript(f.read())
    conn.commit()
    conn.close()

# ============= USER OPERATIONS =============

def get_user(user_id: int = 1) -> Optional[Dict]:
    """Get user by ID (defaults to single user)"""
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE user_id = ?', (user_id,)).fetchone()
    conn.close()
    return dict(user) if user else None

def create_user(username: str, email: str = None) -> int:
    """Create new user and return user_id"""
    conn = get_db_connection()
    cursor = conn.execute(
        'INSERT INTO users (username, email) VALUES (?, ?)',
        (username, email)
    )
    user_id = cursor.lastrowid
    
    # Initialize stats for new user
    conn.execute('INSERT INTO user_stats (user_id) VALUES (?)', (user_id,))
    conn.commit()
    conn.close()
    return user_id

# ============= PROBLEM OPERATIONS =============

def add_problem(title: str, topic: str, difficulty: str, 
                platform: str = None, problem_url: str = None, 
                tags: str = None) -> int:
    """Add new problem and return problem_id"""
    conn = get_db_connection()
    cursor = conn.execute(
        '''INSERT INTO problems (title, topic, difficulty, platform, problem_url, tags)
           VALUES (?, ?, ?, ?, ?, ?)''',
        (title, topic, difficulty, platform, problem_url, tags)
    )
    problem_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return problem_id

def get_problem(problem_id: int) -> Optional[Dict]:
    """Get problem by ID"""
    conn = get_db_connection()
    problem = conn.execute('SELECT * FROM problems WHERE problem_id = ?', (problem_id,)).fetchone()
    conn.close()
    return dict(problem) if problem else None

def get_all_problems() -> List[Dict]:
    """Get all problems"""
    conn = get_db_connection()
    problems = conn.execute('SELECT * FROM problems ORDER BY created_at DESC').fetchall()
    conn.close()
    return [dict(p) for p in problems]

def search_problems(topic: str = None, difficulty: str = None) -> List[Dict]:
    """Search problems by topic and/or difficulty"""
    conn = get_db_connection()
    query = 'SELECT * FROM problems WHERE 1=1'
    params = []
    
    if topic:
        query += ' AND topic = ?'
        params.append(topic)
    if difficulty:
        query += ' AND difficulty = ?'
        params.append(difficulty)
    
    query += ' ORDER BY created_at DESC'
    problems = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(p) for p in problems]

# ============= ATTEMPT OPERATIONS =============

def add_attempt(user_id: int, problem_id: int, result: str, 
                time_taken: int = None, notes: str = None) -> int:
    """Add attempt and update user stats"""
    conn = get_db_connection()
    
    # Insert attempt
    cursor = conn.execute(
        '''INSERT INTO attempts (user_id, problem_id, result, time_taken, notes)
           VALUES (?, ?, ?, ?, ?)''',
        (user_id, problem_id, result, time_taken, notes)
    )
    attempt_id = cursor.lastrowid
    
    # Update user stats
    update_user_stats(user_id, conn)
    
    conn.commit()
    conn.close()
    return attempt_id

def get_user_attempts(user_id: int, limit: int = 50) -> List[Dict]:
    """Get recent attempts for a user with problem details"""
    conn = get_db_connection()
    attempts = conn.execute(
        '''SELECT a.*, p.title, p.topic, p.difficulty, p.platform
           FROM attempts a
           JOIN problems p ON a.problem_id = p.problem_id
           WHERE a.user_id = ?
           ORDER BY a.attempt_date DESC
           LIMIT ?''',
        (user_id, limit)
    ).fetchall()
    conn.close()
    return [dict(a) for a in attempts]

def get_attempt(attempt_id: int) -> Optional[Dict]:
    """Get specific attempt"""
    conn = get_db_connection()
    attempt = conn.execute('SELECT * FROM attempts WHERE attempt_id = ?', (attempt_id,)).fetchone()
    conn.close()
    return dict(attempt) if attempt else None

# ============= ANALYTICS OPERATIONS =============

def get_topic_distribution(user_id: int) -> List[Dict]:
    """Get count of problems solved per topic"""
    conn = get_db_connection()
    data = conn.execute(
        '''SELECT p.topic, COUNT(*) as count
           FROM attempts a
           JOIN problems p ON a.problem_id = p.problem_id
           WHERE a.user_id = ? AND a.result = 'Solved'
           GROUP BY p.topic
           ORDER BY count DESC''',
        (user_id,)
    ).fetchall()
    conn.close()
    return [dict(row) for row in data]

def get_difficulty_distribution(user_id: int) -> Dict[str, int]:
    """Get count of solved problems by difficulty"""
    conn = get_db_connection()
    data = conn.execute(
        '''SELECT p.difficulty, COUNT(*) as count
           FROM attempts a
           JOIN problems p ON a.problem_id = p.problem_id
           WHERE a.user_id = ? AND a.result = 'Solved'
           GROUP BY p.difficulty''',
        (user_id,)
    ).fetchall()
    conn.close()
    
    result = {'Easy': 0, 'Medium': 0, 'Hard': 0}
    for row in data:
        result[row['difficulty']] = row['count']
    return result

def get_weekly_progress(user_id: int, weeks: int = 4) -> List[Dict]:
    """Get solved problems count per week"""
    conn = get_db_connection()
    data = conn.execute(
        '''SELECT DATE(attempt_date) as date, COUNT(*) as count
           FROM attempts
           WHERE user_id = ? AND result = 'Solved'
           AND attempt_date >= datetime('now', '-' || ? || ' days')
           GROUP BY DATE(attempt_date)
           ORDER BY date ASC''',
        (user_id, weeks * 7)
    ).fetchall()
    conn.close()
    return [dict(row) for row in data]

def get_user_stats(user_id: int) -> Optional[Dict]:
    """Get precomputed user statistics"""
    conn = get_db_connection()
    stats = conn.execute('SELECT * FROM user_stats WHERE user_id = ?', (user_id,)).fetchone()
    conn.close()
    return dict(stats) if stats else None

# ============= LEADERBOARD OPERATIONS =============

def get_leaderboard(limit: int = 10) -> List[Dict]:
    """Get top users by score with additional stats"""
    conn = get_db_connection()
    
    # First, ensure all users have stats (recalculate if needed)
    all_users = conn.execute('SELECT user_id FROM users').fetchall()
    for user_row in all_users:
        user_id = user_row['user_id']
        # Check if stats exist, if not create them
        stats_check = conn.execute('SELECT user_id FROM user_stats WHERE user_id = ?', (user_id,)).fetchone()
        if not stats_check:
            update_user_stats(user_id, conn)
            conn.commit()
    
    leaderboard = conn.execute(
        '''SELECT u.username, s.total_solved, s.total_attempted, s.easy_solved, s.medium_solved, 
                  s.hard_solved, s.score, s.streak_days, s.total_time_spent
           FROM user_stats s
           JOIN users u ON s.user_id = u.user_id
           WHERE s.total_solved > 0
           ORDER BY s.score DESC, s.total_solved DESC, s.streak_days DESC
           LIMIT ?''',
        (limit,)
    ).fetchall()
    conn.close()
    return [dict(row) for row in leaderboard]

# ============= HELPER FUNCTIONS =============

def update_user_stats(user_id: int, conn=None):
    """Recalculate and update user statistics"""
    streak = calculate_streak(user_id)
    should_close = False
    if conn is None:
        conn = get_db_connection()
        should_close = True
    
    # Get counts by difficulty for solved problems
    stats = conn.execute(
        '''SELECT 
               COUNT(DISTINCT CASE WHEN a.result = 'Solved' THEN a.problem_id END) as total_solved,
               COUNT(*) as total_attempted,
               COUNT(DISTINCT CASE WHEN a.result = 'Solved' AND p.difficulty = 'Easy' THEN a.problem_id END) as easy_solved,
               COUNT(DISTINCT CASE WHEN a.result = 'Solved' AND p.difficulty = 'Medium' THEN a.problem_id END) as medium_solved,
               COUNT(DISTINCT CASE WHEN a.result = 'Solved' AND p.difficulty = 'Hard' THEN a.problem_id END) as hard_solved,
               SUM(CASE WHEN a.time_taken IS NOT NULL THEN a.time_taken ELSE 0 END) as total_time
           FROM attempts a
           JOIN problems p ON a.problem_id = p.problem_id
           WHERE a.user_id = ?''',
        (user_id,)
    ).fetchone()
    
    # Calculate score (Easy=1, Medium=2, Hard=3)
    score = stats['easy_solved'] + (stats['medium_solved'] * 2) + (stats['hard_solved'] * 3)
    
    # Get last solved date
    last_solved = conn.execute(
        '''SELECT MAX(DATE(attempt_date)) as last_date
           FROM attempts
           WHERE user_id = ? AND result = 'Solved' ''',
        (user_id,)
    ).fetchone()
    
    last_solved_date = last_solved['last_date'] if last_solved else None
    
    # Check if user_stats row exists
    existing = conn.execute('SELECT user_id FROM user_stats WHERE user_id = ?', (user_id,)).fetchone()
    
    if existing:
        # Update existing stats
        conn.execute(
            '''UPDATE user_stats
               SET total_solved = ?,
                   total_attempted = ?,
                   easy_solved = ?,
                   medium_solved = ?,
                   hard_solved = ?,
                   total_time_spent = ?,
                   score = ?,
                   last_solved_date = ?,
                   streak_days = ?,
                   updated_at = CURRENT_TIMESTAMP
               WHERE user_id = ?''',
            (
                stats['total_solved'],
                stats['total_attempted'],
                stats['easy_solved'],
                stats['medium_solved'],
                stats['hard_solved'],
                stats['total_time'],
                score,
                last_solved_date,
                streak,
                user_id
            )
        )
    else:
        # Insert new stats row
        conn.execute(
            '''INSERT INTO user_stats 
               (user_id, total_solved, total_attempted, easy_solved, medium_solved, 
                hard_solved, total_time_spent, score, last_solved_date, streak_days)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
            (
                user_id,
                stats['total_solved'],
                stats['total_attempted'],
                stats['easy_solved'],
                stats['medium_solved'],
                stats['hard_solved'],
                stats['total_time'],
                score,
                last_solved_date,
                streak
            )
        )

    
    if should_close:
        conn.commit()
        conn.close()

def calculate_streak(user_id: int) -> int:
    """Calculate current solving streak in days"""
    conn = get_db_connection()
    dates = conn.execute(
        '''SELECT DISTINCT DATE(attempt_date) as date
           FROM attempts
           WHERE user_id = ? AND result = 'Solved'
           ORDER BY date DESC''',
        (user_id,)
    ).fetchall()
    conn.close()
    
    if not dates:
        return 0
    
    streak = 1
    today = date.today()
    yesterday = today - timedelta(days=1)
    dates_list = [datetime.strptime(d['date'], '%Y-%m-%d').date() for d in dates]
    
    # Check if solved today or yesterday
    if dates_list[0] not in [today, yesterday]:
        return 0
    
    # Count consecutive days
    for i in range(len(dates_list) - 1):
        diff = (dates_list[i] - dates_list[i+1]).days
        if diff == 1:
            streak += 1
        else:
            break
    
    return streak
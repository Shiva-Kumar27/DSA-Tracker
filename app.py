from flask import Flask, render_template, request, jsonify, redirect, url_for
from db.models import (
    init_db, add_problem, add_attempt, get_all_problems,
    get_user_attempts, get_topic_distribution, get_difficulty_distribution,
    get_weekly_progress, get_leaderboard, get_user_stats, search_problems,
    update_user_stats
)
from Core.leaderboard import get_rank_badge, get_achievement_level, get_streak_status
from Core.analysis import format_leaderboard_rank, calculate_success_rate
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'database.db')

app = Flask(__name__)
app.config['SECRET_KEY'] = 'change-this-in-production'

DEFAULT_USER_ID = 1

# ============= INITIALIZATION =============
_db_initialized = False

@app.before_request
def init_database():
    global _db_initialized
    if not _db_initialized:
        if not os.path.exists(DB_PATH):
            init_db()
        _db_initialized = True

# ============= MAIN ROUTES =============

@app.route('/')
def index():
    stats = get_user_stats(DEFAULT_USER_ID)
    topic_dist = get_topic_distribution(DEFAULT_USER_ID)
    difficulty_dist = get_difficulty_distribution(DEFAULT_USER_ID)
    weekly_progress = get_weekly_progress(DEFAULT_USER_ID, weeks=4)
    recent_attempts = get_user_attempts(DEFAULT_USER_ID, limit=10)

    return render_template(
        'index.html',
        stats=stats,
        topic_dist=topic_dist,
        difficulty_dist=difficulty_dist,
        weekly_progress=weekly_progress,
        recent_attempts=recent_attempts
    )

@app.route('/add-problem', methods=['GET', 'POST'])
def add_problem_route():
    if request.method == 'POST':
        title = request.form.get('title')
        topic = request.form.get('topic')
        difficulty = request.form.get('difficulty')
        platform = request.form.get('platform', '')
        problem_url = request.form.get('problem_url', '')
        result = request.form.get('result')
        time_taken = request.form.get('time_taken')
        notes = request.form.get('notes', '')

        if not all([title, topic, difficulty, result]):
            return jsonify({'error': 'Missing required fields'}), 400

        problem_id = add_problem(
            title=title,
            topic=topic,
            difficulty=difficulty,
            platform=platform,
            problem_url=problem_url
        )

        add_attempt(
            user_id=DEFAULT_USER_ID,
            problem_id=problem_id,
            result=result,
            time_taken=int(time_taken) if time_taken else None,
            notes=notes
        )

        return redirect(url_for('index'))

    return render_template('add_problem.html')

@app.route('/leaderboard')
def leaderboard():
    rankings = get_leaderboard(limit=50)
    
    # Enhance rankings with additional data
    enhanced_rankings = []
    total_solved_all = 0
    max_streak = 0
    
    for i, rank in enumerate(rankings, 1):
        success_rate = calculate_success_rate({
            'total_solved': rank.get('total_solved', 0),
            'total_attempted': rank.get('total_attempted', 0)
        })
        
        total_solved_all += rank.get('total_solved', 0)
        if rank.get('streak_days', 0) > max_streak:
            max_streak = rank.get('streak_days', 0)
        
        enhanced_rankings.append({
            **rank,
            'rank': i,
            'badge': get_rank_badge(i),
            'achievement': get_achievement_level(rank.get('total_solved', 0)),
            'streak_status': get_streak_status(rank.get('streak_days', 0)),
            'success_rate': success_rate
        })
    
    # Calculate summary stats
    summary_stats = {
        'total_players': len(enhanced_rankings),
        'total_solved': total_solved_all,
        'top_score': enhanced_rankings[0].get('score', 0) if enhanced_rankings else 0,
        'max_streak': max_streak
    }
    
    return render_template('leaderboard.html', rankings=enhanced_rankings, summary=summary_stats)

# ============= API ROUTES =============

@app.route('/api/problems', methods=['GET'])
def api_get_problems():
    """API endpoint to get all problems"""
    topic = request.args.get('topic')
    difficulty = request.args.get('difficulty')
    
    if topic or difficulty:
        problems = search_problems(topic=topic, difficulty=difficulty)
    else:
        problems = get_all_problems()
    
    return jsonify(problems)

@app.route('/api/attempts', methods=['GET'])
def api_get_attempts():
    """API endpoint to get user attempts"""
    limit = request.args.get('limit', 50, type=int)
    attempts = get_user_attempts(DEFAULT_USER_ID, limit=limit)
    return jsonify(attempts)

@app.route('/api/stats', methods=['GET'])
def api_get_stats():
    """API endpoint to get user statistics"""
    stats = get_user_stats(DEFAULT_USER_ID)
    return jsonify(stats if stats else {})

@app.route('/api/analytics/topic', methods=['GET'])
def api_topic_distribution():
    """API endpoint for topic distribution"""
    data = get_topic_distribution(DEFAULT_USER_ID)
    return jsonify(data)

@app.route('/api/analytics/difficulty', methods=['GET'])
def api_difficulty_distribution():
    """API endpoint for difficulty distribution"""
    data = get_difficulty_distribution(DEFAULT_USER_ID)
    return jsonify(data)

@app.route('/api/analytics/progress', methods=['GET'])
def api_weekly_progress():
    """API endpoint for weekly progress"""
    weeks = request.args.get('weeks', 4, type=int)
    data = get_weekly_progress(DEFAULT_USER_ID, weeks=weeks)
    return jsonify(data)

@app.route('/api/leaderboard', methods=['GET'])
def api_leaderboard():
    """API endpoint for leaderboard"""
    limit = request.args.get('limit', 10, type=int)
    rankings = get_leaderboard(limit=limit)
    return jsonify(rankings)

# ============= ERROR HANDLERS =============

@app.errorhandler(404)
def not_found(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    return render_template('500.html'), 500

# ============= RUN APPLICATION =============

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

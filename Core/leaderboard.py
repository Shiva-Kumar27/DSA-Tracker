"""
Leaderboard calculation module
Handles scoring logic and ranking
"""

from typing import Dict

# Scoring weights
DIFFICULTY_POINTS = {
    'Easy': 1,
    'Medium': 2,
    'Hard': 3
}

def calculate_user_score(easy: int, medium: int, hard: int) -> int:
    """
    Calculate total score based on difficulty
    Formula: Easy*1 + Medium*2 + Hard*3
    """
    return (easy * DIFFICULTY_POINTS['Easy'] + 
            medium * DIFFICULTY_POINTS['Medium'] + 
            hard * DIFFICULTY_POINTS['Hard'])

def get_rank_badge(rank: int) -> str:
    """
    Get badge emoji/symbol based on rank
    """
    badges = {
        1: '🥇',
        2: '🥈',
        3: '🥉'
    }
    return badges.get(rank, f'#{rank}')

def calculate_percentile(user_score: int, all_scores: list) -> float:
    """
    Calculate what percentile the user is in
    """
    if not all_scores:
        return 0.0
    
    below = sum(1 for score in all_scores if score < user_score)
    percentile = (below / len(all_scores)) * 100
    
    return round(percentile, 1)

def get_achievement_level(total_solved: int) -> Dict:
    """
    Get achievement level based on problems solved
    """
    levels = [
        {'name': 'Beginner', 'min': 0, 'max': 10, 'icon': '🌱'},
        {'name': 'Novice', 'min': 11, 'max': 25, 'icon': '🌿'},
        {'name': 'Intermediate', 'min': 26, 'max': 50, 'icon': '🌳'},
        {'name': 'Advanced', 'min': 51, 'max': 100, 'icon': '🏆'},
        {'name': 'Expert', 'min': 101, 'max': 200, 'icon': '⭐'},
        {'name': 'Master', 'min': 201, 'max': 999999, 'icon': '👑'}
    ]
    
    for level in levels:
        if level['min'] <= total_solved <= level['max']:
            return {
                'name': level['name'],
                'icon': level['icon'],
                'progress': total_solved - level['min'],
                'next_milestone': level['max'] + 1 if level['max'] < 999999 else None
            }
    
    return levels[0]

def format_rank_change(current_rank: int, previous_rank: int = None) -> str:
    """
    Format rank change indicator
    """
    if previous_rank is None:
        return 'NEW'
    
    change = previous_rank - current_rank
    
    if change > 0:
        return f'↑{change}'
    elif change < 0:
        return f'↓{abs(change)}'
    else:
        return '━'

def get_streak_status(streak_days: int) -> Dict:
    """
    Get streak status with motivation message
    """
    if streak_days == 0:
        return {
            'status': 'inactive',
            'message': 'Start your streak today!',
            'color': 'gray'
        }
    elif streak_days < 7:
        return {
            'status': 'building',
            'message': f'{streak_days} day streak 🔥',
            'color': 'orange'
        }
    elif streak_days < 30:
        return {
            'status': 'strong',
            'message': f'{streak_days} day streak! 🔥🔥',
            'color': 'red'
        }
    else:
        return {
            'status': 'legendary',
            'message': f'{streak_days} day streak! 🔥🔥🔥',
            'color': 'purple'
        }
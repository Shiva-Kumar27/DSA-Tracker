"""
Analytics module for DSA Tracker
Provides data processing functions for dashboard visualizations
"""

from typing import List, Dict
from datetime import datetime, timedelta

def prepare_topic_chart_data(topic_dist: List[Dict]) -> Dict:
    """
    Transform topic distribution for Chart.js
    Returns: {labels: [...], data: [...]}
    """
    if not topic_dist:
        return {'labels': [], 'data': []}
    
    labels = [item['topic'] for item in topic_dist]
    data = [item['count'] for item in topic_dist]
    
    return {
        'labels': labels,
        'data': data
    }

def prepare_difficulty_chart_data(difficulty_dist: Dict[str, int]) -> Dict:
    """
    Transform difficulty distribution for Chart.js
    Returns: {labels: [...], data: [...], colors: [...]}
    """
    labels = ['Easy', 'Medium', 'Hard']
    data = [
        difficulty_dist.get('Easy', 0),
        difficulty_dist.get('Medium', 0),
        difficulty_dist.get('Hard', 0)
    ]
    colors = ['#4ade80', '#fbbf24', '#f87171']  # Green, Yellow, Red
    
    return {
        'labels': labels,
        'data': data,
        'colors': colors
    }

def prepare_progress_chart_data(weekly_progress: List[Dict], weeks: int = 4) -> Dict:
    """
    Transform weekly progress for line chart with all dates filled
    Returns: {labels: [...], data: [...]}
    """
    # Create date range for past N weeks
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=weeks * 7)
    
    # Create dict of dates with counts
    progress_dict = {}
    for item in weekly_progress:
        date_str = item['date']
        progress_dict[date_str] = item['count']
    
    # Fill all dates in range
    labels = []
    data = []
    current_date = start_date
    
    while current_date <= end_date:
        date_str = current_date.strftime('%Y-%m-%d')
        labels.append(current_date.strftime('%m/%d'))
        data.append(progress_dict.get(date_str, 0))
        current_date += timedelta(days=1)
    
    return {
        'labels': labels,
        'data': data
    }

def calculate_success_rate(stats: Dict) -> float:
    """
    Calculate success rate as percentage
    """
    if not stats or stats.get('total_attempted', 0) == 0:
        return 0.0
    
    total_solved = stats.get('total_solved', 0)
    total_attempted = stats.get('total_attempted', 0)
    
    return round((total_solved / total_attempted) * 100, 1)

def get_performance_metrics(stats: Dict) -> Dict:
    """
    Calculate performance metrics for dashboard cards
    """
    if not stats:
        return {
            'total_solved': 0,
            'success_rate': 0,
            'total_time': 0,
            'avg_time': 0,
            'score': 0
        }
    
    total_solved = stats.get('total_solved', 0)
    total_time = stats.get('total_time_spent', 0)
    
    avg_time = round(total_time / total_solved, 1) if total_solved > 0 else 0
    
    return {
        'total_solved': total_solved,
        'success_rate': calculate_success_rate(stats),
        'total_time': total_time,
        'avg_time': avg_time,
        'score': stats.get('score', 0),
        'streak': stats.get('streak_days', 0)
    }

def format_leaderboard_rank(rankings: List[Dict]) -> List[Dict]:
    """
    Add rank numbers and format leaderboard data
    """
    formatted = []
    for i, user in enumerate(rankings, 1):
        formatted.append({
            'rank': i,
            'username': user['username'],
            'total_solved': user['total_solved'],
            'easy': user['easy_solved'],
            'medium': user['medium_solved'],
            'hard': user['hard_solved'],
            'score': user['score'],
            'streak': user.get('streak_days', 0)
        })
    
    return formatted

def get_top_topics(topic_dist: List[Dict], limit: int = 5) -> List[Dict]:
    """
    Get top N topics by problem count
    """
    return topic_dist[:limit] if topic_dist else []

def calculate_topic_percentages(topic_dist: List[Dict]) -> List[Dict]:
    """
    Add percentage to each topic
    """
    if not topic_dist:
        return []
    
    total = sum(item['count'] for item in topic_dist)
    
    result = []
    for item in topic_dist:
        percentage = round((item['count'] / total) * 100, 1) if total > 0 else 0
        result.append({
            'topic': item['topic'],
            'count': item['count'],
            'percentage': percentage
        })
    
    return result
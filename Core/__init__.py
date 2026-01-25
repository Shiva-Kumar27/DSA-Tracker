"""
Core module for DSA Tracker
Contains analysis and leaderboard utility functions
"""

from .analysis import (
    prepare_topic_chart_data,
    prepare_difficulty_chart_data,
    prepare_progress_chart_data,
    calculate_success_rate,
    get_performance_metrics,
    format_leaderboard_rank,
    get_top_topics,
    calculate_topic_percentages
)

from .leaderboard import (
    calculate_user_score,
    get_rank_badge,
    calculate_percentile,
    get_achievement_level,
    format_rank_change,
    get_streak_status
)

__all__ = [
    # Analysis functions
    'prepare_topic_chart_data',
    'prepare_difficulty_chart_data',
    'prepare_progress_chart_data',
    'calculate_success_rate',
    'get_performance_metrics',
    'format_leaderboard_rank',
    'get_top_topics',
    'calculate_topic_percentages',
    # Leaderboard functions
    'calculate_user_score',
    'get_rank_badge',
    'calculate_percentile',
    'get_achievement_level',
    'format_rank_change',
    'get_streak_status'
]


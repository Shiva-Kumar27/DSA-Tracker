-- DSA Tracker Database Schema
-- SQLite Compatible

PRAGMA foreign_keys = ON;

-- ================= USERS =================
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ================= PROBLEMS =================
CREATE TABLE IF NOT EXISTS problems (
    problem_id INTEGER PRIMARY KEY AUTOINCREMENT,
    title VARCHAR(200) NOT NULL,
    topic VARCHAR(100) NOT NULL,
    difficulty VARCHAR(20) NOT NULL CHECK (difficulty IN ('Easy', 'Medium', 'Hard')),
    platform VARCHAR(50),
    problem_url TEXT,
    tags TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ================= ATTEMPTS =================
CREATE TABLE IF NOT EXISTS attempts (
    attempt_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    problem_id INTEGER NOT NULL,
    result VARCHAR(20) NOT NULL CHECK (result IN ('Solved', 'Attempted', 'Revisit')),
    time_taken INTEGER,
    notes TEXT,
    attempt_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (problem_id) REFERENCES problems(problem_id) ON DELETE CASCADE
);

-- ================= USER STATS =================
CREATE TABLE IF NOT EXISTS user_stats (
    stat_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER UNIQUE NOT NULL,
    total_solved INTEGER DEFAULT 0,
    total_attempted INTEGER DEFAULT 0,
    easy_solved INTEGER DEFAULT 0,
    medium_solved INTEGER DEFAULT 0,
    hard_solved INTEGER DEFAULT 0,
    total_time_spent INTEGER DEFAULT 0,
    streak_days INTEGER DEFAULT 0,
    last_solved_date DATE,
    score INTEGER DEFAULT 0,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

-- ================= INDEXES =================
CREATE INDEX IF NOT EXISTS idx_attempts_user ON attempts(user_id);
CREATE INDEX IF NOT EXISTS idx_attempts_problem ON attempts(problem_id);
CREATE INDEX IF NOT EXISTS idx_attempts_date ON attempts(attempt_date);
CREATE INDEX IF NOT EXISTS idx_problems_topic ON problems(topic);
CREATE INDEX IF NOT EXISTS idx_problems_difficulty ON problems(difficulty);
CREATE INDEX IF NOT EXISTS idx_user_stats_score ON user_stats(score DESC);



-- ================= DEFAULT USER =================
INSERT OR IGNORE INTO users (user_id, username, email)
VALUES (1, 'default_user', 'user@example.com');

-- 🔥 THIS IS THE MISSING PIECE (CRITICAL)
-- Ensure user_stats row exists for default user
INSERT OR IGNORE INTO user_stats (user_id)
VALUES (1);

-- ================= SAMPLE DATA (OPTIONAL) =================
INSERT OR IGNORE INTO problems (title, topic, difficulty, platform, problem_url)
VALUES
('Two Sum', 'Arrays', 'Easy', 'LeetCode', 'https://leetcode.com/problems/two-sum'),
('Merge Intervals', 'Arrays', 'Medium', 'LeetCode', 'https://leetcode.com/problems/merge-intervals'),
('Binary Tree Level Order', 'Trees', 'Medium', 'LeetCode', 'https://leetcode.com/problems/binary-tree-level-order-traversal');

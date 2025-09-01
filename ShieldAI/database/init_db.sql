-- Initialize the database schema and add sample data

-- Create users table if it doesn't exist
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    role TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert initial users if they don't exist
INSERT OR IGNORE INTO users (name, email, role) VALUES
    ('Hanisha', 'hanisha@shieldai.com', 'Admin'),
    ('Bhakti', 'bhakti@shieldai.com', 'Analyst'),
    ('Vaidehi', 'vaidehi@shieldai.com', 'Manager'),
    ('Gagan', 'gagan@shieldai.com', 'Analyst'),
    ('Harshit', 'harshit@shieldai.com', 'User');

-- Create threats table if it doesn't exist
CREATE TABLE IF NOT EXISTS threats (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp DATETIME NOT NULL,
    platform TEXT NOT NULL,
    region TEXT NOT NULL,
    text TEXT NOT NULL,
    category TEXT NOT NULL,
    risk_level TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

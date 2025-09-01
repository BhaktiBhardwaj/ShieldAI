-- Create users table
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL,
    role VARCHAR(50) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert the 5 members
INSERT INTO users (name, email, role) VALUES
('Hanisha', 'hanisha@shieldai.com', 'Admin'),
('Bhakti', 'bhakti@shieldai.com', 'Analyst'),
('Vaidehi', 'vaidehi@shieldai.com', 'Manager'),
('Gagan', 'gagan@shieldai.com', 'Analyst'),
('Harshit', 'harshit@shieldai.com', 'User');

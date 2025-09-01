import os
import sqlite3
import json
import pickle
import logging
import random
from datetime import datetime, timedelta
from typing import Dict, List, Any
import hashlib
import re
from collections import Counter
import pandas as pd
import numpy as np
from flask import Flask, render_template, request, jsonify, g, session, redirect, url_for, send_from_directory
from flask_cors import CORS
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.multioutput import MultiOutputClassifier
from sklearn.metrics import accuracy_score
from textblob import TextBlob
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer

try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')
try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')
try:
    nltk.data.find('corpora/wordnet')
except LookupError:
    nltk.download('wordnet')

class Config:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    PARENT_DIR = os.path.dirname(BASE_DIR)
    
    DATABASE_PATH = os.path.join(PARENT_DIR, 'database', 'threat_detection.db')
    DATASET_PATH = os.path.join(PARENT_DIR, 'shieldai_training_large.csv')
    STATIC_FOLDER = r"C:\Users\91975\OneDrive\Desktop\ShieldAI\frontend"
    TEMPLATES_FOLDER = r"C:\Users\91975\OneDrive\Desktop\ShieldAI\frontend"
    BLOCKLIST_PATH = os.path.join(BASE_DIR, 'data', 'datasets', 'keyword_blocklist.txt')
    MODEL_PATH = os.path.join(BASE_DIR, 'threat_model.pkl')
    DEFAULT_CONFIDENCE_THRESHOLD = 0.7
    DEFAULT_DETECTION_SENSITIVITY = 0.8
    THREAT_CATEGORIES = [
        'education', 'communal_hate', 'anti_institution', 'misinformation',
        'separatist', 'innovation', 'normal_news', 'public_service'
    ]

app = Flask(__name__, static_folder=Config.STATIC_FOLDER, template_folder=Config.TEMPLATES_FOLDER)
app.secret_key = "shieldai_secret_key_2025"
CORS(app)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

otps = {}

class DatabaseManager:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.init_database()
    def get_db(self):
        db = getattr(g, '_database', None)
        if db is None:
            db = g._database = sqlite3.connect(self.db_path)
            db.row_factory = sqlite3.Row
        return db
    def init_database(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id TEXT UNIQUE NOT NULL, username TEXT NOT NULL, email TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL, full_name TEXT, role TEXT DEFAULT 'analyst', department TEXT, phone TEXT, status TEXT DEFAULT 'active', last_login TIMESTAMP, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
        cursor.execute('''CREATE TABLE IF NOT EXISTS reports (id INTEGER PRIMARY KEY AUTOINCREMENT, report_id TEXT UNIQUE NOT NULL, title TEXT NOT NULL, description TEXT, report_type TEXT NOT NULL, status TEXT DEFAULT 'draft', priority TEXT DEFAULT 'medium', assigned_to TEXT, created_by TEXT NOT NULL, file_path TEXT, metadata TEXT, start_date DATE, end_date DATE, parameters TEXT, results TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
        cursor.execute('''CREATE TABLE IF NOT EXISTS threats (id INTEGER PRIMARY KEY AUTOINCREMENT, threat_id TEXT UNIQUE NOT NULL, content TEXT NOT NULL, source TEXT, platform TEXT, location TEXT, severity TEXT, status TEXT DEFAULT 'Active', threat_categories TEXT, confidence_scores TEXT, sentiment_score REAL, sentiment_label TEXT, detected_by TEXT, reviewed_by TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
        admin_user_id = 'admin_001'
        cursor.execute('''INSERT OR IGNORE INTO users (user_id, username, email, password_hash, full_name, role, status) VALUES (?, ?, ?, ?, ?, ?, ?)''', (admin_user_id, 'admin', 'admin@shieldai.com', hashlib.sha256('admin123'.encode()).hexdigest(), 'System Administrator', 'admin', 'active'))
        conn.commit()
        conn.close()
    def add_user(self, user_data: dict) -> dict:
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            user_id = f"USR_{datetime.now().strftime('%Y%m%d')}_{hashlib.md5(user_data['email'].encode()).hexdigest()[:8]}"
            password_hash = hashlib.sha256(user_data['password'].encode()).hexdigest()
            cursor.execute('''INSERT INTO users (user_id, username, email, password_hash, full_name, role, department, phone, status) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''', (user_id, user_data['username'], user_data['email'], password_hash, user_data.get('full_name', ''), user_data.get('role', 'analyst'), user_data.get('department', ''), user_data.get('phone', ''), user_data.get('status', 'active')))
            conn.commit()
            conn.close()
            logger.info(f"User {user_data['username']} added successfully with ID {user_id}")
            return {"success": True, "user_id": user_id, "message": "User added successfully"}
        except sqlite3.IntegrityError as e:
            logger.error(f"User creation failed - integrity error: {e}")
            return {"success": False, "error": "Username or email already exists"}
        except Exception as e:
            logger.error(f"User creation failed: {e}")
            return {"success": False, "error": str(e)}

class TextPreprocessor:
    def __init__(self):
        self.lemmatizer = WordNetLemmatizer()
        self.stop_words = set(stopwords.words('english'))
    def clean_text(self, text: str) -> str:
        text = text.lower()
        text = re.sub(r'http\S+|www\S+|https\S+|@\w+|#\w+', '', text)
        text = re.sub(r'[^a-zA-Z\s]', '', text)
        tokens = word_tokenize(text)
        tokens = [self.lemmatizer.lemmatize(token) for token in tokens if token not in self.stop_words and len(token) > 2]
        return ' '.join(tokens)

class ThreatDetectionModel:
    def __init__(self):
        self.preprocessor = TextPreprocessor()
        self.model = None
        self.is_trained = False
        self.blocklist = self.load_blocklist()
    def load_blocklist(self) -> set:
        if not os.path.exists(Config.BLOCKLIST_PATH):
            os.makedirs(os.path.dirname(Config.BLOCKLIST_PATH), exist_ok=True)
            with open(Config.BLOCKLIST_PATH, 'w') as f: f.write('')
            logger.warning("Blocklist file not found, created a new empty one.")
            return set()
        try:
            with open(Config.BLOCKLIST_PATH, 'r') as f: return set(word.strip().lower() for word in f.readlines())
        except FileNotFoundError:
            logger.warning("Blocklist file not found")
            return set()
    def train_model(self):
        try:
            logger.info("Starting model training...")
            if not os.path.exists(Config.DATASET_PATH):
                logger.error("CSV dataset not found!")
                return {"success": False, "error": "CSV dataset not found"}
            df = pd.read_csv(Config.DATASET_PATH)
            df = df.dropna(subset=['text', 'category'])
            df['cleaned_text'] = df['text'].apply(self.preprocessor.clean_text)
            X = df['cleaned_text'].values
            y = np.zeros((len(df), len(Config.THREAT_CATEGORIES)))
            for i, category in enumerate(df['category']):
                category = str(category).strip().lower()
                if category in Config.THREAT_CATEGORIES: y[i, Config.THREAT_CATEGORIES.index(category)] = 1
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
            pipeline = Pipeline([
                ('tfidf', TfidfVectorizer(max_features=5000, ngram_range=(1, 2))),
                ('clf', MultiOutputClassifier(RandomForestClassifier(n_estimators=100, random_state=42)))
            ])
            pipeline.fit(X_train, y_train)
            y_pred = pipeline.predict(X_test)
            accuracy = accuracy_score(y_test, y_pred)
            with open(Config.MODEL_PATH, 'wb') as f: pickle.dump(pipeline, f)
            self.model = pipeline
            self.is_trained = True
            logger.info(f"Training complete with accuracy {accuracy:.3f}")
            return {"success": True, "accuracy": accuracy}
        except Exception as e:
            logger.error(f"Training failed: {e}")
            return {"success": False, "error": str(e)}
    def load_model(self) -> bool:
        try:
            with open(Config.MODEL_PATH, 'rb') as f: self.model = pickle.load(f)
            self.is_trained = True
            return True
        except: return self.train_model().get("success", False)
    def analyze_text(self, text: str, confidence_threshold: float = 0.7):
        if not self.is_trained:
            if not self.load_model(): return {"error": "Model not available"}
        cleaned_text = self.preprocessor.clean_text(text)
        preds = self.model.predict([cleaned_text])[0]
        detected = [cat for cat, val in zip(Config.THREAT_CATEGORIES, preds) if val == 1]
        threat_predictions = [{"category": cat, "confidence": 1.0} for cat in detected]
        blob = TextBlob(text)
        sentiment_score = blob.sentiment.polarity
        sentiment_label = "positive" if sentiment_score > 0.1 else "negative" if sentiment_score < -0.1 else "neutral"
        return {
            "threat_detected": len(threat_predictions) > 0, "categories": detected, "threat_categories": threat_predictions,
            "sentiment_score": sentiment_score, "sentiment_label": sentiment_label
        }

db_manager = DatabaseManager(Config.DATABASE_PATH)
threat_model = ThreatDetectionModel()
@app.before_request
def before_request(): g.db = db_manager.get_db()
@app.teardown_appcontext
def close_db(error):
    db = getattr(g, '_database', None)
    if db is not None: db.close()
def load_csv_data():
    try: return pd.read_csv(Config.DATASET_PATH)
    except Exception as e:
        logger.error(f"Error loading CSV data: {e}")
        return pd.DataFrame()
@app.route('/')
def home(): return render_template('homepage.html')
@app.route('/login')
def login(): return render_template('login.html')
@app.route('/signup')
def signup(): return render_template('signup.html')
@app.route('/dashboard')
def dashboard():
    df = load_csv_data()
    threat_by_platform = df['platform'].value_counts().to_dict() if not df.empty else {}
    threat_by_region = df['region'].value_counts().to_dict() if not df.empty else {}
    threat_by_category = df['category'].value_counts().to_dict() if not df.empty else {}
    return render_template("dashboard.html", platforms=threat_by_platform, regions=threat_by_region, categories=threat_by_category)
@app.route("/users")
def users():
    db_users = db_manager.get_all_users()
    return render_template("users.html", users=db_users)
@app.route("/threat-management")
def threat_management():
    threats = []
    try:
        df = pd.read_csv(Config.DATASET_PATH)
        for idx, row in df.iterrows():
            threats.append({
                'id': f'THR-{row["id"]:03d}', 'content': row['text'], 'source': row['platform'], 'location': row['region'],
                'category': row['category'], 'risk_level': 'High' if row['risk_keywords_count'] > 0 else 'Medium',
                'status': 'Active' if idx < 10 else 'Resolved', 'engagement': f"{row.get('follower_count', 0):,} followers",
                'timestamp': row['timestamp']})
    except Exception as e: logger.error(f"Error loading threat data: {e}"); return render_template("error.html", error=f"Failed to load threat data: {e}")
    active_threats = sum(1 for t in threats if t['status'] == 'Active')
    blocked_threats = sum(1 for t in threats if t['status'] == 'Blocked')
    resolved_threats = sum(1 for t in threats if t['status'] == 'Resolved')
    investigating = sum(1 for t in threats if t['risk_level'] == 'High' and t['status'] == 'Active')
    return render_template("threat-management.html", threats=threats[:10], stats={'active': active_threats, 'investigating': investigating, 'blocked': blocked_threats, 'resolved': resolved_threats})
@app.route("/reports")
def reports():
    db_reports = db_manager.get_all_reports()
    df = load_csv_data()
    csv_stats = {'daily_summary': { 'total_threats': len(df) if not df.empty else 0, 'high_risk': df['risk_keywords_count'].gt(0).sum() if not df.empty else 0}}
    return render_template("report.html", reports={"database_reports": db_reports, "csv_stats": csv_stats})
@app.route("/new-report")
def new_report():
    df = load_csv_data()
    available_metrics = { 'platforms': df['platform'].unique().tolist() if not df.empty else [], 'regions': df['region'].unique().tolist() if not df.empty else [],
        'categories': df['category'].unique().tolist() if not df.empty else []}
    users = db_manager.get_all_users()
    return render_template("newreport.html", metrics=available_metrics, users=users)
@app.route("/settings")
def settings():
    current_settings = { 'confidence_threshold': Config.DEFAULT_CONFIDENCE_THRESHOLD, 'detection_sensitivity': Config.DEFAULT_DETECTION_SENSITIVITY}
    return render_template("settings.html", settings=current_settings)
@app.route("/analytics")
def analytics():
    df = load_csv_data()
    analytics_data = { 'platform_distribution': df['platform'].value_counts().to_dict() if not df.empty else {},
        'region_heatmap': df.groupby('region')['risk_keywords_count'].mean().to_dict() if not df.empty else {},
        'category_analysis': df['category'].value_counts().to_dict() if not df.empty else {}}
    return render_template("analytic.html", analytics=analytics_data)
@app.route("/sidebar")
def sidebar():
    df = load_csv_data()
    sidebar_stats = { 'active_threats': len(df[df['risk_keywords_count'] > 0]) if not df.empty else 0, 'monitored_platforms': df['platform'].nunique() if not df.empty else 0}
    return render_template("sidebar.html", stats=sidebar_stats)
@app.route('/static/<path:filename>')
def serve_static(filename): return send_from_directory(app.static_folder, filename)
@app.route('/api/auth/login', methods=['POST'])
def login_user_api():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    if not email or not password: return jsonify({"success": False, "error": "Email and password required"}), 400
    try:
        conn = sqlite3.connect(Config.DATABASE_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE email = ? AND status = "active"', (email,))
        user = cursor.fetchone()
        if user:
            password_hash = hashlib.sha256(password.encode()).hexdigest()
            if user['password_hash'] == password_hash:
                cursor.execute('UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE user_id = ?', (user['user_id'],))
                conn.commit()
                conn.close()
                return jsonify({"success": True, "user": dict(user)})
            else:
                conn.close()
                return jsonify({"success": False, "error": "Invalid credentials"}), 401
        else:
            conn.close()
            return jsonify({"success": False, "error": "User not found"}), 404
    except Exception as e:
        logger.error(f"Login error: {e}")
        return jsonify({"success": False, "error": "Login failed"}), 500
@app.route("/api/auth/request-otp", methods=["POST"])
def request_otp():
    data = request.get_json()
    email = data.get('email')
    if not email: return jsonify({"success": False, "error": "Email is required"}), 400
    otp = str(random.randint(100000, 999999))
    otps[email] = {'otp': otp, 'timestamp': datetime.now()}
    logger.info(f"Generated OTP for {email}: {otp}")
    return jsonify({"success": True, "message": "OTP generated. Check console for demo OTP."}), 200
@app.route("/api/auth/register-with-otp", methods=["POST"])
def register_with_otp():
    data = request.get_json()
    email = data.get('email')
    otp = data.get('otp')
    if email not in otps or otps[email]['otp'] != otp: return jsonify({"success": False, "error": "Invalid OTP"}), 400
    otps.pop(email, None)
    required_fields = ['name', 'email', 'password', 'mobile', 'govtid', 'role']
    for field in required_fields:
        if not data.get(field): return jsonify({"success": False, "error": f"Missing required field: {field}"}), 400
    user_data = {
        'username': data['name'], 'email': data['email'], 'password': data['password'], 'full_name': data['name'],
        'role': data['role'], 'department': 'Cyber Cell', 'phone': data['mobile'], 'status': 'active'
    }
    result = db_manager.add_user(user_data)
    if result["success"]: return jsonify(result), 201
    else: return jsonify(result), 400
@app.errorhandler(404)
def not_found(error): return render_template("404.html"), 404
@app.errorhandler(500)
def internal_error(error): return jsonify({"success": False, "error": "Internal server error"}), 500
if __name__ == "__main__":
    print(f"Templates folder path: {app.template_folder}")
    if not threat_model.load_model():
        logger.warning("No trained model found, training with dummy data...")
        threat_model.train_model()
    logger.info("ShieldAI Backend Server Starting...")
    app.run(debug=True, host="0.0.0.0", port=5000)
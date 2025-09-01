from flask import Flask, render_template, request, redirect, url_for, session, send_from_directory
from flask_cors import CORS
import os

app = Flask(__name__)
app.secret_key = "shieldai_secret_key_2025"
CORS(app)

# Route for static files
@app.route('/static/<path:filename>')
def serve_static(filename):
    return send_from_directory('static', filename)

# Route for serving the CSV file
@app.route('/shieldai_training_large.csv')
def serve_csv():
    return send_from_directory('.', 'shieldai_training_large.csv')

# Main routes
@app.route('/')
def home():
    return render_template('homepage.html')

@app.route('/login')
def login():
    return render_template('login.html')

@app.route('/signup')
def signup():
    return render_template('signup.html')

@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect(url_for('login'))
    return render_template('dashboard.html')

@app.route('/analytic')
def analytics():
    if 'user' not in session:
        return redirect(url_for('login'))
    return render_template('analytic.html')

@app.route('/threat-management')
def threat_management():
    if 'user' not in session:
        return redirect(url_for('login'))
    return render_template('threat-management.html')

@app.route('/report')
def report():
    if 'user' not in session:
        return redirect(url_for('login'))
    return render_template('report.html')

@app.route('/user')
def user():
    if 'user' not in session:
        return redirect(url_for('login'))
    return render_template('user.html')

@app.route('/setting')
def settings():
    if 'user' not in session:
        return redirect(url_for('login'))
    return render_template('setting.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('login'))

# Error handlers
@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

if __name__ == '__main__':
    # Start the backend API server
    import subprocess
    subprocess.Popen(['python', 'backend.py'])
    
    # Start the frontend server
    app.run(debug=True, port=5000)

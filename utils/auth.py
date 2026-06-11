"""Authentication utilities for AgriVision AI."""
import re
from functools import wraps
from flask import session, redirect, url_for, flash, jsonify, request
from werkzeug.security import generate_password_hash, check_password_hash
from database.init_db import get_db


def hash_password(password):
    """Hash password using werkzeug."""
    return generate_password_hash(password, method='pbkdf2:sha256')


def verify_password(password_hash, password):
    """Verify password against hash."""
    return check_password_hash(password_hash, password)


def validate_email(email):
    """Validate email format."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def validate_password(password):
    """Validate password strength."""
    if len(password) < 8:
        return False, 'Password must be at least 8 characters'
    if not re.search(r'[A-Z]', password):
        return False, 'Password must contain an uppercase letter'
    if not re.search(r'[a-z]', password):
        return False, 'Password must contain a lowercase letter'
    if not re.search(r'\d', password):
        return False, 'Password must contain a number'
    return True, 'Valid'


def validate_username(username):
    """Validate username format."""
    if len(username) < 3 or len(username) > 30:
        return False, 'Username must be 3-30 characters'
    if not re.match(r'^[a-zA-Z0-9_]+$', username):
        return False, 'Username can only contain letters, numbers, and underscores'
    return True, 'Valid'


def login_required(f):
    """Decorator to require user login."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            if request.is_json or request.path.startswith('/api/'):
                return jsonify({'error': 'Authentication required'}), 401
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated


def admin_required(f):
    """Decorator to require admin role."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            if request.is_json or request.path.startswith('/api/'):
                return jsonify({'error': 'Authentication required'}), 401
            return redirect(url_for('login'))
        if session.get('role') != 'admin':
            if request.is_json or request.path.startswith('/api/'):
                return jsonify({'error': 'Admin access required'}), 403
            flash('Admin access required.', 'danger')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated


def get_current_user():
    """Get current logged-in user from database."""
    if 'user_id' not in session:
        return None
    conn = get_db()
    user = conn.execute(
        'SELECT id, username, email, full_name, phone, location, role, created_at FROM users WHERE id = ?',
        (session['user_id'],)
    ).fetchone()
    conn.close()
    return dict(user) if user else None


def log_action(user_id, action, details=None, ip_address=None):
    """Log user action to system_logs table."""
    conn = get_db()
    conn.execute(
        'INSERT INTO system_logs (user_id, action, details, ip_address) VALUES (?, ?, ?, ?)',
        (user_id, action, details, ip_address)
    )
    conn.commit()
    conn.close()

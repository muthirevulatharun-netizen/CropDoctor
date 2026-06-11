"""
AgriVision AI - Crop Disease Detection System
Main Flask Application
"""
import os
import json
from datetime import datetime
from flask import (
    Flask, render_template, request, redirect, url_for,
    session, flash, jsonify, send_file, send_from_directory
)
from werkzeug.security import generate_password_hash

from config import Config
from database.init_db import get_db, init_database
from database.mongo_db import (
    init_mongo_crops, get_all_crops, get_crop_by_name, is_mongo_connected
)
from utils.auth import (
    hash_password, verify_password, validate_email, validate_password,
    validate_username, login_required, admin_required, get_current_user, log_action
)
from utils.validators import save_uploaded_image, sanitize_input
from utils.weather_api import get_weather, get_weather_recommendations
from utils.report_generator import generate_pdf_report, export_history_csv
from utils.logger import logger
from models.predictor import get_predictor
from models.disease_data import get_disease_info, get_recommendations

app = Flask(__name__)
app.config.from_object(Config)

# Ensure required directories exist
for folder in [Config.UPLOAD_FOLDER, Config.REPORTS_FOLDER,
               os.path.join(os.path.dirname(os.path.abspath(__file__)), 'logs'),
               os.path.dirname(Config.DATABASE_PATH)]:
    os.makedirs(folder, exist_ok=True)


# ─── Error Handlers ───────────────────────────────────────────────

@app.errorhandler(404)
def not_found(e):
    if request.path.startswith('/api/'):
        return jsonify({'error': 'Not found'}), 404
    return render_template('404.html'), 404


@app.errorhandler(413)
def too_large(e):
    return jsonify({'error': 'File too large. Maximum 16MB.'}), 413


@app.errorhandler(500)
def server_error(e):
    logger.error(f'Server error: {e}')
    if request.path.startswith('/api/'):
        return jsonify({'error': 'Internal server error'}), 500
    flash('An error occurred. Please try again.', 'danger')
    return redirect(url_for('index'))


# ─── Context Processor ────────────────────────────────────────────

@app.context_processor
def inject_globals():
    return {
        'current_user': get_current_user(),
        'developer_name': Config.DEVELOPER_NAME,
        'mongo_connected': is_mongo_connected(),
    }


def get_supported_crops():
    """Get crop names from MongoDB or config fallback."""
    crops = get_all_crops()
    return [c['name'] for c in crops] if crops else Config.SUPPORTED_CROPS


# ─── Page Routes ──────────────────────────────────────────────────

@app.route('/')
def index():
    crops = get_all_crops()
    return render_template('index.html', crops=crops)


@app.route('/crops')
def crops_page():
    crops = get_all_crops()
    return render_template('crops.html', crops=crops)


@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        email = sanitize_input(request.form.get('email', ''))
        password = request.form.get('password', '')

        conn = get_db()
        user = conn.execute(
            'SELECT * FROM users WHERE email = ?', (email,)
        ).fetchone()
        conn.close()

        if user and verify_password(user['password_hash'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            log_action(user['id'], 'login', ip_address=request.remote_addr)
            flash(f'Welcome back, {user["username"]}!', 'success')
            return redirect(url_for('dashboard'))

        flash('Invalid email or password.', 'danger')

    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        username = sanitize_input(request.form.get('username', ''))
        email = sanitize_input(request.form.get('email', ''))
        password = request.form.get('password', '')
        full_name = sanitize_input(request.form.get('full_name', ''))

        valid, msg = validate_username(username)
        if not valid:
            flash(msg, 'danger')
            return render_template('register.html')

        if not validate_email(email):
            flash('Invalid email address.', 'danger')
            return render_template('register.html')

        valid, msg = validate_password(password)
        if not valid:
            flash(msg, 'danger')
            return render_template('register.html')

        conn = get_db()
        existing = conn.execute(
            'SELECT id FROM users WHERE email = ? OR username = ?',
            (email, username)
        ).fetchone()

        if existing:
            conn.close()
            flash('Email or username already registered.', 'danger')
            return render_template('register.html')

        conn.execute(
            'INSERT INTO users (username, email, password_hash, full_name) VALUES (?, ?, ?, ?)',
            (username, email, hash_password(password), full_name)
        )
        conn.commit()
        conn.close()

        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')


@app.route('/logout')
def logout():
    if 'user_id' in session:
        log_action(session['user_id'], 'logout', ip_address=request.remote_addr)
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))


@app.route('/dashboard')
@login_required
def dashboard():
    conn = get_db()
    user_id = session['user_id']

    total_scans = conn.execute(
        'SELECT COUNT(*) FROM predictions WHERE user_id = ?', (user_id,)
    ).fetchone()[0]

    recent = conn.execute(
        '''SELECT * FROM predictions WHERE user_id = ?
           ORDER BY created_at DESC LIMIT 5''', (user_id,)
    ).fetchall()

    disease_stats = conn.execute(
        '''SELECT disease_name, COUNT(*) as count FROM predictions
           WHERE user_id = ? GROUP BY disease_name ORDER BY count DESC LIMIT 5''',
        (user_id,)
    ).fetchall()

    crop_stats = conn.execute(
        '''SELECT crop_type, COUNT(*) as count FROM predictions
           WHERE user_id = ? AND crop_type IS NOT NULL
           GROUP BY crop_type ORDER BY count DESC''',
        (user_id,)
    ).fetchall()

    healthy_count = conn.execute(
        '''SELECT COUNT(*) FROM predictions WHERE user_id = ?
           AND disease_name = 'Healthy' ''', (user_id,)
    ).fetchone()[0]

    conn.close()

    weather = get_weather()
    weather_recs = get_weather_recommendations(weather)

    return render_template('dashboard.html',
                           total_scans=total_scans,
                           recent_predictions=[dict(r) for r in recent],
                           disease_stats=[dict(d) for d in disease_stats],
                           crop_stats=[dict(c) for c in crop_stats],
                           healthy_count=healthy_count,
                           weather=weather,
                           weather_recs=weather_recs)


@app.route('/detect', methods=['GET', 'POST'])
@login_required
def detect():
    if request.method == 'POST':
        return redirect(url_for('api_predict'))

    return render_template('detect.html', crops=get_supported_crops())


@app.route('/history')
@login_required
def history():
    search = request.args.get('search', '')
    conn = get_db()

    if search:
        predictions = conn.execute(
            '''SELECT * FROM predictions WHERE user_id = ?
               AND (disease_name LIKE ? OR crop_type LIKE ?)
               ORDER BY created_at DESC''',
            (session['user_id'], f'%{search}%', f'%{search}%')
        ).fetchall()
    else:
        predictions = conn.execute(
            'SELECT * FROM predictions WHERE user_id = ? ORDER BY created_at DESC',
            (session['user_id'],)
        ).fetchall()

    conn.close()
    return render_template('history.html',
                           predictions=[dict(p) for p in predictions],
                           search=search)


@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        full_name = sanitize_input(request.form.get('full_name', ''))
        phone = sanitize_input(request.form.get('phone', ''))
        location = sanitize_input(request.form.get('location', ''))

        conn = get_db()
        conn.execute(
            '''UPDATE users SET full_name = ?, phone = ?, location = ?,
               updated_at = CURRENT_TIMESTAMP WHERE id = ?''',
            (full_name, phone, location, session['user_id'])
        )
        conn.commit()
        conn.close()

        flash('Profile updated successfully.', 'success')
        return redirect(url_for('profile'))

    user = get_current_user()
    conn = get_db()
    scan_count = conn.execute(
        'SELECT COUNT(*) FROM predictions WHERE user_id = ?',
        (session['user_id'],)
    ).fetchone()[0]
    conn.close()

    return render_template('profile.html', user=user, scan_count=scan_count)


@app.route('/farming-tips')
def farming_tips():
    crop = request.args.get('crop', '')
    conn = get_db()

    if crop:
        tips = conn.execute(
            'SELECT * FROM farming_tips WHERE crop_type = ? OR crop_type = ? ORDER BY id',
            (crop, 'General')
        ).fetchall()
    else:
        tips = conn.execute('SELECT * FROM farming_tips ORDER BY crop_type, id').fetchall()

    conn.close()
    return render_template('farming_tips.html',
                           tips=[dict(t) for t in tips],
                           crops=get_supported_crops(),
                           selected_crop=crop)


@app.route('/admin')
@admin_required
def admin_panel():
    conn = get_db()

    total_users = conn.execute('SELECT COUNT(*) FROM users').fetchone()[0]
    total_predictions = conn.execute('SELECT COUNT(*) FROM predictions').fetchone()[0]
    users = conn.execute(
        'SELECT id, username, email, full_name, role, created_at FROM users ORDER BY created_at DESC'
    ).fetchall()

    disease_analytics = conn.execute(
        '''SELECT disease_name, COUNT(*) as count, AVG(confidence) as avg_conf
           FROM predictions GROUP BY disease_name ORDER BY count DESC LIMIT 10'''
    ).fetchall()

    recent_logs = conn.execute(
        '''SELECT sl.*, u.username FROM system_logs sl
           LEFT JOIN users u ON sl.user_id = u.id
           ORDER BY sl.created_at DESC LIMIT 20'''
    ).fetchall()

    conn.close()

    return render_template('admin.html',
                           total_users=total_users,
                           total_predictions=total_predictions,
                           users=[dict(u) for u in users],
                           disease_analytics=[dict(d) for d in disease_analytics],
                           recent_logs=[dict(l) for l in recent_logs])


@app.route('/result/<int:prediction_id>')
@login_required
def result(prediction_id):
    conn = get_db()
    prediction = conn.execute(
        'SELECT * FROM predictions WHERE id = ? AND user_id = ?',
        (prediction_id, session['user_id'])
    ).fetchone()
    conn.close()

    if not prediction:
        flash('Prediction not found.', 'danger')
        return redirect(url_for('history'))

    pred_dict = dict(prediction)
    pred_dict['top_predictions'] = json.loads(pred_dict.get('top_predictions') or '[]')
    if pred_dict.get('recommendations') and isinstance(pred_dict['recommendations'], str):
        pred_dict['recommendations'] = json.loads(pred_dict['recommendations'])
    disease_info = get_disease_info(pred_dict.get('class_name') or pred_dict['disease_name'])

    return render_template('result.html', prediction=pred_dict, disease_info=disease_info)


# ─── API Routes ───────────────────────────────────────────────────

@app.route('/api/auth/register', methods=['POST'])
def api_register():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Invalid request'}), 400

    username = sanitize_input(data.get('username', ''))
    email = sanitize_input(data.get('email', ''))
    password = data.get('password', '')

    valid, msg = validate_username(username)
    if not valid:
        return jsonify({'error': msg}), 400
    if not validate_email(email):
        return jsonify({'error': 'Invalid email'}), 400
    valid, msg = validate_password(password)
    if not valid:
        return jsonify({'error': msg}), 400

    conn = get_db()
    if conn.execute('SELECT id FROM users WHERE email = ?', (email,)).fetchone():
        conn.close()
        return jsonify({'error': 'Email already registered'}), 409

    conn.execute(
        'INSERT INTO users (username, email, password_hash, full_name) VALUES (?, ?, ?, ?)',
        (username, email, hash_password(password), data.get('full_name', ''))
    )
    conn.commit()
    conn.close()
    return jsonify({'message': 'Registration successful'}), 201


@app.route('/api/auth/login', methods=['POST'])
def api_login():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Invalid request'}), 400

    conn = get_db()
    user = conn.execute(
        'SELECT * FROM users WHERE email = ?', (data.get('email', ''),)
    ).fetchone()
    conn.close()

    if user and verify_password(user['password_hash'], data.get('password', '')):
        session['user_id'] = user['id']
        session['username'] = user['username']
        session['role'] = user['role']
        return jsonify({
            'message': 'Login successful',
            'user': {'id': user['id'], 'username': user['username'], 'role': user['role']}
        })

    return jsonify({'error': 'Invalid credentials'}), 401


@app.route('/api/auth/logout', methods=['POST'])
def api_logout():
    session.clear()
    return jsonify({'message': 'Logged out'})


@app.route('/api/predict', methods=['POST'])
@login_required
def api_predict():
    """Predict disease from uploaded image."""
    if 'image' not in request.files:
        return jsonify({'error': 'No image provided'}), 400

    crop_type = sanitize_input(request.form.get('crop_type', ''))

    try:
        filename, filepath = save_uploaded_image(request.files['image'])
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

    try:
        predictor = get_predictor()
        result = predictor.predict(filepath, crop_type or None)

        weather = get_weather()
        weather_recs = get_weather_recommendations(weather, result['crop_type'])
        recommendations = get_recommendations(
            result['disease_info'], result['severity'], weather_recs
        )

        # Save prediction
        conn = get_db()
        cursor = conn.execute(
            '''INSERT INTO predictions
               (user_id, image_path, crop_type, disease_name, class_name, confidence,
                severity, top_predictions, weather_data, recommendations)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
            (session['user_id'], filename, result['crop_type'],
             result['disease_name'], result['class_name'], result['confidence'],
             result['severity'], json.dumps(result['top_predictions']),
             json.dumps(weather), json.dumps(recommendations))
        )
        prediction_id = cursor.lastrowid
        conn.commit()
        conn.close()

        log_action(session['user_id'], 'prediction',
                   f"Disease: {result['disease_name']}, Confidence: {result['confidence']}%",
                   request.remote_addr)

        if request.headers.get('Accept') == 'application/json' or request.is_json:
            return jsonify({
                'id': prediction_id,
                'disease_name': result['disease_name'],
                'crop_type': result['crop_type'],
                'confidence': result['confidence'],
                'severity': result['severity'],
                'top_predictions': result['top_predictions'],
                'disease_info': result['disease_info'],
                'recommendations': recommendations,
                'weather': weather,
                'image_url': url_for('uploaded_file', filename=filename),
                'model_used': result.get('model_used', 'unknown')
            })

        return render_template('result.html',
                               prediction={
                                   'id': prediction_id,
                                   'disease_name': result['disease_name'],
                                   'crop_type': result['crop_type'],
                                   'confidence': result['confidence'],
                                   'severity': result['severity'],
                                   'top_predictions': result['top_predictions'],
                                   'image_path': filename,
                                   'recommendations': recommendations,
                                   'created_at': datetime.now().strftime('%Y-%m-%d %H:%M')
                               },
                               disease_info=result['disease_info'],
                               weather=weather)

    except Exception as e:
        logger.error(f'Prediction error: {e}')
        return jsonify({'error': 'Prediction failed. Please try again.'}), 500


@app.route('/api/history', methods=['GET'])
@login_required
def api_history():
    search = request.args.get('search', '')
    conn = get_db()

    if search:
        rows = conn.execute(
            '''SELECT * FROM predictions WHERE user_id = ?
               AND (disease_name LIKE ? OR crop_type LIKE ?)
               ORDER BY created_at DESC''',
            (session['user_id'], f'%{search}%', f'%{search}%')
        ).fetchall()
    else:
        rows = conn.execute(
            'SELECT * FROM predictions WHERE user_id = ? ORDER BY created_at DESC',
            (session['user_id'],)
        ).fetchall()

    conn.close()
    return jsonify([dict(r) for r in rows])


@app.route('/api/history/<int:prediction_id>', methods=['DELETE'])
@login_required
def api_delete_history(prediction_id):
    conn = get_db()
    pred = conn.execute(
        'SELECT image_path FROM predictions WHERE id = ? AND user_id = ?',
        (prediction_id, session['user_id'])
    ).fetchone()

    if not pred:
        conn.close()
        return jsonify({'error': 'Not found'}), 404

    # Delete image file
    img_path = os.path.join(Config.UPLOAD_FOLDER, pred['image_path'])
    if os.path.exists(img_path):
        os.remove(img_path)

    conn.execute('DELETE FROM predictions WHERE id = ?', (prediction_id,))
    conn.commit()
    conn.close()

    log_action(session['user_id'], 'delete_prediction', f'ID: {prediction_id}')
    return jsonify({'message': 'Deleted successfully'})


@app.route('/api/history/export', methods=['GET'])
@login_required
def api_export_history():
    conn = get_db()
    rows = conn.execute(
        'SELECT * FROM predictions WHERE user_id = ? ORDER BY created_at DESC',
        (session['user_id'],)
    ).fetchall()
    conn.close()

    csv_data = export_history_csv([dict(r) for r in rows])
    return send_file(
        __import__('io').BytesIO(csv_data.encode()),
        mimetype='text/csv',
        as_attachment=True,
        download_name=f'agrivision_history_{datetime.now().strftime("%Y%m%d")}.csv'
    )


@app.route('/api/report/<int:prediction_id>', methods=['GET'])
@login_required
def api_report(prediction_id):
    conn = get_db()
    prediction = conn.execute(
        'SELECT * FROM predictions WHERE id = ? AND user_id = ?',
        (prediction_id, session['user_id'])
    ).fetchone()
    conn.close()

    if not prediction:
        return jsonify({'error': 'Not found'}), 404

    pred_dict = dict(prediction)
    user = get_current_user()
    disease_info = get_disease_info(pred_dict.get('disease_name', ''))

    try:
        pdf_path = generate_pdf_report(pred_dict, user, disease_info)
        return send_file(pdf_path, as_attachment=True,
                         download_name=f'report_{prediction_id}.pdf')
    except Exception as e:
        logger.error(f'Report generation error: {e}')
        return jsonify({'error': 'Report generation failed'}), 500


@app.route('/api/crops', methods=['GET'])
def api_crops():
    """Get all crops from MongoDB."""
    crops = get_all_crops()
    return jsonify({
        'crops': crops,
        'total': len(crops),
        'source': 'mongodb' if is_mongo_connected() else 'fallback'
    })


@app.route('/api/crops/<name>', methods=['GET'])
def api_crop_detail(name):
    """Get single crop details from MongoDB."""
    crop = get_crop_by_name(name)
    if not crop:
        return jsonify({'error': 'Crop not found'}), 404
    return jsonify(crop)


@app.route('/api/weather', methods=['GET'])
def api_weather():
    city = request.args.get('city', 'London')
    weather = get_weather(city)
    recommendations = get_weather_recommendations(weather)
    return jsonify({'weather': weather, 'recommendations': recommendations})


@app.route('/api/admin/users', methods=['GET'])
@admin_required
def api_admin_users():
    conn = get_db()
    users = conn.execute(
        'SELECT id, username, email, full_name, role, created_at FROM users'
    ).fetchall()
    conn.close()
    return jsonify([dict(u) for u in users])


@app.route('/api/admin/users/<int:user_id>', methods=['DELETE'])
@admin_required
def api_admin_delete_user(user_id):
    if user_id == session['user_id']:
        return jsonify({'error': 'Cannot delete yourself'}), 400

    conn = get_db()
    conn.execute('DELETE FROM users WHERE id = ?', (user_id,))
    conn.commit()
    conn.close()
    return jsonify({'message': 'User deleted'})


@app.route('/api/admin/stats', methods=['GET'])
@admin_required
def api_admin_stats():
    conn = get_db()
    stats = {
        'total_users': conn.execute('SELECT COUNT(*) FROM users').fetchone()[0],
        'total_predictions': conn.execute('SELECT COUNT(*) FROM predictions').fetchone()[0],
        'diseases_detected': conn.execute(
            "SELECT COUNT(*) FROM predictions WHERE disease_name != 'Healthy'"
        ).fetchone()[0],
        'top_diseases': [dict(r) for r in conn.execute(
            '''SELECT disease_name, COUNT(*) as count FROM predictions
               GROUP BY disease_name ORDER BY count DESC LIMIT 5'''
        ).fetchall()]
    }
    conn.close()
    return jsonify(stats)


@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(Config.UPLOAD_FOLDER, filename)


# ─── Initialize ─────────────────────────────────────────────────────

def create_admin_user():
    """Create default admin user if not exists."""
    conn = get_db()
    admin = conn.execute(
        'SELECT id FROM users WHERE email = ?', (Config.ADMIN_EMAIL,)
    ).fetchone()

    if not admin:
        conn.execute(
            'INSERT INTO users (username, email, password_hash, full_name, role) VALUES (?, ?, ?, ?, ?)',
            ('admin', Config.ADMIN_EMAIL, hash_password(Config.ADMIN_PASSWORD),
             'System Administrator', 'admin')
        )
        conn.commit()
        logger.info('Default admin user created.')

    conn.close()


def init_app():
    """Initialize all databases and default data."""
    init_database()
    create_admin_user()
    if init_mongo_crops():
        logger.info('MongoDB crops collection initialized.')
    else:
        logger.warning('MongoDB unavailable — using fallback crop data.')


if __name__ == '__main__':
    init_app()
    logger.info('AgriVision AI started.')
    app.run(debug=True, host='0.0.0.0', port=5000)

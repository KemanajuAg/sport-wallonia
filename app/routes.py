import sqlite3
from functools import wraps
from flask import Blueprint, render_template, request, redirect, url_for, current_app, session

main = Blueprint('main', __name__)

SPORTS = ['Tennis', 'Padel', 'Volleyball', 'Football', 'Basketball']

SPORT_ICONS = {
    'Tennis':     '🎾',
    'Padel':      '🏓',
    'Volleyball': '🏐',
    'Football':   '⚽',
    'Basketball': '🏀',
}

# ── Admin credentials ──
ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = 'CHANGE_ME'  # Şifrenizi buraya yazın

def get_db():
    return sqlite3.connect(current_app.config['DATABASE'])

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('admin_logged_in'):
            return redirect(url_for('main.admin_login'))
        return f(*args, **kwargs)
    return decorated

# ── PUBLIC ROUTES ──

@main.route('/')
def index():
    return render_template('index.html', sports=SPORTS, icons=SPORT_ICONS)


@main.route('/matches')
def matches():
    sport_filter = request.args.get('sport', '')
    db = get_db()
    db.row_factory = sqlite3.Row

    if sport_filter and sport_filter in SPORTS:
        rows = db.execute(
            'SELECT * FROM matches WHERE sport = ? ORDER BY date DESC',
            (sport_filter,)
        ).fetchall()
    else:
        rows = db.execute(
            'SELECT * FROM matches ORDER BY date DESC'
        ).fetchall()

    db.close()
    return render_template(
        'matches.html',
        matches=rows,
        sports=SPORTS,
        icons=SPORT_ICONS,
        selected_sport=sport_filter
    )


@main.route('/add_match', methods=['GET', 'POST'])
def add_match():
    if request.method == 'POST':
        sport   = request.form['sport']
        player1 = request.form['player1'].strip()
        player2 = request.form['player2'].strip()
        date    = request.form['date']
        score   = request.form['score'].strip()
        city    = request.form['city'].strip()

        db = get_db()
        db.execute(
            'INSERT INTO matches (sport, player1, player2, date, score, city) VALUES (?, ?, ?, ?, ?, ?)',
            (sport, player1, player2, date, score, city)
        )
        db.commit()
        db.close()
        return redirect(url_for('main.matches'))

    preselected = request.args.get('sport', '')
    return render_template('add_match.html', sports=SPORTS, preselected=preselected)


# ── ADMIN ROUTES ──

@main.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if session.get('admin_logged_in'):
        return redirect(url_for('main.matches'))
    error = None
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            return redirect(url_for('main.matches'))
        error = 'Identifiants incorrects.'
    return render_template('admin_login.html', error=error)


@main.route('/admin/logout')
def admin_logout():
    session.pop('admin_logged_in', None)
    return redirect(url_for('main.index'))


@main.route('/admin/delete/<int:match_id>', methods=['POST'])
@login_required
def delete_match(match_id):
    db = get_db()
    db.execute('DELETE FROM matches WHERE id = ?', (match_id,))
    db.commit()
    db.close()
    return redirect(url_for('main.matches'))


# ── LEGAL ROUTES ──

@main.route('/privacy')
def privacy():
    return render_template('privacy.html')


@main.route('/mentions-legales')
def mentions_legales():
    return render_template('mentions_legales.html')

from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from app.utils.db import get_connection


auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        confirm_password = request.form.get('confirm_password', '').strip()

        if not username or not password:
            flash('用户名和密码不能为空。', 'danger')
            return render_template('register.html')

        if password != confirm_password:
            flash('两次输入的密码不一致。', 'danger')
            return render_template('register.html')

        conn = get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute('SELECT id FROM users WHERE username=%s', (username,))
                exists = cursor.fetchone()
                if exists:
                    flash('用户名已存在，请更换。', 'warning')
                    return render_template('register.html')

                password_hash = generate_password_hash(password)
                cursor.execute(
                    'INSERT INTO users(username, password_hash) VALUES(%s, %s)',
                    (username, password_hash)
                )
                flash('注册成功，请登录。', 'success')
                return redirect(url_for('auth.login'))
        finally:
            conn.close()

    return render_template('register.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        conn = get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute('SELECT * FROM users WHERE username=%s', (username,))
                user = cursor.fetchone()
        finally:
            conn.close()

        if not user or not check_password_hash(user['password_hash'], password):
            flash('用户名或密码错误。', 'danger')
            return render_template('login.html')

        session['user_id'] = user['id']
        session['username'] = user['username']
        flash('登录成功。', 'success')
        return redirect(url_for('main.dashboard'))

    return render_template('login.html')


@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('您已退出登录。', 'info')
    return redirect(url_for('auth.login'))

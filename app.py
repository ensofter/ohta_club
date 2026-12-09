"""Private prototype only. A production enable switch intentionally does not exist."""
import hashlib
import hmac
import json
import re
import secrets
import sqlite3
import time
from pathlib import Path
from flask import Flask, render_template, request, session
from storage import Store, RateLimited, PayloadConflict, notify_after_save

ROOT = Path(__file__).resolve().parent

def create_app(database, secret_key=None, testing=False, public_preview=False):
    app = Flask(__name__)
    app.config.update(SECRET_KEY=secret_key or secrets.token_hex(32), TESTING=testing,
                      MAX_CONTENT_LENGTH=4096, SESSION_COOKIE_HTTPONLY=True,
                      SESSION_COOKIE_SAMESITE='Strict')
    store = Store(database)
    app.extensions['store'] = store
    content = json.loads((ROOT / 'content/site.json').read_text())

    def form_state():
        if 'token' not in session:
            session['token'] = secrets.token_hex(24)
            session['issued'] = time.time()
        return session['token']

    def page(message=None, error=False, code=200):
        return render_template('index.html', c=content, token=form_state(),
                               message=message, error=error, public_preview=public_preview), code

    @app.after_request
    def headers(response):
        response.headers.update({
            'Content-Security-Policy': "default-src 'self'; img-src 'self'; script-src 'self'; style-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'",
            'X-Content-Type-Options': 'nosniff', 'Referrer-Policy': 'no-referrer',
            'X-Robots-Tag': 'noindex, nofollow', 'Cache-Control': 'no-store'})
        return response

    @app.get('/')
    def index():
        return page()

    @app.post('/apply')
    def apply():
        if request.mimetype != 'application/x-www-form-urlencoded':
            return page('Формат заявки не поддерживается.', True, 400)
        allowed = {'token', 'direction', 'name', 'contact', 'website', 'test_ack'}
        if set(request.form) != allowed or any(len(request.form.getlist(k)) != 1 for k in request.form):
            return page('Проверьте поля формы.', True, 400)
        supplied = request.form['token']
        if not re.fullmatch(r'[a-f0-9]{48}', supplied) or not session.get('token') or not hmac.compare_digest(supplied, session['token']):
            return page('Форма устарела. Обновите страницу и повторите.', True, 400)
        if request.form['website'] or time.time() - session.get('issued', time.time()) < 2:
            return page('Подождите немного и повторите отправку.', True, 429)
        direction = request.form['direction']
        name, contact = request.form['name'].strip(), request.form['contact'].strip()
        if (direction not in {'boxing', 'thai'} or not 1 <= len(name) <= 60
                or not 3 <= len(contact) <= 120 or request.form['test_ack'] != 'yes'
                or any(ord(ch) < 32 for ch in name + contact)
                or not re.fullmatch(r'[\w\s+@().,\-]+', contact, re.UNICODE)):
            return page('Выберите направление, укажите тестовое имя и контакт и подтвердите тестовый режим.', True, 400)
        bucket = hmac.new(app.secret_key.encode(), (request.remote_addr or 'local').encode(), hashlib.sha256).hexdigest()
        try:
            lead_id, created = store.save(supplied, direction, name, contact, bucket)
        except PayloadConflict:
            return page('Эта форма уже использована для другой заявки. Изменённые данные не сохранены. Для новой тестовой заявки откройте отдельную приватную сессию браузера.', True, 409)
        except RateLimited:
            return page('Слишком много заявок. Попробуйте через час.', True, 429)
        except (sqlite3.Error, OSError):
            return page('Не удалось сохранить заявку. Она не принята. Попробуйте позже.', True, 503)
        if created:
            notify_after_save(store, lead_id)  # deliberately no outbound adapter
        # Keep idempotency token: refresh/double-click cannot insert another lead.
        return page('Тестовая заявка сохранена. Уведомления отключены: тренерам она не отправлена. Это не подтверждение записи.', code=200)

    @app.errorhandler(413)
    def too_large(_):
        return page('Заявка слишком большая. Сократите поля.', True, 413)

    @app.errorhandler(500)
    def internal_error(_):
        return 'Временная ошибка. Подтверждение сохранения не получено.', 500

    return app

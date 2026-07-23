from flask import Flask, request, render_template
from datetime import datetime
import mysql.connector
import os
import re

app = Flask(__name__)

# --- Backend validation (OWASP Proactive Control C3: validate all inputs) ---
# Allow-list approach: only letters, digits and spaces are accepted.
# This rejects SQLi/XSS payload characters (', ", ;, <, >, --, /*, etc.)
# by construction, rather than trying to blocklist known bad patterns.
MIN_LEN = 1
MAX_LEN = 50
ALLOWED_PATTERN = re.compile(r'^[A-Za-z0-9 ]+$')


def is_valid_search_term(term):
    if term is None:
        return False
    if not (MIN_LEN <= len(term) <= MAX_LEN):
        return False
    return bool(ALLOWED_PATTERN.match(term))


def get_db_connection():
    return mysql.connector.connect(
        host=os.environ.get('DB_HOST', 'db'),
        user=os.environ.get('DB_USER', 'appuser'),
        password=os.environ.get('DB_PASSWORD', 'apppassword'),
        database=os.environ.get('DB_NAME', 'searchdb'),
    )


def log_search(term):
    conn = get_db_connection()
    cursor = conn.cursor()
    # Parameterized query: defense-in-depth against SQL injection
    cursor.execute(
        "INSERT INTO `2402621` (search_query, query_time) VALUES (%s, %s)",
        (term, datetime.now()),
    )
    conn.commit()
    cursor.close()
    conn.close()


@app.route('/')
def home():
    return render_template('index.html', error=None)


@app.route('/search', methods=['POST'])
def search():
    term = request.form.get('q', '')

    if not is_valid_search_term(term):
        # Attack / invalid input detected: clear input, stay on home page
        return render_template('index.html', error='Invalid search term.')

    log_search(term)
    # Jinja auto-escapes {{ term }} in result.html, so this is also safe to display
    return render_template('result.html', term=term)


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)

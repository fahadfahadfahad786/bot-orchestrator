import sqlite3
import json
from datetime import datetime
from flask import g, current_app


def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(
            current_app.config['DATABASE'],
            detect_types=sqlite3.PARSE_DECLTYPES
        )
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(e=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()


def init_db():
    db_path = current_app.config['DATABASE']
    conn = sqlite3.connect(db_path)
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS bots (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            workflow_type TEXT NOT NULL,
            status TEXT DEFAULT 'idle',
            config TEXT DEFAULT '{}',
            created_at TEXT DEFAULT (datetime('now')),
            updated_at TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            bot_id INTEGER NOT NULL,
            business_data TEXT NOT NULL,
            scraped_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (bot_id) REFERENCES bots(id)
        );

        CREATE TABLE IF NOT EXISTS workflow_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            bot_id INTEGER NOT NULL,
            action TEXT NOT NULL,
            details TEXT,
            timestamp TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (bot_id) REFERENCES bots(id)
        );
    """)
    conn.commit()
    conn.close()
    current_app.teardown_appcontext(close_db)


# ── Bot helpers ────────────────────────────────────────────────

def row_to_bot(row):
    if row is None:
        return None
    d = dict(row)
    try:
        d['config'] = json.loads(d.get('config') or '{}')
    except Exception:
        d['config'] = {}
    return d


def get_bot(bot_id):
    db = get_db()
    row = db.execute('SELECT * FROM bots WHERE id=?', (bot_id,)).fetchone()
    return row_to_bot(row)


def get_all_bots():
    db = get_db()
    rows = db.execute('SELECT * FROM bots ORDER BY created_at DESC').fetchall()
    bots = []
    for row in rows:
        b = row_to_bot(row)
        count = db.execute('SELECT COUNT(*) FROM results WHERE bot_id=?', (b['id'],)).fetchone()[0]
        b['results_count'] = count
        bots.append(b)
    return bots


def create_bot(name, workflow_type, config_dict):
    db = get_db()
    cur = db.execute(
        'INSERT INTO bots (name, workflow_type, config) VALUES (?,?,?)',
        (name, workflow_type, json.dumps(config_dict))
    )
    db.commit()
    return cur.lastrowid


def update_bot_status(bot_id, status):
    db = get_db()
    db.execute("UPDATE bots SET status=?, updated_at=datetime('now') WHERE id=?", (status, bot_id))
    db.commit()


def delete_bot(bot_id):
    db = get_db()
    db.execute('DELETE FROM results WHERE bot_id=?', (bot_id,))
    db.execute('DELETE FROM workflow_logs WHERE bot_id=?', (bot_id,))
    db.execute('DELETE FROM bots WHERE id=?', (bot_id,))
    db.commit()


# ── Result helpers ─────────────────────────────────────────────

def save_results(bot_id, results_list):
    db = get_db()
    db.execute('DELETE FROM results WHERE bot_id=?', (bot_id,))
    for item in results_list:
        db.execute('INSERT INTO results (bot_id, business_data) VALUES (?,?)',
                   (bot_id, json.dumps(item)))
    db.commit()


def get_results(bot_id):
    db = get_db()
    rows = db.execute('SELECT * FROM results WHERE bot_id=?', (bot_id,)).fetchall()
    out = []
    for row in rows:
        try:
            data = json.loads(row['business_data'])
        except Exception:
            data = {}
        data['id'] = row['id']
        data['scraped_at'] = row['scraped_at']
        out.append(data)
    return out


# ── Log helpers ────────────────────────────────────────────────

def add_log(bot_id, action, details=''):
    db = get_db()
    db.execute('INSERT INTO workflow_logs (bot_id, action, details) VALUES (?,?,?)',
               (bot_id, action, details or ''))
    db.commit()


def get_logs(bot_id, limit=50):
    db = get_db()
    rows = db.execute(
        'SELECT * FROM workflow_logs WHERE bot_id=? ORDER BY timestamp DESC LIMIT ?',
        (bot_id, limit)
    ).fetchall()
    return [dict(row) for row in rows]

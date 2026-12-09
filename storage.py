"""SQLite persistence; no request data is logged or returned by this module."""
import os
from contextlib import contextmanager
from pathlib import Path
import sqlite3
import stat
import time
import uuid

class PayloadConflict(Exception):
    """A used idempotency token cannot acknowledge different submitted data."""
    pass

class RateLimited(Exception):
    pass

class Store:
    def __init__(self, path):
        self.path = Path(path).absolute()
        # An existing private directory is required: never chmod existing paths.
        parent = self.path.parent
        for component in [parent, *parent.parents]:
            if component.is_symlink():
                raise ValueError('Unsafe database directory')
        if not parent.is_dir() or parent.stat().st_mode & 0o077:
            raise ValueError('Database directory must be private (0700)')
        fd = os.open(str(self.path), os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
        try:
            info = os.fstat(fd)
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_mode & 0o077:
                raise ValueError('Unsafe database file')
        finally:
            os.close(fd)
        with self.connect() as db:
            db.executescript('''
                CREATE TABLE IF NOT EXISTS leads (
                  id TEXT PRIMARY KEY, token TEXT NOT NULL UNIQUE,
                  created INTEGER NOT NULL, direction TEXT NOT NULL,
                  name TEXT NOT NULL, contact TEXT NOT NULL,
                  notification TEXT NOT NULL DEFAULT 'disabled');
                CREATE TABLE IF NOT EXISTS attempts (
                  bucket TEXT PRIMARY KEY, window INTEGER NOT NULL, count INTEGER NOT NULL);
            ''')

    @contextmanager
    def connect(self):
        db = sqlite3.connect(str(self.path), timeout=3)
        db.execute('PRAGMA synchronous=FULL')
        db.row_factory = sqlite3.Row
        try:
            with db:
                yield db
        finally:
            db.close()

    def save(self, token, direction, name, contact, bucket, now=None):
        now = int(time.time() if now is None else now)
        with self.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            previous = db.execute('SELECT id,direction,name,contact FROM leads WHERE token=?', (token,)).fetchone()
            if previous:
                if (previous['direction'], previous['name'], previous['contact']) != (direction, name, contact):
                    raise PayloadConflict()
                return previous['id'], False
            db.execute('DELETE FROM attempts WHERE window < ?', (now - 3600,))
            row = db.execute('SELECT count FROM attempts WHERE bucket=?', (bucket,)).fetchone()
            if row and row['count'] >= 5:
                raise RateLimited()
            db.execute('INSERT INTO attempts VALUES (?, ?, 1) ON CONFLICT(bucket) DO UPDATE SET count=count+1', (bucket, now))
            lead_id = uuid.uuid4().hex
            db.execute('INSERT INTO leads (id,token,created,direction,name,contact) VALUES (?,?,?,?,?,?)',
                       (lead_id, token, now, direction, name, contact))
        return lead_id, True

    def set_notification(self, lead_id, status):
        if status not in ('disabled', 'failed', 'sent'):
            raise ValueError('Invalid notification status')
        with self.connect() as db:
            db.execute('UPDATE leads SET notification=? WHERE id=?', (status, lead_id))


def notify_after_save(store, lead_id, notifier=None):
    """Separate boundary; only invoked AFTER commit. No real adapter is configured."""
    if notifier is None:
        return 'disabled'
    try:
        notifier(lead_id)
        status = 'sent'
    except Exception:
        status = 'failed'
    try:
        store.set_notification(lead_id, status)
    except sqlite3.Error:
        # Saved lead remains durable, even if recording notification status fails.
        return 'unknown'
    return status

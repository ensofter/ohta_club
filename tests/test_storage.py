import os
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch
from storage import Store, RateLimited, PayloadConflict, notify_after_save

class StorageTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / 'leads.sqlite3'
        self.store = Store(self.path)
    def tearDown(self):
        self.temp.cleanup()
    def save(self, token='one', bucket='test', now=10000):
        return self.store.save(token, 'thai', "Test ' OR 1=1 --", 'test@example.invalid', bucket, now)
    def test_persist_and_parameterized_sql(self):
        lead, new = self.save()
        self.assertTrue(new)
        with Store(self.path).connect() as db:
            row = db.execute('SELECT * FROM leads').fetchone()
            self.assertEqual(row['id'], lead)
            self.assertEqual(row['name'], "Test ' OR 1=1 --")
            self.assertEqual(row['direction'], 'thai')
            self.assertEqual(row['notification'], 'disabled')
    def test_duplicate_is_idempotent(self):
        lead, _ = self.save()
        self.assertEqual(self.save(), (lead, False))
    def test_notification_failure_cannot_lose_saved_lead(self):
        lead, _ = self.save()
        def fail(_):
            raise OSError('fake delivery failure')
        self.assertEqual(notify_after_save(self.store, lead, fail), 'failed')
        with self.store.connect() as db:
            self.assertEqual(db.execute('SELECT notification FROM leads').fetchone()[0], 'failed')
    def test_no_adapter_is_not_delivery(self):
        lead, _ = self.save()
        self.assertEqual(notify_after_save(self.store, lead), 'disabled')
    def test_notification_status_write_failure(self):
        lead, _ = self.save()
        with patch.object(self.store, 'set_notification', side_effect=sqlite3.OperationalError()):
            self.assertEqual(notify_after_save(self.store, lead, lambda _: None), 'unknown')
        with self.store.connect() as db:
            self.assertEqual(db.execute('SELECT count(*) FROM leads').fetchone()[0], 1)
    def test_rate_limit_and_expiry(self):
        for i in range(5):
            self.save(str(i))
        with self.assertRaises(RateLimited):
            self.save('six')
        self.assertTrue(self.save('later', now=14000)[1])
    def test_changed_payload_conflicts_but_identical_retry_succeeds(self):
        original = ('thai', 'Test', 'test@example.invalid')
        lead, created = self.store.save('used', *original, 'bucket', now=10000)
        self.assertTrue(created)
        for changed in [('boxing', original[1], original[2]),
                        (original[0], 'Other', original[2]),
                        (original[0], original[1], 'other@example.invalid')]:
            with self.subTest(changed=changed), self.assertRaises(PayloadConflict):
                self.store.save('used', *changed, 'bucket', now=10001)
        self.assertEqual(self.store.save('used', *original, 'bucket', now=10002), (lead, False))
        with self.store.connect() as db:
            rows = db.execute('SELECT direction,name,contact FROM leads').fetchall()
            self.assertEqual([tuple(row) for row in rows], [original])
            self.assertEqual(db.execute('SELECT count FROM attempts').fetchone()[0], 1)
        self.assertTrue(self.store.save('fresh', 'boxing', 'Other', original[2], 'bucket', now=10003)[1])

    def test_private_permissions(self):
        self.assertEqual(self.path.stat().st_mode & 0o777, 0o600)
    def test_symlink_refused(self):
        link = Path(self.temp.name) / 'link'
        link.symlink_to(self.path)
        with self.assertRaises(OSError):
            Store(link)
    def test_hardlink_refused(self):
        link = Path(self.temp.name) / 'link'
        os.link(self.path, link)
        with self.assertRaises(ValueError):
            Store(link)
    def test_transaction_failure_rolls_back(self):
        with self.store.connect() as db:
            db.execute("CREATE TRIGGER block_insert BEFORE INSERT ON leads BEGIN SELECT RAISE(ABORT, 'fixture'); END")
        with self.assertRaises(sqlite3.Error):
            self.save()
        with self.store.connect() as db:
            self.assertEqual(db.execute('SELECT count(*) FROM leads').fetchone()[0], 0)
            self.assertEqual(db.execute('SELECT count(*) FROM attempts').fetchone()[0], 0)

if __name__ == '__main__':
    unittest.main()

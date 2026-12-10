import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch
from app import create_app

class AppTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.app = create_app(Path(self.temp.name) / 'test.sqlite3', testing=True)
        self.client = self.app.test_client()
        self.client.get('/')
        with self.client.session_transaction() as session:
            self.token = session['token']
            session['issued'] -= 3
        self.data = dict(token=self.token, direction='thai', name='Тест',
                         contact='test@example.invalid', website='', test_ack='yes')
    def tearDown(self):
        self.temp.cleanup()
    def submit(self, **overrides):
        return self.client.post('/apply', data=dict(self.data, **overrides))
    def count(self):
        with self.app.extensions['store'].connect() as db:
            return db.execute('SELECT count(*) FROM leads').fetchone()[0]
    def test_valid_and_duplicate(self):
        for _ in range(2):
            response = self.submit()
            self.assertEqual(response.status_code, 200)
            self.assertIn('тренерам она не отправлена'.encode(), response.data)
        self.assertEqual(self.count(), 1)
    def test_changed_payload_is_conflict_not_success(self):
        self.assertEqual(self.submit().status_code, 200)
        response = self.submit(direction='boxing')
        self.assertEqual(response.status_code, 409)
        self.assertIn('Изменённые данные не сохранены'.encode(), response.data)
        self.assertNotIn('Тестовая заявка сохранена'.encode(), response.data)
        self.assertEqual(self.count(), 1)

    def test_invalid(self):
        for fields in [dict(direction=''), dict(direction='other'), dict(name='x'*61),
                       dict(contact='a'), dict(test_ack='no'), dict(contact='bad\nline')]:
            with self.subTest(fields=fields):
                self.assertEqual(self.submit(**fields).status_code, 400)
        self.assertEqual(self.count(), 0)
    def test_csrf(self):
        self.assertEqual(self.submit(token='bad').status_code, 400)
        self.assertEqual(self.count(), 0)
    def test_honeypot_and_timing(self):
        self.assertEqual(self.submit(website='spam').status_code, 429)
        with self.client.session_transaction() as session:
            import time
            session['issued'] = time.time()
        self.assertEqual(self.submit().status_code, 429)
        self.assertEqual(self.count(), 0)
    def test_save_error_never_success(self):
        with patch.object(self.app.extensions['store'], 'save', side_effect=sqlite3.OperationalError('secret detail')):
            response = self.submit()
        self.assertEqual(response.status_code, 503)
        self.assertNotIn(b'secret detail', response.data)
        self.assertNotIn('Тестовая заявка сохранена'.encode(), response.data)
        self.assertEqual(self.count(), 0)
    def test_oversize(self):
        self.assertEqual(self.submit(name='x'*5000).status_code, 413)
    def test_security_and_content(self):
        response = self.client.get('/')
        body = response.data.decode()
        for block in ['home','trainers','audience','first','club','schedule','faq','contacts']:
            self.assertIn('id="'+block+'"', body)
        self.assertNotIn(' checked', body)
        self.assertNotIn('MMA', body)
        self.assertIn('Пн · Ср · Пт — 18:00', body)
        self.assertIn("frame-ancestors 'none'", response.headers['Content-Security-Policy'])
        self.assertEqual(response.headers['X-Robots-Tag'], 'noindex, nofollow')
    def test_private_files_not_served(self):
        for path in ['/leads.sqlite3','/content/site.json','/.env','/docs/intake/original/assets/logo-reference.jpg']:
            self.assertEqual(self.client.get(path).status_code, 404)
    def test_user_html_not_reflected(self):
        response = self.submit(name='<script>alert(1)</script>')
        self.assertNotIn(b'<script>alert', response.data)
        self.assertEqual(self.count(), 1)

if __name__ == '__main__':
    unittest.main()

class Content990Tests(unittest.TestCase):
    def test_confirmed_boxing_facts_and_scoped_offer(self):
        with tempfile.TemporaryDirectory() as directory:
            client=create_app(Path(directory)/'test.sqlite3',testing=True).test_client()
            response=client.get('/')
            self.assertEqual(response.status_code,200)
            body=response.get_data(as_text=True)
            content=json.loads((Path(__file__).resolve().parents[1]/'content/site.json').read_text())
            boxing,thai=content['coaches']
            self.assertEqual(boxing['children_schedule'],'Пн · Ср · Пт — 18:00–19:00 (60 минут)')
            self.assertEqual(boxing['schedule'],'Пн · Ср · Пт — 19:00–20:15 (75 минут)')
            self.assertEqual(boxing['prices'],[['Взрослые · абонемент на месяц','6 000 ₽'],['Дети · абонемент на месяц','5 000 ₽'],['Разовое занятие','700 ₽'],['Индивидуальное занятие','2 000 ₽']])
            self.assertNotIn('prices',thai);self.assertIsNone(thai['price'])
            for text in ['Пробное групповое занятие по боксу у Александра — бесплатно для детей и взрослых','Бокс — Александр','Метро «Новочеркасская»','Санкт-Петербург, Большеохтинский проспект, 7к1','href="tel:+79500315040"','href="https://t.me/listsam"','Telegram — @listsam']:
                self.assertIn(text,body)
            for stale in ['Дни уточняются','Цены на разовые занятия, абонементы и условия первого посещения пока не предоставлены.','стоимость первого посещения уточняются']:
                self.assertNotIn(stale,body)
            self.assertEqual(boxing['trial'], 'Пробное групповое занятие по боксу у Александра — бесплатно для детей и взрослых')
            self.assertIn('Пробное групповое занятие по боксу у Александра — бесплатно для детей и взрослых', content['audiences'][3][2])
            self.assertIn('Пробное групповое занятие по боксу у Александра — бесплатно для детей и взрослых', content['faq'][2][1])
            for stale in ['Условия детского пробного занятия', 'во взрослой группе бесплатно', 'Взрослая группа для начинающих', 'взрослая группа для начинающих']:
                self.assertNotIn(stale, body)
            self.assertEqual(boxing['individual_schedule'], 'Индивидуальные занятия — по договорённости')
            # Both coaches retain equal peer cards, no prices/free offer on Thai schedule.
            self.assertEqual(body.count('class="coach-card"'),2)
            schedule=body.split('class="schedule-grid"',1)[1].split('</div>',1)[0]
            thai_html=body.split('<h3>Тайский бокс</h3>',1)[1].split('</article>',1)[0]
            self.assertNotIn('бесплатно',thai_html);self.assertNotIn('6 000',thai_html)

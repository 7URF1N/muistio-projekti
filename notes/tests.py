import os
from unittest.mock import patch
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from .models import Note, SecurityPhrase

# Set EXPECT_FIXED=1 only after enabling all five commented fixes.
FIXED = os.environ.get('EXPECT_FIXED') == '1'

class LabTests(TestCase):
    def setUp(self):
        self.aleksi = User.objects.create_user(username='aleksi', password='Aleksi-Test-Password-42')
        self.yusuf = User.objects.create_user(username='yusuf', password='Yusuf-Test-Password-42')
        self.client.force_login(self.aleksi)

    def test_01_access_control(self):
        own = Note.objects.create(owner=self.aleksi, title='Own note', body='Own text')
        self.assertContains(self.client.get(reverse('detail', args=[own.pk])), 'Own text')
        shared = Note.objects.create(owner=self.yusuf, title='Shared note', body='Shared text', shared=True)
        self.assertContains(self.client.get(reverse('detail', args=[shared.pk])), 'Shared text')
        if FIXED:
            private = Note.objects.create(owner=self.yusuf, title='Private note', body='Private text')
            self.assertEqual(self.client.get(reverse('detail', args=[private.pk])).status_code, 404)

    def test_02_phrase_storage_and_verification(self):
        phrase = 'Synthetic phrase 42!'
        self.client.post(reverse('set_phrase'), {'phrase': phrase})
        value = SecurityPhrase.objects.get(owner=self.aleksi).value
        if FIXED:
            self.assertNotEqual(value, phrase)
        else:
            self.assertEqual(value, phrase)
        self.assertContains(self.client.post(reverse('verify_phrase'), {'phrase': phrase}), 'Phrase verified.')
        self.assertContains(self.client.post(reverse('verify_phrase'), {'phrase': 'Different phrase 42!'}), 'Phrase not verified.')

    def test_03_injection(self):
        note = Note.objects.create(owner=self.yusuf, title='HTML test', body='<b>Lab text</b>', shared=True)
        response = self.client.get(reverse('detail', args=[note.pk]))
        self.assertContains(response, '&lt;b&gt;Lab text&lt;/b&gt;' if FIXED else '<b>Lab text</b>')

    def test_04_password_validation(self):
        self.client.logout()
        self.client.post(reverse('register'), {'username': 'weak_demo', 'password': '123'})
        self.assertEqual(User.objects.filter(username='weak_demo').exists(), not FIXED)
        self.client.post(reverse('register'), {'username': 'strong_demo', 'password': 'Long-Test-Phrase-74!'})
        self.assertTrue(User.objects.filter(username='strong_demo').exists())
        self.assertRedirects(self.client.post(reverse('login'), {'username': 'strong_demo', 'password': 'Long-Test-Phrase-74!'}), reverse('home'))

    def test_05_logging(self):
        self.client.logout()
        with patch('notes.views.security_logger.warning') as warning:
            response = self.client.post(reverse('login'), {'username': 'aleksi', 'password': 'Wrong-test-password'})
            self.assertContains(response, 'Invalid username or password.')
            self.assertEqual(warning.called, FIXED)
            if FIXED:
                self.assertNotIn('Wrong-test-password', str(warning.call_args))

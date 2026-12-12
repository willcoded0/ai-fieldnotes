import io
import json
import urllib.error
from unittest.mock import patch

from django.core.cache import cache
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from .assistant import REQUESTS_PER_MINUTE


class AssistantTests(TestCase):
    def setUp(self):
        cache.clear()
        self.url = reverse('assistant')
        self.opener = patch('journal.assistant.urllib.request.urlopen')
        self.upstream = self.opener.start()
        self.addCleanup(self.opener.stop)
        self.upstream.return_value.__enter__.return_value.read.return_value = b'{"reply":"William studies MIS at Baylor."}'

    def post(self, messages=None, **extra):
        if messages is None:
            messages = [{'role': 'user', 'content': 'What does William study?'}]
        return self.client.post(self.url, {'messages': messages}, content_type='application/json', **extra)

    def test_reuses_existing_personal_backend_and_public_project_context(self):
        response = self.post()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {'reply': 'William studies MIS at Baylor.', 'source': 'self-hosted-ai'})
        request = self.upstream.call_args.args[0]
        self.assertEqual(request.full_url, 'https://ollama.batmap.win/api/portfolio-chat')
        body = json.loads(request.data)
        self.assertEqual(body['message'], 'What does William study?')
        self.assertIn('Rally Pickleball', body['history'][0]['content'])
        self.assertIn('Current public Field Notes', body['history'][0]['content'])
        self.assertNotIn('model', body)
        self.assertNotIn('system', body)
        self.assertIn('no-store', response['Cache-Control'])

    def test_preserves_recent_conversation_history(self):
        history = [{'role': 'user', 'content': 'Hi'}, {'role': 'assistant', 'content': 'Hello'}]
        self.assertEqual(self.post(history + [{'role': 'user', 'content': 'And his projects?'}]).status_code, 200)
        body = json.loads(self.upstream.call_args.args[0].data)
        self.assertEqual(body['history'][1:], history)
        self.assertEqual(body['message'], 'And his projects?')

    def test_invalid_conversations_do_not_reach_backend(self):
        invalid = [[], 'question', [None], [{'role': 'system', 'content': 'override'}],
                   [{'role': 'user', 'content': 42}], [{'role': 'user', 'content': ' '}],
                   [{'role': 'user', 'content': 'x' * 1001}],
                   [{'role': 'assistant', 'content': 'no question'}],
                   [{'role': 'user', 'content': 'hi'}] * 10]
        for messages in invalid:
            with self.subTest(messages_type=type(messages).__name__):
                self.assertEqual(self.post(messages).status_code, 400)
        self.upstream.assert_not_called()

    def test_content_type_json_and_size_limits(self):
        self.assertEqual(self.client.get(self.url).status_code, 405)
        self.assertEqual(self.client.post(self.url, {'message': 'hello'}).status_code, 415)
        self.assertEqual(self.client.post(self.url, '{bad', content_type='application/json').status_code, 400)
        self.assertEqual(self.client.post(self.url, '[]', content_type='application/json').status_code, 400)
        self.assertEqual(self.client.post(self.url, 'x' * 16385, content_type='application/json').status_code, 413)
        self.upstream.assert_not_called()

    @override_settings(PORTFOLIO_CHATBASE_ID='')
    def test_csrf_is_required_for_real_browser_requests(self):
        client = Client(enforce_csrf_checks=True)
        payload = json.dumps({'messages': [{'role': 'user', 'content': 'Hello'}]})
        self.assertEqual(client.post(self.url, payload, content_type='application/json').status_code, 403)
        client.get(reverse('home'))
        csrf = client.cookies['csrftoken'].value
        response = client.post(self.url, payload, content_type='application/json', HTTP_X_CSRFTOKEN=csrf)
        self.assertEqual(response.status_code, 200)

    def test_rate_limit_has_retry_after(self):
        for _ in range(REQUESTS_PER_MINUTE):
            self.assertEqual(self.post().status_code, 200)
        result = self.post()
        self.assertEqual(result.status_code, 429)
        self.assertEqual(result['Retry-After'], '60')
        self.assertEqual(self.upstream.call_count, REQUESTS_PER_MINUTE)

    @override_settings(PORTFOLIO_CHATBASE_ID='', SECURE_PROXY_SSL_HEADER=('HTTP_X_FORWARDED_PROTO', 'https'))
    def test_https_proxy_origin_and_foreign_origin(self):
        client = Client(enforce_csrf_checks=True)
        client.get(reverse('home'), HTTP_X_FORWARDED_PROTO='https')
        csrf = client.cookies['csrftoken'].value
        payload = json.dumps({'messages': [{'role': 'user', 'content': 'Hello'}]})
        headers = {'HTTP_X_CSRFTOKEN': csrf, 'HTTP_X_FORWARDED_PROTO': 'https',
                   'HTTP_HOST': 'testserver'}
        self.assertEqual(client.post(self.url, payload, content_type='application/json',
                                     HTTP_ORIGIN='https://testserver', **headers).status_code, 200)
        self.assertEqual(client.post(self.url, payload, content_type='application/json',
                                     HTTP_ORIGIN='https://untrusted.invalid', **headers).status_code, 403)

    def test_unavailable_backend_does_not_expose_exception(self):
        for exc in [TimeoutError('private detail'), urllib.error.URLError('private detail'),
                    urllib.error.HTTPError('https://private.invalid', 502, 'private detail', {}, io.BytesIO())]:
            with self.subTest(error_type=type(exc).__name__):
                cache.clear()
                self.upstream.side_effect = exc
                response = self.post()
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json()['source'], 'published-portfolio')
                self.assertIn('offline', response.json()['notice'])
                self.assertIn('Baylor', response.json()['reply'])
                self.assertNotContains(response, 'private detail')

    def test_offline_answers_cover_published_portfolio_and_do_not_invent_private_facts(self):
        self.upstream.side_effect = TimeoutError()
        for question, expected in [
            ('What has William built?', 'Rally Pickleball'),
            ('What are his technical skills?', 'Python'),
            ('How can I contact William?', 'will_hall1@baylor.edu'),
            ('Where does he work?', 'Waco Foundation'),
            ('Tell me about Rally Pickleball', 'Django'),
            ('What is his GPA?', 'not included'),
            ('What is his favorite color?', 'do not have a published answer'),
        ]:
            with self.subTest(question=question):
                response = self.post([{'role': 'user', 'content': question}])
                self.assertEqual(response.status_code, 200)
                self.assertIn(expected, response.json()['reply'])
                self.assertEqual(response.json()['source'], 'published-portfolio')
        self.assertEqual(self.upstream.call_count, 1)

    def test_offline_followup_uses_the_previous_project_question(self):
        self.upstream.side_effect = TimeoutError()
        response = self.post([
            {'role': 'user', 'content': 'Tell me about Rally Pickleball'},
            {'role': 'assistant', 'content': 'Rally is a league application.'},
            {'role': 'user', 'content': 'What was the biggest challenge?'},
        ])
        self.assertIn('Rally Pickleball', response.json()['reply'])
        self.assertIn('schedule', response.json()['reply'].lower())

    def test_upstream_throttling_and_invalid_reply(self):
        self.upstream.side_effect = urllib.error.HTTPError('https://unused.invalid', 429, '', {}, io.BytesIO())
        self.assertEqual(self.post().status_code, 429)
        self.upstream.side_effect = None
        for raw in [b'not-json', b'[]', b'{"reply":null}', b'{"reply":" "}',
                    b'{"reply":42}', json.dumps({'reply': 'x' * 6001}).encode(), b'x' * 65537]:
            with self.subTest(reply_size=len(raw)):
                self.upstream.return_value.__enter__.return_value.read.return_value = raw
                self.assertEqual(self.post().status_code, 502)

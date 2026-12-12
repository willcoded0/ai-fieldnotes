from django.contrib.staticfiles import finders
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Project


class AssistantWidgetTests(TestCase):
    @override_settings(PORTFOLIO_CHATBASE_ID='')
    def test_widget_is_available_on_every_public_page(self):
        urls = [reverse(name) for name in ('home', 'about', 'projects', 'skills', 'resume', 'contact')]
        urls += [reverse('detail', args=[project.slug]) for project in Project.objects.all()]
        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                for fragment in (
                    'id="assistant-toggle"', 'aria-controls="assistant-panel"',
                    'id="assistant-panel"', 'role="dialog"',
                    'aria-labelledby="assistant-heading"', 'aria-expanded="false"',
                    'name="csrfmiddlewaretoken"', 'action="/api/assistant/"',
                    'for="assistant-input"', 'maxlength="1000"',
                    'aria-live="polite"', 'aria-label="Conversation history"',
                    'What has William built?', 'How can I contact William?',
                    'assistant.css', 'assistant.js', 'defer',
                ):
                    self.assertContains(response, fragment)

    def test_widget_assets_are_local_and_available(self):
        for filename in ('assistant.js', 'assistant.css'):
            self.assertIsNotNone(finders.find(filename))
        with open(finders.find('assistant.js')) as source:
            script = source.read()
        self.assertIn("'X-CSRFToken'", script)
        self.assertIn('text.textContent = message.content', script)
        self.assertNotIn('innerHTML', script)
        self.assertIn('controller.abort()', script)
        self.assertIn('.slice(-8)', script)
        self.assertIn('.slice(0, 1000)', script)

    def test_default_personal_chatbase_id_is_embedded(self):
        response = self.client.get('/')
        self.assertContains(response, 'https://www.chatbase.co/chatbot-iframe/17UCmDJZhF2Y56Fqzrx_l')
        self.assertNotContains(response, 'id="assistant-form"')

    def test_personal_chatbase_is_the_default_and_fallback_is_safe(self):
        personal_id = '17UCmDJZhF2Y56Fqzrx_l'
        for agent in [personal_id, 'demo-public-id']:
            with self.subTest(agent=agent), self.settings(PORTFOLIO_CHATBASE_ID=agent):
                for path in ['/', '/about/', '/projects/r-study-buddy/']:
                    response = self.client.get(path)
                    self.assertContains(response, f'https://www.chatbase.co/chatbot-iframe/{agent}')
                    self.assertNotContains(response, 'id="assistant-form"')

        for agent in ['', 'bad/id']:
            with self.subTest(agent=agent), self.settings(PORTFOLIO_CHATBASE_ID=agent):
                response = self.client.get('/')
                self.assertContains(response, 'id="assistant-form"')
                self.assertNotContains(response, '/chatbot-iframe/')

    def test_r_study_buddy_case_is_an_archived_example_without_a_live_link(self):
        response = self.client.get('/projects/r-study-buddy/')
        self.assertContains(response, 'Archived R Study Buddy example')
        self.assertContains(response, 'The live R tutor is retired.')
        self.assertNotContains(response, 'Open R Study Buddy')
        self.assertNotContains(response, 'class="button" href="https://www.chatbase.co/')

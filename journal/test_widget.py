from django.contrib.staticfiles import finders
from django.test import TestCase
from django.urls import reverse

from .models import Project


class AssistantWidgetTests(TestCase):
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

    def test_personal_chatbase_replaces_fallback_only_for_a_valid_dedicated_id(self):
        from .context_processors import R_STUDY_BUDDY_ID
        for agent in ['', 'bad/id', R_STUDY_BUDDY_ID, 'demo-public-id']:
            with self.subTest(agent=agent), self.settings(PORTFOLIO_CHATBASE_ID=agent):
                for path in ['/', '/about/', '/projects/r-study-buddy/']:
                    response = self.client.get(path)
                    if agent == 'demo-public-id':
                        self.assertContains(response, 'https://www.chatbase.co/chatbot-iframe/demo-public-id')
                        self.assertNotContains(response, 'id="assistant-form"')
                    else:
                        self.assertContains(response, 'id="assistant-form"')
                        self.assertNotContains(response, '/chatbot-iframe/')

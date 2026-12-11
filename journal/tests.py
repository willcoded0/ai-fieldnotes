from django.test import TestCase
from django.contrib.staticfiles import finders
from django.urls import reverse
from .models import Project

class PortfolioTests(TestCase):
    def test_public_pages(self):
        for page in ['home', 'about', 'projects', 'skills', 'resume', 'contact']:
            self.assertEqual(self.client.get(reverse(page)).status_code, 200)

    def test_cases(self):
        self.assertEqual(Project.objects.count(), 6)
        for case in Project.objects.all():
            response = self.client.get(reverse('detail', args=[case.slug]))
            self.assertContains(response, case.title)
            self.assertContains(response, 'Biggest challenge')
            if case.visual:
                self.assertIsNotNone(finders.find(case.visual))
        self.assertEqual(self.client.get('/projects/unknown/').status_code, 404)

    def test_private_editor(self):
        self.assertRedirects(self.client.get('/admin/'), '/admin/login/?next=/admin/')

    def test_public_copy_has_no_editorial_notes(self):
        urls = [reverse(name) for name in ('home','about','projects','skills','resume','contact')]
        urls += [reverse('detail', args=[p.slug]) for p in Project.objects.all()]
        forbidden = ('interview prompt:', 'not yet located', 'local pitch folder', 'pending the original', 'not yet documented', 'awaiting the original', 'artifact recovery')
        for url in urls:
            text = self.client.get(url).content.decode().lower()
            for phrase in forbidden:
                self.assertNotIn(phrase, text, url)
        self.assertContains(self.client.get('/projects/media-studio/'), 'about half of the footage')
        self.assertContains(self.client.get('/projects/rally-pickleball/'), 'https://pickleball.batmap.win')

    def test_assignment_checklist_for_each_case(self):
        import re
        from django.utils.html import escape
        self.assertSetEqual(set(Project.objects.values_list('slug', flat=True)), {
            'r-study-buddy','n8n-job-search','langchain-agent','media-studio','game-ratings','rally-pickleball'})
        for p in Project.objects.all():
            response = self.client.get(reverse('detail', args=[p.slug]))
            self.assertEqual(len(re.split(r'(?<=[.!?])\s+', p.summary)), 1, p.slug)
            for value in [p.title,p.summary,p.problem,p.tools,p.features,p.role,p.challenge,p.lesson]:
                self.assertTrue(value.strip(), p.slug)
                self.assertContains(response, escape(value))
            self.assertContains(response, '<figure>')
            if p.link:
                self.assertContains(response, p.link)
        self.assertRedirects(self.client.get('/projects/portfolio-assistant/'), '/projects/r-study-buddy/', status_code=301)

    def test_media_case_embeds_team_film(self):
        response = self.client.get('/projects/media-studio/')
        self.assertContains(response, 'controls playsinline')
        for filename in ('evidence/bhojwaninator.mp4', 'evidence/bhojwaninator.jpg'):
            self.assertContains(response, filename)
            self.assertIsNotNone(finders.find(filename))

from django.shortcuts import get_object_or_404, render
from .models import Project


def home(request):
    return render(request, 'home.html', {'projects': Project.objects.all()})


def projects(request):
    return render(request, 'projects.html', {'projects': Project.objects.all()})


def detail(request, slug):
    return render(request, 'detail.html', {'p': get_object_or_404(Project, slug=slug)})


PAGES = {
    'about': ('About William', 'I study Management Information Systems at Baylor University and build software for people who need to make decisions with data.', [
        ('Experience', 'My work in fraud analysis involves investigating transaction patterns and identity concerns. In my technical projects, I bring the same attention to what a result shows and what it leaves out.'),
        ('Selected work', 'Rally started with a concrete problem: an organizer at a pickleball court needs to know who plays next. My job-search projects explore a different question: how much of a repetitive search can software handle without losing the user’s criteria?')]),
    'skills': ('Technical skills', 'I work across application development, workflow automation and model evaluation.', [
        ('Python & scikit-learn', 'Trained a distance-weighted classifier and evaluated 500 held-out predictions using a confusion matrix.'),
        ('Django & SQLite', 'Built the data model, scheduling logic and role-specific views for a pickleball league application.'),
        ('LangChain & n8n', 'Implemented two approaches to job search: a visual workflow that structures spreadsheet rows and a Python application that separates intake from search.'),
        ('JavaScript & Ollama', 'Connected a static portfolio to a locally hosted language model without putting model credentials in the browser.'),
        ('Storyboarding & AI video', 'Planned shot sequences for a team production and generated footage primarily with Google Veo.')]),
    'resume': ('Résumé', 'William Hall · Waco, Texas', [
        ('Education', 'Baylor University, B.B.A. in Management Information Systems. Expected graduation: May 2027.'),
        ('Fraud analyst', 'Support Services Group, FanDuel account. Joined July 2025. Investigated identity theft, fraud and unusual transaction patterns.'),
        ('Systems experience', 'Building and repairing PCs since 2014, including component diagnostics, firmware configuration and thermal management.'),
        ('Selected projects', 'Rally Pickleball: Django league management. Portfolio assistant: self-hosted language model integration. Game ratings: supervised classification and error analysis.')]),
    'contact': ('Contact', 'For interview inquiries or a walkthrough of a project, reach me at my Baylor email address.', [('Email', 'will_hall1@baylor.edu'), ('GitHub', 'github.com/willcoded0')]),
}


def page(request, key):
    heading, intro, items = PAGES[key]
    return render(request, 'page.html', dict(heading=heading, intro=intro, items=items, key=key))

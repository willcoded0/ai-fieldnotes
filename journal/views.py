from django.shortcuts import get_object_or_404, render
from .models import Project


def home(request):
    return render(request, 'home.html', {'projects': Project.objects.all()})


def projects(request):
    return render(request, 'projects.html', {'projects': Project.objects.all()})


def detail(request, slug):
    return render(request, 'detail.html', {'p': get_object_or_404(Project, slug=slug)})


PAGES = {
    'about': ('About the author', 'I’m William Hall, a Management Information Systems student at Baylor University in Waco, Texas.', [('What I build', 'I like projects with a clear handoff: a job search that ends in a spreadsheet, a prediction you can check against a label, or a league schedule someone can use courtside.'), ('Why this collection', 'These notes connect the tools to the decisions behind them. Each case separates the problem, implementation and evidence.')]),
    'skills': ('Tools of the trade', 'A working inventory, tied to projects rather than proficiency bars.', [('Python & scikit-learn', 'Train a classifier, inspect its confusion matrix, and compare predictions against held-out labels.'), ('Django & SQLite', 'Model leagues and projects, separate public views from organizer tools, and serve responsive interfaces.'), ('LangChain & n8n', 'Connect model responses to a search API and a spreadsheet. Split intake from execution and shape the handoff.'), ('JavaScript & local inference', 'Build a browser chat interface and connect it to an Ollama-backed assistant through a server-side proxy.')]),
    'resume': ('Résumé', 'William Hall · Management Information Systems · Waco, Texas', [('Education', 'Baylor University | B.B.A. in Management Information Systems, expected May 2027.'), ('Fraud analyst', 'Support Services Group, FanDuel account | Joined July 2025. Investigated identity theft, fraud and transaction anomalies.'), ('Technical experience', 'Self-directed PC hardware and systems engineering since 2014, including system builds, diagnostics, firmware configuration and thermal management.')]),
    'contact': ('Get in touch', 'For questions about a build, an interview, or a project walkthrough.', [('University email', 'will_hall1@baylor.edu'), ('Code', 'github.com/willcoded0')]),
}


def page(request, key):
    heading, intro, items = PAGES[key]
    return render(request, 'page.html', dict(heading=heading, intro=intro, items=items, key=key))

"""Small, transparent public-facts fallback, not a substitute language model."""

import re

from .models import Project
from .views import PAGES


PROJECT_TERMS = {
    'r-study-buddy': ('study buddy', 'chatbase', 'chatbot', 'r tutor'),
    'n8n-job-search': ('n8n', 'workflow'),
    'langchain-agent': ('langchain', 'two-agent', 'two agent'),
    'media-studio': ('bhojwaninator', 'veo', 'movie', 'trailer', 'film'),
    'game-ratings': ('game', 'ratings', 'classifier', 'classification', 'machine learning'),
    'rally-pickleball': ('rally', 'pickleball', 'league', 'django'),
}


def answer_from_public_pages(messages):
    question = messages[-1]['content'].lower()
    words = set(re.findall(r'[a-z0-9]+', question))

    def mentions(*stems):
        return any(word.startswith(stem) for word in words for stem in stems)

    # Never infer sensitive or unpublished facts from the user's question.
    if mentions('gpa', 'grade', 'salary', 'password', 'secret', 'phone'):
        return ('That information is not included in this public portfolio. '
                'You can contact William at will_hall1@baylor.edu.')

    projects = list(Project.objects.all())
    scored = [(sum(term in question for term in PROJECT_TERMS.get(p.slug, ())), p)
              for p in projects]
    matches = sorted((item for item in scored if item[0]), key=lambda item: item[0], reverse=True)
    if not matches and mentions('tool', 'challenge', 'learn', 'feature', 'role', 'contribut'):
        # Resolve a short follow-up from the most recent actual visitor question.
        previous = next((m['content'].lower() for m in reversed(messages[:-1])
                         if m['role'] == 'user'), '')
        matches = [(1, p) for p in projects
                   if any(term in previous for term in PROJECT_TERMS.get(p.slug, ()))]
    if matches:
        project = matches[0][1]
        if mentions('challenge', 'difficul'):
            detail = project.challenge
        elif mentions('learn', 'lesson'):
            detail = project.lesson
        elif mentions('role', 'contribut'):
            detail = project.role
        elif mentions('feature'):
            detail = project.features
        else:
            detail = f'{project.problem} Tools used: {project.tools}.'
        return f'From William\'s published {project.title} project page:\n"{project.summary}"\n\n"{detail}"'

    resume = dict(PAGES['resume'][2])
    if mentions('contact', 'email', 'reach', 'github'):
        return 'You can contact William at will_hall1@baylor.edu. His GitHub profile is github.com/willcoded0.'
    if mentions('stud', 'educat', 'univers', 'school', 'colleg', 'degree', 'major', 'graduat'):
        return f"William's education: {resume['Education']}"
    if mentions('skill', 'technolog', 'language', 'technical'):
        return 'William\'s published technical skills include ' + '; '.join(title for title, _ in PAGES['skills'][2]) + '.'
    if mentions('work', 'employ', 'experien', 'career', 'job', 'fanduel', 'foundation'):
        return (f"William's current AI and data-reporting work: {resume['AI & data reporting']} "
                f"His previous fraud-analyst role: {resume['Fraud analyst']}")
    if mentions('build', 'built', 'project', 'portfolio', 'creat'):
        return 'William\'s published projects are ' + '; '.join(p.title for p in projects) + '. Ask about one for its purpose, tools, challenges or his contribution.'
    if mentions('who', 'about', 'hello') or words & {'hi', 'hey'}:
        return f"William Hall: {resume['Education']} His current work: {resume['AI & data reporting']}"
    return ('I can look up William\'s education, work experience, technical skills and the six projects '
            'in this portfolio. I do not have a published answer to that specific question. '
            'For anything else, contact will_hall1@baylor.edu.')

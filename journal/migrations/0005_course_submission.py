from django.db import migrations


def align_coursework(apps, schema_editor):
    projects = apps.get_model('journal', 'Project').objects.using(schema_editor.connection.alias)
    projects.filter(slug='portfolio-assistant').update(
        slug='r-study-buddy', title='R Study Buddy', category='Course chatbot',
        summary='I built a Chatbase tutor that answers beginner R questions from three reference files and tells students when a question falls outside them.',
        problem='Students learning R can get stuck on a short error message without knowing which part of their code to check.',
        tools='Chatbase, R, tidyverse, ggplot2',
        features='Six conversation starters cover common questions about data frames, filtering, plots and missing values. Students can ask a follow-up without restating the original error.',
        role='I organized the reference material, wrote the tutor instructions and tested six questions plus a follow-up.',
        challenge='The tutor needed to recognize the edge of its material. I asked it to recommend a deep-learning package, a topic the three files do not cover. It directed me back to course resources.',
        lesson='The most useful test was an out-of-scope question. Correct R examples showed what the tutor could explain; the deep-learning question showed whether it knew when to stop.',
        link='https://www.chatbase.co/17UCmDJZhF2Y56Fqzrx_l/help',
        stages=['Student question', 'R reference material', 'Explanation or referral'])
    projects.filter(slug='n8n-job-search').update(summary='My n8n workflow takes a job request in chat, searches Adzuna and saves matching openings to Google Sheets.')
    projects.filter(slug='game-ratings').update(summary='My classifier predicted the correct age rating for 425 of 500 held-out video games (85% accuracy).')


class Migration(migrations.Migration):
    dependencies = [('journal', '0004_interviewer_edition')]
    operations = [migrations.RunPython(align_coursework, migrations.RunPython.noop)]

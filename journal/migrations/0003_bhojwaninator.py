from django.db import migrations


def update_case(apps, schema_editor):
    project = apps.get_model('journal', 'Project')
    project.objects.using(schema_editor.connection.alias).filter(slug='media-studio').update(
        title='The Bhojwaninator',
        summary='A team video project planned through storyboarding and generated primarily with Google Veo, with Gemini in a supporting role.',
        problem='Creative brief: turn a shared story into a sequence of AI-generated shots for a video clip.',
        tools='Google Veo (primary video generation tool) · Gemini (supporting tool) · Storyboarding',
        features='Team storyboarding and AI-generated footage. A source-photo contact sheet survives in the local pitch folder, but the finished clip has not yet been located.',
        role='I did much of the storyboarding and about half of the AI video generation. The finished piece was a team effort.',
        challenge='Interview prompt: Which storyboarded shot was hardest to translate into Veo footage, and what changed between attempts?',
        lesson='Interview prompt: Where did planning a shot in advance help most, and where did the generated footage change the plan?',
        stages=['Team storyboard', 'Veo shot generation', 'Team video clip'],
    )


class Migration(migrations.Migration):
    dependencies = [('journal', '0002_field_cases')]
    operations = [migrations.RunPython(update_case, migrations.RunPython.noop)]

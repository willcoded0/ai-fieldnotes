from django.db import migrations


def archive_r_demo(apps, schema_editor):
    projects = apps.get_model('journal', 'Project').objects.using(schema_editor.connection.alias)
    projects.filter(slug='r-study-buddy').update(link='')


class Migration(migrations.Migration):
    dependencies = [('journal', '0005_course_submission')]
    # Rolling back should not republish the retired tutor link.
    operations = [migrations.RunPython(archive_r_demo, migrations.RunPython.noop)]

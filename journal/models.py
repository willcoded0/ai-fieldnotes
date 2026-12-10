from django.db import models


class Project(models.Model):
    slug = models.SlugField(unique=True)
    title = models.CharField(max_length=150)
    category = models.CharField(max_length=80)
    summary = models.TextField()
    problem = models.TextField()
    tools = models.TextField()
    features = models.TextField()
    role = models.TextField()
    challenge = models.TextField()
    lesson = models.TextField()
    link = models.URLField(blank=True)
    visual = models.CharField(max_length=160, blank=True)
    stages = models.JSONField(default=list)

    class Meta:
        ordering = ['id']

    def __str__(self):
        return self.title

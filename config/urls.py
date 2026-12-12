from django.contrib import admin
from django.urls import path
from django.views.generic.base import RedirectView
from journal import views
from journal.assistant import assistant

urlpatterns = [
    path('', views.home, name='home'),
    path('api/assistant/', assistant, name='assistant'),
    path('projects/', views.projects, name='projects'),
    path('projects/portfolio-assistant/', RedirectView.as_view(pattern_name='detail', permanent=True), {'slug': 'r-study-buddy'}),
    path('projects/<slug:slug>/', views.detail, name='detail'),
    path('admin/', admin.site.urls),
] + [path(key + '/', views.page, {'key': key}, name=key) for key in views.PAGES]

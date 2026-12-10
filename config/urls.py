from django.contrib import admin
from django.urls import path
from journal import views

urlpatterns = [
    path('', views.home, name='home'),
    path('projects/', views.projects, name='projects'),
    path('projects/<slug:slug>/', views.detail, name='detail'),
    path('admin/', admin.site.urls),
] + [path(key + '/', views.page, {'key': key}, name=key) for key in views.PAGES]

from django.urls import path

from . import views

app_name = 'blog'
urlpatterns = [
    path(
        'memberships/',
    ),
    path('memberships/<int:id>/<str:name>', name='detail'),
]

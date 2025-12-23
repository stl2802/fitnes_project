from django.urls import path
from . import views

app_name = 'blog'
urlpatterns = [
    path('clubs/',),
    path('club/<int:id>/<int:city>/<int:street>/detail',name='detail'),
]

from django.urls import path

from . import views

app_name = 'services'
urlpatterns = [
    path('', views.workout_type_list, name='services_list'),
    path('<int:pk>/detail/', views.workout_type_detail, name='services_detail'),
]

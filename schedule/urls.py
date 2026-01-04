from django.urls import path
from . import views

app_name = 'schedule'

urlpatterns = [
    path('', views.ScheduleView.as_view(), name='index'),
    path('calendar/', views.schedule_calendar_view, name='calendar'),
    
    # API
    #path('api/json/', views.schedule_json_api, name='api_json'),
]

# на рассмотрении
admin_urlpatterns = [
    # Создание тренировки
    # path('create/', views.ExerciseCreateView.as_view(), name='create'),
    
    # Редактирование тренировки
    # path('<int:pk>/edit/', views.ExerciseUpdateView.as_view(), name='edit'),
    
    # Удаление тренировки
    # path('<int:pk>/delete/', views.ExerciseDeleteView.as_view(), name='delete'),
    
    # Статистика по тренировкам
    # path('stats/', views.ExerciseStatsView.as_view(), name='stats'),
]

#объединить или разделить по permission
# urlpatterns += admin_urlpatterns
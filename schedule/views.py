from django.shortcuts import render
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import F
from django.utils import timezone
from datetime import timedelta
from django.contrib.auth.decorators import login_required
from django.views.generic import ListView
from django.contrib.auth.mixins import LoginRequiredMixin
import json
from .utils import apply_exercise_filters

from .models import Exercise
from .filters import ExerciseFilterForm

class ScheduleView(LoginRequiredMixin, ListView):
    model = Exercise
    template_name = 'schedule/index.html'
    context_object_name = 'exercises'
    paginate_by = 10
    
    def get_queryset(self):
        queryset = Exercise.objects.all().select_related('coach', 'club', 'workout_type')
        
        form = ExerciseFilterForm(self.request.GET or None)
        
        if form.is_valid():
            queryset = apply_exercise_filters(queryset,form)
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filter_form'] = ExerciseFilterForm(self.request.GET or None)
        
        exercises = context['exercises']

        all_exercises = self.get_queryset()

        context['total_count'] = all_exercises.count()
        context['available_count'] = all_exercises.filter(current_participants__lt=F('max_participants')).count()
        
        # Сериализация данных для JS
        # schedule_data = []
        # for ex in exercises[:50]:
        #     schedule_data.append({
        #         'id': ex.id,
        #         'title': ex.name,
        #         'start': ex.start_datetime.isoformat(),
        #         'end': ex.end_datetime.isoformat() if ex.end_datetime else None,
        #         'coach': str(ex.coach),
        #         'available_spots': ex.spots_available,
        #         'color': '#1e88e5' if ex.spots_available > 0 else '#f44336',
        #     })
        
        #context['schedule_json'] = json.dumps(schedule_data)
        
        
        get_params = self.request.GET.copy()
        if 'page' in get_params:
            del get_params['page']
        context['get_params'] = get_params.urlencode()
        print(context)
        return context


@login_required
def schedule_calendar_view(request):
    form = ExerciseFilterForm(request.GET or None)
    exercises = Exercise.objects.filter(start_datetime__gte=timezone.now())
    
    if form.is_valid():
        exercises = apply_exercise_filters(exercises, form)
    

    
    exercises_by_date = {}
    for exercise in exercises.order_by('start_datetime'):
        day_str = exercise.start_datetime.date().isoformat()
        if day_str not in exercises_by_date:
            exercises_by_date[day_str] = []
        exercises_by_date[day_str].append(exercise)
    
    today = timezone.now().date()
    week_dates = [today + timedelta(days=i) for i in range(7)]
    
    context = {
        'exercises_by_date': exercises_by_date,
        'week_dates': week_dates,
        'today': today.isoformat(),
        'filter_form': form,
    }
    
    return render(request, 'schedule/calendar.html', context)


# API view для AJAX фильтрации
# from django.http import JsonResponse
# from django.views.decorators.http import require_GET

# @require_GET
# @login_required
# def schedule_json_api(request):
#     """API для получения расписания в JSON формате"""
#     form = ExerciseFilterForm(request.GET or None)
    
#     if form.is_valid():
#         # Применяем фильтры как в ScheduleView
#         exercises = Exercise.objects.filter(
#             start_datetime__gte=timezone.now()
#         )
        
#         # ... (применяем фильтры)
        
#         data = []
#         for ex in exercises[:100]:  # Ограничиваем
#             data.append({
#                 'id': ex.id,
#                 'title': ex.name,
#                 'start': ex.start_datetime.isoformat(),
#                 'end': ex.end_datetime.isoformat() if ex.end_datetime else None,
#                 'coach': {
#                     'id': ex.coach.id,
#                     'name': str(ex.coach),
#                 },
#                 'workout_type': str(ex.workout_type),
#                 'club': str(ex.club),
#                 'spots_available': ex.spots_available,
#                 'max_participants': ex.max_participants,
#                 'price': float(ex.price),
#                 'description': ex.description,
#             })
        
#         return JsonResponse({'data': data, 'count': len(data)})
    
#     return JsonResponse({'error': 'Invalid filters'}, status=400)
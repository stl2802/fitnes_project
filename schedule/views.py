from datetime import timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import F
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.generic import ListView

from .filters import ExerciseFilterForm
from .models import Exercise
from .utils import apply_exercise_filters


class ScheduleView(LoginRequiredMixin, ListView):
    model = Exercise
    template_name = 'schedule/index.html'
    context_object_name = 'exercises'
    paginate_by = 10

    def get_queryset(self):
        queryset = Exercise.objects.all().select_related(
            'coach', 'club', 'workout_type'
        )

        form = ExerciseFilterForm(self.request.GET or None)

        if form.is_valid():
            queryset = apply_exercise_filters(queryset, form)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filter_form'] = ExerciseFilterForm(self.request.GET or None)

        all_exercises = self.get_queryset()

        context['total_count'] = all_exercises.count()
        context['available_count'] = all_exercises.filter(
            current_participants__lt=F('max_participants')
        ).count()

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
        'today': today,
        'filter_form': form,
    }

    return render(request, 'schedule/calendar.html', context)


@login_required
def deleteSchedule(request, pk):
    schedule = get_object_or_404(Exercise, pk=pk)

    if request.user.id == schedule.coach.id:
        schedule.delete()
        return redirect('schedule:index')

    elif str(request.user) == str(schedule.coach):
        schedule.delete()
        return redirect('schedule:index')
    else:
        return redirect('schedule:index')


git commit -m "твой комментарий" --no-verify

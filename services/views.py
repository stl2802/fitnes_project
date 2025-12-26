from django.shortcuts import render, get_object_or_404
from .models import WorkoutType
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger

def workout_type_list(request):
    workout_type_list = WorkoutType.objects.all()
    paginator = Paginator(workout_type_list, 20)
    page_number = request.GET.get('page')
    
    try:
        workout_types = paginator.page(page_number)
    except PageNotAnInteger:
        workout_types = paginator.page(1)
    except EmptyPage:
        workout_types = paginator.page(paginator.num_pages)
    
    return render(request, 'services/list.html', {'workouts': workout_types})

def workout_type_detail(request, pk):
    workout_type = get_object_or_404(WorkoutType, pk=pk)
    return render(request, 'services/detail.html', {'workout': workout_type})
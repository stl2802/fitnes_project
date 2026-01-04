from django.db.models import Q, F
from django.utils import timezone
from datetime import datetime, time as time_cls
from datetime import timedelta

def apply_exercise_filters(queryset, form):
    if not hasattr(form, 'cleaned_data'):
        return queryset
    
    form_data = form.cleaned_data

    q_objects = Q()
    
    date_from = form_data.get('date_from')
    date_to = form_data.get('date_to')
    
    if date_from:
        q_objects &= Q(start_datetime__date__gte=date_from)
    
    if date_to:
        date_to_with_time = datetime.combine(date_to, time_cls.max)
        date_to_with_time = timezone.make_aware(date_to_with_time)
        q_objects &= Q(start_datetime__lte=date_to_with_time)
    
    workout_type = form_data.get('workout_type')
    if workout_type:
        q_objects &= Q(workout_type=workout_type)
    
    coach = form_data.get('coach')
    if coach:
        q_objects &= Q(coach=coach)
    
    club = form_data.get('club')
    if club:
        q_objects &= Q(club=club)
    
    availability = form_data.get('availability')
    if availability:
        if availability == 'available':
            q_objects &= Q(current_participants__lt=F('max_participants'))
        elif availability == 'full':
            q_objects &= Q(current_participants__gte=F('max_participants'))
        elif availability == 'free':
            q_objects &= Q(price=0)
        elif availability == 'paid':
            q_objects &= Q(price__gt=0)
    
    search = form_data.get('search')
    if search:
        search_q = Q(name__icontains=search) | Q(description__icontains=search)
        q_objects &= search_q
    
    time_of_day = form_data.get('time_of_day')
    if time_of_day:
        if time_of_day == 'morning':
            q_objects &= Q(start_datetime__hour__gte=6, start_datetime__hour__lt=12)
        elif time_of_day == 'day':
            q_objects &= Q(start_datetime__hour__gte=12, start_datetime__hour__lt=18)
        elif time_of_day == 'evening':
            q_objects &= Q(start_datetime__hour__gte=18, start_datetime__hour__lt=23)
    
    q_objects &= ~Q(start_datetime__lt=timezone.now() - timedelta(minutes=30))
    
    if coach and workout_type:
        complex_q = (
            Q(coach=coach) & Q(workout_type=workout_type)
        ) | (
            Q(price=0) & Q(current_participants__lt=F('max_participants'))
        )
        q_objects &= complex_q
    
    queryset = queryset.filter(q_objects)
    
    sort_by = form_data.get('sort_by')
    if sort_by:
        queryset = queryset.order_by(sort_by)
    else:
        queryset = queryset.order_by('start_datetime')
    
    return queryset
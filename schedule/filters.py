from django import forms
from django.utils import timezone
from .models import Exercise
from users.models import User
from clubs.models import Club
from services.models import WorkoutType

class ExerciseFilterForm(forms.Form):
    date_from = forms.DateField(
        label='С',
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        required=False
    )
    
    date_to = forms.DateField(
        label='По',
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        required=False
    )
    
    workout_type = forms.ModelChoiceField(
        queryset=WorkoutType.objects.all(),
        label='Тип тренировки',
        empty_label='Все типы',
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    coach = forms.ModelChoiceField(
        queryset=User.objects.filter(role=User.Role.TRAINER),
        label='Тренер',
        empty_label='Все тренеры',
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    club = forms.ModelChoiceField(
        queryset=Club.objects.all(),
        label='Клуб',
        empty_label='Все клубы',
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    availability = forms.ChoiceField(
        label='Доступность',
        choices=[
            ('', 'Все'),
            ('available', 'Есть места'),
            ('full', 'Заполнено'),
            ('free', 'Бесплатные'),
            ('paid', 'Платные'),
        ],
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    search = forms.CharField(
        label='Поиск по названию/описанию',
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Введите текст для поиска...'
        })
    )
    
    time_of_day = forms.ChoiceField(
        label='Время суток',
        choices=[
            ('', 'Любое время'),
            ('morning', 'Утро (6:00-12:00)'),
            ('day', 'День (12:00-18:00)'),
            ('evening', 'Вечер (18:00-23:00)'),
        ],
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    sort_by = forms.ChoiceField(
        label='Сортировать по',
        choices=[
            ('start_datetime', 'Дате (по возрастанию)'),
            ('-start_datetime', 'Дате (по убыванию)'),
            ('price', 'Цене (дешевые сначала)'),
            ('-price', 'Цене (дорогие сначала)'),
            ('spots_available', 'Свободным местам'),
        ],
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    def clean(self):
        cleaned_data = super().clean()
        date_from = cleaned_data.get('date_from')
        date_to = cleaned_data.get('date_to')
        
        if date_from and date_to and date_from > date_to:
            raise forms.ValidationError('Дата "С" не может быть позже даты "По"')
        
        return cleaned_data
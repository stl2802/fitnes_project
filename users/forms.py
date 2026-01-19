from django import forms
from django.contrib.auth.forms import UserChangeForm, UserCreationForm

from .models import User


class UserRegisterForm(UserCreationForm):
    email = forms.EmailField(required=True, label='Email')
    first_name = forms.CharField(max_length=150, label='Имя')
    last_name = forms.CharField(max_length=150, label='Фамилия')
    birth_date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date'}), label='Дата рождения'
    )
    phone = forms.CharField(max_length=20, required=False, label='Телефон')

    class Meta:
        model = User
        fields = [
            'email',
            'first_name',
            'last_name',
            'birth_date',
            'phone',
            'password1',
            'password2',
        ]


class UserUpdateForm(UserChangeForm):
    password = None  # Исключаем поле пароля из формы

    class Meta:
        model = User
        fields = ['email', 'first_name', 'last_name', 'birth_date', 'phone', 'avatar']
        widgets = {
            'birth_date': forms.DateInput(attrs={'type': 'date'}),
        }

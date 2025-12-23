# admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.html import format_html
from django.utils import timezone
from django.urls import reverse
from django import forms
from .models import User


class UserCreationForm(forms.ModelForm):
    """Форма создания пользователя"""
    password1 = forms.CharField(
        label='Пароль',
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}),
        strip=False,
        help_text="Введите пароль",
    )
    password2 = forms.CharField(
        label='Подтверждение пароля',
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}),
        strip=False,
        help_text="Введите пароль еще раз",
    )
    
    class Meta:
        model = User
        fields = (
            'email', 'first_name', 'last_name', 'birth_date', 'phone',
            'role', 'specialization', 'work_experience', 
            'trainer_rating', 'is_available', 'avatar'
        )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Сначала скрываем поля тренера
        self.fields['specialization'].required = False
        self.fields['work_experience'].required = False
        self.fields['trainer_rating'].required = False
    
    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get("password1")
        password2 = cleaned_data.get("password2")
        role = cleaned_data.get("role")
        
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("Пароли не совпадают")
        
        # Если роль - тренер, проверяем обязательные поля
        if role == User.Role.TRAINER:
            if not cleaned_data.get('specialization'):
                self.add_error('specialization', 'Это поле обязательно для тренера')
            if not cleaned_data.get('work_experience'):
                self.add_error('work_experience', 'Это поле обязательно для тренера')
        
        return cleaned_data
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password1"])
        
        # Устанавливаем дефолтные значения для тренера
        if user.role == User.Role.TRAINER:
            if not user.specialization:
                user.specialization = 'Общая подготовка'
            if user.work_experience is None:
                user.work_experience = 0
            if user.trainer_rating is None:
                user.trainer_rating = 0.0
        
        if commit:
            user.save()
        
        return user


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    add_form = UserCreationForm
    
    class Media:
        js = ('admin/js/user_admin.js',)
        css = {
            'all': ('admin/css/user_admin.css',)
        }

    # Основные настройки
    list_display = (
        'avatar_small',
        'email_column',
        'full_name_column',
        'role_display',
        'phone_column',
        'is_active',
        'registration_date',
    )
    
    list_display_links = ('avatar_small', 'email_column', 'full_name_column')
    
    # Фильтры
    list_filter = (
        'role',
        'is_staff',
        'is_superuser',
        'is_active',
        'is_available',
        'date_joined',
    )
    
    # Поиск
    search_fields = ('email', 'first_name', 'last_name', 'phone')
    
    # Иерархия дат
    date_hierarchy = 'date_joined'
    
    # Отношения
    filter_horizontal = ('groups', 'user_permissions')
    
    # Только для чтения
    readonly_fields = (
        'last_login',
        'date_joined',
        'password_info',
        'age_calculated',
        'avatar_preview',
    )
    
    # Быстрое редактирование
    list_editable = ('is_active',)
    
    # Сортировка и пагинация
    ordering = ('-date_joined',)
    list_per_page = 50
    
    # ============== КАСТОМНЫЕ МЕТОДЫ ==============
    
    @admin.display(description='')
    def avatar_small(self, obj):
        if obj.avatar:
            return format_html(
                '<img src="{}" width="40" height="40" style="border-radius: 50%; object-fit: cover;">',
                obj.avatar.url
            )
        return ''
    
    @admin.display(description='Email', ordering='email')
    def email_column(self, obj):
        return obj.email
    
    @admin.display(description='ФИО', ordering='last_name')
    def full_name_column(self, obj):
        name = obj.get_full_name()
        if not name:
            return '—'
        return name
    
    @admin.display(description='Телефон')
    def phone_column(self, obj):
        if not obj.phone:
            return '—'
        return obj.phone
    
    @admin.display(description='Роль', ordering='role')
    def role_display(self, obj):
        return obj.get_role_display()
    
    @admin.display(description='Регистрация', ordering='date_joined')
    def registration_date(self, obj):
        return obj.date_joined.strftime('%d.%m.%Y')
    
    @admin.display(description='Возраст')
    def age_calculated(self, obj):
        if not obj.birth_date:
            return '—'
        
        today = timezone.now().date()
        age = today.year - obj.birth_date.year
        
        if today.month < obj.birth_date.month or (today.month == obj.birth_date.month and today.day < obj.birth_date.day):
            age -= 1
        
        return f'{age} лет'
    
    @admin.display(description='Аватар')
    def avatar_preview(self, obj):
        if obj.avatar:
            return format_html(
                '<img src="{}" style="max-width: 200px; max-height: 200px;">',
                obj.avatar.url
            )
        return '—'
    
    @admin.display(description='Пароль')
    def password_info(self, obj):
        if obj.pk:
            return format_html(
                '<a href="{}">Изменить пароль</a>',
                reverse('admin:auth_user_password_change', args=[obj.pk])
            )
        return ''
    
    # ============== ФОРМЫ ==============
    
    def get_fieldsets(self, request, obj=None):
        """Поля для редактирования существующего пользователя"""
        fieldsets = [
            (None, {
                'fields': ('email', 'password', 'password_info')
            }),
            ('Личные данные', {
                'fields': (
                    ('first_name', 'last_name'),
                    'birth_date',
                    'age_calculated',
                    'phone',
                    'avatar',
                    'avatar_preview',
                )
            }),
            ('Роль и доступ', {
                'fields': ('role', 'is_staff', 'is_superuser', 'is_active')
            }),
            ('Права доступа', {
                'fields': ('groups', 'user_permissions'),
                'classes': ('collapse',)
            }),
            ('Системная информация', {
                'fields': ('last_login', 'date_joined'),
                'classes': ('collapse',)
            }),
        ]
        
        # Добавляем поля тренера только если пользователь тренер
        if obj and obj.role == User.Role.TRAINER:
            fieldsets.insert(3, ('Данные тренера', {
                'fields': ('specialization', 'work_experience', 'trainer_rating', 'is_available')
            }))
        
        return tuple(fieldsets)
    
    def get_add_fieldsets(self, request, obj=None):
        """Поля для создания нового пользователя - ВСЕГДА показываем все поля"""
        return (
            (None, {
                'classes': ('wide',),
                'fields': ('email', 'password1', 'password2'),
            }),
            ('Личные данные', {
                'fields': ('first_name', 'last_name', 'birth_date', 'phone', 'avatar'),
            }),
            ('Роль и доступ', {
                'fields': ('role', 'is_staff', 'is_superuser', 'is_active'),
            }),
            ('Данные тренера (только для тренеров)', {
                'fields': ('specialization', 'work_experience', 'trainer_rating', 'is_available'),
                'classes': ('trainer-fields',),
            }),
        )
    
    # ============== JavaScript для динамического отображения ==============
    
    class Media:
        js = ('admin/js/user_admin.js',)
    
    def render_change_form(self, request, context, add=False, change=False, form_url='', obj=None):
        # Добавляем в контекст флаг, что это форма создания
        context['is_add_form'] = add
        return super().render_change_form(request, context, add, change, form_url, obj)
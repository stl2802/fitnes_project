from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.translation import gettext_lazy as _
from .models import User


class CustomUserAdmin(UserAdmin):
    """Кастомная админка для модели User"""
    
    # Поля, отображаемые в списке пользователей
    list_display = (
        'email', 
        'full_name', 
        'role', 
        'is_trainer',
        'is_staff', 
        'is_superuser', 
        'is_active',
        'is_busy'
    )
    
    # Поля для фильтрации
    list_filter = (
        'role',
        'is_staff', 
        'is_superuser', 
        'is_active',
        'is_available',
        'date_joined'
    )
    
    # Поля для поиска
    search_fields = (
        'email',
        'first_name',
        'last_name',
        'phone',
        'specialization'
    )
    
    # Поля, по которым можно кликнуть в списке
    list_display_links = ('email', 'full_name')
    
    # Упорядочивание
    ordering = ('-date_joined', 'email')
    
    # Количество элементов на странице
    list_per_page = 25
    
    # Группировка полей в форме редактирования
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        (_('Персональная информация'), {
            'fields': (
                'first_name',
                'last_name',
                'phone',
                'birth_date',
                'avatar'
            )
        }),
        (_('Роль и специализация'), {
            'fields': (
                'role',
                'specialization',
                'work_experience',
                'trainer_rating',
                'is_available'
            )
        }),
        (_('Права доступа'), {
            'fields': (
                'is_active',
                'is_staff',
                'is_superuser',
                'groups',
                'user_permissions'
            )
        }),
        (_('Важные даты'), {
            'fields': (
                'last_login',
                'date_joined'
            )
        }),
    )
    
    # Поля при создании пользователя
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'email',
                'first_name',
                'last_name',
                'password1',
                'password2',
                'role',
                'phone',
                'birth_date'
            ),
        }),
    )
    
    # Поля только для чтения
    readonly_fields = (
        'last_login',
        'date_joined',
        'full_name',
        'is_trainer',
        'is_busy'
    )
    
    # Настройка отображения связанных объектов
    filter_horizontal = ('groups', 'user_permissions',)
    
    # Дополнительные методы для отображения в списке
    def full_name(self, obj):
        return obj.full_name
    full_name.short_description = _('Полное имя')
    
    def is_trainer(self, obj):
        return obj.is_trainer
    is_trainer.short_description = _('Тренер?')
    is_trainer.boolean = True
    
    def is_busy(self, obj):
        return obj.is_busy
    is_busy.short_description = _('Занят?')
    is_busy.boolean = True


# Регистрация модели в админке
admin.site.register(User, CustomUserAdmin)
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.translation import gettext_lazy as _
from import_export.admin import ImportExportModelAdmin
from simple_history.admin import SimpleHistoryAdmin

from .models import User


class CustomUserAdmin(SimpleHistoryAdmin, UserAdmin, ImportExportModelAdmin):
    list_display = (
        'email',
        'role',
        'phone',
        'is_available',
        'trainer_rating',
        'is_staff',
        'is_active',
        'username',
    )

    history_list_display = ('email', 'role')

    list_filter = (
        'role',
        'is_staff',
        'is_superuser',
        'is_active',
        'is_available',
        'date_joined',
    )

    search_fields = ('email', 'first_name', 'last_name', 'phone', 'specialization')

    list_display_links = ('email',)

    ordering = ('-date_joined', 'email')
    list_per_page = 50

    # --- ПРИ РЕДАКТИРОВАНИИ ---
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        (
            _('Персональная информация'),
            {'fields': ('first_name', 'last_name', 'phone', 'birth_date', 'avatar')},
        ),
        (
            _('Роль и специализация'),
            {
                'fields': (
                    'role',
                    'specialization',
                    'work_experience',
                    'trainer_rating',
                    'is_available',
                )
            },
        ),
        (
            _('Права доступа'),
            {
                'fields': (
                    'is_active',
                    'is_staff',
                    'is_superuser',
                    'groups',
                    'user_permissions',
                )
            },
        ),
        (_('Важные даты'), {'fields': ('last_login', 'date_joined')}),
    )

    # --- ПРИ СОЗДАНИИ НОВОГО ПОЛЬЗОВАТЕЛЯ ---
    add_fieldsets = (
        (
            None,
            {
                'classes': ('wide',),
                'fields': (
                    'email',
                    'first_name',
                    'last_name',
                    'password1',
                    'password2',
                    'role',
                    'phone',
                    'birth_date',
                    'avatar',
                    'specialization',
                    'work_experience',
                    'trainer_rating',
                    'is_available',
                    'is_active',
                    'is_staff',
                    'is_superuser',
                ),
            },
        ),
    )

    # Поля только для чтения
    readonly_fields = (
        'last_login',
        'date_joined',
        'full_name',
        'is_trainer',
        'is_busy',
    )

    filter_horizontal = (
        'groups',
        'user_permissions',
    )

    # Кастомные методы
    def full_name(self, obj):
        return obj.full_name

    full_name.short_description = _('Полное имя')

    def is_trainer(self, obj):
        return obj.is_trainer

    is_trainer.short_description = _('Тренер')
    is_trainer.boolean = True

    def is_busy(self, obj):
        return obj.is_busy

    is_busy.short_description = _('Занят')
    is_busy.boolean = True

    # Умное сохранение в админке
    def save_model(self, request, obj, form, change):
        """Автоматически очищаем поля тренера если роль не 'тренер'"""
        if obj.role != User.Role.TRAINER:
            obj.specialization = None
            obj.work_experience = 0
            obj.trainer_rating = 0.0
            obj.is_available = True
        super().save_model(request, obj, form, change)

    # Динамические поля в зависимости от роли
    def get_fieldsets(self, request, obj=None):
        """Динамически меняем fieldsets в зависимости от наличия объекта"""
        if not obj:
            # При создании используем add_fieldsets
            return self.add_fieldsets
        return super().get_fieldsets(request, obj)

    def get_form(self, request, obj=None, **kwargs):
        """Динамически меняем форму в зависимости от роли"""
        form = super().get_form(request, obj, **kwargs)

        # Если это создание нового пользователя или редактирование существующего
        if not obj:
            # При создании показываем все поля из add_fieldsets
            pass
        else:
            # При редактировании можно добавить логику скрытия полей
            # в зависимости от роли
            pass

        return form


# Регистрация модели
admin.site.register(User, CustomUserAdmin)

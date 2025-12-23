from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.html import format_html
from django.utils import timezone
from .models import User

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = (
        'email_with_icon',
        'full_name_display',
        'phone_display',
        'user_type_display',
        'is_active_display',
        'date_joined_short',
        'last_login_display',
        'trainer_rating_stars',
    )
    

    list_display_links = ('email_with_icon', 'full_name_display')
    
    list_filter = (
        'is_trainer',
        'is_client',
        'is_manager',
        'is_staff',
        'is_superuser',
        'is_active',
        'is_available',
        'date_joined',
        'last_login',
        ('specialization', admin.EmptyFieldListFilter),
    )
    
    search_fields = (
        'email',
        'first_name',
        'last_name',
        'phone',
        'specialization',
    )
    
    date_hierarchy = 'date_joined'
    
    filter_horizontal = ('groups', 'user_permissions')
    
    raw_id_fields = () 
    
    readonly_fields = (
        'last_login',
        'date_joined',
        'password_info',
        'age_display',
        'trainer_status_display',
        'avatar_preview',
    )
    
    fieldsets = (
        ('Учетные данные', {
            'fields': (
                'email',
                'password_info',
                ('first_name', 'last_name'),
            )
        }),
        ('Контактная информация', {
            'fields': (
                'phone_display',
                'birth_date',
                'age_display',
                'avatar',
                'avatar_preview',
            ),
            'classes': ('wide',)
        }),
        ('Роли и статусы', {
            'fields': (
                'is_client',
                'is_trainer',
                'is_manager',
                'is_staff',
                'is_superuser',
                'is_active',
            )
        }),
        ('Данные тренера', {
            'fields': (
                'specialization',
                'work_experience',
                'trainer_rating',
                'is_available',
                'trainer_status_display',
            ),
            'classes': ('collapse',)
        }),
        ('Права доступа', {
            'fields': (
                'groups',
                'user_permissions',
            ),
            'classes': ('collapse',)
        }),
        ('Системная информация', {
            'fields': (
                'last_login',
                'date_joined',
            ),
            'classes': ('collapse',)
        }),
    )
    
    # ============== 10. inlines ==============

    
    @admin.display(description='Email', ordering='email')
    def email_with_icon(self, obj):
        if obj.is_superuser:
            icon = 'корона'
        elif obj.is_trainer:
            icon = 'тренер'
        elif obj.is_manager:
            icon = 'менеджер'
        else:
            icon = 'пользователь'
        
        return format_html('{} {}', icon, obj.email)
    
    @admin.display(description='ФИО', ordering='last_name')
    def full_name_display(self, obj):
        name = obj.get_full_name()
        if not name:
            return format_html('<span style="color: #999;">Не указано</span>')
        return name
    
    @admin.display(description='Телефон')
    def phone_display(self, obj):
        if not obj.phone:
            return format_html('<span style="color: #999;">—</span>')
        clean_phone = ''.join(filter(str.isdigit, obj.phone))
        return format_html(
            '<a href="tel:+{}" style="text-decoration: none; color: #007bff;"> {}</a>',
            clean_phone[-10:],
            obj.phone
        )
    
    @admin.display(description='Тип пользователя')
    def user_type_display(self, obj):
        types = []
        if obj.is_trainer:
            types.append(('Тренер', '#ff6b6b'))
        if obj.is_client:
            types.append(('Клиент', '#4ecdc4'))
        if obj.is_superuser:
            types.append(('Админ', '#ff9ff3'))
        
        if not types:
            return format_html('<span style="color: #999;">—</span>')
        
        html_parts = []
        for label, color in types:
            html_parts.append(
                f'<span style="background: {color}; color: white; '
                f'padding: 2px 6px; border-radius: 3px; margin-right: 3px; '
                f'font-size: 12px;">{label}</span>'
            )
        
        return format_html(' '.join(html_parts))
    
    @admin.display(description='Активен', boolean=True)
    def is_active_display(self, obj):
        if obj.is_active:
            return format_html(
                '<span style="color: green; font-weight: bold;">✓</span>'
            )
        return format_html(
            '<span style="color: red; font-weight: bold;">✗</span>'
        )
    
    @admin.display(description='Дата регистрации', ordering='date_joined')
    def date_joined_short(self, obj):
        now = timezone.now()
        delta = now - obj.date_joined
        
        if delta.days == 0:
            return "Сегодня"
        elif delta.days == 1:
            return "Вчера"
        elif delta.days < 7:
            return f"{delta.days} дн. назад"
        
        return obj.date_joined.strftime('%d.%m.%y')
    
    @admin.display(description='Последний вход')
    def last_login_display(self, obj):
        if not obj.last_login:
            return format_html('<span style="color: #999;">Никогда</span>')
        
        now = timezone.now()
        delta = now - obj.last_login
        
        if delta.days == 0:
            if delta.seconds < 3600:
                return f"{delta.seconds // 60} мин. назад"
            return f"{delta.seconds // 3600} ч. назад"
        
        return obj.last_login.strftime('%d.%m %H:%M')
    
    @admin.display(description='Рейтинг', ordering='trainer_rating')
    def trainer_rating_stars(self, obj):
        if not obj.is_trainer or obj.trainer_rating == 0:
            return format_html('<span style="color: #999;">—</span>')
        
        stars = ''
        full_stars = int(obj.trainer_rating)
        half_star = obj.trainer_rating - full_stars >= 0.5
        
        for i in range(5):
            if i < full_stars:
                stars += '⭐'
            elif i == full_stars and half_star:
                stars += '✨'
            else:
                stars += '☆'
        
        return format_html('{} <small style="color: #666;">{:.1f}</small>', stars, obj.trainer_rating)
    
    @admin.display(description='Возраст')
    def age_display(self, obj):
        if not obj.birth_date:
            return "Не указано"
        
        today = timezone.now().date()
        age = today.year - obj.birth_date.year

        if today.month < obj.birth_date.month or (today.month == obj.birth_date.month and today.day < obj.birth_date.day):
            age -= 1
        
        return f"{age} лет"
    age_display.short_description = 'Возраст'
    
    @admin.display(description='Статус тренера')
    def trainer_status_display(self, obj):
        if not obj.is_trainer:
            return format_html('<span style="color: #999;">Не тренер</span>')
        
        if obj.is_available:
            if hasattr(obj, 'is_busy') and obj.is_busy:
                return format_html(
                    '<span style="color: orange; font-weight: bold;">'
                    'Занят (ведет тренировку)'
                    '</span>'
                )
            return format_html(
                '<span style="color: green; font-weight: bold;">'
                'Доступен для записи'
                '</span>'
            )
        else:
            return format_html(
                '<span style="color: red; font-weight: bold;">'
                'Не доступен'
                '</span>'
            )
    
    @admin.display(description='Превью аватара')
    def avatar_preview(self, obj):
        if obj.avatar:
            return format_html(
                '<img src="{}" style="max-width: 200px; max-height: 200px; '
                'border-radius: 10px; border: 2px solid #ddd;" />',
                obj.avatar.url
            )
        return format_html(
            '<div style="width: 200px; height: 200px; background: #f0f0f0; '
            'border-radius: 10px; display: flex; align-items: center; '
            'justify-content: center; color: #999; border: 2px dashed #ccc;">'
            'Нет аватара'
            '</div>'
        )
    
    @admin.display(description='Информация о пароле')
    def password_info(self, obj):
        return format_html(
            '<div style="background: #f8f9fa; padding: 10px; border-radius: 5px; '
            'border: 1px solid #dee2e6;">'
            '<strong>Пароль хранится в зашифрованном виде</strong><br>'
            '<small style="color: #666;">'
            'Алгоритм: PBKDF2 SHA256<br>'
            'Длина хэша: {} символов<br>'
            '<a href="../password/" style="color: #007bff;">Изменить пароль</a>'
            '</small>'
            '</div>',
            len(obj.password)
        )
    
    
    ordering = ('-date_joined',)
    
    list_per_page = 25
    
    preserve_filters = True
    
    show_full_result_count = True
    
    
    actions = ['make_trainer', 'make_client', 'deactivate_users']
    
    @admin.action(description='Сделать тренером')
    def make_trainer(self, request, queryset):
        updated = queryset.update(is_trainer=True)
        self.message_user(request, f'{updated} пользователей назначены тренерами')
    
    @admin.action(description='Сделать клиентом')
    def make_client(self, request, queryset):
        updated = queryset.update(is_client=True, is_trainer=False)
        self.message_user(request, f'{updated} пользователей назначены клиентами')
    
    @admin.action(description='Деактивировать')
    def deactivate_users(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} пользователей деактивировано')
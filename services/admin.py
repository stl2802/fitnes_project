# workout_types/admin.py
from django.contrib import admin
from django.utils.html import format_html
from django.utils import timezone
from .models import WorkoutType

@admin.register(WorkoutType)
class WorkoutTypeAdmin(admin.ModelAdmin):
    list_display = (
        'name_with_emoji',
        'category_display',
        'difficulty_badge',
        'rating_stars',
        'duration_display',
        'calories_badge',
        'target_muscles_short',
        'is_popular_display',
        'updated_recently',
    )
    
    list_display_links = ('name_with_emoji', 'category_display')
    
    list_filter = (
        'category',
        'difficulty',
        'rating',
        ('duration_minutes', admin.RangeFilter),
        ('calories_burned', admin.RangeFilter),
        'created_at',
        'updated_at',
    )
    
    search_fields = (
        'name',
        'description',
        'exercises_list',
        'required_equipment',
        'target_muscles',
    )
    
    date_hierarchy = 'created_at'
    
    filter_horizontal = ()
    
    raw_id_fields = ()
    
    readonly_fields = (
        'created_at',
        'updated_at',
        'description_preview',
        'exercises_count',
        'popularity_score',
        'calories_per_minute',
    )
    
    fieldsets = (
        ('Основная информация', {
            'fields': (
                'name',
                'description',
                'description_preview',
                ('category', 'difficulty'),
                'rating',
                'rating_stars',
            )
        }),
        ('Содержание тренировки', {
            'fields': (
                'exercises_list',
                'exercises_count',
                'required_equipment',
                'target_muscles',
            ),
            'classes': ('wide', 'collapse')
        }),
        ('Параметры', {
            'fields': (
                'duration_minutes',
                'calories_burned',
                'calories_per_minute',
                'popularity_score',
            )
        }),
        ('Статистика', {
            'fields': (
                'created_at',
                'updated_at',
            ),
            'classes': ('collapse',)
        }),
    )
    
    # ============== 10. inlines ==============
    
    @admin.display(description='Название', ordering='name')
    def name(self, obj):
        return format_html('{}', obj.name)
    
    @admin.display(description='Категория', ordering='category')
    def category_display(self, obj):
        colors = {
            'CA': '#ff6b6b', 
            'ST': '#4ecdc4', 
            'FL': '#45b7d1', 
            'MA': '#feca57',  
            'WA': '#54a0ff', 
            'DA': '#ff9ff3', 
            'RE': '#00d2d3',
        }
        color = colors.get(obj.category, '#999')
        return format_html(
            '<span style="background: {}; color: white; padding: 3px 8px; '
            'border-radius: 12px; font-size: 12px; font-weight: bold;">{}</span>',
            color, obj.get_category_display()
        )
    
    @admin.display(description='Сложность', ordering='difficulty')
    def difficulty_badge(self, obj):
        difficulty_data = {
            'BG': ( 'Для лохов', '#2ecc71'),
            'IM': ( 'Норм', '#f1c40f'),
            'AD': ( 'Жесть', '#e74c3c'),
            'EX': ( 'Капец', '#2c3e50'),
        }
        text, color = difficulty_data.get(obj.difficulty, ('Неизвестно', '#999'))
        
        return format_html(
            '<span style="display: inline-flex; align-items: center; gap: 5px; '
            'background: {}; color: white; padding: 3px 10px; border-radius: 15px; '
            'font-size: 12px; font-weight: bold;">{}</span>',
            color, text
        )
    
    @admin.display(description='Рейтинг', ordering='rating')
    def rating_stars(self, obj):
        if obj.rating == 0:
            return format_html('<span style="color: #999;">—</span>')
        
        if obj.rating > 5:
            color = '#27ae60'
        elif obj.rating > 0:
            color = '#f39c12'
        elif obj.rating > -5:
            color = '#e74c3c'
        else:
            color = '#7f8c8d'
        
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color, obj.rating
        )
    
    @admin.display(description='Длительность')
    def duration_display(self, obj):
        """Длительность в читаемом формате"""
        hours = obj.duration_minutes // 60
        minutes = obj.duration_minutes % 60
        
        if hours > 0:
            return format_html(
                '<span style="display: inline-flex; align-items: center; gap: 3px;">'
                '⏱️ {}ч {}м</span>',
                hours, minutes
            )
        return format_html(
            '<span style="display: inline-flex; align-items: center; gap: 3px;">'
            '⏱️ {}м</span>',
            minutes
        )
    
    @admin.display(description='Калории', ordering='calories_burned')
    def calories_badge(self, obj):
        """Количество калорий с иконкой огня"""
        # Определяем интенсивность по калориям
        if obj.calories_burned > 500:
            intensity = '🔥🔥🔥'
            color = '#e74c3c'
        elif obj.calories_burned > 300:
            intensity = '🔥🔥'
            color = '#e67e22'
        elif obj.calories_burned > 100:
            intensity = '🔥'
            color = '#f1c40f'
        else:
            intensity = '🕯️'
            color = '#95a5a6'
        
        return format_html(
            '<span style="display: inline-flex; align-items: center; gap: 5px; '
            'background: {}; color: white; padding: 3px 10px; border-radius: 15px; '
            'font-size: 12px; font-weight: bold;">{} {} ккал</span>',
            color, intensity, obj.calories_burned
        )
    
    @admin.display(description='Мышцы')
    def target_muscles_short(self, obj):
        """Сокращенный список мышц"""
        if not obj.target_muscles:
            return format_html('<span style="color: #999;">—</span>')
        
        # Берем только первые 20 символов
        if len(obj.target_muscles) > 20:
            return obj.target_muscles[:20] + '...'
        return obj.target_muscles
    
    @admin.display(description='Популярность', boolean=True)
    def is_popular_display(self, obj):
        """Индикатор популярности по рейтингу"""
        if obj.rating >= 7:
            return format_html(
                '<span style="color: #e74c3c; font-weight: bold;">🔥 ПОПУЛЯРНА!</span>'
            )
        elif obj.rating >= 4:
            return format_html(
                '<span style="color: #27ae60; font-weight: bold;">👍 Норм</span>'
            )
        elif obj.rating >= 0:
            return format_html(
                '<span style="color: #f39c12; font-weight: bold;">😐 Среднячок</span>'
            )
        else:
            return format_html(
                '<span style="color: #7f8c8d; font-weight: bold;">💩 Говно</span>'
            )
    
    @admin.display(description='Обновлено', ordering='updated_at')
    def updated_recently(self, obj):
        """Показывает, как давно обновлялось"""
        now = timezone.now()
        delta = now - obj.updated_at
        
        if delta.days == 0:
            if delta.seconds < 3600:
                return format_html(
                    '<span style="color: #27ae60; font-weight: bold;">'
                    '🔄 {} мин. назад</span>',
                    delta.seconds // 60
                )
            return format_html(
                '<span style="color: #2ecc71;">🔄 {} ч. назад</span>',
                delta.seconds // 3600
            )
        elif delta.days < 7:
            return format_html(
                '<span style="color: #f39c12;">📅 {} дн. назад</span>',
                delta.days
            )
        
        return obj.updated_at.strftime('%d.%m.%y')
    
    # ============== Методы для readonly_fields ==============
    
    @admin.display(description='Превью описания')
    def description_preview(self, obj):
        """Превью описания (первые 200 символов)"""
        if not obj.description:
            return format_html('<span style="color: #999;">Нет описания</span>')
        
        preview = obj.description[:200]
        if len(obj.description) > 200:
            preview += '...'
        
        return format_html(
            '<div style="background: #f8f9fa; padding: 10px; '
            'border-radius: 5px; border: 1px solid #dee2e6; '
            'max-height: 150px; overflow-y: auto;">{}</div>',
            preview.replace('\n', '<br>')
        )
    
    @admin.display(description='Упражнений')
    def exercises_count(self, obj):
        """Количество упражнений в списке"""
        if not obj.exercises_list:
            return format_html('<span style="color: #999;">0</span>')
        
        # Считаем количество строк (каждая строка - упражнение)
        lines = [line.strip() for line in obj.exercises_list.split('\n') if line.strip()]
        count = len(lines)
        
        if count == 0:
            return format_html('<span style="color: #999;">0</span>')
        elif count <= 5:
            color = '#f39c12'
        elif count <= 10:
            color = '#2ecc71'
        else:
            color = '#e74c3c'
        
        return format_html(
            '<span style="color: {}; font-weight: bold;">{} упр.</span>',
            color, count
        )
    
    @admin.display(description='Калории/мин')
    def calories_per_minute(self, obj):
        """Интенсивность сжигания калорий"""
        if obj.duration_minutes == 0:
            return format_html('<span style="color: #999;">—</span>')
        
        cpm = obj.calories_burned / obj.duration_minutes
        
        if cpm > 10:
            color = '#e74c3c'
            intensity = '🔥 ВЕСЬ В ПОТУ'
        elif cpm > 7:
            color = '#e67e22'
            intensity = '💪 СЕРЬЕЗНО'
        elif cpm > 4:
            color = '#f1c40f'
            intensity = '😅 НОРМАС'
        else:
            color = '#2ecc71'
            intensity = '😌 ЛЕГКО'
        
        return format_html(
            '<span style="color: {}; font-weight: bold;">{} ({:.1f}/мин)</span>',
            color, intensity, cpm
        )
    
    @admin.display(description='Популярность')
    def popularity_score(self, obj):
        """Комплексный показатель популярности"""
        # Берем рейтинг за основу
        score = obj.rating
        
        # Добавляем бонусы
        if obj.difficulty in ['AD', 'EX']:  # Сложные тренировки популярнее
            score += 2
        if obj.calories_burned > 400:  # Эффективные тренировки популярнее
            score += 1
        if obj.duration_minutes < 45:  # Короткие тренировки популярнее
            score += 1
        
        # Определяем уровень популярности
        if score >= 10:
            level = '🔥 МЕГА ХИТ'
            color = '#e74c3c'
        elif score >= 7:
            level = '🌟 ХИТ'
            color = '#e67e22'
        elif score >= 4:
            level = '👍 ПОПУЛЯРНО'
            color = '#2ecc71'
        elif score >= 0:
            level = '😐 СРЕДНЕ'
            color = '#f39c12'
        elif score >= -3:
            level = '👎 НЕ ОЧ'
            color = '#95a5a6'
        else:
            level = '💩 ОТСТОЙ'
            color = '#7f8c8d'
        
        return format_html(
            '<div style="background: {}; color: white; padding: 8px; '
            'border-radius: 5px; text-align: center; font-weight: bold;">'
            '{}<br><small>Счет: {}</small></div>',
            color, level, score
        )
    
    # ============== Дополнительные настройки ==============
    
    ordering = ('-rating', 'name')
    list_per_page = 25
    preserve_filters = True
    show_full_result_count = True
    
    # Действия для списка тренировок
    actions = ['reset_ratings', 'duplicate_workout']
    
    @admin.action(description='Сбросить рейтинги')
    def reset_ratings(self, request, queryset):
        """Сбросить рейтинги выбранных тренировок"""
        updated = queryset.update(rating=0)
        self.message_user(request, f'Рейтинги {updated} тренировок сброшены')
    
    @admin.action(description='Дублировать тренировки')
    def duplicate_workout(self, request, queryset):
        """Создать копии выбранных тренировок"""
        count = 0
        for workout in queryset:
            # Создаем копию с приставкой "Копия"
            WorkoutType.objects.create(
                name=f"Копия: {workout.name}",
                description=workout.description,
                category=workout.category,
                difficulty=workout.difficulty,
                rating=0,  # Новая копия с нулевым рейтингом
                exercises_list=workout.exercises_list,
                required_equipment=workout.required_equipment,
                duration_minutes=workout.duration_minutes,
                calories_burned=workout.calories_burned,
                target_muscles=workout.target_muscles,
            )
            count += 1
        self.message_user(request, f'Создано {count} копий тренировок')
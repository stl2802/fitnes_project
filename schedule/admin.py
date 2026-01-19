from django.contrib import admin
from django.urls import reverse
from django.utils import timezone
from django.utils.html import format_html
from import_export.admin import ImportExportModelAdmin
from rangefilter.filters import NumericRangeFilter
from simple_history.admin import SimpleHistoryAdmin

from .models import Exercise


@admin.register(Exercise)
class ExerciseAdmin(SimpleHistoryAdmin, ImportExportModelAdmin):
    list_display = (
        'name_with_status',
        'coach_display',
        'club_display',
        'workout_type_display',
        'datetime_display',
        'duration_badge',
        'participants_progress',
        'price_display',
        'spots_available_badge',
        'is_upcoming_display',
        'actions_column',
    )

    history_list_display = ('workout_type', 'name')

    list_display_links = ('name_with_status', 'datetime_display')

    list_filter = (
        'club',
        'coach',
        'workout_type',
        'start_datetime',
        ('max_participants', NumericRangeFilter),
        ('price', NumericRangeFilter),
        'created',
        'updated',
    )

    search_fields = (
        'name',
        'description',
        'coach__email',
        'coach__first_name',
        'coach__last_name',
        'club__name',
        'workout_type__name',
        'workout_type__description',
    )

    date_hierarchy = 'start_datetime'

    filter_horizontal = ()

    readonly_fields = (
        'created',
        'updated',
        'duration_minutes_display',
        'spots_available_display',
        'is_full_display',
        'status_display',
        'time_until_start',
        'participants_progress_bar',
        'revenue_calculation',
        'coach_busy_status',
        'is_upcoming_display',
        'end_datetime',
    )

    add_fieldsets = (
        (
            'Основная информация',
            {'fields': ('name', 'description', 'coach', 'club', 'workout_type')},
        ),
        ('Время проведения', {'fields': ('start_datetime', 'end_datetime')}),
        ('Участники', {'fields': ('max_participants',)}),
        ('Финансы', {'fields': ('price',)}),
    )

    edit_fieldsets = (
        (
            'Основная информация',
            {
                'fields': (
                    'name',
                    'description',
                    'coach',
                    'coach_busy_status',
                    'club',
                    'workout_type',
                )
            },
        ),
        (
            'Время проведения',
            {
                'fields': (
                    'start_datetime',
                    'duration_minutes_display',
                    'time_until_start',
                    'status_display',
                    'is_upcoming_display',
                )
            },
        ),
        (
            'Участники и бронирование',
            {
                'fields': (
                    'max_participants',
                    'participants_progress_bar',
                    'spots_available_display',
                    'is_full_display',
                )
            },
        ),
        ('Финансы', {'fields': ('price', 'revenue_calculation')}),
        ('Системная информация', {'fields': ('created', 'updated')}),
    )

    def get_fieldsets(self, request, obj=None):
        if not obj:
            return self.add_fieldsets
        return self.edit_fieldsets

    @admin.display(description='Class', ordering='name')
    def name_with_status(self, obj):
        now = timezone.now()

        if now > obj.end_datetime:
            color = '#95a5a6'
        elif obj.start_datetime <= now <= obj.end_datetime:
            color = '#f1c40f'
        else:
            if obj.is_full:
                color = '#e74c3c'
            elif obj.spots_available <= 3:
                color = '#e67e22'
            else:
                color = '#2ecc71'

        return format_html(
            '<span style="display: inline-flex; align-items: center; gap: 5px; '
            'color: {}; font-weight: bold;">{}</span>',
            color,
            obj.name,
        )

    @admin.display(description='Coach', ordering='coach__last_name')
    def coach_display(self, obj):
        if not obj.coach:
            return format_html('<span style="color: #999;">{}</span>', '-')

        url = reverse('admin:users_user_change', args=[obj.coach.id])

        role_colors = {
            'trainer': '#3498db',
            'admin': '#e74c3c',
            'manager': '#f39c12',
            'client': '#2ecc71',
        }

        color = role_colors.get(obj.coach.role, '#95a5a6')

        return format_html(
            '<a href="{}" style="text-decoration: none; color: {}; '
            'display: inline-flex; align-items: center; gap: 5px;">'
            '{} {}</a>',
            url,
            color,
            obj.coach.first_name,
            obj.coach.last_name,
        )

    @admin.display(description='Club', ordering='club__name')
    def club_display(self, obj):
        if not obj.club:
            return format_html('<span style="color: #999;">{}</span>', '-')

        url = reverse('admin:clubs_club_change', args=[obj.club.id])
        return format_html(
            '<a href="{}" style="text-decoration: none; color: #9b59b6; '
            'display: inline-flex; align-items: center; gap: 5px;">'
            '{}</a>',
            url,
            obj.club.name,
        )

    @admin.display(description='Class Type', ordering='workout_type__name')
    def workout_type_display(self, obj):
        if not obj.workout_type:
            return format_html('<span style="color: #999;">{}</span>', '-')
        return format_html(
            '<span color: white; padding: 3px 8px; '
            ' font-size: 12px; font-weight: bold;">{}</span>',
            obj.workout_type.name[:20],
        )

    @admin.display(description='Date and time', ordering='start_datetime')
    def datetime_display(self, obj):
        now = timezone.now()
        start_str = obj.start_datetime.strftime('%d.%m %H:%M')
        end_str = obj.end_datetime.strftime('%H:%M')

        if now > obj.end_datetime:
            color = '#95a5a6'
        elif obj.start_datetime <= now <= obj.end_datetime:
            color = '#f1c40f'
        elif (obj.start_datetime - now).days < 1:
            color = '#e74c3c'
        elif (obj.start_datetime - now).days < 7:
            color = '#e67e22'
        else:
            color = '#2ecc71'

        return format_html(
            '<span style="color: {}; font-weight: bold;">{} - {}</span>',
            color,
            start_str,
            end_str,
        )

    @admin.display(description='Duration')
    def duration_badge(self, obj):
        minutes = obj.duration_minutes

        if minutes > 90:
            color = '#e74c3c'
        elif minutes > 60:
            color = '#e67e22'
        elif minutes > 30:
            color = '#f1c40f'
        else:
            color = '#2ecc71'

        return format_html(
            '<span style="background: {}; color: white; padding: 3px 8px; '
            'font-size: 12px; font-weight: bold;">'
            '{}</span>',
            color,
            f'{minutes}м',
        )

    @admin.display(description='Members')
    def participants_progress(self, obj):
        if obj.max_participants == 0:
            return format_html(
                '<span style="color: #27ae60; font-weight: bold;">' '{}</span>',
                'Безлимит',
            )

        percentage = (
            (obj.current_participants / obj.max_participants * 100)
            if obj.max_participants > 0
            else 0
        )

        if percentage >= 100:
            bar_color = '#e74c3c'
            text_color = '#e74c3c'
        elif percentage >= 80:
            bar_color = '#e67e22'
            text_color = '#e67e22'
        elif percentage >= 50:
            bar_color = '#f1c40f'
            text_color = '#f1c40f'
        else:
            bar_color = '#2ecc71'
            text_color = '#27ae60'

        return format_html(
            '<div style="display: flex; align-items: center; gap: 10px; width: 150px;">'
            '<div style="flex: 1; background: #ecf0f1; border-radius: 3px; height: 6px; overflow: hidden;">'
            '<div style="width: {}%; height: 100%; background: {};"></div>'
            '</div>'
            '<span style="color: {}; font-weight: bold; min-width: 40px;">{}/{}</span>'
            '</div>',
            percentage,
            bar_color,
            text_color,
            obj.current_participants,
            obj.max_participants,
        )

    @admin.display(description='Price', ordering='price')
    def price_display(self, obj):
        if obj.price == 0:
            return format_html(
                '<span style="background: #2ecc71; color: white; padding: 3px 8px; '
                ' font-size: 12px; font-weight: bold;">'
                '{}</span>',
                'Бесплатно',
            )

        if obj.price > 2000:
            color = '#e74c3c'
            label = 'ПРЕМИУМ'
        elif obj.price > 1000:
            color = '#e67e22'
            label = 'СРЕДНЯЯ'
        elif obj.price > 500:
            color = '#f1c40f'
            label = 'СТАНДАРТ'
        else:
            color = '#2ecc71'
            label = 'БЮДЖЕТ'

        return format_html(
            '<span style="background: {}; color: white; padding: 3px 8px; '
            'border-radius: 12px; font-size: 12px; font-weight: bold;">'
            '{} {}₽</span>',
            color,
            label,
            obj.price,
        )

    @admin.display(description='available seats')
    def spots_available_badge(self, obj):
        spots = obj.spots_available

        if spots == float('inf'):
            return format_html(
                '<span style="background: #27ae60; color: white; padding: 3px 8px; '
                'border-radius: 12px; font-size: 12px; font-weight: bold;">'
                '{}</span>',
                'Безлимит',
            )

        if spots == 0:
            color = '#e74c3c'
            text = 'ПОЛНО'
        elif spots <= 3:
            color = '#e67e22'
            text = f'{spots} МЕСТА'
        elif spots <= 10:
            color = '#f1c40f'
            text = f'{spots} МЕСТ'
        else:
            color = '#2ecc71'
            text = f'{spots} МЕСТ'

        return format_html(
            '<span style="background: {}; color: white; padding: 3px 8px; '
            'border-radius: 12px; font-size: 12px; font-weight: bold;">'
            '{}</span>',
            color,
            text,
        )

    @admin.display(description='Soon')
    def is_upcoming_display(self, obj):
        now = timezone.now()

        if now > obj.end_datetime:
            return format_html('<span style="color: #999;">{}</span>', 'Прошло')
        elif obj.start_datetime <= now <= obj.end_datetime:
            return format_html(
                '<span style="color: #f1c40f; font-weight: bold;">{}</span>',
                'Идет сейчас!',
            )

        hours_until = (obj.start_datetime - now).total_seconds() / 3600

        if hours_until < 1:
            return format_html(
                '<span style="color: #e74c3c; font-weight: bold;">ЧЕРЕЗ {} МИН!</span>',
                int(hours_until * 60),
            )
        elif hours_until < 24:
            return format_html(
                '<span style="color: #e67e22; font-weight: bold;">ЧЕРЕЗ {} ЧАСОВ</span>',
                int(hours_until),
            )
        elif hours_until < 168:
            return format_html(
                '<span style="color: #f1c40f;">ЧЕРЕЗ {} ДНЕЙ</span>',
                int(hours_until / 24),
            )

        return format_html(
            '<span style="color: #2ecc71;">{}</span>',
            obj.start_datetime.strftime('%d.%m'),
        )

    @admin.display(description='Do')
    def actions_column(self, obj):
        now = timezone.now()

        buttons = []

        if not obj.is_full and obj.start_datetime > now:
            buttons.append(
                '<button type="button" style="background: #27ae60; color: white; '
                'border: none; padding: 3px 8px; border-radius: 3px; cursor: pointer; '
                'font-size: 11px;" onclick="location.href=\'add_participant/{}/\';'
                'return false;">+1</button>'.format(obj.id)
            )

        if obj.current_participants > 0 and obj.start_datetime > now:
            buttons.append(
                '<button type="button" style="background: #e74c3c; color: white; '
                'border: none; padding: 3px 8px; border-radius: 3px; cursor: pointer; '
                'font-size: 11px;" onclick="location.href=\'remove_participant/{}/\';'
                'return false;">-1</button>'.format(obj.id)
            )

        buttons.append(
            '<button type="button" style="background: #3498db; color: white; '
            'border: none; padding: 3px 8px; border-radius: 3px; cursor: pointer; '
            'font-size: 11px;" onclick="location.href=\'duplicate/{}/\';'
            'return false;">Копия</button>'.format(obj.id)
        )

    @admin.display(description='Duration (мин)')
    def duration_minutes_display(self, obj):
        return f"{obj.duration_minutes} минут"

    @admin.display(description='avaible seats')
    def spots_available_display(self, obj):
        spots = obj.spots_available
        if spots == float('inf'):
            return "Без ограничений"
        return f"{spots} мест"

    @admin.display(description='Filled in')
    def is_full_display(self, obj):
        if obj is None:
            return format_html('<span style="color: #999;">{}</span>', '-')

        if obj.is_full:
            return format_html(
                '<span style="color: #e74c3c; font-weight: bold;">{}</span>',
                'Полностью',
            )
        return format_html(
            '<span style="color: #2ecc71; font-weight: bold;">{}</span>', 'Есть места'
        )

    @admin.display(description='Status')
    def status_display(self, obj):
        now = timezone.now()

        if now > obj.end_datetime:
            return format_html(
                '<span style="background: #95a5a6; color: white; padding: 5px 10px; '
                'border-radius: 5px; font-weight: bold;">{}</span>',
                'ЗАВЕРШЕНО',
            )
        elif obj.start_datetime <= now <= obj.end_datetime:
            return format_html(
                '<span style="background: #f1c40f; color: white; padding: 5px 10px; '
                'border-radius: 5px; font-weight: bold;">{}</span>',
                'ИДЕТ СЕЙЧАС!',
            )
        else:
            return format_html(
                '<span style="background: #2ecc71; color: white; padding: 5px 10px; '
                'border-radius: 5px; font-weight: bold;">{}</span>',
                'ЗАПЛАНИРОВАНО',
            )

    @admin.display(description='Before begining')
    def time_until_start(self, obj):
        now = timezone.now()

        if now >= obj.start_datetime:
            return format_html(
                '<span style="color: #95a5a6;">{}</span>', 'Уже началось'
            )

        delta = obj.start_datetime - now
        days = delta.days
        hours = delta.seconds // 3600
        minutes = (delta.seconds % 3600) // 60

        if days > 0:
            return f"Через {days} д {hours} ч"
        elif hours > 0:
            return f"Через {hours} ч {minutes} м"
        else:
            return f"Через {minutes} минут"

    @admin.display(description='Recording progress')
    def participants_progress_bar(self, obj):
        if obj.max_participants == 0:
            return "Без ограничений по участникам"

        percentage = (
            (obj.current_participants / obj.max_participants * 100)
            if obj.max_participants > 0
            else 0
        )

        return format_html(
            '<div style="margin: 10px 0;">'
            '<div style="display: flex; justify-content: space-between; margin-bottom: 5px;">'
            '<span>{}/{} участников</span>'
            '<span style="font-weight: bold;">{}%</span>'
            '</div>'
            '<div style="width: 100%; height: 20px; background: #ecf0f1; border-radius: 10px; overflow: hidden;">'
            '<div style="width: {}%; height: 100%; background: linear-gradient(90deg, #2ecc71, #f1c40f, #e74c3c);"></div>'
            '</div>'
            '</div>',
            obj.current_participants,
            obj.max_participants,
            int(percentage),
            percentage,
        )

    @admin.display(description='Income')
    def revenue_calculation(self, obj):
        revenue = obj.current_participants * obj.price

        if revenue == 0:
            return format_html(
                '<div style="background: #f8f9fa; padding: 10px; border-radius: 5px; '
                'text-align: center; color:#95a5a6;">'
                'Пока {} дохода'
                '</div>',
                'нет',
            )

        potential = obj.max_participants * obj.price
        percentage = (revenue / potential * 100) if potential > 0 else 0

        return format_html(
            '<div style="background: #f8f9fa; padding: 15px; border-radius: 5px;">'
            '<div style="display: flex; justify-content: space-between; margin-bottom: 10px;">'
            '<div>'
            '<div style="font-size: 12px; color: #7f8c8d;">Текущий доход</div>'
            '<div style="font-size: 20px; font-weight: bold; color: #27ae60;">{}₽</div>'
            '</div>'
            '<div>'
            '<div style="font-size: 12px; color: #7f8c8d;">Потенциальный</div>'
            '<div style="font-size: 20px; font-weight: bold; color: #3498db;">{}₽</div>'
            '</div>'
            '</div>'
            '<div style="text-align: center; color: #7f8c8d; font-size: 12px;">'
            'Занято {}% от максимального дохода'
            '</div>'
            '</div>',
            revenue,
            potential,
            int(percentage),
        )

    @admin.display(description='Coach status')
    def coach_busy_status(self, obj):
        if not obj.coach:
            return format_html('<span style="color: #999;">{}</span>', '-')
        end_dt = obj.end_datetime
        if not end_dt:
            return format_html(
                '<div style="background: #d1f7c4; padding: 10px; border-radius: 5px; '
                'border: 1px solid #55efc4; margin: 10px 0;">'
                '<span style="color: #27ae60; font-weight: bold;">{}</span>'
                '</div>',
                'Не определено время окончания',
            )

        overlapping = Exercise.objects.filter(
            coach=obj.coach,
            start_datetime__lt=end_dt,
            start_datetime__gte=obj.start_datetime,
        ).exclude(pk=obj.pk)

        if overlapping.exists():
            conflicts = []
            for conflict in overlapping[:3]:
                conflict_end = conflict.end_datetime
                conflicts.append(
                    f"• {conflict.name} ({conflict.start_datetime.strftime('%H:%M')}-"
                    f"{conflict_end.strftime('%H:%M') if conflict_end else '?'})"
                )

            conflicts_html = '<br>'.join(conflicts)

            return format_html(
                '<div style="background: #ffeaa7; padding: 10px; border-radius: 5px; '
                'border: 1px solid #fdcb6e; margin: 10px 0;">'
                '<span style="color: #d63031; font-weight: bold;">КОНФЛИКТ РАСПИСАНИЯ!</span><br>'
                '<span style="font-size: 12px; color: #636e72;">'
                'Тренер уже занят в это время:<br>'
                '{}'
                '</span>'
                '</div>',
                conflicts_html,
            )

        return format_html(
            '<div style="background: #d1f7c4; padding: 10px; border-radius: 5px; '
            'border: 1px solid #55efc4; margin: 10px 0;">'
            '<span style="color: #27ae60; font-weight: bold;">{}</span>'
            '</div>',
            'Расписание свободно',
        )

    ordering = ('start_datetime',)
    list_per_page = 25
    preserve_filters = True
    show_full_result_count = True
    save_on_top = True

    actions = ['cancel_exercises', 'duplicate_exercises', 'increase_price_10percent']

    def cancel_exercises(self, request, queryset):
        now = timezone.now()
        future_exercises = queryset.filter(start_datetime__gt=now)
        count = future_exercises.count()
        self.message_user(request, f'{count} будущих занятий помечены для отмены')

    def duplicate_exercises(self, request, queryset):
        count = 0
        for exercise in queryset:
            new_start = exercise.start_datetime + timezone.timedelta(days=7)
            new_end = exercise.end_datetime + timezone.timedelta(days=7)

            Exercise.objects.create(
                name=f"Копия: {exercise.name}",
                description=exercise.description,
                coach=exercise.coach,  # Добавили тренера
                club=exercise.club,
                workout_type=exercise.workout_type,
                start_datetime=new_start,
                end_datetime=new_end,
                max_participants=exercise.max_participants,
                current_participants=0,
                price=exercise.price,
            )
            count += 1

        self.message_user(request, f'Создано {count} копий занятий на следующую неделю')

    def increase_price_10percent(self, request, queryset):
        updated = 0
        for exercise in queryset:
            exercise.price *= 1.1
            exercise.save()
            updated += 1

        self.message_user(request, f'Цена {updated} занятий увеличена на 10%')

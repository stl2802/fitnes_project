from django.contrib import admin

from django.utils.html import format_html
from django.utils import timezone
from django.db.models import Sum
from django.contrib.admin import SimpleListFilter
from .models import Membership, Visit, Payment


# --- Inline модели ---
class VisitInline(admin.TabularInline):
    model = Visit
    extra = 0
    readonly_fields = ['visit_date']
    can_delete = False
    show_change_link = True
    max_num = 5
    
    def has_add_permission(self, request, obj=None):
        return False


class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 1
    fields = ['amount', 'payment_date', 'is_confirmed']
    show_change_link = True
    max_num = 3
    
    def get_formset(self, request, obj=None, **kwargs):
        formset = super().get_formset(request, obj, **kwargs)
        if hasattr(formset.form, 'base_fields') and 'payment_date' in formset.form.base_fields:
            formset.form.base_fields['payment_date'].initial = timezone.now()
        return formset


# --- Кастомные фильтры ---
class ExpiryStatusFilter(SimpleListFilter):
    title = 'Статус срока действия'
    parameter_name = 'expiry_status'
    
    def lookups(self, request, model_admin):
        return (
            ('expired', 'Просроченные'),
            ('week', 'Истекают в течение недели'),
            ('month', 'Истекают в течение месяца'),
            ('valid', 'Действующие'),
            ('unlimited', 'Безлимитные'),
        )
    
    def queryset(self, request, queryset):
        today = timezone.now().date()
        
        if self.value() == 'expired':
            return queryset.filter(expiry_date__lt=today, status=Membership.Status.ACTIVE)
        elif self.value() == 'week':
            next_week = today + timezone.timedelta(days=7)
            return queryset.filter(
                expiry_date__range=[today, next_week],
                status=Membership.Status.ACTIVE
            )
        elif self.value() == 'month':
            next_month = today + timezone.timedelta(days=30)
            return queryset.filter(
                expiry_date__range=[today, next_month],
                status=Membership.Status.ACTIVE
            )
        elif self.value() == 'valid':
            return queryset.filter(
                expiry_date__gte=today,
                status=Membership.Status.ACTIVE
            )
        elif self.value() == 'unlimited':
            return queryset.filter(visits_remaining=0)
        return queryset


class PaymentStatusFilter(SimpleListFilter):
    title = 'Статус оплаты'
    parameter_name = 'payment_status'
    
    def lookups(self, request, model_admin):
        return (
            ('paid', 'Оплачено'),
            ('unpaid', 'Не оплачено'),
            ('free', 'Бесплатно'),
        )
    
    def queryset(self, request, queryset):
        if self.value() == 'paid':
            return queryset.filter(is_paid=True)
        elif self.value() == 'unpaid':
            return queryset.filter(is_paid=False, price__gt=0)
        elif self.value() == 'free':
            return queryset.filter(price=0)
        return queryset


# --- Основной класс админки ---
@admin.register(Membership)
class MembershipAdmin(admin.ModelAdmin):
    # 1. list_display (+использование внутри list_display собственного метода)
    list_display = [
        'card_number_display',
        'user_display',
        'type_display',
        'status_display',
        'expiry_date_display',
        'payment_display',
        'visits_info',
        'remaining_days',
        'validity_check',
        'summary_info',
    ]
    
    # 2. list_display_links
    list_display_links = ['card_number_display', 'user_display']
    
    # 3. list_filter
    list_filter = [
        ExpiryStatusFilter,
        PaymentStatusFilter,
        'status',
        'type',
        'is_paid',
        'issue_date',
        'expiry_date',
        ('user', admin.RelatedOnlyFieldListFilter),
    ]
    
    # 4. inlines
    inlines = [VisitInline, PaymentInline]
    
    # 5. date_hierarchy
    date_hierarchy = 'expiry_date'
    
    # 6. filter_horizontal (пример для ManyToMany поля)
    # filter_horizontal = ['tags']  # раскомментировать если добавите ManyToMany поле
    
    # 7. raw_id_fields
    raw_id_fields = ['user']
    
    # 8. readonly_fields
    readonly_fields = [
        'created',
        'updated',
        'total_visits_info',
        'visits_remaining_info',
        'validity_status',
        'days_remaining_calc',
        'membership_summary',
        'card_number',
    ]
    
    # 9. search_fields
    search_fields = [
        'card_number',
        'user__username',
        'user__email',
        'user__first_name',
        'user__last_name',
    ]
    
    # Дополнительные настройки
    list_per_page = 50
    list_max_show_all = 200
    save_on_top = True
    save_as = True
    
    # Поля для формы редактирования
    fieldsets = (
        ('Основная информация', {
            'fields': ('user', 'type', 'status'),
            'description': 'Основные данные о членстве'
        }),
        ('Срок действия', {
            'fields': ('issue_date', 'expiry_date', 'days_remaining_calc'),
            'classes': ('collapse', 'wide')
        }),
        ('Финансы', {
            'fields': ('price', 'is_paid'),
            'classes': ('collapse',)
        }),
        ('Посещения', {
            'fields': ('total_visits', 'visits_remaining', 'total_visits_info'),
            'classes': ('collapse',)
        }),
        ('Статус', {
            'fields': ('validity_status', 'membership_summary'),
            'classes': ('wide',)
        }),
        ('Системная информация', {
            'fields': ('created', 'updated'),
            'classes': ('collapse',)
        }),
    )
    
    # Автозаполнение
    autocomplete_fields = []  # не используется с raw_id_fields
    
    # Быстрые действия
    actions = [
        'mark_as_paid',
        'mark_as_unpaid',
        'freeze_memberships',
        'activate_memberships',
        'extend_expiry_30_days',
    ]
    
    def get_readonly_fields(self, request, obj=None):
        if obj:
            return self.readonly_fields + ['card_number']
        return self.readonly_fields

    def get_fieldsets(self, request, obj=None):
        fieldsets = list(self.fieldsets)
        
        if obj: 
            fieldsets[0][1]['fields'] = ('card_number', 'user', 'type', 'status')
        else: 
            fieldsets[0][1]['fields'] = ('user', 'type', 'status')
        
        return fieldsets

    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)
        
        if not obj:
            if 'card_number' in form.base_fields:
                del form.base_fields['card_number']
        
        return form

    # --- Кастомные методы для list_display с декоратором @admin.display ---
    
    @admin.display(
        description='Номер карты',
        ordering='card_number',
    )
    def card_number_display(self, obj):
        return format_html(
            '<strong style="font-family: monospace; font-size: 14px;">{}</strong>',
            obj.card_number
        )
    
    @admin.display(
        description='Владелец',
        ordering='user__username',
    )
    def user_display(self, obj):
        full_name = obj.user.get_full_name()
        display_text = f"{full_name}" if full_name else obj.user.username
        return format_html(
            '<a href="{}">{}</a><br>',
            f"/admin/auth/user/{obj.user.id}/change/",
            display_text,
        )
    
    @admin.display(
        description='Тип',
        ordering='type',
    )
    def type_display(self, obj):
        return obj.get_type_display()
    
    @admin.display(
        description='Статус',
        ordering='status',
    )
    def status_display(self, obj):
        status_config = {
            'active': {'color': '#10b981', 'text': 'Активна'},
            'frozen': {'color': '#3b82f6', 'text': 'Заморожена'},
            'blocked': {'color': '#ef4444', 'text': 'Заблокирована'},
            'exp': {'color': '#6b7280', 'text': 'Просрочена'},
        }
        
        config = status_config.get(obj.status, {'color': '#000', 'text': obj.get_status_display()})
        
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            config['color'],
            config['text']
        )
    
    @admin.display(
        description='Срок действия',
        ordering='expiry_date',
    )
    def expiry_date_display(self, obj):

        if obj.expiry_date is None:
            return "Не установлен"

        today = timezone.now().date()
        days_left = (obj.expiry_date - today).days if obj.expiry_date > today else 0
        
        if days_left == 0:
            return format_html(
                '<span style="color: #ef4444; font-weight: bold;">{} (ПРОСРОЧЕНО)</span>',
                obj.expiry_date
            )
        elif days_left <= 7:
            return format_html(
                '<span style="color: #f59e0b; font-weight: bold;">{} <small>(осталось {} дн.)</small></span>',
                obj.expiry_date,
                days_left
            )
        else:
            return obj.expiry_date
    
    @admin.display(
        description='Оплата',
        ordering='is_paid',
    )
    def payment_display(self, obj):
        if obj.price == 0:
            return format_html('<span style="color: #6b7280;">{}</span>','Бесплатно')
        elif obj.is_paid:
            return format_html(
                '<span style="color: #10b981;">Оплачено: {} руб.</span>',
                obj.price
            )
        else:
            return format_html(
                '<span style="color: #ef4444;">Не оплачено: {} руб.</span>',
                obj.price
            )
    
    @admin.display(
        description='Посещения',
        ordering='total_visits',
    )
    def visits_info(self, obj):
        if obj.visits_remaining == 0:
            return format_html('<span style="color: #8b5cf6;">{}</span>','Безлимит')
        
        total = obj.total_visits + obj.visits_remaining
        percentage = (obj.total_visits / total * 100) if total > 0 else 0
        
        percentage_text = f"{percentage:.0f}%"
        
        return format_html(
            '{} из {} ({})',
            obj.total_visits,
            total,
            percentage_text
        )
    
    @admin.display(
        description='Осталось дней',
        ordering='expiry_date',
    )
    def remaining_days(self, obj):
        days = obj.get_remaining_days
        
        if days == 0:
            return format_html('<span style="color: #ef4444; font-weight: bold;">{}</span>','0')
        elif days <= 7:
            return format_html('<span style="color: #f59e0b;">{}</span>', days)
        else:
            return str(days)
    
    @admin.display(
        description='Валидность',
        ordering='status',
    )
    def validity_check(self, obj):
        if obj.is_valid():
            return format_html('<span style="color: #10b981; font-weight: bold;">{}</span>','Действительна')
        else:
            return format_html('<span style="color: #ef4444; font-weight: bold;">{}</span>','Недействительна')
    
    @admin.display(
        description='Сводная информация',
    )
    def summary_info(self, obj):
        total_payments = obj.payments.aggregate(total=Sum('amount'))['total'] or 0
        visits_count = obj.visits.count()
        
        return format_html(
            'Платежи: {} руб.<br>Всего посещений: {}',
            total_payments,
            visits_count
        )
    
    # --- Методы для readonly_fields ---
    
    @admin.display(
        description='Информация о посещениях',
    )
    def total_visits_info(self, obj):
        return f"Всего посещений: {obj.total_visits}"
    
    @admin.display(
        description='Осталось посещений',
    )
    def visits_remaining_info(self, obj):
        if obj.visits_remaining == 0:
            return "Безлимитный доступ"
        return f"Осталось посещений: {obj.visits_remaining}"
    
    @admin.display(
        description='Статус валидности',
    )
    def validity_status(self, obj):
        return self.validity_check(obj)
    
    @admin.display(
        description='Расчет оставшихся дней',
    )
    def days_remaining_calc(self, obj):
        days = obj.get_remaining_days
        if days == 0:
            return "Срок действия карты истек"
        return f"Осталось дней до окончания: {days}"
    
    @admin.display(
        description='Сводка по карте',
    )
    def membership_summary(self, obj):
        return format_html(
            '<div style="padding: 10px; background: #f3f4f6; border-radius: 5px; border: 1px solid #e5e7eb;">'
            '<strong>Сводная информация:</strong><br><br>'
            '• Тип карты: {}<br>'
            '• Дата выдачи: {}<br>'
            '• Дата окончания: {}<br>'
            '• Статус: {}<br>'
            '• Стоимость: {} руб.<br>'
            '• Оплачено: {}<br>'
            '• Посещений использовано: {}<br>'
            '• Посещений осталось: {}'
            '</div>',
            obj.get_type_display(),
            obj.issue_date,
            obj.expiry_date,
            obj.get_status_display(),
            obj.price,
            "Да" if obj.is_paid else "Нет",
            obj.total_visits,
            "Безлимит" if obj.visits_remaining == 0 else obj.visits_remaining
        )
    
    # --- Кастомные действия ---
    
    @admin.action(
        description="Отметить выбранные как оплаченные"
    )
    def mark_as_paid(self, request, queryset):
        updated = queryset.update(is_paid=True)
        self.message_user(
            request, 
            f"Обновлено {updated} карт. Статус изменен на 'Оплачено'."
        )
    
    @admin.action(
        description="Отметить выбранные как неоплаченные"
    )
    def mark_as_unpaid(self, request, queryset):
        updated = queryset.update(is_paid=False)
        self.message_user(
            request,
            f"Обновлено {updated} карт. Статус изменен на 'Не оплачено'."
        )
    
    @admin.action(
        description="Заморозить выбранные карты"
    )
    def freeze_memberships(self, request, queryset):
        updated = queryset.update(status=Membership.Status.FROZEN)
        self.message_user(
            request,
            f"Заблокировано {updated} карт."
        )
    
    @admin.action(
        description="Активировать выбранные карты"
    )
    def activate_memberships(self, request, queryset):
        updated = queryset.update(status=Membership.Status.ACTIVE)
        self.message_user(
            request,
            f"Активировано {updated} карт."
        )
    
    @admin.action(
        description="Продлить срок действия на 30 дней"
    )
    def extend_expiry_30_days(self, request, queryset):
        today = timezone.now().date()
        
        for membership in queryset:
            if membership.expiry_date < today:
                membership.expiry_date = today + timezone.timedelta(days=30)
            else:
                membership.expiry_date = membership.expiry_date + timezone.timedelta(days=30)
            membership.save()
        
        self.message_user(
            request,
            f"Срок действия {queryset.count()} карт продлен на 30 дней."
        )
    
    # --- Методы для изменения поведения ---
    
    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        return queryset.select_related('user').prefetch_related('visits', 'payments')
    
    def changelist_view(self, request, extra_context=None):
        extra_context = extra_context or {}
        today = timezone.now().date()
        
        extra_context['stats'] = {
            'total': Membership.objects.count(),
            'active': Membership.objects.filter(
                status=Membership.Status.ACTIVE,
                expiry_date__gte=today
            ).count(),
            'expired': Membership.objects.filter(
                expiry_date__lt=today,
                status=Membership.Status.ACTIVE
            ).count(),
            'frozen': Membership.objects.filter(status=Membership.Status.FROZEN).count(),
            'unpaid': Membership.objects.filter(is_paid=False, price__gt=0).count(),
        }
        
        return super().changelist_view(request, extra_context=extra_context)


# --- Регистрация связанных моделей ---
@admin.register(Visit)
class VisitAdmin(admin.ModelAdmin):
    list_display = ['membership_link', 'visit_date']
    list_filter = ['visit_date', 'membership__type', 'membership__status']
    search_fields = ['membership__card_number', 'description']
    date_hierarchy = 'visit_date'
    raw_id_fields = ['membership']
    
    @admin.display(description='Карта')
    def membership_link(self, obj):
        return format_html(
            '<a href="{}">{}</a>',
            f"/admin/membership/membership/{obj.membership.id}/change/",
            obj.membership.card_number
        )


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['membership_link', 'amount', 'payment_date', 'is_confirmed_display']
    list_filter = ['payment_date', 'is_confirmed']
    search_fields = ['membership__card_number']
    date_hierarchy = 'payment_date'
    raw_id_fields = ['membership']
    
    @admin.display(description='Карта')
    def membership_link(self, obj):
        return format_html(
            '<a href="{}">{}</a>',
            f"/admin/membership/membership/{obj.membership.id}/change/",
            obj.membership.card_number
        )
    
    @admin.display(description='Подтвержден', ordering='is_confirmed')
    def is_confirmed_display(self, obj):
        if obj.is_confirmed:
            return format_html('<span style="color: #10b981;">{}</span>','Да')
        return format_html('<span style="color: #ef4444;">{}</span>','Нет')


# --- Настройка админ-сайта ---
admin.site.site_header = "Система управления членствами"
admin.site.site_title = "Администрирование карт лояльности"
admin.site.index_title = "Панель управления"
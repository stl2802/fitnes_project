from django.contrib import admin
from django.utils.html import format_html
from .models import Club


class ClubAdmin(admin.ModelAdmin):
    list_display = (
        'name', 
        'address', 
        'phone', 
        'rating_display', 
        'status',  # ← ДОБАВЬ ПОЛЕ status
        'status_badge', 
        'is_open_display',
        'created', 
        'updated'
    )
    
    list_display_links = ('name', 'address')
    
    list_filter = ('status', 'rating', 'created', 'updated')
    
    search_fields = ('name', 'address', 'phone', 'desc')
    
    date_hierarchy = 'created'
    
    readonly_fields = ('created', 'updated', 'rating_stars')
    
    ordering = ('-rating', 'name')
    
    list_per_page = 25
    
    list_editable = ('status',)  # Теперь status есть в list_display
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('name', 'address', 'phone')
        }),
        ('Описание', {
            'fields': ('desc',),
            'classes': ('collapse',)
        }),
        ('Статус и рейтинг', {
            'fields': ('status', 'rating', 'rating_stars')
        }),
        ('Служебная информация', {
            'fields': ('created', 'updated'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['make_open', 'make_closed', 'make_repair']
    
    
    @admin.display(description='Рейтинг', ordering='rating')
    def rating_display(self, obj):
        if obj.rating >= 4.0:
            color = 'green'
        elif obj.rating >= 2.5:
            color = 'orange'
        else:
            color = 'red'
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color,
            obj.rating
        )
    
    @admin.display(description='Статус', ordering='status')
    def status_badge(self, obj):
        """Отображение статуса в виде цветного бейджа"""
        colors = {
            Club.Status.OPEN: '#28a745',
            Club.Status.REPAIR: '#ffc107',
            Club.Status.CLOSE: '#dc3545',
        }
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; '
            'border-radius: 3px; font-size: 11px;">{}</span>',
            colors.get(obj.status, '#6c757d'),
            obj.get_status_display()
        )
    
    @admin.display(description='Открыт?', boolean=True)
    def is_open_display(self, obj):
        return obj.is_open()
    
    @admin.display(description='Рейтинг звёздами')
    def rating_stars(self, obj):
        full_stars = int(obj.rating)
        half_star = 1 if obj.rating - full_stars >= 0.5 else 0
        empty_stars = 5 - full_stars - half_star
        
        stars_html = '★' * full_stars + '⯨' * half_star + '☆' * empty_stars
        return format_html(
            '<span style="color: gold; font-size: 18px;">{}</span> ({})',
            stars_html,
            obj.rating
        )

    @admin.action(description='Открыть выбранные клубы')
    def make_open(self, request, queryset):
        updated = queryset.update(status=Club.Status.OPEN)
        self.message_user(request, f'{updated} клуб(ов) открыто.')
    
    @admin.action(description='Закрыть выбранные клубы')
    def make_closed(self, request, queryset):
        updated = queryset.update(status=Club.Status.CLOSE)
        self.message_user(request, f'{updated} клуб(ов) закрыто.')
    
    @admin.action(description='Отправить на ремонт')
    def make_repair(self, request, queryset):
        updated = queryset.update(status=Club.Status.REPAIR)
        self.message_user(request, f'{updated} клуб(ов) отправлено на ремонт.')

admin.site.register(Club, ClubAdmin)
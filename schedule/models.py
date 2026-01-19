import datetime

from django.core.exceptions import ValidationError
from django.db import models
from simple_history.models import HistoricalRecords

from users.models import User


# Create your models here.
class Exercise(models.Model):
    coach = models.ForeignKey(
        'users.User',
        on_delete=models.PROTECT,
        related_name='coached_exercises',
        verbose_name='Тренер',
        limit_choices_to={'role': User.Role.TRAINER},
        help_text='Тренер, проводящий занятие',
    )

    history = HistoricalRecords()

    club = models.ForeignKey(
        'clubs.Club',
        on_delete=models.CASCADE,
        related_name='exercises',
        verbose_name='Клуб',
        help_text='Клуб, в котором проходит занятие',
    )

    workout_type = models.ForeignKey(
        'services.WorkoutType',
        on_delete=models.PROTECT,
        related_name='exercises',
        verbose_name='тип',
        help_text='Тип занятия',
    )

    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    name = models.CharField(
        max_length=200,
        verbose_name='Название занятия',
        help_text='Например: "Утренняя йога", "Силовая тренировка"',
    )
    description = models.TextField(
        blank=True, verbose_name='Описание', help_text='Подробное описание занятия'
    )

    start_datetime = models.DateTimeField()

    max_participants = models.IntegerField(default=10)
    current_participants = models.IntegerField(default=0, editable=False)

    price = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)

    class Meta:
        ordering = ['start_datetime']
        indexes = [
            models.Index(fields=['club', 'start_datetime']),
            models.Index(fields=['coach', 'start_datetime']),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(
                    current_participants__lte=models.F('max_participants')
                ),
                name='participants_within_limit',
            ),
            models.CheckConstraint(
                condition=models.Q(price__gte=0), name='price_non_negative'
            ),
        ]

    def __str__(self):
        start_date = self.start_datetime.strftime('%d.%m.%Y')
        return f"{self.name} - {start_date}"

    def clean(self):
        super().clean()

        if self.current_participants > self.max_participants:
            raise ValidationError(
                {
                    'current_participants': f'Количество участников ({self.current_participants}) превышает лимит ({self.max_participants})'
                }
            )

    @property
    def end_datetime(self):
        if (
            self.start_datetime
            and self.workout_type
            and self.workout_type.duration_minutes
        ):
            return self.start_datetime + datetime.timedelta(
                minutes=self.workout_type.duration_minutes
            )
        return None

    @property
    def duration_minutes(self):
        duration = self.end_datetime - self.start_datetime
        return duration.total_seconds() // 60

    @property
    def spots_available(self):
        if self.max_participants == 0:
            return float('inf')
        return max(0, self.max_participants - self.current_participants)

    @property
    def is_full(self):
        if self.max_participants == 0:
            return False
        return self.current_participants >= self.max_participants

    def increment_participants(self):
        if not self.is_full:
            self.current_participants += 1
            self.save(update_fields=['current_participants'])
            return True
        return False

    def decrement_participants(self):
        if self.current_participants > 0:
            self.current_participants -= 1
            self.save(update_fields=['current_participants'])
            return True
        return False

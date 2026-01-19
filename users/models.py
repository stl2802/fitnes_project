from django.contrib.auth.models import AbstractUser, Group, Permission
from django.db import models
from simple_history.models import HistoricalRecords


class User(AbstractUser):
    email = models.EmailField(unique=True, verbose_name='Email')

    username = models.CharField(max_length=150, unique=False, blank=True, null=True)

    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'first_name', 'last_name']

    groups = models.ManyToManyField(
        Group,
        verbose_name='groups',
        blank=True,
        help_text='The groups this user belongs to.',
        related_name='custom_user_set',
        related_query_name='user',
    )

    history = HistoricalRecords()

    user_permissions = models.ManyToManyField(
        Permission,
        verbose_name='user permissions',
        blank=True,
        help_text='Specific permissions for this user.',
        related_name='custom_user_set',
        related_query_name='user',
    )

    phone = models.CharField(max_length=20, null=True, verbose_name='Телефон')
    birth_date = models.DateField(verbose_name='Дата рождения')
    avatar = models.ImageField(
        upload_to='avatars/', blank=True, null=True, verbose_name='Аватар'
    )

    class Role(models.TextChoices):
        CLIENT = 'client', 'Клиент'
        TRAINER = 'trainer', 'Тренер'
        MANAGER = 'manager', 'Менеджер'
        ADMIN = 'admin', 'Админ'

    role = models.CharField(
        max_length=20, choices=Role.choices, default=Role.CLIENT, verbose_name='Роль'
    )

    specialization = models.CharField(
        max_length=250, blank=True, null=True, verbose_name='Специализация'
    )
    work_experience = models.IntegerField(
        default=0, blank=True, null=True, verbose_name='Стаж работы'
    )
    trainer_rating = models.FloatField(
        default=0.0, blank=True, null=True, verbose_name='Рейтинг тренера'
    )
    is_available = models.BooleanField(default=True, verbose_name='Доступен для записи')

    def __str__(self):
        return f'{self.email} ({self.get_full_name()})'

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    @property
    def is_busy(self):
        if not self.is_trainer:
            return False
        from schedule.models import Exercise

        return Exercise.objects.filter(
            coach=self, status=Exercise.Status.ONGOING
        ).exists()

    @property
    def is_trainer(self):
        return self.role == self.Role.TRAINER

    def save(self, *args, **kwargs):
        if not self.username:
            self.username = self.email.split('@')[0]
        if not self.is_trainer:
            self.specialization = None
            self.work_experience = 0
            self.trainer_rating = 0.0
            self.is_available = True
        super().save(*args, **kwargs)

from django.contrib.auth.models import AbstractUser, Group, Permission  # 👈 Добавь Group!
from django.db import models

class User(AbstractUser):
    email = models.EmailField(unique=True, verbose_name='Email')
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']
    
    groups = models.ManyToManyField(
        Group,
        verbose_name='groups',
        blank=True,
        help_text='The groups this user belongs to.',
        related_name='custom_user_set',
        related_query_name='user',
    )
    
    user_permissions = models.ManyToManyField(
        Permission,
        verbose_name='user permissions',
        blank=True,
        help_text='Specific permissions for this user.',
        related_name='custom_user_set', 
        related_query_name='user',
    )
    
    phone = models.CharField(max_length=20, blank=True, null=True, verbose_name='Телефон')
    birth_date = models.DateField(null=True, blank=True, verbose_name='Дата рождения')
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True, verbose_name='Аватар')
    is_client = models.BooleanField(default=True, verbose_name='Клиент')
    is_trainer = models.BooleanField(default=False, verbose_name='Тренер')
    is_manager = models.BooleanField(default=False, verbose_name='Менеджер')
    
    specialization = models.CharField(max_length=250, blank=True, null=True, verbose_name='Специализация')
    work_experience = models.IntegerField(default=0, verbose_name='Стаж работы')
    trainer_rating = models.FloatField(default=0.0, verbose_name='Рейтинг тренера')
    is_available = models.BooleanField(default=True, verbose_name='Доступен для записи')
    
    def __str__(self):
        return f'{self.email} ({self.get_full_name()})'
    
    @property
    def is_busy(self):
        if not self.is_trainer:
            return False
        from schedule.models import Exercise
        return Exercise.objects.filter(coach=self, status=Exercise.Status.ONGOING).exists()
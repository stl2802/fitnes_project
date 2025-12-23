from django.db import models

class WorkoutType(models.Model):
    
    class Category(models.TextChoices):
        CARDIO = 'CA', 'Кардио '
        STRENGTH = 'ST', 'Силовая ' 
        FLEXIBILITY = 'FL', 'Гибкость '
        MARTIAL = 'MA', 'Единоборства '
        WATER = 'WA', 'Водные'
        DANCE = 'DA', 'Танцевальные'
        RECOVERY = 'RE', 'Восстановление'
    
    class Difficulty(models.TextChoices):
        BEGINNER = 'BG', 'Для лохов '
        INTERMEDIATE = 'IM', 'Норм '
        ADVANCED = 'AD', 'Жесть'
        EXTREME = 'EX', 'Капец'
    
    name = models.CharField(
        max_length=100,
        verbose_name='Название тренировки',
        help_text='То, как это называется в народе'
    )
    
    description = models.TextField(
        verbose_name='Описание тренировки',
        help_text='Чё тут делать-то?'
    )

    category = models.CharField(
        max_length=2,
        choices=Category.choices,
        default=Category.STRENGTH,
        verbose_name='Категория'
    )
    
    difficulty = models.CharField(
        max_length=2,
        choices=Difficulty.choices,
        default=Difficulty.BEGINNER,
        verbose_name='Сложность'
    )
    
    rating = models.IntegerField(
        default=0,
        verbose_name='Рейтинг от клиентов',
        help_text='От -10 до 10'
    )
    exercises_list = models.TextField(
        blank=True,
        verbose_name='Что делать',
        help_text='Конкретные упражнения по порядку'
    )
    
    required_equipment = models.TextField(
        blank=True,
        verbose_name='Что нужно из оборудования',
        help_text='Штанга, гантели, коврик и т.д.'
    )
    
    duration_minutes = models.IntegerField(
        default=60,
        verbose_name='Длительность (минут)',
        help_text='Сколько обычно длится'
    )
    
    calories_burned = models.IntegerField(
        default=300,
        verbose_name='Сжигает калорий',
        help_text='Примерно, на среднего человека'
    )
    
    target_muscles = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='Какие мышцы качаем',
        help_text='Грудь, спина, ноги, жопа'
    )
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Создано')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Обновлено')
    
    class Meta:
        verbose_name = 'Вид тренировки'
        verbose_name_plural = 'Виды тренировок'
        ordering = ['-rating', 'name']
    
    def __str__(self):
        return f"{self.name} ({self.get_category_display()}) - рейтинг: {self.rating}"
    
    @property
    def is_easy(self):
        return self.difficulty == self.Difficulty.BEGINNER
    
    @property
    def is_hard(self):
        return self.difficulty in [self.Difficulty.ADVANCED, self.Difficulty.EXTREME]
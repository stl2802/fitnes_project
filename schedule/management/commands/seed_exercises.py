import random
from datetime import datetime, timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.contrib.auth import get_user_model

from schedule.models import Exercise
from clubs.models import Club
from services.models import WorkoutType

class Command(BaseCommand):
    help = 'Создает тестовые тренировки'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--count',
            type=int,
            default=50,
            help='Количество тренировок для создания'
        )
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Очистить существующие тренировки'
        )
    
    def handle(self, *args, **options):
        count = options['count']
        clear = options['clear']
        
        if clear:
            self.stdout.write('Очищаем тренировки...')
            Exercise.objects.all().delete()
        
        self.create_prerequisites()
        
        created_count = 0
        for i in range(count):
            try:
                exercise = self.create_random_exercise(i)
                if exercise:
                    created_count += 1
                    if created_count % 10 == 0:
                        self.stdout.write(f'Создано: {created_count}')
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'Ошибка: {e}'))
                continue
        
        self.stdout.write(self.style.SUCCESS(f'Готово! Создано {created_count} тренировок'))
    
    def create_prerequisites(self):
        User = get_user_model()
        
        if not User.objects.filter(is_superuser=True).exists():
            User.objects.create_superuser(
                email='admin@example.com',
                username='admin',
                first_name='Админ',
                last_name='Админов',
                password='admin123',
                role=User.Role.ADMIN,
                birth_date='1990-01-01'
            )
            self.stdout.write('Создан суперпользователь: admin@example.com/admin123')
        
        if not Club.objects.exists():
            clubs_data = [
                {'name': 'Фитнес-центр "Энергия"', 'address': 'ул. Ленина, 15'},
                {'name': 'Спорткомплекс "Олимп"', 'address': 'пр. Мира, 42'},
                {'name': 'Фитнес-клуб "Атлетик"', 'address': 'ул. Спортивная, 8'},
            ]
            
            for data in clubs_data:
                Club.objects.create(**data)
            self.stdout.write('Созданы клубы')
        
        if not WorkoutType.objects.exists():
            workout_types_data = [
                {'name': 'Йога', 'duration_minutes': 60},
                {'name': 'Кардио', 'duration_minutes': 45},
                {'name': 'Силовая', 'duration_minutes': 60},
                {'name': 'Пилатес', 'duration_minutes': 50},
                {'name': 'Кроссфит', 'duration_minutes': 60},
                {'name': 'Танцы', 'duration_minutes': 55},
            ]
            
            for data in workout_types_data:
                WorkoutType.objects.create(
                    name=data['name'],
                    duration_minutes=data['duration_minutes']
                )
            self.stdout.write('Созданы типы тренировок')
        
        trainers = User.objects.filter(role=User.Role.TRAINER)
        if not trainers.exists():
            coaches_data = [
                {
                    'email': 'ivan.petrov@example.com',
                    'first_name': 'Иван',
                    'last_name': 'Петров',
                    'specialization': 'Йога',
                    'work_experience': 5,
                    'trainer_rating': 4.8
                },
                {
                    'email': 'maria.sidorova@example.com',
                    'first_name': 'Мария',
                    'last_name': 'Сидорова',
                    'specialization': 'Кардио',
                    'work_experience': 3,
                    'trainer_rating': 4.5
                },
                {
                    'email': 'alexey.volkov@example.com',
                    'first_name': 'Алексей',
                    'last_name': 'Волков',
                    'specialization': 'Силовые',
                    'work_experience': 7,
                    'trainer_rating': 4.9
                },
                {
                    'email': 'ekaterina.kozlova@example.com',
                    'first_name': 'Екатерина',
                    'last_name': 'Козлова',
                    'specialization': 'Пилатес',
                    'work_experience': 4,
                    'trainer_rating': 4.7
                },
            ]
            
            for data in coaches_data:
                try:
                    User.objects.create_user(
                        email=data['email'],
                        username=data['email'].split('@')[0],
                        first_name=data['first_name'],
                        last_name=data['last_name'],
                        password='trainer123',
                        role=User.Role.TRAINER,
                        specialization=data['specialization'],
                        work_experience=data['work_experience'],
                        trainer_rating=data['trainer_rating'],
                        birth_date='1990-01-01',
                        is_available=True,
                        phone='+79990000000'
                    )
                except Exception as e:
                    self.stdout.write(f'Ошибка при создании тренера {data["email"]}: {e}')
            
            self.stdout.write('Созданы тренеры')
    
    def create_random_exercise(self, index):
        User = get_user_model()
        
        try:
            trainers = list(User.objects.filter(role=User.Role.TRAINER, is_available=True))
            clubs = list(Club.objects.all())
            workout_types = list(WorkoutType.objects.all())
            
            if not trainers or not clubs or not workout_types:
                self.stdout.write('Не хватает данных для создания тренировки')
                return None
            
            coach = random.choice(trainers)
            club = random.choice(clubs)
            workout_type = random.choice(workout_types)
            
            # Генерируем дату начала (от сегодня до +60 дней)
            days_ahead = random.randint(0, 60)
            hour = random.choice([9, 10, 11, 14, 15, 16, 17, 18, 19, 20])
            minute = random.choice([0, 15, 30, 45])
            
            start_datetime = timezone.now() + timedelta(days=days_ahead)
            start_datetime = start_datetime.replace(
                hour=hour, 
                minute=minute, 
                second=0, 
                microsecond=0
            )
            
            # Генерируем данные тренировки
            price = random.choice([0, 0, 0, 300, 500, 700, 1000])  # 30% бесплатных
            
            max_participants = random.choice([10, 12, 15, 20, 25])
            current_participants = random.randint(0, max_participants)
            
            workout_names = [
                "Утренняя йога для начинающих",
                "Интенсивное кардио",
                "Силовая тренировка всего тела", 
                "Растяжка и релакс",
                "HIIT тренировка",
                "Танцевальный фитнес",
                "Функциональный тренинг",
                "Кроссфит WOD",
                "Персональная тренировка",
                "Групповая тренировка"
            ]
            
            descriptions = [
                "Отличная возможность начать свой день с энергии!",
                "Интенсивная тренировка для сжигания калорий.",
                "Укрепите мышцы всего тела под руководством опытного тренера.",
                "Идеально для восстановления после тяжелой недели.",
                "Высокоинтенсивный интервальный тренинг для продвинутых.",
                "Танцуйте и сжигайте калории в удовольствие!",
                "Тренировка, которая подготовит вас к любым вызовам.",
                "Ежедневная тренировка по программе CrossFit.",
                "Индивидуальный подход к каждому участнику.",
                "Тренировка в группе для дополнительной мотивации."
            ]
            
            # СОЗДАЕМ ТРЕНИРОВКУ БЕЗ ПОЛЯ is_active
            exercise = Exercise.objects.create(
                name=f"{random.choice(workout_names)} #{index + 1}",
                description=random.choice(descriptions),
                coach=coach,
                club=club,
                workout_type=workout_type,
                start_datetime=start_datetime,
                max_participants=max_participants,
                current_participants=current_participants,
                price=price,
                # НЕТ поля is_active - убираем его!
            )
            
            return exercise
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Ошибка при создании тренировки: {e}'))
            import traceback
            traceback.print_exc()
            return None
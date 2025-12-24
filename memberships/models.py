from django.db import models
import hashlib
from django.conf import settings
from django.utils import timezone
from django.core.cache import cache
from django.utils.crypto import get_random_string
# Create your models here.

class ActiveManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(status=Membership.Status.ACTIVE)
    
# Create your models here.
class Membership(models.Model):
    card_number = models.CharField(max_length=20,unique=True,verbose_name='Номер карты',help_text='Уникальный номер карты')

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='memberships', verbose_name='Владелец карты')


    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Status(models.TextChoices):
        ACTIVE = 'active', 'Активна'
        FROZEN = 'frozen', 'Заморожена'
        BLOCKED = 'blocked', 'Заблокирована'
        EXPIRED = 'exp', 'Просрочена'

    class Type(models.TextChoices):
        STANDARD = 'STA', 'Стандарт'
        VIP = 'VIP', 'VIP'
        UNLIMITED = 'UL', 'Безлимит'
        STUDENT = 'STU', 'Студент'
        CORPORATE = 'COR', 'Корпоративный'

    status = models.CharField(choices=Status.choices, default=Status.ACTIVE)
    type = models.CharField(max_length=3, choices=Type.choices, default=Type.STANDARD)

    # --- Срок действия ---
    issue_date = models.DateField(default=timezone.now,verbose_name='Дата выдачи')
    
    expiry_date = models.DateField(verbose_name='Срок действия',help_text='Дата окончания действия карты')

        # --- Стоимость и оплата ---
    price = models.DecimalField(max_digits=10,decimal_places=2, default=0.00,verbose_name='Стоимость')
    
    is_paid = models.BooleanField(default=False,verbose_name='Оплачено')

    objects = models.Manager()
    active = ActiveManager()

    # --- Количество посещений ---
    total_visits = models.IntegerField(default=0,verbose_name='Всего посещений')
    
    visits_remaining = models.IntegerField(default=0,verbose_name='Осталось посещений', help_text='0 = безлимит')

    class Meta:
        ordering = ['created']
        indexes = [
            models.Index(fields=['status', 'expiry_date']),
            models.Index(fields=['card_number']),
            models.Index(fields=['user', 'status']),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(expiry_date__gte=models.F('issue_date')),  # 👈 condition а не check!
                name='expiry_after_issue'
            ),
        ]

    def __str__(self):
        return f"карта {self.card_number} пользователя номер {self.user}"
    
    def is_valid(self):
        today = timezone.now().date()
        if self.expiry_date is None:
            return False
        return (
            self.status == self.Status.ACTIVE
            and self.expiry_date >= today
        )
    
    def save(self, *args, **kwargs):
        if not self.card_number and self.user:
            self.card_number = self.generate_card_number()
        super().save(*args, **kwargs)
    
    def freeze(self):
        self.status = self.Status.FROZEN
        self.save()
    
    def unfreeze(self):
        self.status = self.Status.ACTIVE
        self.save()

    def generate_card_number(self):
        """
        Генерация номера карты на основе email пользователя с кэшированием
        Формат: MEM-XXXX-XXXX
        """
        if self.user and self.user.email:
            email = self.user.email.lower().strip()
            
            email_hash = hashlib.md5(email.encode()).hexdigest()
            
            base_number = email_hash[:8].upper()
            
            card_num = f"MEM-{base_number[:4]}-{base_number[4:8]}"
            
            counter = 1
            original_card_num = card_num
            
            while Membership.objects.filter(card_number=card_num).exists():
                suffix = get_random_string(3, allowed_chars='0123456789')
                card_num = f"{original_card_num}-{suffix}"
                counter += 1
                if counter > 10:
                    card_num = f"MEM-{get_random_string(4, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789')}"
                    break
            
            return card_num
        return None
    
    @property
    def get_remaining_days(self):
        from datetime import date
        today = date.today()
        if self.expiry_date is None:
            return 0
        if self.expiry_date > today:
            return (self.expiry_date - today).days
        return 0
    
    @property
    def is_unlimited(self):
        return self.visits_remaining == 0
    


class Visit(models.Model):
    membership = models.ForeignKey(
        Membership, 
        on_delete=models.CASCADE, 
        related_name='visits',
        verbose_name='Карта'
    )
    visit_date = models.DateTimeField(default=timezone.now, verbose_name='Дата посещения')
    
    class Meta:
        ordering = ['-visit_date']
        verbose_name = 'Посещение'
        verbose_name_plural = 'Посещения'
    
    def __str__(self):
        return f"Посещение {self.membership.card_number} от {self.visit_date.strftime('%Y-%m-%d %H:%M')}"


class Payment(models.Model):
    membership = models.ForeignKey(
        Membership, 
        on_delete=models.CASCADE, 
        related_name='payments',
        verbose_name='Карта'
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Сумма')
    payment_date = models.DateTimeField(default=timezone.now, verbose_name='Дата оплаты')
    is_confirmed = models.BooleanField(default=True, verbose_name='Подтвержден')
    
    class Meta:
        ordering = ['-payment_date']
        verbose_name = 'Платеж'
        verbose_name_plural = 'Платежи'
    
    def __str__(self):
        return f"Оплата {self.amount} за карту {self.membership.card_number}"
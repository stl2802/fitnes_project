import hashlib

from django.conf import settings
from django.db import models, transaction
from django.db.models import F
from django.utils import timezone
from django.utils.crypto import get_random_string

# Create your models here.


class ActiveManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(status=Membership.Status.ACTIVE)


# Create your models here.
class Membership(models.Model):
    card_number = models.CharField(
        max_length=20,
        unique=True,
        verbose_name='Номер карты',
        help_text='Уникальный номер карты',
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='memberships',
        verbose_name='Владелец карты',
    )

    balance = models.DecimalField(
        max_digits=10, decimal_places=2, default=0.00, verbose_name='Баланс карты'
    )
    last_charge_date = models.DateTimeField(
        null=True, blank=True, verbose_name='Дата последнего списания'
    )
    months_in_debt = models.PositiveSmallIntegerField(
        default=0, verbose_name='Месяцев долга'
    )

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
    issue_date = models.DateField(default=timezone.now, verbose_name='Дата выдачи')

    expiry_date = models.DateField(
        verbose_name='Срок действия', help_text='Дата окончания действия карты'
    )

    # --- Стоимость и оплата ---
    price = models.DecimalField(
        max_digits=10, decimal_places=2, default=0.00, verbose_name='Стоимость'
    )

    is_paid = models.BooleanField(default=False, verbose_name='Оплачено')

    objects = models.Manager()
    active = ActiveManager()

    # --- Количество посещений ---
    total_visits = models.IntegerField(default=0, verbose_name='Всего посещений')

    visits_remaining = models.IntegerField(
        default=0, verbose_name='Осталось посещений', help_text='0 = безлимит'
    )

    class Meta:
        ordering = ['created']
        indexes = [
            models.Index(fields=['status', 'expiry_date']),
            models.Index(fields=['card_number']),
            models.Index(fields=['user', 'status']),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(
                    expiry_date__gte=models.F('issue_date')
                ),  # 👈 condition а не check!
                name='expiry_after_issue',
            ),
        ]

    def __str__(self):
        return f"карта {self.card_number} пользователя номер {self.user}"

    def is_valid(self):
        today = timezone.now().date()
        if self.expiry_date is None:
            return False
        return self.status == self.Status.ACTIVE and self.expiry_date >= today

    def save(self, *args, **kwargs):
        if not self.card_number and self.user:
            self.card_number = self.generate_card_number()

        if not self.pk and not self.last_charge_date:
            self.last_charge_date = timezone.now()

        super().save(*args, **kwargs)

    def freeze(self):
        self.status = self.Status.FROZEN
        self.save()
        return True

    def unfreeze(self):
        self.status = self.Status.ACTIVE
        self.save()
        return True

    @transaction.atomic
    def charge_monthly_fee(self):
        now = timezone.now()

        if self.type != self.Type.UNLIMITED:
            return False, "Ежемесячная плата не применяется для этого типа карты"

        Membership.objects.select_for_update().get(pk=self.pk)

        if self.last_charge_date and (now - self.last_charge_date).days < 30:
            return (
                False,
                "Следующее списание через: "
                + str(30 - (now - self.last_charge_date).days)
                + " дней",
            )

        self.balance = F('balance') - self.price
        self.last_charge_date = now

        if self.balance < 0:
            self.months_in_debt = F('months_in_debt') + 1
        else:
            self.months_in_debt = 0

        self.save(update_fields=['balance', 'last_charge_date', 'months_in_debt'])

        self.refresh_from_db()

        if self.months_in_debt >= 2 and self.balance < 0:
            self.status = self.Status.BLOCKED
            self.save(update_fields=['status'])
            message = f"Карта заблокирована из-за долга в течение {self.months_in_debt} месяцев"
            return False, message

        return True, f"Списано {self.price} руб. Баланс: {self.balance} руб."

    def add_payment(self, amount):
        if self.type != self.Type.UNLIMITED:
            return False, "данный тип карт не нуждается в пополнении"
        self.balance = F('balance') + amount
        self.months_in_debt = 0
        self.save(update_fields=['balance', 'months_in_debt'])
        self.refresh_from_db()
        return True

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
        verbose_name='Карта',
    )
    visit_date = models.DateTimeField(
        default=timezone.now, verbose_name='Дата посещения'
    )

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
        verbose_name='Карта',
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Сумма')
    payment_date = models.DateTimeField(
        default=timezone.now, verbose_name='Дата оплаты'
    )
    is_confirmed = models.BooleanField(default=True, verbose_name='Подтвержден')

    class Meta:
        ordering = ['-payment_date']
        verbose_name = 'Платеж'
        verbose_name_plural = 'Платежи'

    def __str__(self):
        return f"Оплата {self.amount} за карту {self.membership.card_number}"

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)

        if is_new and self.is_confirmed:
            self.membership.add_payment(self.amount)

from django.db import models
# Create your models here.

class OpenManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(status=Club.Status.OPEN)
    

# Create your models here.
class Club(models.Model):
    name = models.CharField(max_length=250, unique_for_date='publish', unique=True, verbose_name='Название клуба')
    address = models.CharField(max_length=500,verbose_name='Адрес')
    phone = models.CharField(max_length=20, blank=True, verbose_name='Телефон')
    desc = models.TextField()
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    rating = models.DecimalField(max_digits=3, decimal_places=1, default=0.0, verbose_name='Рейтинг')

    class Status(models.TextChoices):
        OPEN = 'OP', 'Открыт'
        REPAIR = 'RP', 'На ремонте'
        CLOSE = 'CL', 'Закрыт'

    status = models.CharField(max_length=2, choices=Status.choices, default=Status.OPEN)


    objects = models.Manager()
    opened = OpenManager()

    class Meta:
        ordering = ['rating']
        indexes = [
            models.Index(fields=['status', 'rating']),
            models.Index(fields=['name']),
        ]

    def __str__(self):
        return self.name
    
    def is_open(self):
        return self.status == self.Status.OPEN
    
    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('club_detail', kwargs={'pk': self.pk})
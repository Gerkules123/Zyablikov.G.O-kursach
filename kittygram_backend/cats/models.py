from django.contrib.auth import get_user_model
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone

User = get_user_model()

class Achievement(models.Model):
    name = models.CharField(max_length=64)

    def __str__(self):
        return self.name

class Cat(models.Model):
    name = models.CharField(max_length=16)
    color = models.CharField(max_length=16)
    birth_year = models.IntegerField(
        validators=[
            MinValueValidator(1900),
            MaxValueValidator(timezone.now().year)
        ]
    )
    owner = models.ForeignKey(
        User, related_name='cats', 
        on_delete=models.CASCADE
    )
    achievements = models.ManyToManyField(Achievement, through='AchievementCat')
    image = models.ImageField(
        upload_to='cats/images/', 
        null=True,  
        default=None
    )
    is_adopted = models.BooleanField(default=False)  # Новое поле: усыновлён ли кот

    def __str__(self):
        return self.name

class AchievementCat(models.Model):
    achievement = models.ForeignKey(Achievement, on_delete=models.CASCADE)
    cat = models.ForeignKey(Cat, on_delete=models.CASCADE)

    def __str__(self):
        return f'{self.achievement} {self.cat}'

# НОВАЯ МОДЕЛЬ: Заявка на усыновление
class AdoptionRequest(models.Model):
    STATUS_CHOICES = [
        ('pending', 'На рассмотрении'),
        ('approved', 'Одобрена'),
        ('rejected', 'Отклонена'),
    ]
    
    cat = models.ForeignKey(
        Cat, 
        on_delete=models.CASCADE, 
        related_name='adoption_requests',
        verbose_name='Кот'
    )
    applicant = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='adoption_requests',
        verbose_name='Заявитель'
    )
    status = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES, 
        default='pending',
        verbose_name='Статус'
    )
    message = models.TextField(
        blank=True, 
        verbose_name='Сообщение заявителя',
        help_text='Расскажите, почему вы хотите усыновить этого кота'
    )
    admin_comment = models.TextField(
        blank=True, 
        verbose_name='Комментарий администратора'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')

    class Meta:
        ordering = ['-created_at']
        unique_together = ['cat', 'applicant']  # Одна заявка от пользователя на одного кота
        verbose_name = 'Заявка на усыновление'
        verbose_name_plural = 'Заявки на усыновление'

    def __str__(self):
        return f'Заявка от {self.applicant.username} на {self.cat.name}'
from django.db import models
from decimal import Decimal
from django.utils import timezone
from django.core.validators import  MinValueValidator
from django.core.exceptions import ValidationError
from select import error


class Type(models.Model):
    name = models.CharField('Тип', max_length=100, unique=True)
    class Meta:
        verbose_name = 'Тип'
        verbose_name_plural = 'Типы'
    def __str__(self):
        return self.name

class Status(models.Model):
    name = models.CharField('Статус', max_length=100, unique=True)
    class Meta:
        verbose_name = 'Статус'
        verbose_name_plural = 'Статусы'

    def __str__(self):
        return self.name

class Category(models.Model):
    name = models.CharField('Категория', max_length=150)
    type = models.ForeignKey(Type, on_delete=models.CASCADE, related_name='category')

    class Meta:
        unique_together = ('name', 'type')
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'

    def __str__(self):
        return f"{self.name} ({self.type})"


class Subcategory(models.Model):
    name = models.CharField('Подкатегория', max_length=150)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='subcategory')

    class Meta:
        unique_together = ('name', 'category')
        verbose_name = 'Подкатегория'
        verbose_name_plural = 'Подкатегории'

    def __str__(self):
        return f"{self.name} ({self.category.name})"

class Transaction(models.Model):
    date = models.DateField('Дата', default=timezone.now)
    status = models.ForeignKey(Status, on_delete=models.PROTECT, related_name='transactions')
    type = models.ForeignKey(Type, on_delete=models.PROTECT, related_name='transactions')
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='transactions')
    subcategory =models.ForeignKey(Subcategory, on_delete=models.PROTECT, related_name='transactions')
    amount = models.DecimalField(
        'Сумма',
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
        help_text='Сумма в рублях'
    )
    comment = models.CharField('Комментарий', null=True, blank=True)

    class Meta:
        verbose_name = 'Транзакция'
        verbose_name_plural = 'Транзакции'
        ordering = ['-date']

    def clean(self):
        """
            Серверная валидация бизнес-правил:
            - Категория должна принадлежать выбранному типу.
            - Подкатегория должна принадлежать выбранной категории.
            """
        errors = {}
        if self.category_id and self.type_id and self.category.type_id != self.type_id:
            errors['category'] = ValidationError('Выбранная категория не относится к выбранному типу.')
        if self.subcategory_id and self.category_id and self.subcategory.category_id != self.category_id:
            errors['subcategory']  = ValidationError("Выбранная подкатегория не относится к выбранной категории.")
        if errors:
            raise ValidationError

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.date} - {self.type} - {self.amount}"
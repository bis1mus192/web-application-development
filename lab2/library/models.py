from django.core.validators import MinValueValidator
from django.db import models


class Book(models.Model):
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=150)
    year = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    isbn = models.CharField(max_length=13, unique=True)
    is_available = models.BooleanField(default=True)
    pages = models.PositiveIntegerField(validators=[MinValueValidator(1)])

    def __str__(self):
        return self.title

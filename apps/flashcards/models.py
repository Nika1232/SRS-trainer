from django.db import models
from django.contrib.auth.models import User


class BaseModel(models.Model):

    created_at = models.DateTimeField(
        auto_now_add=True,
    )


class Deck(BaseModel):
    name = models.CharField()
    description = models.TextField()
    owner = models.ForeignKey(User, )
    is_public = models.BooleanField()


class Card(BaseModel):

    class CreationMethod(models.TextChoices):
        MANUAL = 'manual', 'Вручную'
        AI = 'ai', 'Искуственный Интелект'

    deck = models.ForeignKey(
        Deck,
        on_delete=models.CASCADE,
        related_name='cards',
    )
    front = models.TextField()
    back = models.TextField()
    notes = models.TextField(blank=True)
    source = models.CharField(
        choices=CreationMethod.choices,
        default=CreationMethod.MANUAL,
        verbose_name='Способ создания',
    )

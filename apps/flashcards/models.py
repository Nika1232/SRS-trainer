from django.conf import settings
from django.db import models


class BaseModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        abstract = True


class Deck(BaseModel):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="decks",
    )
    is_public = models.BooleanField(default=False)

    def __str__(self):
        return self.name


class Card(BaseModel):

    class CreationMethod(models.TextChoices):
        MANUAL = "manual", "Вручную"
        AI = "ai", "Искусственный интеллект"

    deck = models.ForeignKey(
        Deck,
        on_delete=models.CASCADE,
        related_name="cards",
    )
    front = models.TextField()
    back = models.TextField()
    notes = models.TextField(blank=True)
    source = models.CharField(
        max_length=20,
        choices=CreationMethod.choices,
        default=CreationMethod.MANUAL,
        verbose_name="Способ создания",
    )

    def __str__(self):
        return self.front[:60]

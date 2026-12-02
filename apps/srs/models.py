from django.conf import settings
from django.utils import timezone
from django.contrib.auth.models import User
from django.db import models

from apps.flashcards.models import Card


class CardReview(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    card = models.ForeignKey(Card, on_delete=models.CASCADE)
    ease_factor = models.FloatField(default=2.5)
    interval = models.PositiveIntegerField(default=0)
    repetitions = models.PositiveIntegerField(default=0)
    due_date = models.DateField(db_index=True)
    last_reviewed_at = models.DateTimeField(null=True)


class ReviewLog(models.Model):
    """Один ответ пользователя по одной карточке.

    CardReview хранит «что сейчас», ReviewLog — «как я сюда попал».
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="review_logs",
    )
    card = models.ForeignKey(
        "flashcards.Card",
        on_delete=models.CASCADE,
        related_name="review_logs",
    )
    reviewed_at = models.DateTimeField(default=timezone.now, db_index=True)
    quality = models.PositiveSmallIntegerField()

    interval_before = models.PositiveIntegerField()
    interval_after = models.PositiveIntegerField()

    ease_before = models.FloatField()
    ease_after = models.FloatField()

    repetitions_before = models.PositiveSmallIntegerField()
    repetitions_after = models.PositiveSmallIntegerField()

    class Meta:
        ordering = ["-reviewed_at"]
        indexes = [
            models.Index(fields=["user", "reviewed_at"]),
            models.Index(fields=["card", "user"]),
        ]

    def __str__(self):
        return f"{self.user} / {self.card_id} @ {self.reviewed_at:%Y-%m-%d %H:%M} (q={self.quality})"

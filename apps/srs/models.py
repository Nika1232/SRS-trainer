from django.db import models


class CardReview(models.Model):
    user = models.ForeignKey("app.Model", verbose_name=_(""), on_delete=models.CASCADE)
    card = models.ForeignKey("app.Model", verbose_name=_(""), on_delete=models.CASCADE)
    ease_factor = models.FloatField(_(""))
    interval = models.PositiveIntegerField(_(""))
    repetitions = models.PositiveIntegerField(_(""))
    due_date = models.DateField(_(""), auto_now=False, auto_now_add=False)
    last_reviewed_at = models.DateTimeField(_(""), auto_now=False, auto_now_add=False)


class ReviewLog():
from datetime import date, timedelta

from django.db import transaction
from django.utils import timezone

from apps.flashcards.models import Card

from .models import CardReview, ReviewLog
from .sm2 import schedule


def get_or_create_review(user, card):
    review, _ = CardReview.objects.get_or_create(
        user=user,
        card=card,
        defaults={"due_date": date.today()},
    )
    return review


def ensure_reviews_exist(user, deck=None):
    card_qs = Card.objects.filter(deck__owner=user)
    if deck is not None:
        card_qs = card_qs.filter(deck=deck)

    existing_ids = set(
        CardReview.objects.filter(user=user).values_list("card_id", flat=True)
    )
    to_create = [
        CardReview(user=user, card=card, due_date=date.today())
        for card in card_qs
        if card.id not in existing_ids
    ]
    if to_create:
        CardReview.objects.bulk_create(to_create)


def get_due_reviews(user, deck=None, today=None):
    today = today or date.today()
    ensure_reviews_exist(user, deck=deck)

    # qs - QuerySet
    qs = CardReview.objects.filter(
        user=user, due_date__lte=today
    ).select_related("card", "card__deck").order_by("due_date", "id")

    if deck is not None:
        qs = qs.filter(card__deck=deck)

    return qs


def get_due_count(user, deck=None, today=None):
    return get_due_reviews(user, deck=deck, today=today).count()


@transaction.atomic
def submit_answer(user, card, quality, today=None):
    today = today or date.today()
    review = get_or_create_review(user, card)

    interval_before = review.interval
    ease_before = review.ease_factor
    reps_before = review.repetitions

    state = {"n": reps_before, "EF": ease_before, "I": interval_before}
    new_state = schedule(state, quality, today)

    ReviewLog.objects.create(
        user=user,
        card=card,
        quality=quality,
        interval_before=interval_before,
        interval_after=new_state["I"],
        ease_before=ease_before,
        ease_after=new_state["EF"],
        repetitions_before=reps_before,
        repetitions_after=new_state["n"],
    )

    review.repetitions = new_state["n"]
    review.ease_factor = new_state["EF"]
    review.interval = new_state["I"]
    review.due_date = new_state["due_date"]
    review.last_reviewed_at = timezone.now()
    review.save()

    return review


@transaction.atomic
def undo_last_review(user, card):
    log = (
        ReviewLog.objects.filter(user=user, card=card)
        .order_by("-reviewed_at")
        .first()
    )
    if log is None:
        return False

    review = CardReview.objects.filter(user=user, card=card).first()
    if review is None:
        return False

    review.interval = log.interval_before
    review.ease_factor = log.ease_before
    review.repetitions = log.repetitions_before
    review.due_date = log.reviewed_at.date() + timedelta(days=log.interval_before)
    review.save()

    log.delete()
    return True

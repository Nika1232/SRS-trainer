from django.contrib.auth.decorators import login_required
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from apps.flashcards.models import Card, Deck

from . import services


@login_required
def review_session(request):
    deck_id = request.GET.get("deck")
    deck = None
    if deck_id:
        deck = get_object_or_404(Deck, pk=deck_id, owner=request.user)

    due_qs = services.get_due_reviews(request.user, deck=deck)
    review = due_qs.first()

    if review is None:
        return render(request, "srs/review_empty.html", {"deck": deck})

    return render(request, "srs/review.html", {
        "review": review,
        "card": review.card,
        "deck": deck,
        "total_left": due_qs.count(),
    })


@login_required
def answer(request, card_id):
    if request.method != "POST":
        return HttpResponseBadRequest("POST required")

    card = get_object_or_404(Card, pk=card_id, deck__owner=request.user)

    try:
        quality = int(request.POST.get("quality", ""))
    except (TypeError, ValueError):
        return HttpResponseBadRequest("quality must be an integer 0..5")

    if not 0 <= quality <= 5:
        return HttpResponseBadRequest("quality must be 0..5")

    services.submit_answer(request.user, card, quality)

    url = reverse("srs:review")
    deck_id = request.POST.get("deck")
    if deck_id:
        url = f"{url}?deck={deck_id}"
    return redirect(url)

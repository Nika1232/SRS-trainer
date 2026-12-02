import json

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.flashcards.models import Card, Deck

from .forms import GenerateCardsForm
from .providers import AIProviderError
from .services import explain_mistake, generate_cards_for_topic


@login_required
def generate_cards(request):
    """GET — форма. POST — генерация и редирект на карточки колоды."""
    # Предзаполнить deck, если пришли из deck_detail (?deck=<id>)
    initial = {}
    deck_id = request.GET.get("deck")
    if deck_id:
        initial["deck"] = deck_id

    if request.method == "POST":
        form = GenerateCardsForm(request.POST, user=request.user)
        if form.is_valid():
            deck = form.cleaned_data["deck"]
            try:
                cards = generate_cards_for_topic(
                    topic=form.cleaned_data["topic"],
                    n=form.cleaned_data["count"],
                    deck=deck,
                )
            except AIProviderError as e:
                messages.error(request, f"Не получилось: {e}")
            else:
                messages.success(request, f"Готово: {len(cards)} карточек в «{deck.name}»")
                return redirect("flashcards:deck-detail", pk=deck.pk)
    else:
        form = GenerateCardsForm(user=request.user, initial=initial)

    return render(request, "ai/generate_cards.html", {"form": form})


@login_required
@require_POST
def explain_mistake_view(request, card_id):
    """AJAX-эндпоинт для кнопки «Объясни, что не так» в квизе.

    Возвращает JSON {"explanation": "..."} или {"error": "..."}.
    Код 200 в обоих случаях — чтобы фронт всегда мог прочитать поле.
    """
    # Фильтр по deck__owner=request.user — защита от IDOR:
    # без него пользователь дёрнет чужую карточку по id и получит объяснение
    card = get_object_or_404(Card, pk=card_id, deck__owner=request.user)

    try:
        payload = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return JsonResponse({"error": "Некорректный JSON"}, status=400)

    user_answer = (payload.get("user_answer") or "").strip()

    try:
        explanation = explain_mistake(card, user_answer)
    except AIProviderError as e:
        return JsonResponse({"error": str(e)})

    return JsonResponse({"explanation": explanation})

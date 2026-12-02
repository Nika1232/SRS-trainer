"""Сервисный слой ИИ.

Вьюхи и шаблоны зовут ТОЛЬКО эти функции.
Внутри — вызов провайдера, валидация результата, запись в БД,
и превращение любых ошибок сети/модели в AIProviderError.
"""

from apps.flashcards.models import Card, Deck

from .factory import get_provider
from .providers import AIProviderError


def generate_cards_for_topic(topic: str, n: int, deck: Deck) -> list[Card]:
    """Сгенерировать карточки через ИИ и сохранить их в колоду.

    Возвращает созданные Card (с id после сохранения).
    При любой ошибке провайдера кидает AIProviderError — её ловит вьюха.
    """
    topic = (topic or "").strip()
    if not topic:
        raise AIProviderError("Тема пустая — нечего генерировать")
    if not 1 <= n <= 20:
        raise AIProviderError("Количество карточек должно быть от 1 до 20")

    provider = get_provider()
    raw_cards = provider.generate_cards(topic=topic, n=n)

    created = []
    for raw in raw_cards:
        card = Card.objects.create(
            deck=deck,
            front=raw["front"],
            back=raw["back"],
            notes=raw.get("notes", ""),
            source="ai",
        )
        created.append(card)

    return created


def explain_mistake(card: Card, user_answer: str) -> str:
    """Попросить ИИ объяснить, почему ответ неверный.

    Возвращает текст-пояснение. При ошибке провайдера — AIProviderError.
    """
    user_answer = (user_answer or "").strip()
    if not user_answer:
        raise AIProviderError("Пустой ответ — нечего объяснять")

    provider = get_provider()
    return provider.explain_answer(
        front=card.front,
        back=card.back,
        user_answer=user_answer,
    )

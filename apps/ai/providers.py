"""Провайдеры LLM: один интерфейс — разные бэкенды.

- OpenAICompatibleProvider — работает и с OpenAI API, и с LMStudio,
  потому что у них одинаковый формат (/v1/chat/completions).
  Разница только в base_url/api_key/model — они приходят из настроек.

- FakeProvider — заглушка для тестов и для случая,
  когда ИИ выключен (AI_PROVIDER=fake). Не ходит в сеть вообще.

Все остальные части проекта не должны создавать провайдер напрямую —
только через get_provider().
"""

from .promts import GENERATE_CARDS_PROMPT, EXPLAIN_ANSWER_PROMPT

import json
import re
from abc import ABC, abstractmethod

import httpx
from django.conf import settings


# ---------- Исключение ----------

class AIProviderError(Exception):
    """Единый тип ошибки для всех провайдеров.

    Ловим его в apps/ai/services.py и превращаем в человекочитаемое
    сообщение для пользователя. Внутри — никогда не даём наружу
    голый httpx/HTPError.
    """


# ---------- Базовый интерфейс ----------

class BaseLLMProvider(ABC):
    """Что должен уметь любой провайдер. Больше ничего не требуется."""

    @abstractmethod
    def generate_cards(self, topic: str, n: int = 5) -> list[dict]:
        """Вернуть список словарей: [{"front": ..., "back": ..., "notes": ...}, ...]."""

    @abstractmethod
    def explain_answer(self, front: str, back: str, user_answer: str) -> str:
        """Вернуть текст-пояснение (2-4 предложения)."""


# ---------- Утилиты ----------

def _extract_json(text: str):
    """Достать JSON из ответа модели.

    Модели возвращают по-разному:
      - чистый JSON,
      - JSON в ```json ... ```,
      - текст + JSON внутри.

    Пробуем три способа по очереди. Если всё провалилось — кидаем AIProviderError,
    чтобы сервис наверху знал, что модель ответила мусором.
    """
    text = text.strip()

    # 1. Прямой parse
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # 2. Внутри ```json ... ``` или ``` ... ```
    match = re.search(r"```(?:json)?\s*(.+?)```", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1).strip())
        except json.JSONDecodeError:
            pass

    # 3. Просто первый попавшийся [...] или {...}
    for pattern in (r"\[.*\]", r"\{.*\}"):
        match = re.search(pattern, text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                pass

    raise AIProviderError(
        f"Модель вернула не JSON. Первые 200 символов: {text[:200]!r}"
    )


# ---------- Основной провайдер ----------

class OpenAICompatibleProvider(BaseLLMProvider):
    """Работает с любым сервером, у которого OpenAI-совместимый API.

    Это покрывает:
      - OpenAI:        base_url="https://api.openai.com/v1", api_key="sk-...", model="gpt-4o-mini"
      - LMStudio:      base_url="http://localhost:1234/v1", api_key="lm-studio", model="<имя модели>"
      - Ollama (через /v1): base_url="http://localhost:11434/v1", api_key="ollama", model="llama3"
      - OpenRouter, Together, Groq — тоже сюда.
    """

    def __init__(self, base_url: str, api_key: str, model: str, timeout: float = 60.0):
        if not base_url or not model:
            raise AIProviderError("base_url и model обязательны")
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key or ""
        self.model = model
        self.timeout = timeout

    def _chat(self, messages: list[dict], temperature: float = 0.7) -> str:
        """Один запрос к /chat/completions. Возвращает текст ответа модели."""
        url = f"{self.base_url}/chat/completions"
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
        }

        try:
            with httpx.Client(timeout=self.timeout) as client:
                response = client.post(url, json=payload, headers=headers)
                response.raise_for_status()
        except httpx.HTTPStatusError as e:
            # Сервер ответил 4xx/5xx — покажем статус и кусок тела, этого хватит для отладки
            raise AIProviderError(
                f"LLM ответила статусом {e.response.status_code}: "
                f"{e.response.text[:300]}"
            ) from e
        except httpx.RequestError as e:
            # Сеть: таймаут, соединение, DNS
            raise AIProviderError(f"Не удалось связаться с LLM: {e}") from e

        try:
            data = response.json()
            return data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, ValueError) as e:
            raise AIProviderError(
                f"Неожиданный формат ответа LLM: {response.text[:300]!r}"
            ) from e

    def generate_cards(self, topic: str, n: int = 5) -> list[dict]:
        prompt = GENERATE_CARDS_PROMPT.format(topic=topic, n=n)
        content = self._chat(
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
        )

        data = _extract_json(content)
        if not isinstance(data, list):
            raise AIProviderError(
                f"Ожидался JSON-массив карточек, пришло: {type(data).__name__}"
            )

        # Нормализуем: гарантируем нужные ключи и строковые значения,
        # отбрасываем карточки без front/back
        cards = []
        for item in data:
            if not isinstance(item, dict):
                continue
            front = str(item.get("front", "")).strip()
            back = str(item.get("back", "")).strip()
            if not front or not back:
                continue
            cards.append({
                "front": front,
                "back": back,
                "notes": str(item.get("notes", "")).strip(),
            })

        if not cards:
            raise AIProviderError("Модель вернула пустой список карточек")

        return cards

    def explain_answer(self, front: str, back: str, user_answer: str) -> str:
        prompt = EXPLAIN_ANSWER_PROMPT.format(
            front=front, back=back, user_answer=user_answer
        )
        content = self._chat(
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5,
        )
        text = content.strip()
        if not text:
            raise AIProviderError("Модель вернула пустое пояснение")
        return text


# ---------- Заглушка ----------

class FakeProvider(BaseLLMProvider):
    """Не ходит в сеть. Используется в тестах и при AI_PROVIDER=fake.

    Возвращает предсказуемые данные — на них можно писать тесты
    без моков HTTP.
    """

    def generate_cards(self, topic: str, n: int = 5) -> list[dict]:
        return [
            {
                "front": f"[fake] Вопрос {i + 1} по теме «{topic}»",
                "back": f"[fake] Ответ {i + 1}",
                "notes": "",
            }
            for i in range(n)
        ]

    def explain_answer(self, front: str, back: str, user_answer: str) -> str:
        return (
            f"[fake] Твой ответ «{user_answer}» неверный. "
            f"Правильно: «{back}». Попробуй запомнить ключевое отличие."
        )

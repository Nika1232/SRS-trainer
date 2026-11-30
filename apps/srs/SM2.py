"""Алгоритм SM-2 Супермемо.

Алгоритм SM-2 Супермемо: три параметра у карточки — repetitions (n),
easiness_factor (EF), interval_days (I). Плюс quality ответа 0–5.
Расчёт фактора лёгкости (EF):
EF = EF + (0.1 - (5 - q) * (0.08 + (5 - q) * 0.02))
"""

from datetime import timedelta


MIN_EF = 1.3
DEFAULT_EF = 2.5
FIRST_INTERVAL = 1
SECOND_INTERVAL = 6


def schedule(card, quality, today):

    if not 0 <= quality <= 5:
        raise ValueError("quality must be in 0..5")

    n = card.get("n", 0)
    ef = card.get("EF", DEFAULT_EF)
    interval = card.get("I", 0)

    if quality >= 3:
        if n == 0:
            interval = FIRST_INTERVAL
        elif n == 1:
            interval = SECOND_INTERVAL
        else:
            interval = round(interval * ef)

        n += 1

        ef = ef + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
        if ef < MIN_EF:
            ef = MIN_EF
    else:
        n = 0
        interval = FIRST_INTERVAL

    due_date = today + timedelta(days=interval)

    return {"n": n, "EF": ef, "I": interval, "due_date": due_date}

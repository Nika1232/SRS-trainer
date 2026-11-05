"""Алгоритм SM-2 Супермемо.

Алгоритм SM-2 Супермемо: три параметра у карточки — repetitions (n),
easiness_factor (EF), interval_days (I). Плюс quality ответа 0–5.
"""

from datetime import date, timedelta


def schedule(card, quality, today):
    n = card.get("n", 0)
    EF = card.get("EF", 2.5)
    I = card.get("I", 0)

    EF = EF + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
    if EF < 1.3:
        EF = 1.3

    if quality >= 3:
        if n == 0:
            I = 1
        elif n == 1:
            I = 6
        else:
            I = round(I * EF)

        n += 1

    else:
        n = 0
        I = 1

    due_date = today + timedelta(days=I)

    return {"n": n, "EF": EF, "I": I, "due_date": due_date}

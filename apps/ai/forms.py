from django import forms

from apps.flashcards.models import Deck


class GenerateCardsForm(forms.Form):
    """Форма генерации карточек через ИИ.

    Поле `deck` — ModelChoiceField, но его queryset ограничен колодами
    текущего пользователя (см. __init__). Иначе в выпадашке появятся
    чужие колоды, и пользователь сможет сгенерировать карточки в чужую.
    """

    topic = forms.CharField(
        label="Тема",
        max_length=200,
        widget=forms.TextInput(attrs={"placeholder": "Например: основы Python"}),
    )
    count = forms.IntegerField(
        label="Сколько карточек",
        min_value=1,
        max_value=20,
        initial=5,
    )
    deck = forms.ModelChoiceField(
        label="Колода",
        queryset=Deck.objects.none(),  # заполним в __init__
    )

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user is not None:
            self.fields["deck"].queryset = Deck.objects.filter(owner=user)

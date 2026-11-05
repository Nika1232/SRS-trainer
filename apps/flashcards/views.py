from django.views.generic import (
    CreateView,
    DeleteView,
    ListView,
    UpdateView,
)
from django.urls import reverse_lazy
from .models import Card, Deck


class DeckCreateView(CreateView):
    model = Deck
    fields = ['name', 'description']
    template_name = "decks/deck_form.html"
    success_url = reverse_lazy('deck-list')


class DeckListView(ListView):
    model = Deck
    template_name = "decks/deck_list.html"

    def get_queryset(self):
        return Deck.objects.filter(owner=self.request.user)


class DeckUpdateView(UpdateView):
    model = Deck
    fields = ['name', 'description']
    template_name = "decks/deck_form.html"
    success_url = reverse_lazy('deck-list')


class DeckDeleteView(DeleteView):
    model = Deck
    template_name = "decks/delete_form.html"
    success_url = reverse_lazy('deck-list')


class CardCreateView(CreateView):
    model = Card
    fields = ['front', 'back']
    template_name = "decks/create_form.html"


class CardUpdateView(UpdateView):
    model = Card
    fields = ['front', 'back']
    template_name = "decks/card_form.html"


class CardDeleteView(DeleteView):
    model = Card
    template_name = "decks/card_delete_form.html"

from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)

from .forms import CardForm, DeckForm
from .models import Card, Deck


class DeckListView(LoginRequiredMixin, ListView):
    model = Deck
    template_name = "flashcards/deck_list.html"
    context_object_name = "decks"

    def get_queryset(self):
        return Deck.objects.filter(owner=self.request.user)


class DeckCreateView(LoginRequiredMixin, CreateView):
    model = Deck
    form_class = DeckForm
    template_name = "flashcards/deck_form.html"
    success_url = reverse_lazy("flashcards:deck-list")

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


class DeckDetailView(LoginRequiredMixin, DetailView):
    model = Deck
    template_name = "flashcards/deck_detail.html"
    context_object_name = "deck"

    def get_queryset(self):
        return Deck.objects.filter(owner=self.request.user)


class DeckUpdateView(LoginRequiredMixin, UpdateView):
    model = Deck
    form_class = DeckForm
    template_name = "flashcards/deck_form.html"
    success_url = reverse_lazy("flashcards:deck-list")

    def get_queryset(self):
        return Deck.objects.filter(owner=self.request.user)


class DeckDeleteView(LoginRequiredMixin, DeleteView):
    model = Deck
    template_name = "flashcards/deck_confirm_delete.html"
    success_url = reverse_lazy("flashcards:deck-list")

    def get_queryset(self):
        return Deck.objects.filter(owner=self.request.user)


class CardCreateView(LoginRequiredMixin, CreateView):
    model = Card
    form_class = CardForm
    template_name = "flashcards/card_form.html"

    def form_valid(self, form):
        deck = get_object_or_404(
            Deck, pk=self.kwargs["deck_pk"], owner=self.request.user
        )
        form.instance.deck = deck
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy(
            "flashcards:deck-detail", kwargs={"pk": self.object.deck.pk}
        )


class CardUpdateView(LoginRequiredMixin, UpdateView):
    model = Card
    form_class = CardForm
    template_name = "flashcards/card_form.html"

    def get_queryset(self):
        return Card.objects.filter(deck__owner=self.request.user)

    def get_success_url(self):
        return reverse_lazy(
            "flashcards:deck-detail", kwargs={"pk": self.object.deck.pk}
        )


class CardDeleteView(LoginRequiredMixin, DeleteView):
    model = Card
    template_name = "flashcards/card_confirm_delete.html"

    def get_queryset(self):
        return Card.objects.filter(deck__owner=self.request.user)

    def get_success_url(self):
        return reverse_lazy(
            "flashcards:deck-detail", kwargs={"pk": self.object.deck.pk}
        )

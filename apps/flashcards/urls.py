from django.urls import include, path

from . import views


app_name = "flashcards"

urlpatterns = [
    path("", views.DeckListView.as_view(), name="deck-list"),
    path("decks/new/", views.DeckCreateView.as_view(), name="deck-create"),
    path("decks/<int:pk>/", views.DeckDetailView.as_view(), name="deck-detail"),
    path("decks/<int:pk>/edit/", views.DeckUpdateView.as_view(), name="deck-update"),
    path("decks/<int:pk>/delete/", views.DeckDeleteView.as_view(), name="deck-delete"),
    path("decks/<int:deck_pk>/cards/new/", views.CardCreateView.as_view(), name="card-create"),
    path("cards/<int:pk>/edit/", views.CardUpdateView.as_view(), name="card-update"),
    path("cards/<int:pk>/delete/", views.CardDeleteView.as_view(), name="card-delete"),
]
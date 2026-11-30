from django.urls import include, path

from .models import Deck, Card


app_name = 'flashcards'


urlpatterns = [
    path(name='deck-list'),
    path(name='card-list'),
]

from django.urls import path

from . import views

app_name = "ai"

urlpatterns = [
    path("generate/", views.generate_cards, name="generate"),
    path("explain/<int:card_id>/", views.explain_mistake_view, name="explain"),
]

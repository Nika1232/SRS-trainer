from django.urls import path

from . import views

app_name = "srs"

urlpatterns = [
    path("review/", views.review_session, name="review"),
    path("answer/<int:card_id>/", views.answer, name="answer"),
]

from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", ),
    path("ai/", include('apps.ai.urls')),
    path("flashcards/", include('apps.flashcards.urls')),
    path("", include('apps.flashcards.urls')),
]

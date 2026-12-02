from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),
    path("ai/", include("apps.ai.urls")),
    path("srs/", include("apps.srs.urls")),
    path("", include("apps.flashcards.urls")),
]

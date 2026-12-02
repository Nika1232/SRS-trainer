from django.contrib import admin
from .models import CardReview, ReviewLog


@admin.register(ReviewLog)
class ReviewLogAdmin(admin.ModelAdmin):
    list_display = (
        "reviewed_at", "user", "card",
        "quality", "interval_before", "interval_after",
    )
    list_filter = ("quality", "reviewed_at", "user")
    search_fields = ("card__front", "user__username")
    date_hierarchy = "reviewed_at"
    readonly_fields = (
        "user", "card", "reviewed_at", "quality",
        "interval_before", "interval_after",
        "ease_before", "ease_after",
        "repetitions_before", "repetitions_after",
    )

    def has_add_permission(self, request):
        return False

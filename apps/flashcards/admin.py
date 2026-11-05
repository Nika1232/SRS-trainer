from django.contrib import admin
from .models import Deck, Card

admin.site.empty_value_display = 'Не задано'


class AdminDeck(admin.ModelAdmin):
    list_display = (
        'name',
        'description',
        'owner',
        'is_public',
    )
    search_fields = ('name')


class AdminCard(admin.ModelAdmin):
    list_display = (
        'deck',
        'front',
        'back',
        'notes',
        'source',
    )
    search_fields = ('front')


admin.site.register(Deck, AdminDeck)
admin.site.register(Card, AdminCard)

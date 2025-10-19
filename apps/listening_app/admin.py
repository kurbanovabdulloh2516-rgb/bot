from django.contrib import admin
from .models import Listening

@admin.register(Listening)
class ListeningAdmin(admin.ModelAdmin):
    list_display = ("title", "level", "created_at", "has_telegram_id")
    list_filter = ("level",)
    search_fields = ("title",)
    readonly_fields = ("created_at",)

    def has_telegram_id(self, obj):
        return bool(obj.telegram_file_id)
    has_telegram_id.boolean = True
    has_telegram_id.short_description = "Telegram file_id"

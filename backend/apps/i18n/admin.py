from django.contrib import admin
from .models import ContentI18n


@admin.register(ContentI18n)
class ContentI18nAdmin(admin.ModelAdmin):
    list_display = ['version', 'lang_code', 'spot_name', 'translation_status', 'translation_progress', 'translator']
    list_filter = ['lang_code', 'translation_status']
    search_fields = ['spot_name', 'short_description']
    ordering = ['lang_code']

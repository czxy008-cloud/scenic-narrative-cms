from django.contrib import admin
from .models import PublishRecord


@admin.register(PublishRecord)
class PublishRecordAdmin(admin.ModelAdmin):
    list_display = ['spot', 'version', 'publish_type', 'cdn_sync_status', 'operator', 'created_at']
    list_filter = ['publish_type', 'cdn_sync_status']
    search_fields = ['spot__default_name', 'remark']
    ordering = ['-created_at']

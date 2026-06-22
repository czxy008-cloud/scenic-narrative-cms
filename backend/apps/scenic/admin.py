from django.contrib import admin
from .models import ScenicSpot, ContentVersion, VersionMediaRelation


@admin.register(ScenicSpot)
class ScenicSpotAdmin(admin.ModelAdmin):
    list_display = ['spot_code', 'default_name', 'spot_type', 'status', 'sort_order', 'created_at']
    list_filter = ['status', 'spot_type']
    search_fields = ['spot_code', 'default_name']
    ordering = ['sort_order', '-created_at']


@admin.register(ContentVersion)
class ContentVersionAdmin(admin.ModelAdmin):
    list_display = ['spot', 'version_number', 'version_label', 'status', 'creator', 'created_at']
    list_filter = ['status']
    search_fields = ['spot__default_name', 'version_label']
    ordering = ['-version_number']


@admin.register(VersionMediaRelation)
class VersionMediaRelationAdmin(admin.ModelAdmin):
    list_display = ['version', 'media', 'media_role', 'sort_order']
    list_filter = ['media_role']
    ordering = ['sort_order']

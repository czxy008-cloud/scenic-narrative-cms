from django.contrib import admin
from .models import MediaCategory, MediaAsset


@admin.register(MediaCategory)
class MediaCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'level', 'parent', 'sort_order', 'status']
    list_filter = ['level', 'status']
    search_fields = ['name', 'code']
    ordering = ['level', 'sort_order']


@admin.register(MediaAsset)
class MediaAssetAdmin(admin.ModelAdmin):
    list_display = ['title', 'media_type', 'category', 'file_size', 'uploader', 'is_compressed', 'created_at']
    list_filter = ['media_type', 'status', 'is_compressed', 'category']
    search_fields = ['title', 'file_name', 'md5_hash']
    ordering = ['-created_at']

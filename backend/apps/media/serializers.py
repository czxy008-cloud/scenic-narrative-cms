from rest_framework import serializers
from .models import MediaCategory, MediaAsset
from common.utils import format_file_size


class MediaCategorySerializer(serializers.ModelSerializer):
    children = serializers.SerializerMethodField()

    class Meta:
        model = MediaCategory
        fields = ['id', 'parent_id', 'name', 'code', 'level', 'path', 'sort_order',
                  'icon', 'description', 'status', 'children']

    def get_children(self, obj):
        if not hasattr(obj, 'children'):
            return []
        qs = obj.children.filter(status=1).order_by('sort_order')
        return MediaCategorySerializer(qs, many=True).data


class MediaAssetSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    uploader_name = serializers.CharField(source='uploader.username', read_only=True)
    file_size_formatted = serializers.SerializerMethodField()
    resolution = serializers.SerializerMethodField()

    class Meta:
        model = MediaAsset
        fields = [
            'id', 'category_id', 'category_name', 'media_type', 'title', 'description',
            'file_name', 'file_url', 'thumbnail_url', 'file_size', 'file_size_formatted',
            'mime_type', 'width', 'height', 'resolution', 'duration', 'md5_hash',
            'tags', 'meta_data', 'uploader_id', 'uploader_name', 'status',
            'is_compressed', 'cdn_url', 'cdn_synced_at', 'created_at', 'updated_at'
        ]
        read_only_fields = ['file_path', 'md5_hash', 'uploader', 'is_compressed', 'created_at', 'updated_at']

    def get_file_size_formatted(self, obj):
        return format_file_size(obj.file_size)

    def get_resolution(self, obj):
        if obj.width and obj.height:
            return f'{obj.width}x{obj.height}'
        return None


class MediaAssetCreateSerializer(serializers.Serializer):
    file = serializers.FileField()
    category_id = serializers.IntegerField(required=False, allow_null=True)
    title = serializers.CharField(max_length=255, required=False)
    description = serializers.CharField(required=False, allow_blank=True)
    tags = serializers.ListField(child=serializers.CharField(), required=False)
    auto_compress = serializers.BooleanField(default=True)

from rest_framework import serializers
from .models import ScenicSpot, ContentVersion, VersionMediaRelation


class ScenicSpotListSerializer(serializers.ModelSerializer):
    cover_image_url = serializers.CharField(source='cover_image.file_url', read_only=True)
    creator_name = serializers.CharField(source='creator.username', read_only=True)
    current_version_number = serializers.IntegerField(source='current_version.version_number', read_only=True)
    published_version_number = serializers.IntegerField(source='published_version.version_number', read_only=True)

    class Meta:
        model = ScenicSpot
        fields = [
            'id', 'spot_code', 'default_name', 'spot_type', 'parent_id',
            'longitude', 'latitude', 'cover_image_id', 'cover_image_url',
            'sort_order', 'status', 'current_version_id', 'current_version_number',
            'published_version_id', 'published_version_number',
            'creator_id', 'creator_name', 'published_at', 'created_at', 'updated_at'
        ]


class ScenicSpotDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = ScenicSpot
        fields = '__all__'
        read_only_fields = ['creator', 'created_at', 'updated_at']


class ScenicSpotCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ScenicSpot
        fields = ['spot_code', 'default_name', 'spot_type', 'parent_id', 'longitude',
                  'latitude', 'cover_image_id', 'sort_order']


class VersionMediaRelationSerializer(serializers.ModelSerializer):
    media_url = serializers.CharField(source='media.file_url', read_only=True)
    media_thumbnail = serializers.CharField(source='media.thumbnail_url', read_only=True)
    media_title = serializers.CharField(source='media.title', read_only=True)
    media_type = serializers.CharField(source='media.media_type', read_only=True)

    class Meta:
        model = VersionMediaRelation
        fields = [
            'id', 'media_id', 'media_url', 'media_thumbnail', 'media_title',
            'media_type', 'media_role', 'sort_order', 'caption_i18n'
        ]


class ContentVersionSerializer(serializers.ModelSerializer):
    media_relations = VersionMediaRelationSerializer(many=True, read_only=True)
    creator_name = serializers.CharField(source='creator.username', read_only=True)
    reviewer_name = serializers.CharField(source='reviewer.username', read_only=True)
    translation_progress = serializers.SerializerMethodField()

    class Meta:
        model = ContentVersion
        fields = [
            'id', 'spot_id', 'version_number', 'version_label', 'change_summary',
            'base_version_id', 'status', 'cover_image_id', 'narration_audio_id',
            'background_audio_id', 'video_id', 'creator_id', 'creator_name',
            'reviewer_id', 'reviewer_name', 'reviewed_at', 'review_comment',
            'media_relations', 'translation_progress', 'created_at', 'updated_at'
        ]
        read_only_fields = ['version_number', 'creator', 'created_at', 'updated_at']

    def get_translation_progress(self, obj):
        from common.i18n_service import I18nService
        return I18nService.get_overall_progress(obj)


class ContentVersionCreateSerializer(serializers.Serializer):
    change_summary = serializers.CharField(max_length=512, required=False, allow_blank=True)
    base_version_id = serializers.IntegerField(required=False, allow_null=True)


class MediaReorderSerializer(serializers.Serializer):
    media_ids = serializers.ListField(child=serializers.IntegerField())
    media_role = serializers.CharField(default='gallery')

from rest_framework import serializers
from .models import PublishRecord


class PublishRecordSerializer(serializers.ModelSerializer):
    publish_type_label = serializers.CharField(source='get_publish_type_display', read_only=True)
    cdn_sync_status_label = serializers.CharField(source='get_cdn_sync_status_display', read_only=True)
    spot_name = serializers.CharField(source='spot.default_name', read_only=True)
    version_label = serializers.CharField(source='version.version_label', read_only=True)
    operator_name = serializers.CharField(source='operator.username', read_only=True)

    class Meta:
        model = PublishRecord
        fields = [
            'id', 'spot_id', 'spot_name', 'version_id', 'version_label',
            'publish_type', 'publish_type_label',
            'cdn_synced', 'cdn_sync_status', 'cdn_sync_status_label',
            'cdn_sync_log', 'cdn_synced_at',
            'preview_qr_code', 'preview_token', 'preview_expires_at',
            'operator_id', 'operator_name', 'remark', 'created_at'
        ]
        read_only_fields = ['created_at']


class PublishRequestSerializer(serializers.Serializer):
    spot_id = serializers.IntegerField()
    version_id = serializers.IntegerField()
    confirm_code = serializers.CharField(max_length=32, required=False, allow_blank=True)
    remark = serializers.CharField(max_length=512, required=False, allow_blank=True)


class PreviewRequestSerializer(serializers.Serializer):
    spot_id = serializers.IntegerField()
    version_id = serializers.IntegerField()


class CdnSyncSerializer(serializers.Serializer):
    spot_id = serializers.IntegerField()
    version_id = serializers.IntegerField()

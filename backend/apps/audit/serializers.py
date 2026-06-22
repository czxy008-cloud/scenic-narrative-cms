from rest_framework import serializers
from .models import AuditLog, SensitiveOperationConfirm


class AuditLogSerializer(serializers.ModelSerializer):
    action_label = serializers.CharField(source='get_action_display', read_only=True)

    class Meta:
        model = AuditLog
        fields = [
            'id', 'user_id', 'username', 'action', 'action_label',
            'resource_type', 'resource_id', 'resource_name',
            'method', 'request_url', 'request_params',
            'old_value', 'new_value', 'ip_address', 'user_agent',
            'status_code', 'error_message', 'duration_ms',
            'is_sensitive', 'created_at'
        ]


class SensitiveOperationConfirmSerializer(serializers.ModelSerializer):
    status_label = serializers.CharField(source='get_status_display', read_only=True)
    requester_name = serializers.CharField(source='requester.username', read_only=True)
    approver_name = serializers.CharField(source='approver.username', read_only=True)

    class Meta:
        model = SensitiveOperationConfirm
        fields = [
            'id', 'operation_type', 'target_type', 'target_id',
            'operation_data', 'requester_id', 'requester_name',
            'approver_id', 'approver_name', 'confirm_code',
            'confirm_code_expires', 'status', 'status_label',
            'confirmed_at', 'reject_reason', 'ip_address',
            'user_agent', 'created_at'
        ]
        read_only_fields = ['confirm_code', 'confirm_code_expires', 'status', 'created_at']


class SensitiveOperationRequestSerializer(serializers.Serializer):
    operation_type = serializers.CharField(max_length=64)
    target_type = serializers.CharField(max_length=32)
    target_id = serializers.IntegerField()
    operation_data = serializers.JSONField(required=False)
    valid_minutes = serializers.IntegerField(default=30)


class SensitiveOperationApproveSerializer(serializers.Serializer):
    confirm_code = serializers.CharField(max_length=32)


class SensitiveOperationRejectSerializer(serializers.Serializer):
    confirm_code = serializers.CharField(max_length=32)
    reject_reason = serializers.CharField(max_length=512)

from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from .models import AuditLog, SensitiveOperationConfirm
from .serializers import (
    AuditLogSerializer, SensitiveOperationConfirmSerializer,
    SensitiveOperationRequestSerializer,
    SensitiveOperationApproveSerializer, SensitiveOperationRejectSerializer,
)


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AuditLog.objects.all()
    serializer_class = AuditLogSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['user_id', 'action', 'resource_type', 'is_sensitive']
    search_fields = ['username', 'resource_name', 'ip_address']
    ordering_fields = ['created_at', 'duration_ms']
    ordering = ['-created_at']

    def get_permissions(self):
        return [permissions.IsAuthenticated()]


class SensitiveOperationConfirmViewSet(viewsets.ModelViewSet):
    queryset = SensitiveOperationConfirm.objects.all()
    serializer_class = SensitiveOperationConfirmSerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ['operation_type', 'target_type', 'status']
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    @action(detail=False, methods=['post'], url_path='request')
    def request_confirmation(self, request):
        s = SensitiveOperationRequestSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        v = s.validated_data
        confirmation = SensitiveOperationConfirm.create_confirmation(
            operation_type=v['operation_type'],
            target_type=v['target_type'],
            target_id=v['target_id'],
            requester=request.user,
            operation_data=v.get('operation_data'),
            valid_minutes=v.get('valid_minutes', 30),
        )
        return Response({
            'id': confirmation.id,
            'confirm_code': confirmation.confirm_code,
            'expires_at': confirmation.confirm_code_expires,
        }, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['post'], url_path='approve')
    def approve(self, request):
        s = SensitiveOperationApproveSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        try:
            confirmation = SensitiveOperationConfirm.objects.get(
                confirm_code=s.validated_data['confirm_code']
            )
        except SensitiveOperationConfirm.DoesNotExist:
            return Response({'error': '确认码无效'}, status=status.HTTP_404_NOT_FOUND)

        if confirmation.confirm(request.user):
            return Response({'status': 'confirmed'})
        return Response({'error': '确认码已过期或无效'}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'], url_path='reject')
    def reject(self, request):
        s = SensitiveOperationRejectSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        try:
            confirmation = SensitiveOperationConfirm.objects.get(
                confirm_code=s.validated_data['confirm_code']
            )
        except SensitiveOperationConfirm.DoesNotExist:
            return Response({'error': '确认码无效'}, status=status.HTTP_404_NOT_FOUND)

        confirmation.reject(request.user, s.validated_data['reject_reason'])
        return Response({'status': 'rejected'})

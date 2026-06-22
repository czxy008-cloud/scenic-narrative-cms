from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from .models import PublishRecord
from .serializers import (
    PublishRecordSerializer, PublishRequestSerializer,
    PreviewRequestSerializer, CdnSyncSerializer,
)
from common.publish_service import PublishService
from apps.scenic.models import ScenicSpot, ContentVersion


class PublishRecordViewSet(viewsets.ModelViewSet):
    queryset = PublishRecord.objects.all()
    serializer_class = PublishRecordSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['spot_id', 'version_id', 'publish_type', 'cdn_sync_status']
    search_fields = ['remark', 'spot__default_name']
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    @action(detail=False, methods=['post'], url_path='publish')
    def publish(self, request):
        s = PublishRequestSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        v = s.validated_data

        try:
            spot = ScenicSpot.objects.get(id=v['spot_id'])
            version = ContentVersion.objects.get(id=v['version_id'], spot=spot)
        except (ScenicSpot.DoesNotExist, ContentVersion.DoesNotExist):
            return Response({'error': '景点或版本不存在'}, status=status.HTTP_404_NOT_FOUND)

        result = PublishService.publish_version(
            spot, version, request.user,
            confirm_code=v.get('confirm_code'),
        )
        if result['success']:
            return Response(PublishRecordSerializer(result['record']).data)
        return Response(result, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'], url_path='preview')
    def create_preview(self, request):
        s = PreviewRequestSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        v = s.validated_data

        try:
            spot = ScenicSpot.objects.get(id=v['spot_id'])
            version = ContentVersion.objects.get(id=v['version_id'], spot=spot)
        except (ScenicSpot.DoesNotExist, ContentVersion.DoesNotExist):
            return Response({'error': '景点或版本不存在'}, status=status.HTTP_404_NOT_FOUND)

        result = PublishService.create_preview(spot, version, request.user)
        return Response({
            'record': PublishRecordSerializer(result['record']).data,
            'qr_code_url': result['qr_code_url'],
            'preview_url': result['preview_url'],
            'preview_token': result['preview_token'],
            'expires_at': result['expires_at'],
        })

    @action(detail=False, methods=['post'], url_path='sync-cdn')
    def sync_cdn(self, request):
        s = CdnSyncSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        v = s.validated_data

        try:
            spot = ScenicSpot.objects.get(id=v['spot_id'])
            version = ContentVersion.objects.get(id=v['version_id'], spot=spot)
        except (ScenicSpot.DoesNotExist, ContentVersion.DoesNotExist):
            return Response({'error': '景点或版本不存在'}, status=status.HTTP_404_NOT_FOUND)

        result = PublishService.sync_to_cdn(spot, version)
        return Response(result)

    @action(detail=False, methods=['post'], url_path='unpublish')
    def unpublish(self, request):
        s = PublishRequestSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        v = s.validated_data

        try:
            spot = ScenicSpot.objects.get(id=v['spot_id'])
        except ScenicSpot.DoesNotExist:
            return Response({'error': '景点不存在'}, status=status.HTTP_404_NOT_FOUND)

        result = PublishService.unpublish_spot(
            spot, request.user,
            confirm_code=v.get('confirm_code'),
        )
        if result['success']:
            return Response({'status': 'ok'})
        return Response(result, status=status.HTTP_400_BAD_REQUEST)

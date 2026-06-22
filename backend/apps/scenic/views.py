from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from .models import ScenicSpot, ContentVersion, VersionMediaRelation
from .serializers import (
    ScenicSpotListSerializer, ScenicSpotDetailSerializer, ScenicSpotCreateSerializer,
    ContentVersionSerializer, ContentVersionCreateSerializer,
    VersionMediaRelationSerializer, MediaReorderSerializer,
)
from common.publish_service import PublishService
from common.media_service import MediaUploadService


class ScenicSpotViewSet(viewsets.ModelViewSet):
    queryset = ScenicSpot.objects.all()
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status', 'spot_type', 'parent_id']
    search_fields = ['spot_code', 'default_name']
    ordering_fields = ['sort_order', 'created_at', 'updated_at']
    ordering = ['sort_order', '-created_at']

    def get_serializer_class(self):
        if self.action == 'list':
            return ScenicSpotListSerializer
        elif self.action == 'create':
            return ScenicSpotCreateSerializer
        return ScenicSpotDetailSerializer

    def perform_create(self, serializer):
        spot = serializer.save(creator=self.request.user)
        PublishService.create_new_version(spot, self.request.user)

    @action(detail=True, methods=['get'], url_path='versions')
    def list_versions(self, request, pk=None):
        spot = self.get_object()
        versions = ContentVersion.objects.filter(spot=spot).order_by('-version_number')
        serializer = ContentVersionSerializer(versions, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'], url_path='versions')
    def create_version(self, request, pk=None):
        spot = self.get_object()
        s = ContentVersionCreateSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        base_version = None
        if s.validated_data.get('base_version_id'):
            base_version = ContentVersion.objects.filter(
                id=s.validated_data['base_version_id'], spot=spot
            ).first()
        version = PublishService.create_new_version(
            spot, request.user,
            change_summary=s.validated_data.get('change_summary'),
            base_version=base_version,
        )
        serializer = ContentVersionSerializer(version)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'], url_path='submit-review')
    def submit_review(self, request, pk=None):
        spot = self.get_object()
        version = spot.current_version
        if not version:
            return Response({'error': '无当前编辑版本'}, status=status.HTTP_400_BAD_REQUEST)
        version = PublishService.submit_for_review(version)
        return Response({'status': 'ok', 'version_status': version.status})


class ContentVersionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ContentVersion.objects.all()
    serializer_class = ContentVersionSerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ['spot_id', 'status']
    ordering_fields = ['version_number', 'created_at']
    ordering = ['-version_number']

    @action(detail=True, methods=['post'], url_path='reorder-media')
    def reorder_media(self, request, pk=None):
        version = self.get_object()
        s = MediaReorderSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        MediaUploadService.reorder_media_relations(
            version.id,
            s.validated_data['media_ids'],
            s.validated_data.get('media_role', 'gallery'),
        )
        return Response({'status': 'ok'})

    @action(detail=True, methods=['post'], url_path='add-media')
    def add_media(self, request, pk=None):
        version = self.get_object()
        media_id = request.data.get('media_id')
        media_role = request.data.get('media_role', 'gallery')
        sort_order = request.data.get('sort_order', 0)
        caption_i18n = request.data.get('caption_i18n')

        rel, created = VersionMediaRelation.objects.get_or_create(
            version=version, media_id=media_id, media_role=media_role,
            defaults={'sort_order': sort_order, 'caption_i18n': caption_i18n}
        )
        if not created and (sort_order or caption_i18n):
            if sort_order:
                rel.sort_order = sort_order
            if caption_i18n:
                rel.caption_i18n = caption_i18n
            rel.save()
        return Response(VersionMediaRelationSerializer(rel).data)

    @action(detail=True, methods=['post'], url_path='remove-media')
    def remove_media(self, request, pk=None):
        version = self.get_object()
        media_id = request.data.get('media_id')
        media_role = request.data.get('media_role', 'gallery')
        deleted, _ = VersionMediaRelation.objects.filter(
            version=version, media_id=media_id, media_role=media_role
        ).delete()
        return Response({'deleted': deleted})

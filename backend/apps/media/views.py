from rest_framework import viewsets, status, permissions, parsers
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from .models import MediaCategory, MediaAsset
from .serializers import (
    MediaCategorySerializer, MediaAssetSerializer, MediaAssetCreateSerializer,
)
from common.media_service import MediaUploadService, MediaCategoryService


class MediaCategoryViewSet(viewsets.ModelViewSet):
    queryset = MediaCategory.objects.filter(status=1)
    serializer_class = MediaCategorySerializer
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ['name', 'code']
    ordering_fields = ['level', 'sort_order']
    ordering = ['level', 'sort_order']

    @action(detail=False, methods=['get'], url_path='tree')
    def get_tree(self, request):
        tree = MediaCategoryService.get_tree()
        return Response(tree)


class MediaAssetViewSet(viewsets.ModelViewSet):
    queryset = MediaAsset.objects.filter(status=MediaAsset.STATUS_NORMAL)
    serializer_class = MediaAssetSerializer
    parser_classes = [parsers.MultiPartParser, parsers.FormParser, parsers.JSONParser]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['media_type', 'category_id', 'is_compressed']
    search_fields = ['title', 'file_name', 'tags']
    ordering_fields = ['created_at', 'file_size']
    ordering = ['-created_at']

    @action(detail=False, methods=['post'], url_path='upload')
    def upload(self, request):
        s = MediaAssetCreateSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        v = s.validated_data
        try:
            asset, created = MediaUploadService.process_upload(
                file_obj=v['file'],
                uploader=request.user,
                category_id=v.get('category_id'),
                title=v.get('title'),
                description=v.get('description'),
                tags=v.get('tags'),
                auto_compress=v.get('auto_compress', True),
            )
            return Response({
                'asset': MediaAssetSerializer(asset).data,
                'created': created,
            }, status=status.HTTP_201_CREATED)
        except ValueError as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'], url_path='batch-upload')
    def batch_upload(self, request):
        files = request.FILES.getlist('files')
        if not files:
            return Response({'error': '未选择文件'}, status=status.HTTP_400_BAD_REQUEST)
        category_id = request.data.get('category_id')
        tags = request.data.get('tags', [])
        auto_compress = request.data.get('auto_compress', True)

        results = MediaUploadService.batch_process(
            files, request.user,
            category_id=category_id, tags=tags, auto_compress=auto_compress,
        )
        return Response(results)

from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import ContentI18n
from .serializers import (
    ContentI18nSerializer, ContentI18nUpdateSerializer,
    TranslationProgressSerializer, BatchTranslateSerializer,
)
from common.i18n_service import I18nService


class ContentI18nViewSet(viewsets.ModelViewSet):
    queryset = ContentI18n.objects.all()
    serializer_class = ContentI18nSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['version_id', 'lang_code', 'translation_status']

    @action(detail=False, methods=['get'], url_path='by-version/(?P<version_id>[^/.]+)')
    def list_by_version(self, request, version_id=None):
        records = I18nService.ensure_language_records(version_id)
        serializer = ContentI18nSerializer(records, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['post'], url_path='update-content')
    def update_content(self, request):
        s = ContentI18nUpdateSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        obj = I18nService.update_content(
            version_id=request.data.get('version_id'),
            lang_code=s.validated_data['lang_code'],
            data=s.validated_data,
            translator=request.user,
        )
        return Response(ContentI18nSerializer(obj).data)

    @action(detail=False, methods=['get'], url_path='progress/(?P<version_id>[^/.]+)')
    def get_progress(self, request, version_id=None):
        from apps.scenic.models import ContentVersion
        try:
            version = ContentVersion.objects.get(id=version_id)
        except ContentVersion.DoesNotExist:
            return Response({'error': '版本不存在'}, status=status.HTTP_404_NOT_FOUND)
        progress = I18nService.get_overall_progress(version)
        return Response(progress)

    @action(detail=False, methods=['post'], url_path='batch-translate')
    def batch_translate(self, request):
        s = BatchTranslateSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        result = I18nService.batch_translate(
            version_id=s.validated_data['version_id'],
            source_lang=s.validated_data['source_lang'],
            target_langs=s.validated_data['target_langs'],
        )
        if 'error' in result:
            return Response(result, status=status.HTTP_400_BAD_REQUEST)
        return Response(result)

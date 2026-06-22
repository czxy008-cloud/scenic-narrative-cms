from rest_framework import serializers
from django.conf import settings
from .models import ContentI18n


class ContentI18nSerializer(serializers.ModelSerializer):
    lang_label = serializers.SerializerMethodField()
    missing_fields = serializers.SerializerMethodField()

    class Meta:
        model = ContentI18n
        fields = [
            'id', 'version_id', 'lang_code', 'lang_label',
            'spot_name', 'short_description', 'full_description',
            'narrative_text', 'cultural_story', 'historical_background', 'tips',
            'meta_title', 'meta_keywords', 'meta_description',
            'translator_id', 'translation_status', 'translation_progress',
            'missing_fields', 'reviewed_at', 'reviewer_id',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']

    def get_lang_label(self, obj):
        return settings.LANGUAGE_LABELS.get(obj.lang_code, obj.lang_code)

    def get_missing_fields(self, obj):
        return obj.get_missing_fields()


class ContentI18nUpdateSerializer(serializers.Serializer):
    lang_code = serializers.ChoiceField(choices=list(settings.LANGUAGE_LABELS.items()))
    spot_name = serializers.CharField(max_length=255, required=False, allow_blank=True)
    short_description = serializers.CharField(max_length=512, required=False, allow_blank=True)
    full_description = serializers.CharField(required=False, allow_blank=True)
    narrative_text = serializers.CharField(required=False, allow_blank=True)
    cultural_story = serializers.CharField(required=False, allow_blank=True)
    historical_background = serializers.CharField(required=False, allow_blank=True)
    tips = serializers.CharField(max_length=1024, required=False, allow_blank=True)
    meta_title = serializers.CharField(max_length=255, required=False, allow_blank=True)
    meta_keywords = serializers.CharField(max_length=512, required=False, allow_blank=True)
    meta_description = serializers.CharField(max_length=1024, required=False, allow_blank=True)


class TranslationProgressSerializer(serializers.Serializer):
    version_id = serializers.IntegerField()


class BatchTranslateSerializer(serializers.Serializer):
    version_id = serializers.IntegerField()
    source_lang = serializers.ChoiceField(choices=list(settings.LANGUAGE_LABELS.items()))
    target_langs = serializers.ListField(
        child=serializers.ChoiceField(choices=list(settings.LANGUAGE_LABELS.items()))
    )

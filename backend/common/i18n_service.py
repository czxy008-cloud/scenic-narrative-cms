from django.conf import settings
from django.db import transaction
from apps.i18n.models import ContentI18n


class I18nService:
    REQUIRED_FIELDS = ['spot_name', 'short_description', 'full_description',
                       'narrative_text', 'cultural_story', 'historical_background', 'tips']

    @staticmethod
    def ensure_language_records(version):
        existing_langs = set(
            ContentI18n.objects.filter(version=version).values_list('lang_code', flat=True)
        )
        to_create = []
        for lang_code in settings.LANGUAGES_SUPPORTED:
            if lang_code not in existing_langs:
                to_create.append(ContentI18n(version=version, lang_code=lang_code))
        if to_create:
            ContentI18n.objects.bulk_create(to_create)
        return ContentI18n.objects.filter(version=version)

    @staticmethod
    def get_translation_progress(version):
        records = I18nService.ensure_language_records(version)
        progress = {}
        for rec in records:
            rec.calculate_progress()
            progress[rec.lang_code] = {
                'label': settings.LANGUAGE_LABELS.get(rec.lang_code, rec.lang_code),
                'status': rec.translation_status,
                'status_label': rec.get_translation_status_display(),
                'progress': rec.translation_progress,
                'missing_fields': rec.get_missing_fields(),
                'is_complete': rec.translation_progress == 100,
            }
        return progress

    @staticmethod
    def get_overall_progress(version):
        progress = I18nService.get_translation_progress(version)
        total = len(progress)
        completed = sum(1 for v in progress.values() if v['is_complete'])
        avg_progress = sum(v['progress'] for v in progress.values()) / total if total > 0 else 0
        return {
            'total_languages': total,
            'completed_languages': completed,
            'average_progress': round(avg_progress, 1),
            'all_complete': completed == total,
            'details': progress,
        }

    @staticmethod
    @transaction.atomic
    def update_content(version_id, lang_code, data, translator=None):
        obj, created = ContentI18n.objects.get_or_create(
            version_id=version_id,
            lang_code=lang_code,
        )
        for field in I18nService.REQUIRED_FIELDS + ['meta_title', 'meta_keywords', 'meta_description']:
            if field in data:
                setattr(obj, field, data[field])
        if translator:
            obj.translator = translator
        obj.calculate_progress()
        obj.save()
        return obj

    @staticmethod
    def batch_translate(version_id, source_lang, target_langs):
        from apps.i18n.models import ContentI18n
        try:
            source = ContentI18n.objects.get(version_id=version_id, lang_code=source_lang)
        except ContentI18n.DoesNotExist:
            return {'error': '源语言内容不存在'}

        results = {}
        for target_lang in target_langs:
            if target_lang == source_lang:
                continue
            target, _ = ContentI18n.objects.get_or_create(
                version_id=version_id, lang_code=target_lang
            )
            for field in I18nService.REQUIRED_FIELDS:
                source_val = getattr(source, field)
                if source_val and not getattr(target, field):
                    setattr(target, field, source_val)
            target.translation_status = ContentI18n.TRANS_IN_PROGRESS
            target.calculate_progress()
            target.save()
            results[target_lang] = target.translation_progress
        return results

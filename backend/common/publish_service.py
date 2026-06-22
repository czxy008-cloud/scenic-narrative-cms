from django.db import transaction
from django.utils import timezone
from apps.scenic.models import ScenicSpot, ContentVersion
from apps.publish.models import PublishRecord
from apps.audit.models import SensitiveOperationConfirm
from common.cdn_service import CDNService, QRCodeService


class PublishService:
    SENSITIVE_OPERATIONS = ['publish', 'unpublish']

    @staticmethod
    @transaction.atomic
    def create_new_version(spot, creator, change_summary=None, base_version=None):
        last_version = ContentVersion.objects.filter(spot=spot).order_by('-version_number').first()
        next_version_number = (last_version.version_number + 1) if last_version else 1

        new_version = ContentVersion.objects.create(
            spot=spot,
            version_number=next_version_number,
            version_label=f'v{next_version_number}.0',
            change_summary=change_summary,
            base_version=base_version,
            status=ContentVersion.STATUS_EDITING,
            creator=creator,
        )

        if base_version:
            from apps.scenic.models import VersionMediaRelation
            from apps.i18n.models import ContentI18n

            old_relations = VersionMediaRelation.objects.filter(version=base_version)
            new_relations = [
                VersionMediaRelation(
                    version=new_version,
                    media_id=rel.media_id,
                    media_role=rel.media_role,
                    sort_order=rel.sort_order,
                    caption_i18n=rel.caption_i18n,
                ) for rel in old_relations
            ]
            if new_relations:
                VersionMediaRelation.objects.bulk_create(new_relations)

            old_i18ns = ContentI18n.objects.filter(version=base_version)
            new_i18ns = [
                ContentI18n(
                    version=new_version,
                    lang_code=old.lang_code,
                    spot_name=old.spot_name,
                    short_description=old.short_description,
                    full_description=old.full_description,
                    narrative_text=old.narrative_text,
                    cultural_story=old.cultural_story,
                    historical_background=old.historical_background,
                    tips=old.tips,
                    meta_title=old.meta_title,
                    meta_keywords=old.meta_keywords,
                    meta_description=old.meta_description,
                    translation_status=old.translation_status,
                    translation_progress=old.translation_progress,
                ) for old in old_i18ns
            ]
            if new_i18ns:
                ContentI18n.objects.bulk_create(new_i18ns)

            new_version.cover_image = base_version.cover_image
            new_version.narration_audio = base_version.narration_audio
            new_version.background_audio = base_version.background_audio
            new_version.video = base_version.video
            new_version.save()

        spot.current_version = new_version
        spot.save(update_fields=['current_version'])

        return new_version

    @staticmethod
    def submit_for_review(version, reviewer=None):
        version.status = ContentVersion.STATUS_PENDING
        if reviewer:
            version.reviewer = reviewer
        version.save(update_fields=['status', 'reviewer'])
        return version

    @staticmethod
    def review_version(version, reviewer, approved, comment=None):
        if approved:
            version.status = ContentVersion.STATUS_PUBLISHED
        else:
            version.status = ContentVersion.STATUS_EDITING
        version.reviewer = reviewer
        version.reviewed_at = timezone.now()
        version.review_comment = comment
        version.save(update_fields=['status', 'reviewer', 'reviewed_at', 'review_comment'])
        return version

    @staticmethod
    @transaction.atomic
    def publish_version(spot, version, operator, confirm_code=None):
        if confirm_code:
            confirmation = SensitiveOperationConfirm.objects.filter(
                confirm_code=confirm_code,
                operation_type='publish',
                target_type='spot',
                target_id=spot.id,
                status=SensitiveOperationConfirm.STATUS_PENDING,
            ).first()
            if not confirmation:
                return {'success': False, 'message': '确认码无效或已过期'}
            if confirmation.is_expired():
                confirmation.status = SensitiveOperationConfirm.STATUS_EXPIRED
                confirmation.save()
                return {'success': False, 'message': '确认码已过期'}
            confirmation.confirm(operator)

        version.status = ContentVersion.STATUS_PUBLISHED
        version.reviewer = operator
        version.reviewed_at = timezone.now()
        version.save()

        spot.status = ScenicSpot.STATUS_PUBLISHED
        spot.published_version = version
        spot.published_at = timezone.now()
        spot.save()

        record = PublishRecord.objects.create(
            spot=spot,
            version=version,
            publish_type=PublishRecord.TYPE_RELEASE,
            operator=operator,
        )
        return {'success': True, 'record': record}

    @staticmethod
    def create_preview(spot, version, operator):
        record = PublishRecord.create_preview_record(spot, version, operator)
        qr_url, preview_url = QRCodeService.generate_preview_qrcode(spot.id, record.preview_token)
        record.preview_qr_code = qr_url
        record.save(update_fields=['preview_qr_code'])
        return {
            'record': record,
            'qr_code_url': qr_url,
            'preview_url': preview_url,
            'preview_token': record.preview_token,
            'expires_at': record.preview_expires_at,
        }

    @staticmethod
    def sync_to_cdn(spot, version):
        cdn = CDNService()
        if not cdn.enabled:
            return {'success': False, 'message': 'CDN未启用'}
        results = cdn.sync_spot_content(spot, version)

        from apps.publish.models import PublishRecord
        latest = PublishRecord.objects.filter(
            spot=spot, version=version, publish_type=PublishRecord.TYPE_RELEASE
        ).order_by('-created_at').first()
        if latest:
            latest.cdn_synced = results['success'] > 0
            latest.cdn_sync_status = (
                PublishRecord.CDN_STATUS_SUCCESS if results['failed'] == 0
                else PublishRecord.CDN_STATUS_FAILED if results['success'] == 0
                else PublishRecord.CDN_STATUS_SUCCESS
            )
            latest.cdn_sync_log = f"成功: {results['success']}, 失败: {results['failed']}"
            latest.cdn_synced_at = timezone.now()
            latest.save()
        return results

    @staticmethod
    @transaction.atomic
    def unpublish_spot(spot, operator, confirm_code=None):
        if confirm_code:
            confirmation = SensitiveOperationConfirm.objects.filter(
                confirm_code=confirm_code,
                operation_type='unpublish',
                target_type='spot',
                target_id=spot.id,
                status=SensitiveOperationConfirm.STATUS_PENDING,
            ).first()
            if not confirmation or confirmation.is_expired():
                return {'success': False, 'message': '确认码无效或已过期'}
            confirmation.confirm(operator)

        spot.status = ScenicSpot.STATUS_OFFLINE
        spot.save(update_fields=['status'])
        return {'success': True}

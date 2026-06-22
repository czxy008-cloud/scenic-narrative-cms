import logging
import os
from django.conf import settings
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
import qrcode
import io

try:
    import boto3
    from botocore.exceptions import ClientError
    BOTO3_AVAILABLE = True
except ImportError:
    BOTO3_AVAILABLE = False

logger = logging.getLogger(__name__)


class CDNService:
    def __init__(self):
        self.config = settings.CDN_CONFIG
        self.enabled = self.config.get('ENABLED', False)
        self.client = None
        if self.enabled and BOTO3_AVAILABLE:
            self._init_client()

    def _init_client(self):
        try:
            self.client = boto3.client(
                's3',
                endpoint_url=self.config.get('ENDPOINT'),
                aws_access_key_id=self.config.get('ACCESS_KEY'),
                aws_secret_access_key=self.config.get('SECRET_KEY'),
            )
        except Exception as e:
            logger.error(f'CDN客户端初始化失败: {e}')
            self.enabled = False

    def upload_file(self, local_path, remote_key):
        if not self.enabled:
            logger.warning('CDN未启用，跳过上传')
            return False, None

        if not self.client:
            return False, 'CDN客户端未初始化'

        try:
            with open(local_path, 'rb') as f:
                self.client.put_object(
                    Bucket=self.config['BUCKET'],
                    Key=remote_key,
                    Body=f
                )
            public_url = f"{self.config.get('PUBLIC_URL', '').rstrip('/')}/{remote_key.lstrip('/')}"
            return True, public_url
        except ClientError as e:
            logger.error(f'CDN上传失败: {e}')
            return False, str(e)

    def upload_fileobj(self, file_obj, remote_key):
        if not self.enabled:
            return False, None
        if not self.client:
            return False, 'CDN客户端未初始化'
        try:
            file_obj.seek(0)
            self.client.put_object(
                Bucket=self.config['BUCKET'],
                Key=remote_key,
                Body=file_obj
            )
            public_url = f"{self.config.get('PUBLIC_URL', '').rstrip('/')}/{remote_key.lstrip('/')}"
            return True, public_url
        except ClientError as e:
            logger.error(f'CDN上传失败: {e}')
            return False, str(e)

    def sync_media_asset(self, media_asset):
        from apps.media.models import MediaAsset
        if not self.enabled:
            return False

        local_full_path = os.path.join(settings.MEDIA_ROOT, media_asset.file_path)
        if not os.path.exists(local_full_path):
            logger.error(f'本地文件不存在: {local_full_path}')
            return False

        remote_key = f'media/{media_asset.media_type}/{media_asset.id}/{media_asset.file_name}'
        success, url = self.upload_file(local_full_path, remote_key)
        if success:
            media_asset.cdn_url = url
            media_asset.cdn_synced_at = None
            from django.utils import timezone
            media_asset.cdn_synced_at = timezone.now()
            media_asset.save(update_fields=['cdn_url', 'cdn_synced_at'])
            return True
        return False

    def sync_spot_content(self, spot, version):
        results = {'success': 0, 'failed': 0, 'media_ids': []}
        from apps.scenic.models import VersionMediaRelation
        relations = VersionMediaRelation.objects.filter(version=version).select_related('media')
        for rel in relations:
            ok = self.sync_media_asset(rel.media)
            if ok:
                results['success'] += 1
                results['media_ids'].append(rel.media_id)
            else:
                results['failed'] += 1
        return results


class QRCodeService:
    @staticmethod
    def generate_qrcode(content, box_size=10, border=4):
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=box_size,
            border=border,
        )
        qr.add_data(content)
        qr.make(fit=True)
        img = qr.make_image(fill_color='black', back_color='white')
        return img

    @staticmethod
    def save_qrcode(content, filename=None):
        if not filename:
            import uuid
            filename = f'qrcode/{uuid.uuid4().hex}.png'
        img = QRCodeService.generate_qrcode(content)
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        saved_path = default_storage.save(filename, ContentFile(buffer.read()))
        return default_storage.url(saved_path)

    @staticmethod
    def generate_preview_qrcode(spot_id, token):
        base_url = settings.QRCODE_CONFIG.get('PREVIEW_BASE_URL', 'https://preview.example.com/scenic/')
        preview_url = f'{base_url.rstrip("/")}/{spot_id}?token={token}'
        return QRCodeService.save_qrcode(preview_url), preview_url

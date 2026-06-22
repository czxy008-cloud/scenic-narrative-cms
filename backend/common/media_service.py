import os
import logging
from django.db import transaction
from django.conf import settings
from django.core.files.base import ContentFile
from apps.media.models import MediaAsset
from common.utils import (
    generate_file_hash, get_upload_path, detect_media_type,
    validate_file_size, validate_mime_type, compress_image, generate_thumbnail
)

logger = logging.getLogger(__name__)


class MediaUploadService:
    @staticmethod
    def process_upload(file_obj, uploader, category_id=None, title=None, description=None, tags=None, auto_compress=True):
        filename = getattr(file_obj, 'name', 'unknown')
        mime_type = getattr(file_obj, 'content_type', '')
        file_size = getattr(file_obj, 'size', 0)

        media_type = detect_media_type(mime_type, filename)
        if not media_type:
            raise ValueError(f'不支持的文件类型: {mime_type}')

        if not validate_mime_type(media_type, mime_type):
            raise ValueError(f'文件类型校验失败: {mime_type}')

        if not validate_file_size(media_type, file_size):
            raise ValueError('文件大小超出限制')

        file_hash = generate_file_hash(file_obj)
        existing = MediaAsset.objects.filter(md5_hash=file_hash, status=MediaAsset.STATUS_NORMAL).first()
        if existing:
            return existing, False

        is_compressed = False
        thumbnail_url = None
        width = None
        height = None

        upload_path = get_upload_path(None, filename, media_type)

        if media_type == 'image' and auto_compress:
            try:
                compressed_file, size = compress_image(file_obj)
                if size:
                    width, height = size
                file_content = compressed_file.read()
                is_compressed = True
                file_obj.seek(0)
            except Exception as e:
                logger.warning(f'图片压缩失败，使用原图: {e}')
                file_content = file_obj.read()
                try:
                    from PIL import Image
                    file_obj.seek(0)
                    img = Image.open(file_obj)
                    width, height = img.size
                except Exception:
                    pass
        else:
            file_content = file_obj.read()

        from django.core.files.storage import default_storage
        saved_path = default_storage.save(upload_path, ContentFile(file_content))
        file_url = default_storage.url(saved_path)

        if media_type == 'image':
            try:
                file_obj.seek(0)
                thumb = generate_thumbnail(file_obj)
                if thumb:
                    thumb_path = get_upload_path(None, f'thumb_{filename}', 'image/thumb')
                    thumb_saved = default_storage.save(thumb_path, ContentFile(thumb.read()))
                    thumbnail_url = default_storage.url(thumb_saved)
            except Exception as e:
                logger.warning(f'缩略图生成失败: {e}')

        with transaction.atomic():
            asset = MediaAsset.objects.create(
                category_id=category_id,
                media_type=media_type,
                title=title or os.path.splitext(filename)[0],
                description=description,
                file_name=filename,
                file_path=saved_path,
                file_url=file_url,
                thumbnail_url=thumbnail_url,
                file_size=len(file_content),
                mime_type=mime_type,
                width=width,
                height=height,
                md5_hash=file_hash,
                tags=tags or [],
                uploader=uploader,
                is_compressed=is_compressed,
            )

        return asset, True

    @staticmethod
    def batch_process(files, uploader, **kwargs):
        results = {'success': [], 'failed': []}
        for f in files:
            try:
                asset, created = MediaUploadService.process_upload(f, uploader, **kwargs)
                results['success'].append({'id': asset.id, 'created': created})
            except Exception as e:
                results['failed'].append({'file': getattr(f, 'name', 'unknown'), 'error': str(e)})
        return results

    @staticmethod
    def reorder_media_relations(version_id, media_ids, media_role='gallery'):
        from apps.scenic.models import VersionMediaRelation
        with transaction.atomic():
            VersionMediaRelation.objects.filter(
                version_id=version_id,
                media_role=media_role,
                media_id__in=media_ids
            ).delete()

            relations = []
            for idx, media_id in enumerate(media_ids):
                relations.append(VersionMediaRelation(
                    version_id=version_id,
                    media_id=media_id,
                    media_role=media_role,
                    sort_order=idx
                ))
            if relations:
                VersionMediaRelation.objects.bulk_create(relations)
        return True


class MediaCategoryService:
    @staticmethod
    def get_tree(category_id=None):
        from apps.media.models import MediaCategory
        categories = MediaCategory.objects.filter(status=1).order_by('level', 'sort_order').values()
        category_list = list(categories)
        return MediaCategoryService._build_tree(category_list, category_id)

    @staticmethod
    def _build_tree(categories, parent_id=None):
        tree = []
        for cat in categories:
            if cat.get('parent_id') == parent_id:
                children = MediaCategoryService._build_tree(categories, cat['id'])
                cat['children'] = children
                tree.append(cat)
        return tree

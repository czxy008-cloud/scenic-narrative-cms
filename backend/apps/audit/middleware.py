import time
import json
import logging
from django.utils.deprecation import MiddlewareMixin
from django.utils.timezone import now
from apps.audit.models import AuditLog

logger = logging.getLogger(__name__)

SENSITIVE_ACTIONS = {'publish', 'unpublish', 'delete'}
SENSITIVE_RESOURCES = {'user', 'role', 'sensitive_operation'}


class AuditLogMiddleware(MiddlewareMixin):
    def process_request(self, request):
        request._audit_start_time = time.time()
        request._audit_old_values = {}
        return None

    def process_response(self, request, response):
        try:
            self._save_audit_log(request, response)
        except Exception as e:
            logger.error(f'审计日志保存失败: {e}')
        return response

    def process_exception(self, request, exception):
        try:
            self._save_audit_log(request, None, exception)
        except Exception as e:
            logger.error(f'审计日志保存失败: {e}')
        return None

    def _save_audit_log(self, request, response, exception=None):
        if not hasattr(request, '_audit_start_time'):
            return

        user = getattr(request, 'user', None)
        if not user or not user.is_authenticated:
            return

        path = request.path_info
        if path.startswith('/static/') or path.startswith('/media/') or path.startswith('/swagger/'):
            return

        action = self._detect_action(request)
        resource_type = self._detect_resource_type(path)

        if not action or not resource_type:
            return

        is_sensitive = action in SENSITIVE_ACTIONS or resource_type in SENSITIVE_RESOURCES

        duration_ms = int((time.time() - request._audit_start_time) * 1000)

        request_params = {}
        if request.method in ['POST', 'PUT', 'PATCH']:
            try:
                if request.content_type and 'application/json' in request.content_type:
                    body = request.body
                    if body:
                        request_params = json.loads(body.decode('utf-8'))
                else:
                    request_params = dict(request.POST)
            except Exception:
                pass
        elif request.method == 'GET':
            request_params = dict(request.GET)

        if request_params:
            for sensitive_field in ['password', 'token', 'secret', 'confirm_code']:
                if sensitive_field in request_params:
                    request_params[sensitive_field] = '***'

        status_code = response.status_code if response else 500
        error_message = str(exception) if exception else None

        resource_id = getattr(request, '_audit_resource_id', None)
        resource_name = getattr(request, '_audit_resource_name', None)
        old_value = getattr(request, '_audit_old_values', {})
        new_value = getattr(request, '_audit_new_values', {})

        AuditLog.objects.create(
            user=user,
            username=getattr(user, 'username', ''),
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            resource_name=resource_name,
            method=request.method,
            request_url=path,
            request_params=request_params if request_params else None,
            old_value=old_value if old_value else None,
            new_value=new_value if new_value else None,
            ip_address=self._get_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', '')[:512],
            status_code=status_code,
            error_message=error_message,
            duration_ms=duration_ms,
            is_sensitive=is_sensitive,
        )

    def _detect_action(self, request):
        method = request.method
        path = request.path_info

        if '/login' in path:
            return 'login'
        if '/logout' in path:
            return 'logout'
        if '/publish' in path:
            return 'publish'
        if '/unpublish' in path or '/offline' in path:
            return 'unpublish'
        if '/upload' in path:
            return 'upload'
        if '/export' in path:
            return 'export'
        if '/import' in path:
            return 'import'

        action_map = {
            'POST': 'create',
            'GET': None,
            'PUT': 'update',
            'PATCH': 'update',
            'DELETE': 'delete',
        }
        return action_map.get(method)

    def _detect_resource_type(self, path):
        parts = [p for p in path.split('/') if p]
        if len(parts) >= 2 and parts[0] == 'api':
            return parts[1]
        return None

    def _get_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR', '')
        return ip[:64]

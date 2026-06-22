export const LANGUAGE_OPTIONS = [
  { code: 'zh-CN', label: '简体中文', flag: '🇨🇳' },
  { code: 'en-US', label: 'English', flag: '🇺🇸' },
  { code: 'ja-JP', label: '日本語', flag: '🇯🇵' },
  { code: 'ko-KR', label: '한국어', flag: '🇰🇷' }
]

export const LANGUAGE_LABELS = {
  'zh-CN': '简体中文',
  'en-US': 'English',
  'ja-JP': '日本語',
  'ko-KR': '한국어'
}

export const SPOT_STATUS_MAP = {
  0: { label: '已下线', type: 'info' },
  1: { label: '草稿', type: 'warning' },
  2: { label: '待审核', type: 'primary' },
  3: { label: '已发布', type: 'success' }
}

export const VERSION_STATUS_MAP = {
  1: { label: '编辑中', type: 'warning' },
  2: { label: '待审核', type: 'primary' },
  3: { label: '已发布', type: 'success' },
  4: { label: '已归档', type: 'info' }
}

export const TRANSLATION_STATUS_MAP = {
  0: { label: '未开始', type: 'info' },
  1: { label: '翻译中', type: 'warning' },
  2: { label: '已完成', type: 'success' },
  3: { label: '需修订', type: 'danger' }
}

export const MEDIA_TYPE_MAP = {
  image: { label: '图片', type: 'primary', icon: 'Picture' },
  audio: { label: '音频', type: 'success', icon: 'Headset' },
  video: { label: '视频', type: 'warning', icon: 'VideoCamera' }
}

export const PUBLISH_TYPE_MAP = {
  release: { label: '正式发布', type: 'success' },
  preview: { label: '预览发布', type: 'primary' }
}

export const CDN_STATUS_MAP = {
  pending: { label: '待同步', type: 'info' },
  syncing: { label: '同步中', type: 'warning' },
  success: { label: '同步成功', type: 'success' },
  failed: { label: '同步失败', type: 'danger' }
}

export const MEDIA_ROLE_MAP = {
  cover: '封面',
  gallery: '图集',
  narration: '解说音频',
  background: '背景音乐',
  video: '视频'
}

export const formatFileSize = (bytes) => {
  if (!bytes) return '0 B'
  const units = ['B', 'KB', 'MB', 'GB', 'TB']
  let size = bytes
  let unitIndex = 0
  while (size >= 1024 && unitIndex < units.length - 1) {
    size /= 1024
    unitIndex++
  }
  return `${size.toFixed(2)} ${units[unitIndex]}`
}

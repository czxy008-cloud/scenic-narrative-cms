import request from '@/utils/request'

export const getI18nContents = (versionId) => request({
  url: `/i18n/contents/by-version/${versionId}/`,
  method: 'get'
})

export const updateI18nContent = (data) => request({
  url: '/i18n/contents/update-content/',
  method: 'post',
  data
})

export const getTranslationProgress = (versionId) => request({
  url: `/i18n/contents/progress/${versionId}/`,
  method: 'get'
})

export const batchTranslate = (data) => request({
  url: '/i18n/contents/batch-translate/',
  method: 'post',
  data
})

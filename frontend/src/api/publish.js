import request from '@/utils/request'

export const getPublishRecords = (params) => request({ url: '/publish/records/', method: 'get', params })

export const publishSpot = (data) => request({
  url: '/publish/records/publish/',
  method: 'post',
  data
})

export const createPreview = (data) => request({
  url: '/publish/records/preview/',
  method: 'post',
  data
})

export const syncToCdn = (data) => request({
  url: '/publish/records/sync-cdn/',
  method: 'post',
  data
})

export const unpublishSpot = (data) => request({
  url: '/publish/records/unpublish/',
  method: 'post',
  data
})

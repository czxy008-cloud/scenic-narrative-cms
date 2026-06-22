import request from '@/utils/request'

export const getMediaCategories = () => request({ url: '/media/categories/', method: 'get' })
export const getCategoryTree = () => request({ url: '/media/categories/tree/', method: 'get' })
export const createCategory = (data) => request({ url: '/media/categories/', method: 'post', data })

export const getMediaList = (params) => request({ url: '/media/assets/', method: 'get', params })
export const getMediaDetail = (id) => request({ url: `/media/assets/${id}/`, method: 'get' })
export const updateMedia = (id, data) => request({ url: `/media/assets/${id}/`, method: 'put', data })
export const deleteMedia = (id) => request({ url: `/media/assets/${id}/`, method: 'delete' })

export const uploadMedia = (formData, onProgress) => {
  return request({
    url: '/media/assets/upload/',
    method: 'post',
    data: formData,
    isUpload: true,
    onUploadProgress: onProgress
  })
}

export const batchUploadMedia = (formData) => request({
  url: '/media/assets/batch-upload/',
  method: 'post',
  data: formData,
  isUpload: true
})

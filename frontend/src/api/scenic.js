import request from '@/utils/request'

export const getSpotList = (params) => request({ url: '/scenic/spots/', method: 'get', params })
export const getSpotDetail = (id) => request({ url: `/scenic/spots/${id}/`, method: 'get' })
export const createSpot = (data) => request({ url: '/scenic/spots/', method: 'post', data })
export const updateSpot = (id, data) => request({ url: `/scenic/spots/${id}/`, method: 'put', data })
export const deleteSpot = (id) => request({ url: `/scenic/spots/${id}/`, method: 'delete' })
export const getSpotVersions = (id) => request({ url: `/scenic/spots/${id}/versions/`, method: 'get' })
export const createSpotVersion = (id, data) => request({ url: `/scenic/spots/${id}/versions/`, method: 'post', data })
export const submitReview = (id) => request({ url: `/scenic/spots/${id}/submit-review/`, method: 'post' })

export const getVersionDetail = (id) => request({ url: `/scenic/versions/${id}/`, method: 'get' })
export const reorderVersionMedia = (id, data) => request({ url: `/scenic/versions/${id}/reorder-media/`, method: 'post', data })
export const addMediaToVersion = (id, data) => request({ url: `/scenic/versions/${id}/add-media/`, method: 'post', data })
export const removeMediaFromVersion = (id, data) => request({ url: `/scenic/versions/${id}/remove-media/`, method: 'post', data })

import request from '@/utils/request'

export const getAuditLogs = (params) => request({ url: '/audit/logs/', method: 'get', params })

export const getConfirmations = (params) => request({ url: '/audit/confirmations/', method: 'get', params })
export const requestConfirmation = (data) => request({ url: '/audit/confirmations/request/', method: 'post', data })
export const approveConfirmation = (data) => request({ url: '/audit/confirmations/approve/', method: 'post', data })
export const rejectConfirmation = (data) => request({ url: '/audit/confirmations/reject/', method: 'post', data })

import axios from 'axios'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useUserStore } from '@/stores/user'
import router from '@/router'

const request = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

request.interceptors.request.use(
  config => {
    const userStore = useUserStore()
    if (userStore.token) {
      config.headers['Authorization'] = `Token ${userStore.token}`
    }
    if (config.isUpload) {
      config.headers['Content-Type'] = 'multipart/form-data'
    }
    return config
  },
  error => Promise.reject(error)
)

request.interceptors.response.use(
  response => response.data,
  error => {
    if (error.response) {
      const { status, data } = error.response
      if (status === 401) {
        ElMessageBox.confirm('登录已过期，请重新登录', '提示', {
          showCancelButton: false,
          confirmButtonText: '确定',
          type: 'warning'
        }).then(() => {
          const userStore = useUserStore()
          userStore.logout()
          router.push('/login')
        })
      } else if (status === 403) {
        ElMessage.error('没有权限执行该操作')
      } else if (status === 404) {
        ElMessage.error('请求的资源不存在')
      } else if (status === 400 || status === 500) {
        const msg = data?.detail || data?.error || data?.message || '请求失败'
        ElMessage.error(typeof msg === 'string' ? msg : JSON.stringify(msg))
      } else {
        ElMessage.error('服务器异常')
      }
    } else if (error.code === 'ECONNABORTED') {
      ElMessage.error('请求超时')
    } else {
      ElMessage.error('网络连接异常')
    }
    return Promise.reject(error)
  }
)

export default request

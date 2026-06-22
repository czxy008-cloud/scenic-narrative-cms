import { defineStore } from 'pinia'
import request from '@/utils/request'

export const useUserStore = defineStore('user', {
  state: () => ({
    token: '',
    userInfo: null
  }),
  persist: {
    paths: ['token', 'userInfo']
  },
  getters: {
    isLoggedIn: (state) => !!state.token,
    username: (state) => state.userInfo?.username || ''
  },
  actions: {
    async login(username, password) {
      const res = await request({
        url: '/auth/login/',
        method: 'post',
        data: { username, password }
      })
      if (res?.token || res?.key) {
        this.token = res.token || res.key
        await this.fetchUserInfo()
      }
      return res
    },
    async fetchUserInfo() {
      try {
        const res = await request({ url: '/auth/user/', method: 'get' })
        this.userInfo = res
      } catch (e) {
        console.warn('获取用户信息失败', e)
      }
    },
    logout() {
      this.token = ''
      this.userInfo = null
    }
  }
})

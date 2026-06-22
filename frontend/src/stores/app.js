import { defineStore } from 'pinia'

export const useAppStore = defineStore('app', {
  state: () => ({
    sidebarCollapsed: false,
    currentSpot: null,
    currentVersion: null
  }),
  persist: {
    paths: ['sidebarCollapsed']
  },
  actions: {
    toggleSidebar() {
      this.sidebarCollapsed = !this.sidebarCollapsed
    },
    setCurrentSpot(spot) {
      this.currentSpot = spot
    },
    setCurrentVersion(version) {
      this.currentVersion = version
    }
  }
})

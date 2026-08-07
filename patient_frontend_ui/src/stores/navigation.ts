import { defineStore } from 'pinia'
import type { MenuItemConfig } from '@/config/menuConfig'

export const useNavigationStore = defineStore('navigation', {
  state: () => ({
    current_menu_id: 'upload',
    sidebar_collapsed: false,
    last_route: '/upload'
  }),
  
  getters: {
    isCollapsed: (state) => state.sidebar_collapsed,
    currentMenuId: (state) => state.current_menu_id
  },
  
  actions: {
    setActiveMenu(menu_id: string) {
      this.current_menu_id = menu_id
    },
    
    toggleSidebar() {
      this.sidebar_collapsed = !this.sidebar_collapsed
    },
    
    setCollapsed(collapsed: boolean) {
      this.sidebar_collapsed = collapsed
    },
    
    setLastRoute(route: string) {
      this.last_route = route
    },
    
    findMenuItemByRoute(route: string, items: MenuItemConfig[]): MenuItemConfig | undefined {
      for (const item of items) {
        if (item.route === route || (
          item.route !== '/' && route.startsWith(`${item.route}/`)
        )) {
          return item
        }
        if (item.children) {
          const found = this.findMenuItemByRoute(route, item.children)
          if (found) return found
        }
      }
      return undefined
    },
    
    syncMenuFromRoute(route: string, items: MenuItemConfig[]) {
      const item = this.findMenuItemByRoute(route, items)
      if (item) {
        this.setActiveMenu(item.id)
        this.setLastRoute(route)
      }
    }
  }
})

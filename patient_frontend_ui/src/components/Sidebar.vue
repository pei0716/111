<template>
  <div class="sidebar" :class="{ collapsed: is_collapsed }">
    <div class="sidebar-header">
      <div class="logo">
        <el-icon class="logo-icon"><FirstAidKit /></el-icon>
        <span v-show="!is_collapsed" class="logo-text">麻醉科智能辅助系统</span>
      </div>
    </div>
    
    <el-menu
      :default-active="current_menu_id"
      :collapse="is_collapsed"
      :collapse-transition="false"
      class="sidebar-menu"
      @select="handleMenuSelect"
    >
      <el-menu-item
        v-for="item in menu_items"
        :key="item.id"
        :index="item.id"
        :disabled="item.disabled"
      >
        <el-icon>
          <component :is="getIconComponent(item.icon)" />
        </el-icon>
        <template #title>{{ item.label }}</template>
      </el-menu-item>
    </el-menu>
    
    <div class="sidebar-footer">
      <el-button
        :icon="is_collapsed ? Expand : Fold"
        text
        @click="toggleSidebar"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import {
  FirstAidKit,
  Upload,
  Document,
  DocumentChecked,
  DataAnalysis,
  ChatLineSquare,
  Collection,
  Setting,
  Fold,
  Expand
} from '@element-plus/icons-vue'
import { getMenuItems, type AppRole } from '@/config/menuConfig'
import { useNavigationStore } from '@/stores/navigation'

const router = useRouter()
const route = useRoute()
const navigation_store = useNavigationStore()

const is_collapsed = computed(() => navigation_store.sidebar_collapsed)
const current_menu_id = computed(() => navigation_store.current_menu_id)
const role = computed(() => (route.meta.role || 'doctor') as AppRole)
const menu_items = computed(() => getMenuItems(role.value))

const icon_map: Record<string, any> = {
  Upload,
  Document,
  DocumentChecked,
  DataAnalysis,
  ChatLineSquare,
  Collection,
  Setting
}

const getIconComponent = (icon_name: string) => {
  return icon_map[icon_name] || Document
}

const handleMenuSelect = (menu_id: string) => {
  const item = menu_items.value.find(i => i.id === menu_id)
  if (item && item.route) {
    navigation_store.setActiveMenu(menu_id)
    router.push(item.route)
  }
}

const toggleSidebar = () => {
  navigation_store.toggleSidebar()
}
</script>

<style scoped>
.sidebar {
  width: 240px;
  height: 100vh;
  background: linear-gradient(180deg, #1e3c72 0%, #2a5298 100%);
  display: flex;
  flex-direction: column;
  transition: width 0.3s;
  position: fixed;
  left: 0;
  top: 0;
  z-index: 100;
}

.sidebar.collapsed {
  width: 64px;
}

.sidebar-header {
  padding: 20px 16px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.logo {
  display: flex;
  align-items: center;
  gap: 12px;
  color: white;
}

.logo-icon {
  font-size: 28px;
  flex-shrink: 0;
}

.logo-text {
  font-size: 16px;
  font-weight: 600;
  white-space: nowrap;
  overflow: hidden;
}

.sidebar-menu {
  flex: 1;
  border: none;
  background: transparent;
}

.sidebar-menu :deep(.el-menu-item) {
  color: rgba(255, 255, 255, 0.7);
  height: 50px;
  line-height: 50px;
}

.sidebar-menu :deep(.el-menu-item:hover) {
  background-color: rgba(255, 255, 255, 0.1);
  color: white;
}

.sidebar-menu :deep(.el-menu-item.is-active) {
  background-color: rgba(255, 255, 255, 0.2);
  color: white;
  border-right: 3px solid #409eff;
}

.sidebar-footer {
  padding: 12px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
  display: flex;
  justify-content: center;
}

.sidebar-footer :deep(.el-button) {
  color: rgba(255, 255, 255, 0.7);
}

.sidebar-footer :deep(.el-button:hover) {
  color: white;
}
</style>

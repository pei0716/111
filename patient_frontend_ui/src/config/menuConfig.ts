export interface MenuItemConfig {
  id: string
  label: string
  icon: string
  route: string
  order: number
  visible: boolean
  disabled?: boolean
  children?: MenuItemConfig[]
}

export type AppRole = 'doctor' | 'training' | 'management'

export const doctor_menu_items: MenuItemConfig[] = [
  {
    id: 'upload',
    label: '文件上传',
    icon: 'Upload',
    route: '/doctor/upload',
    order: 1,
    visible: true
  },
  {
    id: 'result',
    label: '风险画像',
    icon: 'Document',
    route: '/doctor/result',
    order: 2,
    visible: true
  },
  {
    id: 'plan',
    label: '麻醉方案',
    icon: 'DocumentChecked',
    route: '/doctor/plan',
    order: 3,
    visible: true
  },
  {
    id: 'plan-risk',
    label: '方案风险审核',
    icon: 'DataAnalysis',
    route: '/doctor/plan-risk',
    order: 4,
    visible: true
  },
  {
    id: 'conversation',
    label: '知情谈话',
    icon: 'ChatLineSquare',
    route: '/doctor/conversation',
    order: 5,
    visible: true
  }
]

export const training_menu_items: MenuItemConfig[] = [
  {
    id: 'training-cases',
    label: '病例训练库',
    icon: 'Collection',
    route: '/training',
    order: 1,
    visible: true
  }
]

export const management_menu_items: MenuItemConfig[] = [
  {
    id: 'management-home',
    label: '病例数据管理',
    icon: 'Setting',
    route: '/management',
    order: 1,
    visible: true
  },
  {
    id: 'management-knowledge',
    label: '知识库维护',
    icon: 'Collection',
    route: '/management/knowledge',
    order: 2,
    visible: true
  }
]

export const getMenuItems = (role: AppRole): MenuItemConfig[] => {
  if (role === 'training') return training_menu_items
  if (role === 'management') return management_menu_items
  return doctor_menu_items
}

export const menu_items = doctor_menu_items

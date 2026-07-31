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

export const menu_items: MenuItemConfig[] = [
  {
    id: 'upload',
    label: '文件上传',
    icon: 'Upload',
    route: '/upload',
    order: 1,
    visible: true
  },
  {
    id: 'result',
    label: '风险画像',
    icon: 'Document',
    route: '/result',
    order: 2,
    visible: true
  },
  {
    id: 'plan',
    label: '麻醉方案',
    icon: 'DocumentChecked',
    route: '/plan',
    order: 3,
    visible: true
  },
  {
    id: 'plan-risk',
    label: '方案风险审核',
    icon: 'DataAnalysis',
    route: '/plan-risk',
    order: 4,
    visible: true
  },
  {
    id: 'conversation',
    label: '知情谈话',
    icon: 'ChatLineSquare',
    route: '/conversation',
    order: 5,
    visible: true
  }
]

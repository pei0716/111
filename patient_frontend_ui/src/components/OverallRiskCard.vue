<template>
  <div class="overall-risk-card" :class="risk_level_class">
    <div class="risk-header">
      <el-icon v-if="overall_risk_level === '高'" class="warning-icon"><WarningFilled /></el-icon>
      <h3 class="card-title">总体风险评估</h3>
    </div>
    
    <div class="risk-level-display">
      <div class="risk-badge" :class="risk_badge_class">
        {{ overall_risk_level }}
      </div>
    </div>
    
    <div class="risk-summary">
      <p>{{ summary }}</p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { WarningFilled } from '@element-plus/icons-vue'
import { RiskLevel } from '@/types'

const props = defineProps<{
  overall_risk_level: RiskLevel
  summary: string
}>()

const risk_level_class = computed(() => {
  switch (props.overall_risk_level) {
    case RiskLevel.LOW:
      return 'risk-low'
    case RiskLevel.MEDIUM:
      return 'risk-medium'
    case RiskLevel.HIGH:
      return 'risk-high'
    default:
      return 'risk-insufficient'
  }
})

const risk_badge_class = computed(() => {
  switch (props.overall_risk_level) {
    case RiskLevel.LOW:
      return 'low'
    case RiskLevel.MEDIUM:
      return 'medium'
    case RiskLevel.HIGH:
      return 'high'
    default:
      return 'insufficient'
  }
})
</script>

<style scoped>
.overall-risk-card {
  background: white;
  border-radius: 8px;
  padding: 24px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
  border-left: 6px solid;
}

.risk-low {
  border-left-color: #67c23a;
}

.risk-medium {
  border-left-color: #e6a23c;
}

.risk-high {
  border-left-color: #f56c6c;
  background: linear-gradient(to right, #fef0f0, white);
}

.risk-insufficient {
  border-left-color: #909399;
}

.risk-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 16px;
}

.warning-icon {
  font-size: 24px;
  color: #f56c6c;
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.5;
  }
}

.card-title {
  font-size: 20px;
  font-weight: 600;
  color: #303133;
  margin: 0;
}

.risk-level-display {
  display: flex;
  justify-content: center;
  margin-bottom: 16px;
}

.risk-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 12px 32px;
  border-radius: 8px;
  font-size: 24px;
  font-weight: 700;
}

.risk-badge.low {
  background-color: #f0f9ff;
  color: #67c23a;
  border: 2px solid #67c23a;
}

.risk-badge.medium {
  background-color: #fdf6ec;
  color: #e6a23c;
  border: 2px solid #e6a23c;
}

.risk-badge.high {
  background-color: #fef0f0;
  color: #f56c6c;
  border: 2px solid #f56c6c;
}

.risk-badge.insufficient {
  background-color: #f4f4f5;
  color: #909399;
  border: 2px solid #909399;
}

.risk-summary {
  font-size: 16px;
  color: #606266;
  line-height: 1.8;
  text-align: center;
}
</style>
<template>
  <div class="dimension-card card">
    <div class="dimension-header" @click="toggleExpand">
      <div class="dimension-title">
        <span class="dimension-name">{{ risk_dimension.dimension }}</span>
        <span class="risk-badge" :class="risk_badge_class">{{ risk_dimension.risk_level }}</span>
      </div>
      <el-icon class="expand-icon" :class="{ expanded: is_expanded }">
        <ArrowDown />
      </el-icon>
    </div>
    
    <div class="dimension-overview">
      <p>{{ risk_dimension.overview }}</p>
    </div>
    
    <el-collapse-transition>
      <div v-show="is_expanded" class="findings-list">
        <div 
          v-for="finding in risk_dimension.findings" 
          :key="finding.rule_id"
          class="finding-item"
        >
          <div class="finding-header">
            <el-tag :type="getFindingTagType(finding.risk_level)" size="small">
              {{ finding.risk_level }}
            </el-tag>
          </div>
          
          <div class="finding-content">
            <div class="finding-section">
              <span class="section-label">证据：</span>
              <p class="section-text">{{ finding.evidence }}</p>
            </div>
            
            <div class="finding-section">
              <span class="section-label">建议：</span>
              <p class="section-text advice">{{ finding.advice }}</p>
            </div>
          </div>
        </div>
      </div>
    </el-collapse-transition>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { ArrowDown } from '@element-plus/icons-vue'
import { RiskLevel } from '@/types'
import type { RiskDimension } from '@/types'

const props = defineProps<{
  risk_dimension: RiskDimension
}>()

const is_expanded = ref(false)

const toggleExpand = () => {
  is_expanded.value = !is_expanded.value
}

const risk_badge_class = computed(() => {
  switch (props.risk_dimension.risk_level) {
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

const getFindingTagType = (risk_level: RiskLevel): 'success' | 'warning' | 'danger' | 'info' => {
  switch (risk_level) {
    case RiskLevel.LOW:
      return 'success'
    case RiskLevel.MEDIUM:
      return 'warning'
    case RiskLevel.HIGH:
      return 'danger'
    default:
      return 'info'
  }
}
</script>

<style scoped>
.dimension-card {
  margin-bottom: 16px;
}

.dimension-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  cursor: pointer;
  padding-bottom: 12px;
  border-bottom: 1px solid #ebeef5;
}

.dimension-title {
  display: flex;
  align-items: center;
  gap: 12px;
}

.dimension-name {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.risk-badge {
  display: inline-flex;
  align-items: center;
  padding: 4px 12px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 600;
}

.risk-badge.low {
  background-color: #f0f9ff;
  color: #67c23a;
  border: 1px solid #67c23a;
}

.risk-badge.medium {
  background-color: #fdf6ec;
  color: #e6a23c;
  border: 1px solid #e6a23c;
}

.risk-badge.high {
  background-color: #fef0f0;
  color: #f56c6c;
  border: 1px solid #f56c6c;
}

.risk-badge.insufficient {
  background-color: #f4f4f5;
  color: #909399;
  border: 1px solid #909399;
}

.expand-icon {
  font-size: 16px;
  color: #909399;
  transition: transform 0.3s;
}

.expand-icon.expanded {
  transform: rotate(180deg);
}

.dimension-overview {
  padding: 12px 0;
  font-size: 14px;
  color: #606266;
  line-height: 1.6;
}

.findings-list {
  padding-top: 12px;
  border-top: 1px solid #ebeef5;
}

.finding-item {
  padding: 12px;
  margin-bottom: 12px;
  background: #f5f7fa;
  border-radius: 4px;
}

.finding-header {
  margin-bottom: 8px;
}

.finding-content {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.finding-section {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.section-label {
  font-size: 13px;
  font-weight: 600;
  color: #909399;
}

.section-text {
  font-size: 14px;
  color: #303133;
  line-height: 1.6;
  margin: 0;
}

.section-text.advice {
  color: #409eff;
  font-weight: 500;
}
</style>
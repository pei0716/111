<template>
  <div class="result-view">
    <div v-if="!risk_portrait" class="empty-state">
      <el-empty description="暂无分析结果">
        <el-button type="primary" @click="goToUpload">上传文件</el-button>
      </el-empty>
    </div>
    
    <div v-else class="result-content">
      <div class="result-header">
        <h2 class="result-title">围术期风险分析结果</h2>
        <div class="result-actions">
          <el-button v-if="analysis_store.anesthesia_plan" type="primary" @click="router.push('/plan')">
            <el-icon><DocumentChecked /></el-icon>
            麻醉方案
          </el-button>
          <el-button @click="goToUpload">
            <el-icon><Back /></el-icon>
            重新分析
          </el-button>
        </div>
      </div>
      
      <div class="result-grid">
        <div class="left-section">
          <PatientOverviewCard :patient_overview="risk_portrait.patient_overview" />
          
          <OverallRiskCard 
            :overall_risk_level="risk_portrait.overall_risk_level"
            :summary="risk_portrait.summary"
          />
          
          <div v-if="risk_portrait.data_completeness.status !== '完整'" class="completeness-tip card">
            <el-icon><WarningFilled /></el-icon>
            <span>
              数据完整度：{{ risk_portrait.data_completeness.assessed_dimensions }} / 
              {{ risk_portrait.data_completeness.total_dimensions }}
            </span>
            <p class="tip-text">部分数据缺失可能影响评估准确性</p>
          </div>
        </div>
        
        <div class="right-section">
          <h3 class="section-title">七维风险评估</h3>
          
          <DimensionCard
            v-for="dimension in risk_portrait.risk_dimensions"
            :key="dimension.dimension"
            :risk_dimension="dimension"
          />
        </div>
      </div>
      
      <div class="disclaimer-section">
        <el-alert
          title="医疗免责声明"
          type="warning"
          :closable="false"
          show-icon
        >
          {{ risk_portrait.disclaimer }}
        </el-alert>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { Back, DocumentChecked, WarningFilled } from '@element-plus/icons-vue'
import PatientOverviewCard from '@/components/PatientOverviewCard.vue'
import OverallRiskCard from '@/components/OverallRiskCard.vue'
import DimensionCard from '@/components/DimensionCard.vue'
import { useAnalysisStore } from '@/stores/analysis'

const router = useRouter()
const analysis_store = useAnalysisStore()

const risk_portrait = computed(() => analysis_store.risk_portrait)

const goToUpload = () => {
  router.push('/upload')
}
</script>

<style scoped>
.result-view {
  max-width: 1400px;
  margin: 0 auto;
}

.empty-state {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 400px;
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.result-title {
  font-size: 24px;
  font-weight: 600;
  color: #303133;
}

.result-actions {
  display: flex;
  gap: 10px;
}

.result-grid {
  display: grid;
  grid-template-columns: 1fr 2fr;
  gap: 24px;
  margin-bottom: 24px;
}

.left-section {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.right-section {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.section-title {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 8px;
}

.completeness-tip {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 16px;
}

.tip-text {
  font-size: 13px;
  color: #909399;
  margin: 0;
}

.disclaimer-section {
  margin-top: 24px;
}
</style>

<template>
  <div class="patient-overview-card card">
    <h3 class="card-title">患者基本信息</h3>
    
    <div class="info-grid">
      <div class="info-item">
        <span class="label">年龄：</span>
        <span class="value">{{ patient_overview.age }} 岁</span>
      </div>
      
      <div class="info-item">
        <span class="label">性别：</span>
        <span class="value">{{ patient_overview.sex }}</span>
      </div>
      
      <div class="info-item">
        <span class="label">体重：</span>
        <span class="value">{{ patient_overview.weight_kg }} kg</span>
      </div>
      
      <div class="info-item">
        <span class="label">身高：</span>
        <span class="value">{{ patient_overview.height_cm }} cm</span>
      </div>
      
      <div class="info-item">
        <span class="label">BMI：</span>
        <span class="value">{{ patient_overview.bmi.toFixed(1) }}</span>
      </div>
      
      <div class="info-item">
        <span class="label">ASA分级：</span>
        <el-tag :type="getAsaTagType(patient_overview.asa_class)" size="small">
          {{ patient_overview.asa_class }}
        </el-tag>
      </div>
    </div>
    
    <div class="surgery-info">
      <div class="info-row">
        <span class="label">手术名称：</span>
        <span class="value">{{ patient_overview.surgery_name }}</span>
      </div>
      
      <div v-if="underlying_disease_tags.length" class="info-row">
        <span class="label">合并症：</span>
        <div class="tags">
          <el-tag 
            v-for="disease in underlying_disease_tags"
            :key="disease"
            size="small"
            type="info"
          >
            {{ disease }}
          </el-tag>
        </div>
      </div>
      
      <div v-if="allergy_history_tags.length" class="info-row">
        <span class="label">过敏史：</span>
        <div class="tags">
          <el-tag 
            v-for="allergy in allergy_history_tags"
            :key="allergy"
            size="small"
            type="warning"
          >
            {{ allergy }}
          </el-tag>
        </div>
      </div>
      
      <div v-if="medication_history_tags.length" class="info-row">
        <span class="label">用药史：</span>
        <div class="tags">
          <el-tag 
            v-for="medication in medication_history_tags"
            :key="medication"
            size="small"
          >
            {{ medication }}
          </el-tag>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { PatientOverview } from '@/types'

const props = defineProps<{
  patient_overview: PatientOverview
}>()

const toTagList = (value?: string[] | string | null): string[] => {
  if (Array.isArray(value)) {
    return value.filter((item) => typeof item === 'string' && item.trim().length > 0)
  }
  return typeof value === 'string' && value.trim() ? [value.trim()] : []
}

const underlying_disease_tags = computed(() => toTagList(props.patient_overview.underlying_diseases))
const allergy_history_tags = computed(() => toTagList(props.patient_overview.allergy_history))
const medication_history_tags = computed(() => toTagList(props.patient_overview.medication_history))

const getAsaTagType = (asa_class: string): 'success' | 'warning' | 'danger' | 'info' => {
  if (asa_class.includes('I') || asa_class.includes('1')) {
    return 'success'
  } else if (asa_class.includes('II') || asa_class.includes('2')) {
    return 'success'
  } else if (asa_class.includes('III') || asa_class.includes('3')) {
    return 'warning'
  } else if (asa_class.includes('IV') || asa_class.includes('4')) {
    return 'danger'
  } else {
    return 'info'
  }
}
</script>

<style scoped>
.card-title {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 2px solid #409eff;
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 12px;
  margin-bottom: 16px;
}

.info-item {
  display: flex;
  align-items: center;
  gap: 8px;
}

.info-row {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  margin-bottom: 12px;
}

.label {
  font-size: 14px;
  color: #909399;
  min-width: 80px;
}

.value {
  font-size: 14px;
  color: #303133;
  font-weight: 500;
}

.tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.surgery-info {
  padding-top: 16px;
  border-top: 1px solid #ebeef5;
}
</style>

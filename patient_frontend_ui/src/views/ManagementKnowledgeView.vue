<template>
  <div class="knowledge-view">
    <header class="view-header">
      <div>
        <div class="title-row"><h2>知识库维护</h2><el-tag type="warning" effect="dark">管理端</el-tag></div>
        <p>维护模块二风险评估使用的知识条目，保存后对后续分析生效。</p>
      </div>
      <el-button @click="router.push('/management')"><el-icon><ArrowLeft /></el-icon>返回病例管理</el-button>
    </header>
    <KnowledgeMaintenance />
  </div>
</template>

<script setup lang="ts">
import { ArrowLeft } from '@element-plus/icons-vue'
import { useRouter } from 'vue-router'
import KnowledgeMaintenance from '@/components/KnowledgeMaintenance.vue'

const router = useRouter()
</script>

<style scoped>
.knowledge-view{max-width:1280px;margin:0 auto}.view-header,.title-row{display:flex;align-items:center}.view-header{justify-content:space-between;gap:18px;margin-bottom:18px}.title-row{gap:10px;flex-wrap:wrap}h2{margin:0;font-size:24px}.view-header p{margin:8px 0 0;color:#606266}@media(max-width:700px){.view-header{align-items:flex-start;flex-direction:column}}
</style>

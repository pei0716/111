<template>
  <div class="layout">
    <header class="layout-header">
      <div class="header-content">
        <h1 class="system-title">患者围术期风险分析系统</h1>
        <div class="header-actions">
          <el-button text @click="showHelp">
            <el-icon><QuestionFilled /></el-icon>
            帮助文档
          </el-button>
        </div>
      </div>
    </header>
    
    <main class="layout-main">
      <router-view />
    </main>
    
    <footer class="layout-footer">
      <div class="disclaimer">
        <el-icon><WarningFilled /></el-icon>
        <span>医疗免责声明：本系统分析结果仅供参考，不构成医疗建议。最终诊断和治疗方案请以临床医生判断为准。</span>
      </div>
      <div class="copyright">
        © 2026 患者围术期风险分析系统 | 华为云码道(CodeArts)
      </div>
    </footer>
  </div>
</template>

<script setup lang="ts">
import { QuestionFilled, WarningFilled } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const showHelp = () => {
  ElMessage.info('帮助文档功能开发中')
}
</script>

<style scoped>
.layout {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
  background-color: #f5f7fa;
}

.layout-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 0 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.header-content {
  max-width: 1400px;
  margin: 0 auto;
  display: flex;
  justify-content: space-between;
  align-items: center;
  height: 60px;
}

.system-title {
  font-size: 20px;
  font-weight: 600;
  margin: 0;
}

.header-actions {
  display: flex;
  gap: 16px;
}

.layout-main {
  flex: 1;
  max-width: 1400px;
  width: 100%;
  margin: 0 auto;
  padding: 20px;
}

.layout-footer {
  background-color: white;
  border-top: 1px solid #e4e7ed;
  padding: 16px 20px;
}

.disclaimer {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #e6a23c;
  font-size: 14px;
  margin-bottom: 8px;
}

.copyright {
  text-align: center;
  color: #909399;
  font-size: 12px;
}
</style>
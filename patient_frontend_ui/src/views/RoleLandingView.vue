<template>
  <div class="role-landing">
    <div class="landing-header">
      <div class="brand-mark"><el-icon><FirstAidKit /></el-icon></div>
      <div>
        <p class="eyebrow">PERIOPERATIVE INTELLIGENCE PLATFORM</p>
        <h1>麻醉科围术期智能辅助决策与培训系统</h1>
        <p>请选择进入的工作空间</p>
      </div>
    </div>
    <div class="role-grid">
      <button class="role-card doctor" @click="router.push('/doctor')">
        <el-icon><UserFilled /></el-icon>
        <span>医生端</span>
        <small>患者资料分析、风险画像、方案审核与知情谈话</small>
        <el-icon class="arrow"><ArrowRight /></el-icon>
      </button>
      <button class="role-card training" @click="router.push('/training')">
        <el-icon><Reading /></el-icon>
        <span>培训端</span>
        <small>病例训练、模拟决策、智能评分与解析反馈</small>
        <el-icon class="arrow"><ArrowRight /></el-icon>
      </button>
      <button class="role-card management" @click="router.push('/management')">
        <el-icon><Setting /></el-icon>
        <span>管理端</span>
        <small>病例、规则、培训数据和系统配置管理</small>
        <el-icon class="arrow"><ArrowRight /></el-icon>
      </button>
    </div>
    <p class="landing-disclaimer">演示版本 · 培训内容和临床辅助结果均需专业人员审核</p>
  </div>
</template>

<script setup lang="ts">
import { useRouter } from 'vue-router'
import { ArrowRight, FirstAidKit, Reading, Setting, UserFilled } from '@element-plus/icons-vue'

const router = useRouter()
</script>

<style scoped>
.role-landing { min-height: 100vh; padding: 9vh 7vw; background: #f5f7fa; }
.landing-header { display: flex; gap: 18px; align-items: flex-start; max-width: 1120px; margin: 0 auto 52px; }
.brand-mark { display: grid; place-items: center; width: 54px; height: 54px; border-radius: 8px; background: #1e3c72; color: white; font-size: 28px; }
.eyebrow { margin: 0 0 8px; color: #909399; font-size: 11px; letter-spacing: 1px; }
h1 { margin: 0; color: #1f2d3d; font-size: 36px; font-weight: 650; }
.landing-header p:last-child { margin: 12px 0 0; color: #606266; font-size: 16px; }
.role-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 18px; max-width: 1120px; margin: 0 auto; }
.role-card { position: relative; display: flex; flex-direction: column; align-items: flex-start; min-height: 230px; padding: 28px; border: 1px solid #dcdfe6; border-top: 4px solid #409eff; border-radius: 6px; background: white; color: #303133; text-align: left; cursor: pointer; transition: transform .2s, box-shadow .2s; }
.role-card:hover { transform: translateY(-3px); box-shadow: 0 10px 24px rgba(31,45,61,.12); }
.role-card > .el-icon { margin-bottom: 28px; color: #409eff; font-size: 32px; }
.role-card span { font-size: 21px; font-weight: 600; }
.role-card small { max-width: 240px; margin-top: 10px; color: #606266; line-height: 1.7; }
.role-card .arrow { position: absolute; right: 24px; bottom: 26px; margin: 0; font-size: 20px; }
.role-card.training { border-top-color: #67c23a; }
.role-card.training > .el-icon { color: #67c23a; }
.role-card.management { border-top-color: #e6a23c; }
.role-card.management > .el-icon { color: #e6a23c; }
.landing-disclaimer { max-width: 1120px; margin: 48px auto 0; color: #909399; font-size: 13px; }
@media (max-width: 800px) { h1 { font-size: 27px; } .role-grid { grid-template-columns: 1fr; } .role-card { min-height: 170px; } }
</style>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import LayoutView from '@/views/LayoutView.vue'
import RoleLandingView from '@/views/RoleLandingView.vue'

const route = useRoute()
const is_public = computed(() => route.meta.public === true)
</script>

<template>
  <RoleLandingView v-if="is_public" />
  <LayoutView v-else />
</template>

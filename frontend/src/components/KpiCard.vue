<template>
  <div class="kpi-card">
    <div class="kpi-icon">{{ icon }}</div>
    <div>
      <div class="kpi-title">{{ title }}</div>
      <div class="kpi-value">{{ value }}<span>{{ unit }}</span></div>
    </div>
  </div>
</template>

<script setup>
defineProps({
  title: { type: String, required: true },
  value: { type: [String, Number], required: true },
  unit: { type: String, default: '' },
  icon: { type: String, default: '◇' }
})
</script>

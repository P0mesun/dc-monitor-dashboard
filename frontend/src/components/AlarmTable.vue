<template>
  <section class="panel alarm-panel">
    <div class="panel-title">实时告警 / 异常事件</div>
    <div class="alarm-list">
      <div v-for="(item, index) in alarms" :key="index" class="alarm-row">
        <span class="alarm-level" :class="levelClass(item.level)">{{ item.level }}</span>
        <span class="alarm-host">{{ item.host }}</span>
        <span class="alarm-msg">{{ item.message }}</span>
      </div>
    </div>
  </section>
</template>

<script setup>
defineProps({
  alarms: { type: Array, default: () => [] }
})

function levelClass(level) {
  if (level === '严重') return 'danger'
  if (level === '警告') return 'warning'
  return 'info'
}
</script>

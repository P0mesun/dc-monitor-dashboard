<template>
  <main class="dashboard-shell">
    <header class="dashboard-header">
      <div class="header-line"></div>
      <div>
        <h1>数据中心运行监控大屏</h1>
        <p>Data Center Operation Monitoring Dashboard</p>
      </div>
      <div class="time-box">
        <span>{{ currentTime }}</span>
        <small>数据更新时间：{{ data.updatedAt }}</small>
      </div>
    </header>

    <section class="kpi-grid">
      <KpiCard title="主机总数" :value="data.overview.totalHosts" unit="台" icon="H" />
      <KpiCard title="在线主机" :value="data.overview.onlineHosts" unit="台" icon="O" />
      <KpiCard title="异常主机" :value="data.overview.abnormalHosts" unit="台" icon="A" />
      <KpiCard title="告警事件" :value="data.overview.alarmCount" unit="条" icon="W" />
      <KpiCard title="平均CPU" :value="data.overview.avgCpu" unit="%" icon="C" />
      <KpiCard title="平均内存" :value="data.overview.avgMemory" unit="%" icon="M" />
      <KpiCard title="平均磁盘" :value="data.overview.avgDisk" unit="%" icon="D" />
      <KpiCard title="健康评分" :value="data.overview.healthScore" unit="分" icon="S" />
    </section>

    <section class="dashboard-grid">
      <div class="left-column">
        <ChartPanel title="主机运行状态分布" :option="statusOption" />
        <ChartPanel title="机房资源分布" :option="locationOption" />
      </div>
      <div class="center-column">
        <section class="core-panel panel">
          <div class="panel-title">数据中心综合态势</div>
          <div class="core-content">
            <div class="health-ring">
              <span>{{ data.overview.healthScore }}</span>
              <small>健康评分</small>
            </div>
            <div class="core-stats">
              <p>样本总量：{{ data.overview.sampleCount.toLocaleString() }}</p>
              <p>资源覆盖：CPU / 内存 / 网络 / 负载 / 磁盘</p>
              <p>监控对象：{{ data.overview.totalHosts }} 台服务器，{{ metricCount }} 类指标</p>
              <p>运行结论：{{ summaryText }}</p>
            </div>
          </div>
        </section>
        <ChartPanel title="CPU 与磁盘使用趋势" :option="trendOption" />
      </div>
      <div class="right-column">
        <ChartPanel title="CPU 高负载 Top 10" :option="cpuRankOption" />
        <AlarmTable :alarms="data.alarms" />
      </div>
    </section>

    <section class="bottom-grid">
      <ChartPanel title="指标类型分布" :option="metricTypeOption" />
      <ChartPanel title="磁盘高利用率 Top 10" :option="diskRankOption" />
      <ChartPanel title="指标标签样本分布" :option="tagOption" />
    </section>
  </main>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { getDashboardData, fallbackData } from './api/dashboard'
import KpiCard from './components/KpiCard.vue'
import ChartPanel from './components/ChartPanel.vue'
import AlarmTable from './components/AlarmTable.vue'

const data = ref(fallbackData)
const currentTime = ref('')
let timer = null
let clock = null

const colors = ['#00f5ff', '#2f80ff', '#38ef7d', '#ffd166', '#ff6b6b', '#b967ff']

function updateClock() {
  currentTime.value = new Date().toLocaleString('zh-CN', { hour12: false })
}

async function refresh() {
  data.value = await getDashboardData()
}

function baseTextStyle() {
  return { color: '#b9d8ff' }
}

const metricCount = computed(() => data.value.distribution.metricType.reduce((sum, item) => sum + item.value, 0))
const summaryText = computed(() => {
  if (data.value.overview.healthScore >= 85) return '整体运行优秀，资源负载处于健康区间'
  if (data.value.overview.healthScore >= 70) return '整体运行稳定，部分资源需要关注'
  return '存在明显异常，请优先处理高负载主机和磁盘告警'
})

const statusOption = computed(() => ({
  color: ['#38ef7d', '#ffd166', '#ff6b6b'],
  tooltip: { trigger: 'item' },
  legend: { bottom: 0, textStyle: baseTextStyle() },
  series: [{ type: 'pie', radius: ['48%', '72%'], center: ['50%', '45%'], data: data.value.distribution.status, label: { color: '#d7ecff' } }]
}))

const locationOption = computed(() => ({
  color: colors,
  tooltip: {},
  grid: { left: 36, right: 18, top: 28, bottom: 28 },
  xAxis: { type: 'category', data: data.value.distribution.location.map(i => i.name), axisLabel: baseTextStyle() },
  yAxis: { type: 'value', axisLabel: baseTextStyle(), splitLine: { lineStyle: { color: 'rgba(80,160,255,.16)' } } },
  series: [{ type: 'bar', data: data.value.distribution.location.map(i => i.value), barWidth: 18, itemStyle: { borderRadius: [8, 8, 0, 0] } }]
}))

const trendOption = computed(() => ({
  color: ['#00f5ff', '#ffcd4d'],
  tooltip: { trigger: 'axis' },
  legend: { top: 0, textStyle: baseTextStyle() },
  grid: { left: 42, right: 24, top: 42, bottom: 34 },
  xAxis: { type: 'category', data: data.value.trends.labels, axisLabel: { color: '#b9d8ff', rotate: 30 } },
  yAxis: { type: 'value', axisLabel: { color: '#b9d8ff', formatter: '{value}%' }, splitLine: { lineStyle: { color: 'rgba(80,160,255,.16)' } } },
  series: [
    { name: 'CPU使用率', type: 'line', smooth: true, data: data.value.trends.cpu, areaStyle: { opacity: 0.16 } },
    { name: '磁盘利用率', type: 'line', smooth: true, data: data.value.trends.disk, areaStyle: { opacity: 0.12 } }
  ]
}))

const cpuRankOption = computed(() => ({
  color: ['#00f5ff'],
  tooltip: {},
  grid: { left: 92, right: 28, top: 20, bottom: 24 },
  xAxis: { type: 'value', axisLabel: { color: '#b9d8ff', formatter: '{value}%' }, splitLine: { lineStyle: { color: 'rgba(80,160,255,.16)' } } },
  yAxis: { type: 'category', inverse: true, data: data.value.rankings.cpu.map(i => i.hostid), axisLabel: baseTextStyle() },
  series: [{ type: 'bar', data: data.value.rankings.cpu.map(i => i.value), barWidth: 12, itemStyle: { borderRadius: 8 } }]
}))

const diskRankOption = computed(() => ({
  color: ['#ffcd4d'],
  tooltip: {},
  grid: { left: 86, right: 28, top: 20, bottom: 24 },
  xAxis: { type: 'value', axisLabel: { color: '#b9d8ff', formatter: '{value}%' }, splitLine: { lineStyle: { color: 'rgba(80,160,255,.16)' } } },
  yAxis: { type: 'category', inverse: true, data: data.value.rankings.disk.map(i => i.hostid), axisLabel: baseTextStyle() },
  series: [{ type: 'bar', data: data.value.rankings.disk.map(i => i.value), barWidth: 12, itemStyle: { borderRadius: 8 } }]
}))

const metricTypeOption = computed(() => ({
  color: ['#00f5ff', '#38ef7d'],
  tooltip: { trigger: 'item' },
  legend: { bottom: 0, textStyle: baseTextStyle() },
  series: [{ type: 'pie', radius: '64%', data: data.value.distribution.metricType, label: { color: '#d7ecff' } }]
}))

const tagOption = computed(() => ({
  color: colors,
  tooltip: {},
  grid: { left: 38, right: 18, top: 18, bottom: 62 },
  xAxis: { type: 'category', data: data.value.distribution.tag.slice(0, 10).map(i => i.name), axisLabel: { color: '#b9d8ff', rotate: 40 } },
  yAxis: { type: 'value', axisLabel: baseTextStyle(), splitLine: { lineStyle: { color: 'rgba(80,160,255,.16)' } } },
  series: [{ type: 'bar', data: data.value.distribution.tag.slice(0, 10).map(i => i.value), barWidth: 16, itemStyle: { borderRadius: [8, 8, 0, 0] } }]
}))

onMounted(() => {
  updateClock()
  refresh()
  clock = setInterval(updateClock, 1000)
  timer = setInterval(refresh, 30000)
})

onBeforeUnmount(() => {
  clearInterval(clock)
  clearInterval(timer)
})
</script>

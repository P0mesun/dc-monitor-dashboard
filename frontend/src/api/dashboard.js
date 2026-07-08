import axios from 'axios'

export const fallbackData = {
  updatedAt: '暂无数据',
  overview: {
    totalHosts: 20,
    onlineHosts: 20,
    abnormalHosts: 2,
    alarmCount: 3,
    avgCpu: 48.6,
    avgMemory: 57.2,
    avgDisk: 62.3,
    healthScore: 83.5,
    sampleCount: 0
  },
  trends: {
    labels: ['00:00', '04:00', '08:00', '12:00', '16:00', '20:00'],
    cpu: [43, 52, 38, 68, 57, 49],
    disk: [55, 61, 59, 64, 72, 66]
  },
  distribution: {
    status: [{ name: '健康', value: 15 }, { name: '关注', value: 3 }, { name: '告警', value: 2 }],
    metricType: [{ name: 'pref', value: 20 }, { name: 'disk', value: 35 }],
    location: [{ name: 'A机房', value: 6 }, { name: 'B机房', value: 4 }, { name: 'C机房', value: 3 }, { name: 'D机房', value: 2 }, { name: 'E机房', value: 5 }],
    tag: []
  },
  rankings: {
    cpu: [{ name: 'server-001', hostid: 'host001', value: 82 }],
    disk: [{ name: 'server-016', hostid: 'host016', value: 88 }]
  },
  alarms: [{ level: '提示', host: 'ALL', name: '全局', message: '后端未启动，当前展示前端兜底数据' }]
}

export async function getDashboardData() {
  try {
    const { data } = await axios.get('/api/dashboard/all', { timeout: 5000 })
    return data?.data || fallbackData
  } catch (error) {
    return fallbackData
  }
}

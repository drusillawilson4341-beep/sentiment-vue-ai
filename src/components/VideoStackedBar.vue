<script setup>
import { ref, onMounted, watch } from 'vue'
import { Chart, BarController, BarElement, CategoryScale, LinearScale, Tooltip, Legend } from 'chart.js'
Chart.register(BarController, BarElement, CategoryScale, LinearScale, Tooltip, Legend)

const props = defineProps({
  labels: Array,
  posData: Array,
  neuData: Array,
  negData: Array,
})
const canvas = ref(null)
let chart = null

function build() {
  if (chart) chart.destroy()
  const truncated = (props.labels ?? []).map(l => l.length > 18 ? l.slice(0, 17) + '…' : l)
  chart = new Chart(canvas.value, {
    type: 'bar',
    data: {
      labels: truncated,
      datasets: [
        { label: '正面', data: props.posData, backgroundColor: 'rgba(34,197,94,.8)',  borderRadius: 4, stack: 'a' },
        { label: '中性', data: props.neuData, backgroundColor: 'rgba(148,163,184,.6)', borderRadius: 4, stack: 'a' },
        { label: '负面', data: props.negData, backgroundColor: 'rgba(239,68,68,.8)',  borderRadius: 4, stack: 'a' },
      ],
    },
    options: {
      plugins: { legend: { labels: { color: '#f1f5f9', font: { size: 12 } } } },
      scales: {
        x: { stacked: true, ticks: { color: '#94a3b8', maxRotation: 28, font: { size: 10 } }, grid: { color: '#334155' } },
        y: { stacked: true, ticks: { color: '#94a3b8' }, grid: { color: '#334155' } },
      },
    },
  })
}

onMounted(build)
watch(() => [props.labels, props.posData], build, { deep: true })
</script>

<template>
  <div class="ccard wide">
    <h3>各视频评论情感分布（Top 8）</h3>
    <canvas ref="canvas" />
  </div>
</template>

<style scoped>
.ccard { background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 18px; }
.wide { grid-column: 1 / -1; }
h3 { font-size: 13px; font-weight: 600; color: var(--muted); margin-bottom: 14px; }
canvas { max-height: 260px; }
</style>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { Chart, BarController, BarElement, CategoryScale, LinearScale, Tooltip } from 'chart.js'
Chart.register(BarController, BarElement, CategoryScale, LinearScale, Tooltip)

const props = defineProps({
  stats: { type: Array, default: () => [] },  // [{dim, label, color, count}]
})

const canvas = ref(null)
let chart = null

function build() {
  if (!props.stats.length) return
  if (chart) chart.destroy()

  const sorted = [...props.stats].sort((a, b) => b.count - a.count)
  chart = new Chart(canvas.value, {
    type: 'bar',
    data: {
      labels: sorted.map(s => s.label),
      datasets: [{
        label: '命中条数',
        data: sorted.map(s => s.count),
        backgroundColor: sorted.map(s => s.color + 'cc'),
        borderColor:     sorted.map(s => s.color),
        borderWidth: 1,
        borderRadius: 6,
      }],
    },
    options: {
      indexAxis: 'y',   // 横向柱状图，标签更好读
      plugins: { legend: { display: false } },
      scales: {
        x: { ticks: { color: '#94a3b8', precision: 0 }, grid: { color: '#334155' } },
        y: { ticks: { color: '#e2e8f0', font: { size: 12 } }, grid: { display: false } },
      },
    },
  })
}

onMounted(build)
watch(() => props.stats, build, { deep: true })
</script>

<template>
  <div class="ccard">
    <h3>负面评论维度分布</h3>
    <canvas ref="canvas" />
  </div>
</template>

<style scoped>
.ccard { background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 18px; }
h3 { font-size: 13px; font-weight: 600; color: var(--muted); margin-bottom: 14px; }
canvas { max-height: 240px; }
</style>

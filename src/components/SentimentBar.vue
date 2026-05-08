<script setup>
import { ref, onMounted, watch } from 'vue'
import { Chart, BarController, BarElement, CategoryScale, LinearScale, Tooltip } from 'chart.js'
Chart.register(BarController, BarElement, CategoryScale, LinearScale, Tooltip)

const props = defineProps({ pos: Number, neu: Number, neg: Number })
const canvas = ref(null)
let chart = null

function build() {
  if (chart) chart.destroy()
  chart = new Chart(canvas.value, {
    type: 'bar',
    data: {
      labels: ['正面', '中性', '负面'],
      datasets: [{
        label: '评论数',
        data: [props.pos, props.neu, props.neg],
        backgroundColor: ['rgba(34,197,94,.8)', 'rgba(148,163,184,.7)', 'rgba(239,68,68,.8)'],
        borderRadius: 8,
      }],
    },
    options: {
      plugins: { legend: { display: false } },
      scales: {
        x: { ticks: { color: '#94a3b8' }, grid: { color: '#334155' } },
        y: { ticks: { color: '#94a3b8' }, grid: { color: '#334155' } },
      },
    },
  })
}

onMounted(build)
watch(() => [props.pos, props.neu, props.neg], build)
</script>

<template>
  <div class="ccard">
    <h3>各倾向评论数对比</h3>
    <canvas ref="canvas" />
  </div>
</template>

<style scoped>
.ccard { background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 18px; }
h3 { font-size: 13px; font-weight: 600; color: var(--muted); margin-bottom: 14px; }
canvas { max-height: 260px; }
</style>

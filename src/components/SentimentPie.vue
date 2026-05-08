<script setup>
import { ref, onMounted, watch } from 'vue'
import { Chart, DoughnutController, ArcElement, Tooltip, Legend } from 'chart.js'
Chart.register(DoughnutController, ArcElement, Tooltip, Legend)

const props = defineProps({ pos: Number, neu: Number, neg: Number, total: Number })
const canvas = ref(null)
let chart = null

function build() {
  if (chart) chart.destroy()
  const t = props.total || 1
  chart = new Chart(canvas.value, {
    type: 'doughnut',
    data: {
      labels: ['正面', '中性', '负面'],
      datasets: [{
        data: [props.pos, props.neu, props.neg],
        backgroundColor: ['rgba(34,197,94,.85)', 'rgba(148,163,184,.85)', 'rgba(239,68,68,.85)'],
        borderColor: '#1e293b',
        borderWidth: 3,
        hoverOffset: 8,
      }],
    },
    options: {
      cutout: '62%',
      plugins: {
        legend: { labels: { color: '#f1f5f9', font: { size: 12 } } },
        tooltip: {
          callbacks: {
            label: ctx => ` ${ctx.label}: ${ctx.raw} 条 (${(ctx.raw / t * 100).toFixed(1)}%)`,
          },
        },
      },
    },
  })
}

onMounted(build)
watch(() => [props.pos, props.neu, props.neg], build)
</script>

<template>
  <div class="ccard">
    <h3>情感倾向占比</h3>
    <canvas ref="canvas" />
  </div>
</template>

<style scoped>
.ccard { background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 18px; }
h3 { font-size: 13px; font-weight: 600; color: var(--muted); margin-bottom: 14px; }
canvas { max-height: 260px; }
</style>

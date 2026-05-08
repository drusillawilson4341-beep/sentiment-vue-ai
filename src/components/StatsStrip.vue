<script setup>
const props = defineProps({
  total: Number,
  pos: Number,
  neu: Number,
  neg: Number,
})
const pct = (n) => props.total ? `${(n / props.total * 100).toFixed(1)}%` : '—'
</script>

<template>
  <div class="stats">
    <div class="scard">
      <div class="lbl">总评论数</div>
      <div class="val">{{ total }}</div>
      <div class="sub">2026-05-06 ~ 2026-05-07</div>
    </div>
    <div class="scard pos">
      <div class="lbl">✅ 正面评论</div>
      <div class="val">{{ pos }}</div>
      <div class="sub">{{ pct(pos) }}</div>
    </div>
    <div class="scard neu">
      <div class="lbl">⬜ 中性评论</div>
      <div class="val">{{ neu }}</div>
      <div class="sub">{{ pct(neu) }}</div>
    </div>
    <div class="scard neg">
      <div class="lbl">❌ 负面评论</div>
      <div class="val">{{ neg }}</div>
      <div class="sub">{{ pct(neg) }}</div>
    </div>
  </div>
</template>

<style scoped>
.stats {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 14px;
  margin-bottom: 20px;
}
.scard {
  background: var(--card);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 18px 22px;
}
.lbl { font-size: 11px; color: var(--muted); margin-bottom: 5px; }
.val { font-size: 30px; font-weight: 700; }
.sub { font-size: 12px; color: var(--muted); margin-top: 3px; }
.pos .val { color: var(--pos); }
.neu .val { color: var(--neu); }
.neg .val { color: var(--neg); }
</style>

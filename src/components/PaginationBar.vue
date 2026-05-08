<script setup>
import { computed } from 'vue'

const props = defineProps({
  page:     { type: Number, required: true },
  pageSize: { type: Number, required: true },
  total:    { type: Number, required: true },
})
const emit = defineEmits(['update:page', 'update:pageSize'])

const totalPages = computed(() => Math.max(1, Math.ceil(props.total / props.pageSize)))
const from       = computed(() => props.total === 0 ? 0 : (props.page - 1) * props.pageSize + 1)
const to         = computed(() => Math.min(props.page * props.pageSize, props.total))

// 显示的页码数组，最多 7 个槽位，用 null 代表省略号
const pageNums = computed(() => {
  const n = totalPages.value
  const p = props.page
  if (n <= 7) return Array.from({ length: n }, (_, i) => i + 1)

  const left  = Math.max(2, p - 1)
  const right = Math.min(n - 1, p + 1)
  const nums = [1]
  if (left > 2)      nums.push(null)       // 左省略号
  for (let i = left; i <= right; i++) nums.push(i)
  if (right < n - 1) nums.push(null)       // 右省略号
  nums.push(n)
  return nums
})

const pageSizes = [8, 15, 30]

function go(p) {
  if (p < 1 || p > totalPages.value) return
  emit('update:page', p)
}
</script>

<template>
  <div class="pager">
    <!-- 左：范围文字 + 每页条数 -->
    <div class="pager-left">
      <span class="range">
        第 {{ from }}–{{ to }} 条，共
        <strong>{{ total }}</strong> 条
      </span>
      <span class="sep" />
      <span class="size-label">每页</span>
      <button
        v-for="s in pageSizes" :key="s"
        class="size-btn"
        :class="{ active: pageSize === s }"
        @click="emit('update:pageSize', s); emit('update:page', 1)"
      >{{ s }}</button>
    </div>

    <!-- 右：翻页控件 -->
    <div class="pager-right">
      <button class="pg-btn" :disabled="page <= 1" @click="go(page - 1)">‹</button>

      <template v-for="(n, i) in pageNums" :key="i">
        <span v-if="n === null" class="ellipsis">…</span>
        <button
          v-else class="pg-btn num"
          :class="{ active: page === n }"
          @click="go(n)"
        >{{ n }}</button>
      </template>

      <button class="pg-btn" :disabled="page >= totalPages" @click="go(page + 1)">›</button>
    </div>
  </div>
</template>

<style scoped>
.pager {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 16px;
  padding-top: 14px;
  border-top: 1px solid var(--border);
}

/* 左侧 */
.pager-left {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
.range { font-size: 12px; color: var(--muted); }
.range strong { color: var(--text); }
.sep  { width: 1px; height: 14px; background: var(--border); }
.size-label { font-size: 12px; color: var(--muted); }
.size-btn {
  padding: 3px 10px;
  border-radius: 14px;
  border: 1px solid var(--border);
  background: transparent;
  color: var(--muted);
  font-size: 12px;
  cursor: pointer;
  font-family: inherit;
  transition: .15s;
}
.size-btn:hover { border-color: var(--accent); color: var(--text); }
.size-btn.active {
  background: rgba(99,102,241,.15);
  border-color: var(--accent);
  color: #a5b4fc;
}

/* 右侧 */
.pager-right { display: flex; align-items: center; gap: 4px; }
.pg-btn {
  min-width: 30px; height: 30px;
  padding: 0 6px;
  border-radius: 8px;
  border: 1px solid var(--border);
  background: transparent;
  color: var(--muted);
  font-size: 13px;
  cursor: pointer;
  font-family: inherit;
  transition: .15s;
  display: flex; align-items: center; justify-content: center;
}
.pg-btn:hover:not(:disabled) { border-color: var(--accent); color: var(--text); }
.pg-btn.active {
  background: var(--accent);
  border-color: var(--accent);
  color: #fff;
  font-weight: 600;
}
.pg-btn:disabled { opacity: .3; cursor: not-allowed; }
.ellipsis { font-size: 13px; color: var(--muted); padding: 0 4px; line-height: 30px; }
</style>

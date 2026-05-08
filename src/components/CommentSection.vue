<script setup>
import { ref, computed, watch, inject, nextTick } from 'vue'
import CommentCard   from './CommentCard.vue'
import PaginationBar from './PaginationBar.vue'

const props = defineProps({
  topLiked:    Array,
  samples:     Object,
  negComments: Array,
  negDimMeta:  Object,
})

const toast = inject('toast')

const tab      = ref('sample')
const filter   = ref('全部')
const dimFilter = ref('')      // 负面维度子过滤
const query    = ref('')
const page     = ref(1)
const pageSize = ref(8)
const listEl   = ref(null)

const tabs = [
  { key: 'sample', label: '情感样本' },
  { key: 'liked',  label: '高点赞排行' },
  { key: 'neg',    label: '❌ 负面详情' },
]
const filters = [
  { key: '全部', label: '全部', cls: '' },
  { key: '正面', label: '✅ 正面', cls: 'fp' },
  { key: '中性', label: '⬜ 中性', cls: 'fn' },
  { key: '负面', label: '❌ 负面', cls: 'fng' },
]

// 负面维度过滤选项（from dimMeta）
const dimOptions = computed(() =>
  Object.entries(props.negDimMeta ?? {}).map(([key, v]) => ({ key, ...v }))
)

// ── 全量列表 ──────────────────────────────────────────────
const allItems = computed(() => {
  let list = []

  if (tab.value === 'neg') {
    list = [...(props.negComments ?? [])]
    if (dimFilter.value) {
      list = list.filter(c => c.neg_dims?.includes(dimFilter.value))
    }
  } else if (tab.value === 'liked') {
    list = [...(props.topLiked ?? [])]
    if (filter.value !== '全部') list = list.filter(c => c.sentiment === filter.value)
  } else {
    const sents = filter.value === '全部' ? ['正面', '中性', '负面'] : [filter.value]
    sents.forEach(s => list.push(...(props.samples?.[s] ?? [])))
  }

  if (query.value) {
    const q = query.value.toLowerCase()
    list = list.filter(c =>
      (c.content     ?? '').toLowerCase().includes(q) ||
      (c.nickname    ?? '').toLowerCase().includes(q) ||
      (c.video_title ?? '').toLowerCase().includes(q)
    )
  }

  // 去重
  const seen = new Set()
  return list.filter(c => {
    const key = c.comment_id ?? Math.random()
    if (seen.has(key)) return false
    seen.add(key); return true
  })
})

const pageItems = computed(() => {
  const s = (page.value - 1) * pageSize.value
  return allItems.value.slice(s, s + pageSize.value)
})

// 切换时重置
watch([filter, dimFilter, query, tab, pageSize], () => { page.value = 1; scrollTop() })
watch(page, scrollTop)

function scrollTop() {
  nextTick(() => listEl.value?.scrollTo({ top: 0, behavior: 'smooth' }))
}

function switchTab(key) {
  tab.value     = key
  filter.value  = '全部'
  dimFilter.value = ''
  query.value   = ''
}

async function onCopyId(id) {
  await navigator.clipboard.writeText(id)
  toast(`评论 ID 已复制：${id}`)
}
</script>

<template>
  <div class="csec">

    <!-- Tab bar -->
    <div class="tabs">
      <button
        v-for="t in tabs" :key="t.key"
        class="tab" :class="{ active: tab === t.key }"
        @click="switchTab(t.key)"
      >{{ t.label }}</button>
    </div>

    <!-- Filter bar：sample/liked 用情感过滤，neg 用维度过滤 -->
    <div class="fbar">
      <template v-if="tab !== 'neg'">
        <button
          v-for="f in filters" :key="f.key"
          class="fbtn" :class="[f.cls, { active: filter === f.key }]"
          @click="filter = f.key"
        >{{ f.label }}</button>
      </template>

      <template v-else>
        <button
          class="fbtn" :class="{ active: dimFilter === '' }"
          @click="dimFilter = ''"
        >全部维度</button>
        <button
          v-for="d in dimOptions" :key="d.key"
          class="fbtn dim-fbtn"
          :class="{ active: dimFilter === d.key }"
          :style="dimFilter === d.key
            ? { borderColor: d.color, background: d.color+'22', color: d.color }
            : {}"
          @click="dimFilter = d.key"
        >{{ d.label }}</button>
      </template>

      <input
        v-model="query"
        class="search"
        placeholder="搜索评论内容、昵称或视频标题…"
      />
    </div>

    <!-- 列表 -->
    <div ref="listEl" class="clist">
      <TransitionGroup name="card" tag="div" class="card-group">
        <CommentCard
          v-for="(c, i) in pageItems"
          :key="(c.comment_id ?? '') + '_' + i"
          :comment="c"
          :dim-meta="negDimMeta"
          @copy-id="onCopyId"
        />
      </TransitionGroup>
      <div v-if="allItems.length === 0" class="empty">暂无匹配评论</div>
    </div>

    <PaginationBar
      v-if="allItems.length > 0"
      v-model:page="page"
      v-model:pageSize="pageSize"
      :total="allItems.length"
    />

  </div>
</template>

<style scoped>
.csec { background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 20px; }

.tabs { display: flex; border-bottom: 1px solid var(--border); margin-bottom: 16px; }
.tab {
  padding: 9px 18px; font-size: 13px; cursor: pointer;
  color: var(--muted); border: none; background: transparent;
  border-bottom: 2px solid transparent; margin-bottom: -1px;
  transition: .15s; font-family: inherit;
}
.tab.active { color: var(--text); border-bottom-color: var(--accent); }

.fbar { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; margin-bottom: 14px; }
.fbtn {
  padding: 5px 13px; border-radius: 20px;
  border: 1px solid var(--border); background: transparent;
  color: var(--muted); cursor: pointer; font-size: 12px;
  transition: .15s; font-family: inherit;
}
.fbtn:hover, .fbtn.active { color: var(--text); border-color: var(--accent); background: rgba(99,102,241,.1); }
.fbtn.fp.active  { border-color: var(--pos); background: rgba(34,197,94,.1);   color: var(--pos); }
.fbtn.fn.active  { border-color: var(--neu); background: rgba(148,163,184,.1); color: var(--neu); }
.fbtn.fng.active { border-color: var(--neg); background: rgba(239,68,68,.1);   color: var(--neg); }

.search {
  flex: 1; min-width: 180px; padding: 5px 14px; border-radius: 20px;
  border: 1px solid var(--border); background: var(--bg);
  color: var(--text); font-size: 12px; outline: none; font-family: inherit;
}
.search::placeholder { color: var(--muted); }

.clist { min-height: 200px; max-height: 72vh; overflow-y: auto; padding-right: 6px; }
.card-group { display: flex; flex-direction: column; gap: 12px; }
.empty { text-align: center; color: var(--muted); padding: 60px 0; font-size: 14px; }

.card-enter-active { transition: opacity .2s, transform .2s; }
.card-enter-from   { opacity: 0; transform: translateY(6px); }
</style>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'

// ── 单条判定状态 ──────────────────────────────────────────
const inputText   = ref('')
const judging     = ref(false)
const singleResult = ref(null)
const singleError = ref('')

// ── 全量任务状态 ──────────────────────────────────────────
const runState = ref({ running: false, progress: 0, total: 0, done: false, error: '' })
const batchResults = ref(null)
const backendOnline = ref(null)   // null=checking, true, false

let pollTimer = null

// ── API 健康检查 ──────────────────────────────────────────
async function checkHealth() {
  try {
    const r = await fetch('/api/ai/health')
    backendOnline.value = r.ok
  } catch {
    backendOnline.value = false
  }
}

// ── 单条判定 ──────────────────────────────────────────────
async function judgeOne() {
  if (!inputText.value.trim()) return
  judging.value    = true
  singleResult.value = null
  singleError.value  = ''
  try {
    const r = await fetch('/api/ai/judge', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text: inputText.value.trim(), product: '手动输入' }),
    })
    if (!r.ok) throw new Error(`HTTP ${r.status}`)
    singleResult.value = await r.json()
  } catch (e) {
    singleError.value = e.message
  } finally {
    judging.value = false
  }
}

// ── 全量分析 ──────────────────────────────────────────────
async function runAll() {
  runState.value = { running: true, progress: 0, total: 0, done: false, error: '' }
  batchResults.value = null
  try {
    await fetch('/api/ai/run-all', { method: 'POST' })
    startPolling()
  } catch (e) {
    runState.value = { ...runState.value, running: false, error: e.message }
  }
}

function startPolling() {
  clearInterval(pollTimer)
  pollTimer = setInterval(async () => {
    try {
      const r  = await fetch('/api/ai/run-all/status')
      const st = await r.json()
      runState.value = st
      if (!st.running) {
        clearInterval(pollTimer)
        if (st.done) await fetchResults()
      }
    } catch {}
  }, 1500)
}

async function fetchResults() {
  try {
    const r = await fetch('/api/ai/results')
    if (r.ok) batchResults.value = await r.json()
  } catch {}
}

// ── 计算属性 ──────────────────────────────────────────────
const progressPct = computed(() => {
  const { progress, total } = runState.value
  return total > 0 ? Math.round(progress / total * 100) : 0
})

const negativeOnly = computed(() =>
  (batchResults.value?.results ?? []).filter(r => r.is_negative)
)

const resultLabel = computed(() => singleResult.value?.label)
const resultColor = computed(() =>
  resultLabel.value === '差评' ? 'var(--neg)' : 'var(--pos)'
)
const confPct = computed(() =>
  singleResult.value ? Math.round(singleResult.value.confidence * 100) : 0
)

onMounted(() => { checkHealth(); fetchResults() })
onUnmounted(() => clearInterval(pollTimer))
</script>

<template>
  <div class="panel">
    <!-- 顶部：标题 + 后端状态 -->
    <div class="panel-head">
      <div class="head-title">
        <span class="icon">🤖</span>
        <div>
          <h2>AI 差评判定</h2>
          <p class="sub">规则预判 + DeepSeek 语义双引擎 · 基于 comment_2.json 参考数据</p>
        </div>
      </div>
      <div class="status-chip" :class="backendOnline === true ? 'online' : backendOnline === false ? 'offline' : 'checking'">
        <span class="dot" />
        {{ backendOnline === true ? '后端在线' : backendOnline === false ? '后端离线' : '检测中…' }}
      </div>
    </div>

    <div class="body">

      <!-- ── 左列：单条判定 ── -->
      <div class="col-single">
        <div class="sec-title">单条评论判定</div>

        <textarea
          v-model="inputText"
          class="txa"
          placeholder="粘贴一条评论文本，点击「判定」…"
          rows="5"
        />

        <button
          class="btn-primary"
          :disabled="judging || !inputText.trim() || backendOnline === false"
          @click="judgeOne"
        >{{ judging ? '判定中…' : '▶ 判定' }}</button>

        <!-- 结果卡 -->
        <div v-if="singleResult" class="result-card" :style="{ borderColor: resultColor }">
          <div class="result-label" :style="{ color: resultColor }">
            {{ resultLabel === '差评' ? '❌' : '✅' }} {{ resultLabel }}
          </div>

          <!-- 置信度条 -->
          <div class="conf-row">
            <span class="conf-txt">置信度</span>
            <div class="conf-bar">
              <div class="conf-fill"
                :style="{ width: confPct + '%', background: resultColor }" />
            </div>
            <span class="conf-pct">{{ confPct }}%</span>
          </div>

          <div class="result-meta">
            <span class="tag">来源: {{ singleResult.source }}</span>
          </div>

          <ul v-if="singleResult.reasons?.length" class="reasons">
            <li v-for="(r, i) in singleResult.reasons" :key="i">{{ r }}</li>
          </ul>
        </div>

        <div v-if="singleError" class="err-msg">⚠ {{ singleError }}</div>
      </div>

      <!-- ── 右列：全量分析 ── -->
      <div class="col-batch">
        <div class="sec-title">全量分析（comment_2.json · 99 条）</div>

        <!-- 进度条 -->
        <div v-if="runState.running" class="progress-wrap">
          <div class="progress-bar">
            <div class="progress-fill" :style="{ width: progressPct + '%' }" />
          </div>
          <span class="prog-txt">{{ runState.progress }} / {{ runState.total }} （{{ progressPct }}%）</span>
        </div>

        <div class="btn-row">
          <button
            class="btn-primary"
            :disabled="runState.running || backendOnline === false"
            @click="runAll"
          >{{ runState.running ? '分析中…' : '▶ 运行全量分析' }}</button>

          <button
            v-if="!runState.running"
            class="btn-ghost"
            @click="fetchResults"
          >↻ 刷新结果</button>
        </div>

        <div v-if="runState.error" class="err-msg">⚠ {{ runState.error }}</div>

        <!-- 汇总卡 -->
        <div v-if="batchResults" class="summary-strip">
          <div class="scard total">
            <div class="slbl">总评论</div>
            <div class="sval">{{ batchResults.summary.total }}</div>
          </div>
          <div class="scard neg">
            <div class="slbl">❌ 差评</div>
            <div class="sval">{{ batchResults.summary['差评'] }}</div>
          </div>
          <div class="scard pos">
            <div class="slbl">✅ 非差评</div>
            <div class="sval">{{ batchResults.summary['非差评'] }}</div>
          </div>
          <div class="scard time">
            <div class="slbl">耗时</div>
            <div class="sval sm">{{ batchResults.summary.time_taken }}</div>
          </div>
        </div>

        <!-- 差评列表 -->
        <div v-if="negativeOnly.length" class="neg-list">
          <div class="neg-list-head">差评明细（{{ negativeOnly.length }} 条）</div>
          <div class="neg-items">
            <div v-for="(item, i) in negativeOnly" :key="i" class="neg-item">
              <div class="ni-meta">
                <span class="ni-user">{{ item.user }}</span>
                <span class="ni-product">{{ item.product }}</span>
                <span class="ni-conf">{{ Math.round(item.confidence * 100) }}%</span>
                <span class="ni-src tag">{{ item.source }}</span>
              </div>
              <p class="ni-text">{{ item.text }}</p>
              <ul v-if="item.reasons?.length" class="ni-reasons">
                <li v-for="(r, ri) in item.reasons.slice(0, 2)" :key="ri">{{ r }}</li>
              </ul>
            </div>
          </div>
        </div>

        <div v-else-if="batchResults && negativeOnly.length === 0" class="empty">
          差评检测完成，未发现差评
        </div>
      </div>

    </div>
  </div>
</template>

<style scoped>
.panel {
  background: var(--card);
  border: 1px solid var(--border);
  border-radius: 12px;
  overflow: hidden;
  margin-top: 20px;
}

/* 顶部 */
.panel-head {
  display: flex; align-items: center; justify-content: space-between;
  padding: 16px 20px;
  border-bottom: 1px solid var(--border);
  background: rgba(99,102,241,.06);
  gap: 12px; flex-wrap: wrap;
}
.head-title { display: flex; align-items: center; gap: 12px; }
.icon { font-size: 24px; }
h2 { font-size: 16px; font-weight: 700; }
.sub { font-size: 11px; color: var(--muted); margin-top: 1px; }

.status-chip {
  display: flex; align-items: center; gap: 6px;
  font-size: 11px; padding: 4px 12px; border-radius: 20px;
  border: 1px solid; font-weight: 500;
}
.status-chip.online  { border-color: var(--pos); color: var(--pos); }
.status-chip.offline { border-color: var(--neg); color: var(--neg); }
.status-chip.checking{ border-color: var(--neu); color: var(--neu); }
.dot {
  width: 6px; height: 6px; border-radius: 50%;
  background: currentColor;
  animation: pulse 1.5s infinite;
}
@keyframes pulse { 0%,100%{opacity:1} 50%{opacity:.3} }

/* Body：两列 */
.body {
  display: grid;
  grid-template-columns: 1fr 1.5fr;
  gap: 0;
}
.col-single, .col-batch {
  padding: 20px;
}
.col-single { border-right: 1px solid var(--border); }

.sec-title {
  font-size: 12px; font-weight: 600;
  color: var(--muted); margin-bottom: 12px;
  letter-spacing: .3px; text-transform: uppercase;
}

/* 输入框 */
.txa {
  width: 100%; padding: 10px 12px;
  border-radius: 8px; border: 1px solid var(--border);
  background: var(--bg); color: var(--text);
  font-size: 13px; font-family: inherit;
  resize: vertical; outline: none; line-height: 1.6;
  margin-bottom: 10px;
}
.txa:focus { border-color: var(--accent); }

/* 按钮 */
.btn-primary {
  padding: 7px 18px; border-radius: 8px;
  background: var(--accent); border: none;
  color: #fff; font-size: 13px; font-weight: 600;
  cursor: pointer; transition: .15s; font-family: inherit;
}
.btn-primary:hover:not(:disabled) { background: #4f46e5; }
.btn-primary:disabled { opacity: .4; cursor: not-allowed; }

.btn-ghost {
  padding: 7px 14px; border-radius: 8px;
  background: transparent; border: 1px solid var(--border);
  color: var(--muted); font-size: 13px;
  cursor: pointer; transition: .15s; font-family: inherit;
}
.btn-ghost:hover { border-color: var(--accent); color: var(--text); }

.btn-row { display: flex; gap: 8px; margin-bottom: 14px; }

/* 单条结果 */
.result-card {
  margin-top: 14px; border: 2px solid;
  border-radius: 10px; padding: 14px;
}
.result-label { font-size: 20px; font-weight: 700; margin-bottom: 10px; }

.conf-row { display: flex; align-items: center; gap: 8px; margin-bottom: 8px; }
.conf-txt { font-size: 11px; color: var(--muted); width: 44px; flex-shrink: 0; }
.conf-bar { flex: 1; height: 6px; background: var(--border); border-radius: 3px; overflow: hidden; }
.conf-fill { height: 100%; border-radius: 3px; transition: width .4s; }
.conf-pct { font-size: 11px; color: var(--muted); width: 32px; text-align: right; }

.result-meta { margin-bottom: 8px; }
.tag {
  font-size: 10px; padding: 2px 8px; border-radius: 10px;
  border: 1px solid var(--border); color: var(--muted);
}
.reasons { padding-left: 16px; font-size: 12px; color: var(--muted); line-height: 1.7; }
.err-msg { margin-top: 10px; font-size: 12px; color: var(--neg); }

/* 进度条 */
.progress-wrap { margin-bottom: 12px; }
.progress-bar { height: 6px; background: var(--border); border-radius: 3px; overflow: hidden; margin-bottom: 4px; }
.progress-fill { height: 100%; background: var(--accent); border-radius: 3px; transition: width .3s; }
.prog-txt { font-size: 11px; color: var(--muted); }

/* 汇总 */
.summary-strip {
  display: grid; grid-template-columns: repeat(4, 1fr);
  gap: 10px; margin-bottom: 16px;
}
.scard {
  background: var(--bg); border: 1px solid var(--border);
  border-radius: 8px; padding: 10px 14px;
}
.slbl { font-size: 10px; color: var(--muted); margin-bottom: 3px; }
.sval { font-size: 22px; font-weight: 700; }
.sval.sm { font-size: 15px; }
.scard.neg .sval { color: var(--neg); }
.scard.pos .sval { color: var(--pos); }

/* 差评列表 */
.neg-list-head {
  font-size: 12px; font-weight: 600; color: var(--muted);
  margin-bottom: 10px;
}
.neg-items {
  display: flex; flex-direction: column; gap: 10px;
  max-height: 420px; overflow-y: auto; padding-right: 4px;
}
.neg-item {
  background: rgba(239,68,68,.07);
  border: 1px solid rgba(239,68,68,.2);
  border-radius: 8px; padding: 11px 13px;
}
.ni-meta {
  display: flex; align-items: center; gap: 6px;
  flex-wrap: wrap; margin-bottom: 5px;
}
.ni-user   { font-size: 12px; font-weight: 600; }
.ni-product{ font-size: 10px; color: var(--muted); }
.ni-conf   { font-size: 10px; color: var(--neg); margin-left: auto; }
.ni-src    { flex-shrink: 0; }
.ni-text   { font-size: 13px; line-height: 1.65; word-break: break-all; margin-bottom: 5px; }
.ni-reasons{ padding-left: 14px; font-size: 11px; color: var(--muted); line-height: 1.6; }

.empty { text-align: center; color: var(--muted); padding: 32px; font-size: 13px; }

@media (max-width: 900px) {
  .body { grid-template-columns: 1fr; }
  .col-single { border-right: none; border-bottom: 1px solid var(--border); }
  .summary-strip { grid-template-columns: repeat(2, 1fr); }
}
</style>

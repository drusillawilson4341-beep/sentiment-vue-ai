<script setup>
import { provide } from 'vue'
import { useSentimentData } from './composables/useSentimentData.js'
import { useToast } from './composables/useToast.js'

import AppHeader         from './components/AppHeader.vue'
import StatsStrip        from './components/StatsStrip.vue'
import SentimentPie      from './components/SentimentPie.vue'
import SentimentBar      from './components/SentimentBar.vue'
import VideoStackedBar   from './components/VideoStackedBar.vue'
import NegCategoryChart  from './components/NegCategoryChart.vue'
import CommentSection    from './components/CommentSection.vue'
import AiJudgePanel     from './components/AiJudgePanel.vue'
import ToastNotification from './components/ToastNotification.vue'

const {
  loading, error,
  total, pos, neu, neg,
  vidLabels, vidPos, vidNeu, vidNeg,
  topLiked, samples,
  negDimStats, negComments, negDimMeta,
} = useSentimentData()

const { show: toast } = useToast()
provide('toast', toast)
</script>

<template>
  <AppHeader />

  <main class="wrap">
    <div v-if="loading" class="state">数据加载中…</div>
    <div v-else-if="error" class="state err">加载失败：{{ error }}</div>

    <template v-else>
      <StatsStrip :total :pos :neu :neg />

      <div class="charts">
        <SentimentPie      :pos :neu :neg :total />
        <SentimentBar      :pos :neu :neg />
        <VideoStackedBar   :labels="vidLabels" :pos-data="vidPos" :neu-data="vidNeu" :neg-data="vidNeg" />
        <NegCategoryChart  :stats="negDimStats" />
      </div>

      <CommentSection
        :top-liked="topLiked"
        :samples
        :neg-comments="negComments"
        :neg-dim-meta="negDimMeta"
      />

      <AiJudgePanel />
    </template>
  </main>

  <ToastNotification />
</template>

<style scoped>
.wrap { max-width: 1300px; margin: 0 auto; padding: 24px 24px 64px; }
.state { text-align: center; padding: 80px; color: var(--muted); font-size: 15px; }
.state.err { color: var(--neg); }

.charts {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 14px;
  margin-bottom: 20px;
}
/* 第3、4个图表各占全宽 */
.charts > :nth-child(3),
.charts > :nth-child(4) { grid-column: 1 / -1; }
</style>

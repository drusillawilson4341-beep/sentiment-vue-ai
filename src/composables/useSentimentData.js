import { ref, computed } from 'vue'

export function useSentimentData() {
  const raw = ref(null)
  const loading = ref(true)
  const error = ref(null)

  fetch('/sentiment_data.json')
    .then(r => r.json())
    .then(d => { raw.value = d })
    .catch(e => { error.value = e.message })
    .finally(() => { loading.value = false })

  const total        = computed(() => raw.value?.total ?? 0)
  const sentCounts   = computed(() => raw.value?.sent_counts ?? {})
  const pos          = computed(() => sentCounts.value['正面'] ?? 0)
  const neu          = computed(() => sentCounts.value['中性'] ?? 0)
  const neg          = computed(() => sentCounts.value['负面'] ?? 0)
  const vidLabels    = computed(() => raw.value?.vid_labels ?? [])
  const vidPos       = computed(() => raw.value?.vid_pos ?? [])
  const vidNeu       = computed(() => raw.value?.vid_neu ?? [])
  const vidNeg       = computed(() => raw.value?.vid_neg ?? [])
  const topLiked     = computed(() => raw.value?.top_liked ?? [])
  const samples      = computed(() => raw.value?.samples ?? { 正面: [], 中性: [], 负面: [] })
  const negDimStats  = computed(() => raw.value?.neg_dim_stats ?? [])
  const negComments  = computed(() => raw.value?.neg_comments ?? [])
  const negDimMeta   = computed(() => raw.value?.neg_dim_meta ?? {})

  return { loading, error, total, pos, neu, neg, vidLabels, vidPos, vidNeu, vidNeg, topLiked, samples, negDimStats, negComments, negDimMeta }
}

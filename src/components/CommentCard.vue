<script setup>
const props = defineProps({ comment: Object, dimMeta: { type: Object, default: () => ({}) } })
const emit = defineEmits(['copy-id'])

const BILI_SVG = `<svg viewBox="0 0 24 24" fill="#00aeec" class="bili-icon"><path d="M17.813 4.653h.854c1.51.054 2.769.578 3.773 1.574 1.004.995 1.524 2.249 1.56 3.76v7.36c-.036 1.51-.556 2.769-1.56 3.773s-2.262 1.524-3.773 1.56H5.333c-1.51-.036-2.769-.556-3.773-1.56S.036 18.858 0 17.347v-7.36c.036-1.511.556-2.765 1.56-3.76 1.004-.996 2.262-1.52 3.773-1.574h.774l-1.174-1.12a1.234 1.234 0 0 1-.373-.906c0-.356.124-.658.373-.907l.027-.027c.267-.249.573-.373.92-.373.347 0 .653.124.92.373L9.653 4.44c.071.071.134.142.187.213h4.267a.836.836 0 0 1 .16-.213l2.853-2.747c.267-.249.573-.373.92-.373.347 0 .662.151.929.4.267.249.391.551.391.907 0 .355-.124.657-.373.906zM5.333 7.24c-.746.018-1.373.276-1.88.773-.506.498-.769 1.13-.786 1.894v7.52c.017.764.28 1.395.786 1.893.507.498 1.134.756 1.88.773h13.334c.746-.017 1.373-.275 1.88-.773.506-.498.769-1.129.786-1.893v-7.52c-.017-.765-.28-1.396-.786-1.894-.507-.497-1.134-.755-1.88-.773zM8 11.107c.373 0 .684.124.933.373.25.249.383.569.4.96v1.173c-.017.391-.15.711-.4.96-.249.25-.56.374-.933.374s-.684-.125-.933-.374c-.25-.249-.383-.569-.4-.96V12.44c0-.373.129-.689.386-.947.258-.257.574-.386.947-.386zm8 0c.373 0 .684.124.933.373.25.249.383.569.4.96v1.173c-.017.391-.15.711-.4.96-.249.25-.56.374-.933.374s-.684-.125-.933-.374c-.25-.249-.383-.569-.4-.96V12.44c.017-.391.15-.711.4-.96.249-.249.56-.373.933-.373z"/></svg>`

const firstChar = (str) => (str || '匿名').slice(0, 1).toUpperCase()

// 获取维度的颜色
const dimColor = (dim) => props.dimMeta[dim]?.color ?? '#94a3b8'
const dimLabel = (dim) => props.dimMeta[dim]?.label ?? dim
</script>

<template>
  <div class="cc" :class="comment.sentiment">
    <!-- 主体：头像 + 内容 -->
    <div class="cc-body">
      <div class="ava" :class="comment.sentiment">{{ firstChar(comment.nickname) }}</div>
      <div class="cc-main">
        <div class="cc-meta">
          <span class="nick">{{ comment.nickname || '匿名' }}</span>
          <span class="badge" :class="comment.sentiment">{{ comment.sentiment }}</span>
          <span v-if="comment.is_reply" class="reply-tag">↩ 回复</span>
          <span class="likes">👍 {{ comment.like_count || 0 }}</span>
        </div>
        <p class="cc-text">{{ comment.content }}</p>
        <!-- 负面维度标签 -->
        <div v-if="comment.neg_dims?.length" class="dim-tags">
          <span
            v-for="dim in comment.neg_dims" :key="dim"
            class="dim-tag"
            :style="{ borderColor: dimColor(dim)+'99', color: dimColor(dim), background: dimColor(dim)+'18' }"
          >{{ dimLabel(dim) }}</span>
        </div>
      </div>
    </div>

    <!-- 页脚：视频标题行 + 按钮行 -->
    <div class="cc-footer">
      <!-- 第一行：B站图标 + 视频标题 + 关键词 -->
      <div class="vid-info">
        <span v-html="BILI_SVG" class="icon-wrap" />
        <span
          class="vid-title"
          :title="comment.video_title || `视频 av${comment.video_id}`"
        >{{ comment.video_title || `视频 av${comment.video_id}` }}</span>
        <span v-if="comment.source_keyword" class="vid-kw">{{ comment.source_keyword }}</span>
      </div>

      <!-- 第二行：跳转按钮 -->
      <div class="jump-btns">
        <a
          v-if="comment.comment_url"
          :href="comment.comment_url"
          target="_blank" rel="noopener"
          class="jbtn jbtn-primary"
        >↗ 跳转评论</a>
        <a
          v-if="comment.parent_url"
          :href="comment.parent_url"
          target="_blank" rel="noopener"
          class="jbtn jbtn-ghost"
        >↩ 查看父评论</a>
        <button
          v-if="comment.comment_id"
          class="jbtn jbtn-copy"
          @click="emit('copy-id', comment.comment_id)"
        >📋 复制 ID</button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.cc {
  border-radius: 12px;
  border: 1px solid transparent;
  overflow: hidden;
  transition: transform .18s, border-color .18s, box-shadow .18s;
}
.cc:hover { transform: translateY(-1px); box-shadow: 0 4px 16px rgba(0,0,0,.28); border-color: rgba(255,255,255,.13); }
.cc.正面 { background: var(--pos-bg); border-color: rgba(34,197,94,.2); }
.cc.中性 { background: var(--neu-bg); border-color: rgba(148,163,184,.15); }
.cc.负面 { background: var(--neg-bg); border-color: rgba(239,68,68,.2); }

/* body */
.cc-body { padding: 14px 16px 12px; display: flex; gap: 11px; }
.ava {
  width: 32px; height: 32px; border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-size: 13px; font-weight: 700; flex-shrink: 0; margin-top: 1px;
}
.ava.正面 { background: #dcfce7; color: #166534; }
.ava.中性 { background: #e2e8f0; color: #475569; }
.ava.负面 { background: #fee2e2; color: #991b1b; }

.cc-main { flex: 1; min-width: 0; }
.cc-meta { display: flex; align-items: center; gap: 6px; margin-bottom: 6px; flex-wrap: wrap; }
.nick { font-size: 12px; font-weight: 600; }
.badge { font-size: 10px; padding: 1px 8px; border-radius: 20px; font-weight: 600; }
.badge.正面 { background: #dcfce7; color: #166534; }
.badge.中性 { background: #e2e8f0; color: #475569; }
.badge.负面 { background: #fee2e2; color: #991b1b; }
.reply-tag { font-size: 10px; color: var(--muted); padding: 1px 7px; border-radius: 20px; border: 1px solid var(--border); }
.likes { font-size: 11px; color: var(--muted); margin-left: auto; }
.cc-text { font-size: 13px; line-height: 1.7; word-break: break-all; }
.dim-tags { display: flex; flex-wrap: wrap; gap: 5px; margin-top: 7px; }
.dim-tag {
  font-size: 10px; padding: 2px 8px; border-radius: 12px;
  border: 1px solid; font-weight: 500; white-space: nowrap;
}

/* footer */
.cc-footer {
  border-top: 1px solid rgba(255,255,255,.06);
  padding: 9px 16px 10px;
  display: flex; flex-direction: column; gap: 8px;
  background: rgba(0,0,0,.14);
}
.vid-info { display: flex; align-items: flex-start; gap: 7px; flex-wrap: wrap; }
.icon-wrap { flex-shrink: 0; margin-top: 2px; }
:deep(.bili-icon) { width: 15px; height: 15px; opacity: .65; display: block; }
.vid-title {
  font-size: 12px; color: #cbd5e1; line-height: 1.55; flex: 1; min-width: 0;
  display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical;
  overflow: hidden; word-break: break-all;
}
.vid-kw {
  font-size: 10px; color: var(--accent);
  background: rgba(99,102,241,.12);
  padding: 2px 8px; border-radius: 10px;
  flex-shrink: 0; align-self: flex-start; margin-top: 1px;
}
.jump-btns { display: flex; gap: 6px; flex-wrap: wrap; justify-content: flex-end; }
.jbtn {
  display: inline-flex; align-items: center; gap: 4px;
  font-size: 11px; padding: 4px 11px; border-radius: 16px;
  border: 1px solid; cursor: pointer; text-decoration: none;
  transition: .15s; white-space: nowrap; font-family: inherit;
}
.jbtn-primary { background: rgba(99,102,241,.15); border-color: rgba(99,102,241,.4); color: #a5b4fc; }
.jbtn-primary:hover { background: rgba(99,102,241,.3); border-color: #6366f1; }
.jbtn-ghost { background: transparent; border-color: var(--border); color: var(--muted); }
.jbtn-ghost:hover { border-color: var(--neu); color: var(--text); }
.jbtn-copy { background: transparent; border-color: var(--border); color: var(--muted); }
.jbtn-copy:hover { border-color: var(--pos); color: var(--pos); }
</style>

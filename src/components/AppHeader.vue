<script setup>
const now = new Date().toLocaleString('zh-CN')
</script>

<template>
  <header>
    <div class="logo">📊</div>
    <div class="title-block">
      <h1>Bili 评论情感倾向分析</h1>
      <p class="sub">千里江山图 · 点击评论底部按钮可直达 Bilibili 评论位置</p>
    </div>
    <div class="spacer" />
    <span class="pill">{{ now }}</span>
  </header>
</template>

<style scoped>
header {
  padding: 18px 32px;
  border-bottom: 1px solid var(--border);
  display: flex;
  align-items: center;
  gap: 14px;
  position: sticky;
  top: 0;
  background: var(--bg);
  z-index: 100;
}
.logo {
  width: 38px; height: 38px;
  border-radius: 10px;
  background: linear-gradient(135deg, #6366f1, #8b5cf6);
  display: flex; align-items: center; justify-content: center;
  font-size: 20px; flex-shrink: 0;
}
h1 { font-size: 18px; font-weight: 700; }
.sub { font-size: 12px; color: var(--muted); margin-top: 1px; }
.spacer { flex: 1; }
.pill {
  font-size: 11px; padding: 3px 10px;
  border-radius: 20px; border: 1px solid var(--border); color: var(--muted);
  white-space: nowrap;
}
</style>

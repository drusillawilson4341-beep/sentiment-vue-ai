<script setup>
import { useToast } from '../composables/useToast.js'
const { message, visible } = useToast()
</script>

<template>
  <Transition name="toast">
    <div v-if="visible" class="toast">{{ message }}</div>
  </Transition>
</template>

<style scoped>
.toast {
  position: fixed; bottom: 28px; right: 28px;
  background: #334155; color: var(--text);
  padding: 10px 18px; border-radius: 10px;
  font-size: 13px; z-index: 999;
  box-shadow: 0 4px 20px rgba(0,0,0,.4);
}
.toast-enter-active, .toast-leave-active { transition: opacity .25s, transform .25s; }
.toast-enter-from, .toast-leave-to { opacity: 0; transform: translateY(8px); }
</style>

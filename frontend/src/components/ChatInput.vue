<script setup>
import { ref, watch } from 'vue'

const props = defineProps({
  disabled: {
    type: Boolean,
    default: false
  },
  sending: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['send'])

const message = ref('')
const textareaRef = ref(null)

function handleSubmit() {
  const trimmed = message.value.trim()
  if (trimmed && !props.disabled && !props.sending) {
    emit('send', trimmed)
    message.value = ''
    if (textareaRef.value) {
      textareaRef.value.style.height = 'auto'
    }
  }
}

function handleKeydown(e) {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault()
    handleSubmit()
  }
}

function autoResize(e) {
  const textarea = e.target
  textarea.style.height = 'auto'
  textarea.style.height = Math.min(textarea.scrollHeight, 200) + 'px'
}
</script>

<template>
  <div class="border-t border-gray-200 bg-white p-4">
    <div class="max-w-4xl mx-auto">
      <div class="flex gap-3 items-end">
        <div class="flex-1 relative">
          <textarea
            ref="textareaRef"
            v-model="message"
            @keydown="handleKeydown"
            @input="autoResize"
            :disabled="disabled || sending"
            placeholder="Digite sua pergunta sobre os documentos..."
            rows="1"
            class="w-full resize-none rounded-xl border border-gray-300 px-4 py-3 pr-12 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent disabled:bg-gray-100 disabled:cursor-not-allowed"
          />
        </div>

        <button
          @click="handleSubmit"
          :disabled="!message.trim() || disabled || sending"
          class="flex-shrink-0 w-12 h-12 flex items-center justify-center rounded-xl bg-primary-600 text-white hover:bg-primary-700 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors"
        >
          <svg v-if="!sending" class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
              d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
          </svg>
          <div v-else class="flex gap-1">
            <span class="loading-dot w-1.5 h-1.5 bg-white rounded-full"></span>
            <span class="loading-dot w-1.5 h-1.5 bg-white rounded-full"></span>
            <span class="loading-dot w-1.5 h-1.5 bg-white rounded-full"></span>
          </div>
        </button>
      </div>

      <p v-if="disabled" class="mt-2 text-sm text-amber-600 text-center">
        Faça o upload de documentos para começar a conversar
      </p>
    </div>
  </div>
</template>

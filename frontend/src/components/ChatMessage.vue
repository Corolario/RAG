<script setup>
import { ref } from 'vue'

const props = defineProps({
  message: {
    type: Object,
    required: true
  }
})

const showSources = ref(false)

function formatContent(content) {
  // Basic markdown-like formatting
  return content
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.*?)\*/g, '<em>$1</em>')
    .replace(/`(.*?)`/g, '<code>$1</code>')
    .replace(/\n/g, '<br>')
}
</script>

<template>
  <div
    class="flex gap-4 py-6 px-4"
    :class="message.role === 'user' ? 'bg-white' : 'bg-gray-50'"
  >
    <!-- Avatar -->
    <div
      class="w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0"
      :class="message.role === 'user' ? 'bg-primary-600' : 'bg-green-600'"
    >
      <svg v-if="message.role === 'user'" class="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
          d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
      </svg>
      <svg v-else class="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
          d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
      </svg>
    </div>

    <!-- Content -->
    <div class="flex-1 min-w-0">
      <div class="flex items-center gap-2 mb-1">
        <span class="font-medium text-gray-900">
          {{ message.role === 'user' ? 'Você' : 'Assistente' }}
        </span>
        <span v-if="message.model_used" class="text-xs text-gray-400">
          via {{ message.model_used.split('/').pop() }}
        </span>
      </div>

      <div
        class="message-content text-gray-700"
        v-html="formatContent(message.content)"
      />

      <!-- Sources -->
      <div v-if="message.sources?.length" class="mt-4">
        <button
          @click="showSources = !showSources"
          class="flex items-center gap-1 text-sm text-primary-600 hover:text-primary-700"
        >
          <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
              d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
          </svg>
          {{ showSources ? 'Ocultar' : 'Ver' }} fontes ({{ message.sources.length }})
          <svg
            class="w-4 h-4 transition-transform"
            :class="{ 'rotate-180': showSources }"
            fill="none" stroke="currentColor" viewBox="0 0 24 24"
          >
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
          </svg>
        </button>

        <div v-if="showSources" class="mt-3 space-y-2">
          <div
            v-for="(source, index) in message.sources"
            :key="index"
            class="bg-white border border-gray-200 rounded-lg p-3 text-sm"
          >
            <div class="flex items-center gap-2 mb-2">
              <svg class="w-4 h-4 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
              </svg>
              <span class="font-medium text-gray-900">{{ source.document_name }}</span>
              <span v-if="source.page_number" class="text-gray-500">
                • Página {{ source.page_number }}
              </span>
              <span class="ml-auto text-xs text-gray-400">
                {{ (source.relevance_score * 100).toFixed(0) }}% relevante
              </span>
            </div>
            <p class="text-gray-600 text-xs leading-relaxed">
              {{ source.content_snippet }}
            </p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

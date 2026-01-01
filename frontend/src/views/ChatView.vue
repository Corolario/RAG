<script setup>
import { ref, onMounted, watch, nextTick } from 'vue'
import { useRoute } from 'vue-router'
import { useConversationsStore } from '@/stores/conversations'
import { useDocumentsStore } from '@/stores/documents'
import ChatMessage from '@/components/ChatMessage.vue'
import ChatInput from '@/components/ChatInput.vue'

const route = useRoute()
const conversationsStore = useConversationsStore()
const documentsStore = useDocumentsStore()

const messagesContainer = ref(null)

onMounted(async () => {
  await documentsStore.fetchDocuments()

  if (route.params.id) {
    await conversationsStore.loadConversation(Number(route.params.id))
  }
})

watch(() => route.params.id, async (newId) => {
  if (newId) {
    await conversationsStore.loadConversation(Number(newId))
  } else {
    conversationsStore.startNewConversation()
  }
})

watch(() => conversationsStore.messages.length, () => {
  nextTick(() => {
    if (messagesContainer.value) {
      messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
    }
  })
})

async function handleSend(message) {
  try {
    await conversationsStore.sendMessage(message)
  } catch (error) {
    console.error('Error sending message:', error)
  }
}
</script>

<template>
  <div class="flex-1 flex flex-col overflow-hidden">
    <!-- Header -->
    <header class="bg-white border-b border-gray-200 px-6 py-4">
      <h2 class="text-lg font-semibold text-gray-900">
        {{ conversationsStore.currentConversation?.title || 'Nova Conversa' }}
      </h2>
      <p class="text-sm text-gray-500">
        {{ documentsStore.completedDocuments.length }} documento(s) carregado(s)
      </p>
    </header>

    <!-- Messages Area -->
    <div
      ref="messagesContainer"
      class="flex-1 overflow-y-auto"
    >
      <!-- Empty State -->
      <div
        v-if="!conversationsStore.messages.length"
        class="h-full flex flex-col items-center justify-center text-center px-4"
      >
        <div class="w-16 h-16 bg-primary-100 rounded-full flex items-center justify-center mb-4">
          <svg class="w-8 h-8 text-primary-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
              d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
          </svg>
        </div>
        <h3 class="text-xl font-semibold text-gray-900 mb-2">
          Olá! Como posso ajudar?
        </h3>
        <p class="text-gray-500 max-w-md">
          Faça perguntas sobre os documentos carregados e receba respostas baseadas no conteúdo deles.
        </p>

        <div v-if="!documentsStore.hasDocuments" class="mt-6 p-4 bg-amber-50 rounded-lg">
          <p class="text-amber-700">
            Você ainda não carregou nenhum documento.
            <router-link to="/documents" class="font-medium underline">
              Clique aqui para fazer upload
            </router-link>
          </p>
        </div>
      </div>

      <!-- Messages -->
      <div v-else class="max-w-4xl mx-auto">
        <ChatMessage
          v-for="(msg, index) in conversationsStore.messages"
          :key="index"
          :message="msg"
        />

        <!-- Loading indicator -->
        <div v-if="conversationsStore.sending" class="flex gap-4 py-6 px-4 bg-gray-50">
          <div class="w-8 h-8 rounded-full bg-green-600 flex items-center justify-center">
            <svg class="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
            </svg>
          </div>
          <div class="flex items-center gap-1">
            <span class="loading-dot w-2 h-2 bg-gray-400 rounded-full"></span>
            <span class="loading-dot w-2 h-2 bg-gray-400 rounded-full"></span>
            <span class="loading-dot w-2 h-2 bg-gray-400 rounded-full"></span>
          </div>
        </div>
      </div>
    </div>

    <!-- Error Alert -->
    <div
      v-if="conversationsStore.error"
      class="mx-4 mb-2 p-3 bg-red-50 border border-red-200 rounded-lg text-red-700 text-sm"
    >
      {{ conversationsStore.error }}
    </div>

    <!-- Input Area -->
    <ChatInput
      :disabled="!documentsStore.hasDocuments"
      :sending="conversationsStore.sending"
      @send="handleSend"
    />
  </div>
</template>

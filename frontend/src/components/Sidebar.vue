<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useConversationsStore } from '@/stores/conversations'
import { useDocumentsStore } from '@/stores/documents'

const router = useRouter()
const conversationsStore = useConversationsStore()
const documentsStore = useDocumentsStore()

const showDeleteConfirm = ref(false)
const deleteTarget = ref(null)

onMounted(() => {
  conversationsStore.fetchConversations()
  documentsStore.fetchDocuments()
})

function startNewChat() {
  conversationsStore.startNewConversation()
  router.push('/')
}

function selectConversation(id) {
  router.push(`/conversation/${id}`)
}

function confirmDelete(id) {
  deleteTarget.value = id
  showDeleteConfirm.value = true
}

async function deleteConversation() {
  if (deleteTarget.value) {
    await conversationsStore.deleteConversation(deleteTarget.value)
  }
  showDeleteConfirm.value = false
  deleteTarget.value = null
}

function formatDate(dateString) {
  const date = new Date(dateString)
  const now = new Date()
  const diffDays = Math.floor((now - date) / (1000 * 60 * 60 * 24))

  if (diffDays === 0) return 'Hoje'
  if (diffDays === 1) return 'Ontem'
  if (diffDays < 7) return `${diffDays} dias atrás`
  return date.toLocaleDateString('pt-BR')
}
</script>

<template>
  <aside class="w-72 bg-gray-900 text-white flex flex-col">
    <!-- Header -->
    <div class="p-4 border-b border-gray-700">
      <h1 class="text-xl font-semibold flex items-center gap-2">
        <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
            d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
        </svg>
        PDF Chat
      </h1>
    </div>

    <!-- New Chat Button -->
    <div class="p-3">
      <button
        @click="startNewChat"
        class="w-full flex items-center justify-center gap-2 px-4 py-3 bg-primary-600 hover:bg-primary-700 rounded-lg transition-colors"
      >
        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
        </svg>
        Nova Conversa
      </button>
    </div>

    <!-- Documents Link -->
    <div class="px-3 mb-2">
      <router-link
        to="/documents"
        class="flex items-center gap-2 px-4 py-2 text-gray-300 hover:bg-gray-800 rounded-lg transition-colors"
      >
        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
            d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-8l-4-4m0 0L8 8m4-4v12" />
        </svg>
        Documentos
        <span class="ml-auto bg-gray-700 text-xs px-2 py-0.5 rounded-full">
          {{ documentsStore.documentCount }}
        </span>
      </router-link>
    </div>

    <!-- Conversations List -->
    <div class="flex-1 overflow-y-auto px-3">
      <h3 class="text-xs font-semibold text-gray-400 uppercase tracking-wider px-2 mb-2">
        Conversas Recentes
      </h3>

      <div v-if="conversationsStore.loading" class="text-center text-gray-400 py-4">
        Carregando...
      </div>

      <div v-else-if="!conversationsStore.hasConversations" class="text-center text-gray-400 py-4 text-sm">
        Nenhuma conversa ainda
      </div>

      <ul v-else class="space-y-1">
        <li
          v-for="conv in conversationsStore.conversations"
          :key="conv.id"
          class="group"
        >
          <button
            @click="selectConversation(conv.id)"
            class="w-full flex items-start gap-2 px-3 py-2 text-left text-gray-300 hover:bg-gray-800 rounded-lg transition-colors"
            :class="{ 'bg-gray-800': conversationsStore.currentConversation?.id === conv.id }"
          >
            <svg class="w-4 h-4 mt-0.5 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
            </svg>
            <div class="flex-1 min-w-0">
              <p class="text-sm truncate">{{ conv.title }}</p>
              <p class="text-xs text-gray-500">{{ formatDate(conv.updated_at) }}</p>
            </div>
            <button
              @click.stop="confirmDelete(conv.id)"
              class="opacity-0 group-hover:opacity-100 p-1 hover:bg-gray-700 rounded transition-opacity"
            >
              <svg class="w-4 h-4 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
              </svg>
            </button>
          </button>
        </li>
      </ul>
    </div>

    <!-- Footer -->
    <div class="p-4 border-t border-gray-700 text-center text-xs text-gray-500">
      Powered by LlamaIndex + OpenRouter
    </div>

    <!-- Delete Confirmation Modal -->
    <div
      v-if="showDeleteConfirm"
      class="fixed inset-0 bg-black/50 flex items-center justify-center z-50"
      @click.self="showDeleteConfirm = false"
    >
      <div class="bg-white rounded-lg p-6 max-w-sm mx-4 text-gray-900">
        <h3 class="text-lg font-semibold mb-2">Excluir conversa?</h3>
        <p class="text-gray-600 mb-4">Esta ação não pode ser desfeita.</p>
        <div class="flex gap-3 justify-end">
          <button
            @click="showDeleteConfirm = false"
            class="px-4 py-2 text-gray-600 hover:bg-gray-100 rounded-lg"
          >
            Cancelar
          </button>
          <button
            @click="deleteConversation"
            class="px-4 py-2 bg-red-600 text-white hover:bg-red-700 rounded-lg"
          >
            Excluir
          </button>
        </div>
      </div>
    </div>
  </aside>
</template>

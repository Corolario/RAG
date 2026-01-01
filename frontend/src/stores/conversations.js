import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { conversationsApi, chatApi } from '@/api/client'

export const useConversationsStore = defineStore('conversations', () => {
  const conversations = ref([])
  const currentConversation = ref(null)
  const messages = ref([])
  const loading = ref(false)
  const sending = ref(false)
  const error = ref(null)

  const hasConversations = computed(() => conversations.value.length > 0)

  async function fetchConversations() {
    loading.value = true
    error.value = null
    try {
      const response = await conversationsApi.list()
      conversations.value = response.data
    } catch (e) {
      error.value = e.response?.data?.detail || 'Erro ao carregar conversas'
      console.error('Error fetching conversations:', e)
    } finally {
      loading.value = false
    }
  }

  async function loadConversation(id) {
    loading.value = true
    error.value = null
    try {
      const response = await conversationsApi.get(id)
      currentConversation.value = response.data
      messages.value = response.data.messages || []
    } catch (e) {
      error.value = e.response?.data?.detail || 'Erro ao carregar conversa'
      console.error('Error loading conversation:', e)
    } finally {
      loading.value = false
    }
  }

  async function sendMessage(message) {
    sending.value = true
    error.value = null

    // Add user message immediately
    const userMessage = {
      role: 'user',
      content: message,
      created_at: new Date().toISOString(),
    }
    messages.value.push(userMessage)

    try {
      const response = await chatApi.send(
        message,
        currentConversation.value?.id || null
      )

      // Update conversation ID if new
      if (!currentConversation.value) {
        currentConversation.value = {
          id: response.data.conversation_id,
          title: message.substring(0, 50) + (message.length > 50 ? '...' : ''),
        }
        // Refresh conversation list
        await fetchConversations()
      }

      // Add assistant message
      const assistantMessage = {
        role: 'assistant',
        content: response.data.message,
        sources: response.data.sources,
        model_used: response.data.model_used,
        created_at: new Date().toISOString(),
      }
      messages.value.push(assistantMessage)

      return response.data
    } catch (e) {
      // Remove user message on error
      messages.value.pop()
      error.value = e.response?.data?.detail || 'Erro ao enviar mensagem'
      throw e
    } finally {
      sending.value = false
    }
  }

  function startNewConversation() {
    currentConversation.value = null
    messages.value = []
    error.value = null
  }

  async function deleteConversation(id) {
    try {
      await conversationsApi.delete(id)
      conversations.value = conversations.value.filter(c => c.id !== id)
      if (currentConversation.value?.id === id) {
        startNewConversation()
      }
    } catch (e) {
      error.value = e.response?.data?.detail || 'Erro ao excluir conversa'
      throw e
    }
  }

  async function deleteAllConversations() {
    try {
      await conversationsApi.deleteAll()
      conversations.value = []
      startNewConversation()
    } catch (e) {
      error.value = e.response?.data?.detail || 'Erro ao excluir conversas'
      throw e
    }
  }

  return {
    conversations,
    currentConversation,
    messages,
    loading,
    sending,
    error,
    hasConversations,
    fetchConversations,
    loadConversation,
    sendMessage,
    startNewConversation,
    deleteConversation,
    deleteAllConversations,
  }
})

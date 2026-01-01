import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { documentsApi } from '@/api/client'

export const useDocumentsStore = defineStore('documents', () => {
  const documents = ref([])
  const loading = ref(false)
  const uploading = ref(false)
  const uploadProgress = ref(0)
  const error = ref(null)

  const documentCount = computed(() => documents.value.length)
  const hasDocuments = computed(() => documents.value.length > 0)
  const completedDocuments = computed(() =>
    documents.value.filter(d => d.status === 'completed')
  )

  async function fetchDocuments() {
    loading.value = true
    error.value = null
    try {
      const response = await documentsApi.list()
      documents.value = response.data.documents
    } catch (e) {
      error.value = e.response?.data?.detail || 'Erro ao carregar documentos'
      console.error('Error fetching documents:', e)
    } finally {
      loading.value = false
    }
  }

  async function uploadDocuments(files) {
    uploading.value = true
    uploadProgress.value = 0
    error.value = null

    try {
      const response = await documentsApi.upload(files, (progressEvent) => {
        uploadProgress.value = Math.round(
          (progressEvent.loaded * 100) / progressEvent.total
        )
      })

      // Add new documents to the list
      documents.value = [...response.data, ...documents.value]
      return response.data
    } catch (e) {
      error.value = e.response?.data?.detail || 'Erro ao fazer upload'
      throw e
    } finally {
      uploading.value = false
      uploadProgress.value = 0
    }
  }

  async function deleteDocument(id) {
    try {
      await documentsApi.delete(id)
      documents.value = documents.value.filter(d => d.id !== id)
    } catch (e) {
      error.value = e.response?.data?.detail || 'Erro ao excluir documento'
      throw e
    }
  }

  async function deleteAllDocuments() {
    try {
      await documentsApi.deleteAll()
      documents.value = []
    } catch (e) {
      error.value = e.response?.data?.detail || 'Erro ao excluir documentos'
      throw e
    }
  }

  async function refreshDocument(id) {
    try {
      const response = await documentsApi.get(id)
      const index = documents.value.findIndex(d => d.id === id)
      if (index !== -1) {
        documents.value[index] = response.data
      }
    } catch (e) {
      console.error('Error refreshing document:', e)
    }
  }

  return {
    documents,
    loading,
    uploading,
    uploadProgress,
    error,
    documentCount,
    hasDocuments,
    completedDocuments,
    fetchDocuments,
    uploadDocuments,
    deleteDocument,
    deleteAllDocuments,
    refreshDocument,
  }
})

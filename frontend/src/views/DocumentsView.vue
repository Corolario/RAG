<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useDocumentsStore } from '@/stores/documents'

const documentsStore = useDocumentsStore()

const isDragging = ref(false)
const fileInput = ref(null)
const refreshInterval = ref(null)

onMounted(() => {
  documentsStore.fetchDocuments()

  // Refresh documents every 5 seconds to check processing status
  refreshInterval.value = setInterval(() => {
    const hasPending = documentsStore.documents.some(
      d => d.status === 'pending' || d.status === 'processing'
    )
    if (hasPending) {
      documentsStore.fetchDocuments()
    }
  }, 5000)
})

onUnmounted(() => {
  if (refreshInterval.value) {
    clearInterval(refreshInterval.value)
  }
})

function handleDragOver(e) {
  e.preventDefault()
  isDragging.value = true
}

function handleDragLeave(e) {
  e.preventDefault()
  isDragging.value = false
}

function handleDrop(e) {
  e.preventDefault()
  isDragging.value = false

  const files = Array.from(e.dataTransfer.files).filter(
    f => f.type === 'application/pdf'
  )

  if (files.length) {
    uploadFiles(files)
  }
}

function handleFileSelect(e) {
  const files = Array.from(e.target.files)
  if (files.length) {
    uploadFiles(files)
  }
  // Reset input
  e.target.value = ''
}

async function uploadFiles(files) {
  try {
    await documentsStore.uploadDocuments(files)
  } catch (error) {
    console.error('Upload error:', error)
  }
}

function openFileDialog() {
  fileInput.value?.click()
}

function formatFileSize(bytes) {
  if (!bytes) return '—'
  const units = ['B', 'KB', 'MB', 'GB']
  let size = bytes
  let unitIndex = 0
  while (size >= 1024 && unitIndex < units.length - 1) {
    size /= 1024
    unitIndex++
  }
  return `${size.toFixed(1)} ${units[unitIndex]}`
}

function formatDate(dateString) {
  if (!dateString) return '—'
  return new Date(dateString).toLocaleString('pt-BR')
}

function getStatusInfo(status) {
  const statusMap = {
    pending: { text: 'Aguardando', class: 'bg-yellow-100 text-yellow-800' },
    processing: { text: 'Processando', class: 'bg-blue-100 text-blue-800' },
    completed: { text: 'Concluído', class: 'bg-green-100 text-green-800' },
    error: { text: 'Erro', class: 'bg-red-100 text-red-800' },
  }
  return statusMap[status] || { text: status, class: 'bg-gray-100 text-gray-800' }
}
</script>

<template>
  <div class="flex-1 overflow-y-auto bg-gray-50">
    <div class="max-w-4xl mx-auto p-6">
      <!-- Header -->
      <div class="mb-6">
        <h1 class="text-2xl font-bold text-gray-900">Documentos</h1>
        <p class="text-gray-600">Faça upload de arquivos PDF para usar no chat</p>
      </div>

      <!-- Upload Area -->
      <div
        @dragover="handleDragOver"
        @dragleave="handleDragLeave"
        @drop="handleDrop"
        @click="openFileDialog"
        class="drop-zone cursor-pointer mb-6"
        :class="{ 'drag-over': isDragging }"
      >
        <input
          ref="fileInput"
          type="file"
          accept=".pdf"
          multiple
          class="hidden"
          @change="handleFileSelect"
        />

        <div v-if="documentsStore.uploading" class="flex flex-col items-center">
          <div class="w-16 h-16 border-4 border-primary-600 border-t-transparent rounded-full animate-spin mb-4"></div>
          <p class="text-gray-600">Enviando... {{ documentsStore.uploadProgress }}%</p>
        </div>

        <div v-else class="flex flex-col items-center">
          <svg class="w-12 h-12 text-gray-400 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
              d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
          </svg>
          <p class="text-gray-600 mb-1">
            Arraste arquivos PDF aqui ou <span class="text-primary-600 font-medium">clique para selecionar</span>
          </p>
          <p class="text-sm text-gray-400">Máximo 100MB por arquivo</p>
        </div>
      </div>

      <!-- Error Alert -->
      <div
        v-if="documentsStore.error"
        class="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg text-red-700"
      >
        {{ documentsStore.error }}
      </div>

      <!-- Documents List -->
      <div class="bg-white rounded-lg shadow">
        <div class="px-6 py-4 border-b border-gray-200 flex items-center justify-between">
          <h2 class="font-semibold text-gray-900">
            Documentos Carregados ({{ documentsStore.documentCount }})
          </h2>
          <button
            v-if="documentsStore.hasDocuments"
            @click="documentsStore.deleteAllDocuments()"
            class="text-sm text-red-600 hover:text-red-700"
          >
            Excluir todos
          </button>
        </div>

        <div v-if="documentsStore.loading" class="p-8 text-center text-gray-500">
          Carregando documentos...
        </div>

        <div v-else-if="!documentsStore.hasDocuments" class="p-8 text-center text-gray-500">
          Nenhum documento carregado ainda
        </div>

        <ul v-else class="divide-y divide-gray-200">
          <li
            v-for="doc in documentsStore.documents"
            :key="doc.id"
            class="px-6 py-4 flex items-center gap-4"
          >
            <!-- Icon -->
            <div class="flex-shrink-0">
              <svg class="w-10 h-10 text-red-500" fill="currentColor" viewBox="0 0 24 24">
                <path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8l-6-6zm-1 2l5 5h-5V4zM8.5 13H10v4H8.5v-4zm3 0H13v4h-1.5v-4zm3 0H16v4h-1.5v-4z"/>
              </svg>
            </div>

            <!-- Info -->
            <div class="flex-1 min-w-0">
              <p class="font-medium text-gray-900 truncate">{{ doc.filename }}</p>
              <div class="flex items-center gap-4 text-sm text-gray-500">
                <span v-if="doc.page_count">{{ doc.page_count }} páginas</span>
                <span v-if="doc.chunk_count">{{ doc.chunk_count }} chunks</span>
                <span>{{ formatDate(doc.created_at) }}</span>
              </div>
            </div>

            <!-- Status -->
            <div class="flex items-center gap-3">
              <span
                class="px-2.5 py-0.5 rounded-full text-xs font-medium"
                :class="getStatusInfo(doc.status).class"
              >
                {{ getStatusInfo(doc.status).text }}
              </span>

              <button
                @click="documentsStore.deleteDocument(doc.id)"
                class="p-1 text-gray-400 hover:text-red-600 transition-colors"
                title="Excluir documento"
              >
                <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                    d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                </svg>
              </button>
            </div>
          </li>
        </ul>
      </div>

      <!-- Info Card -->
      <div class="mt-6 p-4 bg-blue-50 rounded-lg">
        <h3 class="font-medium text-blue-900 mb-2">Como funciona?</h3>
        <ul class="text-sm text-blue-700 space-y-1">
          <li>1. Faça upload dos seus documentos PDF</li>
          <li>2. Aguarde o processamento (extração de texto e tabelas)</li>
          <li>3. Vá para o chat e faça perguntas sobre o conteúdo</li>
          <li>4. As respostas serão baseadas exclusivamente nos seus documentos</li>
        </ul>
      </div>
    </div>
  </div>
</template>

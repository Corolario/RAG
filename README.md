# PDF Chat RAG

Aplicação de chat para fazer perguntas sobre documentos PDF usando RAG (Retrieval-Augmented Generation).

## Características

- Upload de múltiplos PDFs
- Extração de texto e tabelas
- Chat com respostas baseadas exclusivamente nos documentos
- Histórico de conversas persistente
- Citações com referência ao documento e página
- Interface moderna e responsiva
- Fallback automático entre modelos LLM gratuitos

## Tecnologias

- **Backend**: FastAPI + LlamaIndex
- **Frontend**: Vue 3 + Tailwind CSS
- **Vector Store**: ChromaDB
- **Banco de Dados**: PostgreSQL
- **LLM**: OpenRouter (Llama 3.1 8B, Mistral 7B, DeepSeek)
- **Embeddings**: sentence-transformers (multilingual)

## Requisitos

- Docker e Docker Compose
- Conta no [OpenRouter](https://openrouter.ai/) (API key)

## Instalação

1. Clone o repositório:
```bash
git clone <repo-url>
cd RAG
```

2. Configure as variáveis de ambiente:
```bash
cp .env.example .env
```

3. Edite o arquivo `.env` e adicione sua chave da API do OpenRouter:
```
OPENROUTER_API_KEY=your_api_key_here
```

4. Inicie os containers:
```bash
docker-compose up -d
```

5. Acesse a aplicação:
- Frontend: http://localhost:3000
- API Docs: http://localhost:8000/docs

## Uso

1. Acesse a página de **Documentos** e faça upload dos seus PDFs
2. Aguarde o processamento (extração de texto e indexação)
3. Vá para o **Chat** e faça perguntas sobre o conteúdo
4. As respostas incluirão citações com a fonte

## Configuração com Cloudflare Tunnel

Para expor a aplicação via Cloudflare Tunnel:

1. Instale o cloudflared:
```bash
# Linux
curl -L https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64 -o cloudflared
chmod +x cloudflared
```

2. Autentique:
```bash
./cloudflared tunnel login
```

3. Crie o tunnel:
```bash
./cloudflared tunnel create pdf-chat
```

4. Configure o tunnel para apontar para as portas:
```yaml
# ~/.cloudflared/config.yml
tunnel: <TUNNEL_ID>
credentials-file: ~/.cloudflared/<TUNNEL_ID>.json

ingress:
  - hostname: pdf-chat.seudominio.com
    service: http://localhost:3000
  - hostname: pdf-chat-api.seudominio.com
    service: http://localhost:8000
  - service: http_status:404
```

5. Atualize o `.env` com a URL da API:
```
VITE_API_URL=https://pdf-chat-api.seudominio.com
```

6. Reconstrua o frontend:
```bash
docker-compose up -d --build frontend
```

7. Inicie o tunnel:
```bash
./cloudflared tunnel run pdf-chat
```

## Estrutura do Projeto

```
RAG/
├── backend/
│   ├── app/
│   │   ├── database/      # Modelos e conexão DB
│   │   ├── models/        # Schemas Pydantic
│   │   ├── routers/       # Endpoints API
│   │   └── services/      # Lógica de negócio
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/           # Cliente HTTP
│   │   ├── components/    # Componentes Vue
│   │   ├── stores/        # Estado Pinia
│   │   └── views/         # Páginas
│   ├── Dockerfile
│   └── package.json
├── data/
│   ├── uploads/           # PDFs enviados
│   └── chroma/            # Vector store
├── docker-compose.yml
└── .env.example
```

## API Endpoints

### Documentos
- `POST /documents/upload` - Upload de PDFs
- `GET /documents` - Listar documentos
- `DELETE /documents/{id}` - Excluir documento

### Chat
- `POST /chat` - Enviar mensagem

### Conversas
- `GET /conversations` - Listar conversas
- `GET /conversations/{id}` - Detalhes da conversa
- `DELETE /conversations/{id}` - Excluir conversa

## Modelos LLM

A aplicação usa fallback automático entre modelos gratuitos do OpenRouter:

1. **Llama 3.1 8B** (primário) - Bom desempenho em português
2. **Mistral 7B** (backup) - Rápido e eficiente
3. **DeepSeek Chat** (backup) - Alternativa gratuita

## Limitações

- Tamanho máximo de arquivo: 100MB
- O processamento de PDFs grandes pode demorar
- OCR não está habilitado (imagens são ignoradas)

## Troubleshooting

### Erro de conexão com a API
Verifique se todos os containers estão rodando:
```bash
docker-compose ps
```

### Processamento lento
O primeiro processamento pode demorar pois o modelo de embeddings precisa ser baixado (~500MB).

### Erro de memória
Aumente o limite de memória no docker-compose.yml:
```yaml
deploy:
  resources:
    limits:
      memory: 16G
```

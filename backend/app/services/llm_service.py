import logging
from typing import Optional, List, Tuple
import httpx

from llama_index.llms.openrouter import OpenRouter
from llama_index.core.llms import ChatMessage, MessageRole

from app.config import settings

logger = logging.getLogger(__name__)


class LLMService:
    """Service for managing LLM with automatic fallback between models"""

    def __init__(self):
        self.models = settings.llm_model_list
        self.api_key = settings.openrouter_api_key
        self._current_model_index = 0
        self._llm_cache: dict = {}

    def _create_llm(self, model: str) -> OpenRouter:
        """Create an OpenRouter LLM instance"""
        if model not in self._llm_cache:
            self._llm_cache[model] = OpenRouter(
                api_key=self.api_key,
                model=model,
                max_tokens=2048,
                temperature=0.1,
            )
        return self._llm_cache[model]

    def get_llm(self, model_index: int = 0) -> Tuple[OpenRouter, str]:
        """Get LLM instance and model name"""
        if model_index >= len(self.models):
            model_index = 0
        model = self.models[model_index]
        return self._create_llm(model), model

    async def chat_with_fallback(
        self,
        messages: List[ChatMessage],
        context: str = ""
    ) -> Tuple[str, str]:
        """
        Send chat request with automatic fallback on failure.
        Returns (response, model_used)
        """
        last_error = None

        for i, model in enumerate(self.models):
            try:
                logger.info(f"Attempting to use model: {model}")
                llm = self._create_llm(model)

                # Build the prompt with context
                system_message = ChatMessage(
                    role=MessageRole.SYSTEM,
                    content=self._build_system_prompt(context)
                )

                full_messages = [system_message] + messages

                response = await llm.achat(full_messages)
                logger.info(f"Successfully got response from {model}")
                return response.message.content, model

            except Exception as e:
                last_error = e
                logger.warning(f"Model {model} failed: {str(e)}")
                continue

        # All models failed
        error_msg = f"All models failed. Last error: {str(last_error)}"
        logger.error(error_msg)
        raise Exception(error_msg)

    def _build_system_prompt(self, context: str) -> str:
        """Build system prompt with RAG context"""
        base_prompt = """Você é um assistente útil que responde perguntas baseando-se EXCLUSIVAMENTE no contexto fornecido.

Regras importantes:
1. Responda APENAS com base nas informações do contexto fornecido
2. Se a informação não estiver no contexto, diga claramente que não encontrou essa informação nos documentos
3. Sempre cite a fonte (nome do documento e página) quando usar informações do contexto
4. Responda em português de forma clara e objetiva
5. Se houver tabelas relevantes, formate-as de forma legível

"""
        if context:
            return base_prompt + f"\n\nContexto dos documentos:\n{context}"
        return base_prompt

    def prepare_chat_messages(
        self,
        user_message: str,
        history: Optional[List[dict]] = None
    ) -> List[ChatMessage]:
        """Prepare chat messages including history"""
        messages = []

        # Add history if available
        if history:
            for msg in history[-10:]:  # Keep last 10 messages for context
                role = MessageRole.USER if msg["role"] == "user" else MessageRole.ASSISTANT
                messages.append(ChatMessage(role=role, content=msg["content"]))

        # Add current user message
        messages.append(ChatMessage(role=MessageRole.USER, content=user_message))

        return messages

    async def test_connection(self) -> dict:
        """Test connection to OpenRouter API"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    "https://openrouter.ai/api/v1/models",
                    headers={"Authorization": f"Bearer {self.api_key}"},
                    timeout=10.0
                )
                if response.status_code == 200:
                    return {"status": "connected", "models_available": True}
                else:
                    return {"status": "error", "code": response.status_code}
        except Exception as e:
            return {"status": "error", "message": str(e)}

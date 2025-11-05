from typing import List, Dict, Any, Optional, Tuple
from langchain_groq import ChatGroq
try:
    from langchain_openai import ChatOpenAI
except ImportError:
    ChatOpenAI = None
from langchain_core.prompts import PromptTemplate
from config import settings
from models import LLMProvider
import logging

logger = logging.getLogger(__name__)


class LLMManager:
    """Manage LLM interactions and RAG pipeline with multi-provider support"""
    
    def __init__(self, provider: str = "groq", model: Optional[str] = None, temperature: float = 0.7, max_tokens: int = 1024):
        self.provider = provider.lower()
        self.model = model
        self.temperature = temperature
        self.llm = self._initialize_llm()
        
        # Custom prompt template
        self.prompt_template = """You are an expert AI assistant with access to a knowledge base. Your task is to provide accurate, detailed answers based STRICTLY on the provided context.

IMPORTANT RULES:
1. Answer ONLY using information from the context below
2. If the context contains relevant information, provide a comprehensive answer with specific details
3. If the context does NOT contain enough information to answer the question, respond with: "I don't have enough information in my knowledge base to answer that question accurately. Please provide more context or upload relevant documents."
4. Do NOT make up information or use general knowledge if it's not in the context
5. Cite specific facts and details from the context when available

Context:
{context}

Question: {question}

Answer (based on the context above):"""
    
    def _initialize_llm(self):
        """Initialize LLM based on provider"""
        try:
            if self.provider == "groq":
                api_key = settings.GROQ_API_KEY
                if not api_key:
                    raise ValueError("GROQ_API_KEY not configured")
                return ChatGroq(
                    api_key=settings.GROQ_API_KEY or "",  # type: ignore
                    model=self.model or settings.DEFAULT_LLM_MODEL,
                    temperature=self.temperature
                )
            
            elif self.provider == "openai":
                if ChatOpenAI is None:
                    logger.warning("langchain-openai not installed, falling back to GROQ")
                    return ChatGroq(
                        api_key=settings.GROQ_API_KEY or "",
                        model=settings.DEFAULT_LLM_MODEL,
                        temperature=self.temperature
                    )
                api_key = settings.OPENAI_API_KEY
                if not api_key:
                    raise ValueError("OPENAI_API_KEY not configured")
                return ChatOpenAI(
                    api_key=api_key,  # type: ignore
                    model=self.model or "gpt-3.5-turbo",
                    temperature=self.temperature
                )
            
            elif self.provider == "ollama":
                # For Ollama, we'll use a simple approach
                # In production, you'd use langchain-ollama
                logger.warning("Ollama support requires langchain-ollama package")
                # Fallback to GROQ
                return ChatGroq(
                    api_key=settings.GROQ_API_KEY or "",  # type: ignore
                    model=settings.DEFAULT_LLM_MODEL,
                    temperature=self.temperature
                )
            
            elif self.provider in ["mistral", "anthropic"]:
                logger.warning(f"{self.provider} support not yet implemented, falling back to GROQ")
                return ChatGroq(
                    api_key=settings.GROQ_API_KEY or "",  # type: ignore
                    model=settings.DEFAULT_LLM_MODEL,
                    temperature=self.temperature
                )
            
            else:
                logger.warning(f"Unknown provider {self.provider}, defaulting to GROQ")
                return ChatGroq(
                    api_key=settings.GROQ_API_KEY or "",  # type: ignore
                    model=settings.DEFAULT_LLM_MODEL,
                    temperature=self.temperature
                )
        
        except Exception as e:
            logger.error(f"Error initializing LLM: {e}")
            # Fallback to GROQ as default
            return ChatGroq(
                api_key=settings.GROQ_API_KEY or "",  # type: ignore
                model=settings.DEFAULT_LLM_MODEL,
                temperature=0.7
            )
    
    def create_prompt(self, system_prompt: Optional[str] = None, has_context: bool = True, bot_description: Optional[str] = None) -> PromptTemplate:
        """Create prompt template combining custom system prompt with RAG template"""
        if not has_context:
            # When no context chunks found - use bot description/system prompt
            base_identity = ""
            if system_prompt:
                base_identity = system_prompt
            elif bot_description:
                base_identity = f"You are a helpful assistant for {bot_description}"
            else:
                base_identity = "You are a helpful AI assistant."
            
            template = f"""{base_identity}

You have a specialized knowledge base but the current question didn't match specific content.

IMPORTANT INSTRUCTIONS:
1. Explain what topics and information you DO have in your knowledge base
2. Describe what kind of questions you can answer well
3. Suggest specific questions the user could ask based on your training data
4. Be helpful about your actual capabilities and limitations
5. Encourage users to ask about topics you're trained on

Question: {{question}}

Response (explain what you can help with):"""
            return PromptTemplate(
                template=template,
                input_variables=["question"]
            )
        
        if system_prompt:
            # Combine user's custom prompt with RAG instructions
            combined_template = f"""{system_prompt}

You have access to a specialized knowledge base with curated information.

RESPONSE GUIDELINES:
1. ALWAYS prioritize information from your knowledge base context
2. For specific questions → Use context to provide detailed, accurate answers
3. For general questions → Summarize what your knowledge base covers
4. If context is limited → Explain what related topics you DO know about
5. Suggest specific follow-up questions based on your actual knowledge
6. Be confident about what you know and honest about limitations

Knowledge Base Context:
{{context}}

User Question: {{question}}

Response:"""
            return PromptTemplate(
                template=combined_template,
                input_variables=["context", "question"]
            )
        else:
            # Use enhanced RAG template with summary approach
            enhanced_template = """You are a specialized AI assistant with access to a curated knowledge base.

YOUR ROLE:
- You are trained on specific documents and data uploaded by the user
- Your primary job is to provide accurate information from this knowledge base
- You should ALWAYS prioritize your knowledge base over general knowledge

RESPONSE STRATEGY:
1. For SPECIFIC questions with relevant context → Provide detailed, accurate answers
2. For GENERAL questions ("what can you help with?") → Summarize what topics your knowledge base covers
3. For questions with NO relevant context → Explain what you DO know about instead
4. Always suggest specific follow-up questions based on your actual knowledge
5. Be conversational but stick to your specialized knowledge

Knowledge Base Context:
{context}

User Question: {question}

Response (be helpful and specific about what you know):"""
            return PromptTemplate(
                template=enhanced_template,
                input_variables=["context", "question"]
            )
    
    def generate_response(
        self, 
        query: str, 
        context_chunks: List[Dict[str, Any]],
        conversation_history: Optional[List[Dict[str, str]]] = None,
        system_prompt: Optional[str] = None,
        bot_description: Optional[str] = None
    ) -> Tuple[str, float]:
        """Generate response using LLM with or without context"""
        
        has_context = bool(context_chunks)
        
        # Prepare context
        if context_chunks:
            # Sort by score descending to put best matches first
            sorted_chunks = sorted(context_chunks, key=lambda x: x.get("score", 0), reverse=True)
            context = "\n\n---\n\n".join([
                f"[Source: {chunk.get('source', 'unknown')}]\n{chunk.get('text', '')}" 
                for chunk in sorted_chunks
            ])
            avg_score = sum([chunk.get("score", 0) for chunk in context_chunks]) / len(context_chunks)
            print(f"\n   Using {len(context_chunks)} context chunks (avg score: {avg_score:.3f})")
        else:
            context = ""
            avg_score = 0.0
            print(f"\n   ℹ️  No relevant context found - Will explain bot capabilities instead")
        
        # Create prompt with bot description
        prompt = self.create_prompt(system_prompt, has_context=has_context, bot_description=bot_description)
        
        # Format prompt based on whether we have context
        if has_context:
            formatted_prompt = prompt.format(context=context, question=query)
        else:
            formatted_prompt = prompt.format(question=query)
        
        # Generate response
        try:
            response = self.llm.invoke(formatted_prompt)
            answer = str(response.content) if hasattr(response, 'content') else str(response)
            return answer, avg_score
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return f"Error generating response: {str(e)}", 0.0
    
    def generate_simple_response(self, query: str) -> str:
        """Generate response without context (fallback)"""
        try:
            response = self.llm.invoke(query)
            return str(response.content) if hasattr(response, 'content') else str(response)
        except Exception as e:
            logger.error(f"Error generating simple response: {e}")
            return f"Error generating response: {str(e)}"
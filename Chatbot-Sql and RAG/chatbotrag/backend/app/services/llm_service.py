import logging
from typing import List, Dict, Optional
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate, SystemMessagePromptTemplate, HumanMessagePromptTemplate
from langchain.chains import LLMChain
from langchain.memory import ConversationBufferMemory
from app.core.config import settings

logger = logging.getLogger(__name__)


class LLMService:
    """Service for LLM interactions using LangChain"""

    def __init__(self):
        self.llm = ChatOpenAI(
            openai_api_key=settings.openai_api_key,
            model_name=settings.openai_model,
            temperature=settings.openai_temperature,
            max_tokens=settings.openai_max_tokens,
        )
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True,
        )

    def create_chat_prompt(self, system_message: str) -> ChatPromptTemplate:
        """Create a chat prompt template"""
        return ChatPromptTemplate.from_messages([
            SystemMessagePromptTemplate.from_template(system_message),
            HumanMessagePromptTemplate.from_template("{input}"),
        ])

    def generate_response(
        self,
        prompt: str,
        system_message: Optional[str] = None,
        context: Optional[str] = None,
        conversation_history: Optional[List[Dict]] = None,
    ) -> str:
        """Generate response using LLM"""
        try:
            if system_message is None:
                system_message = "You are a helpful assistant that answers questions accurately and concisely."

            if context:
                full_prompt = f"Context:\n{context}\n\nUser: {prompt}"
            else:
                full_prompt = prompt

            chain_prompt = self.create_chat_prompt(system_message)
            chain = LLMChain(llm=self.llm, prompt=chain_prompt, memory=self.memory)

            response = chain.run(input=full_prompt)
            return response.strip()
        except Exception as e:
            logger.error(f"Error generating response: {str(e)}")
            raise

    def generate_rag_response(
        self,
        question: str,
        context_documents: List[str],
        conversation_history: Optional[List[Dict]] = None,
    ) -> str:
        """Generate response with RAG context"""
        try:
            context = "\n\n".join([f"Document:\n{doc}" for doc in context_documents])

            system_message = """You are a helpful assistant that answers questions based on provided documents.
            Always cite the relevant information from the documents when answering.
            If the information is not in the documents, say so clearly."""

            return self.generate_response(
                prompt=question,
                system_message=system_message,
                context=context,
                conversation_history=conversation_history,
            )
        except Exception as e:
            logger.error(f"Error generating RAG response: {str(e)}")
            raise

    def generate_sql_query(
        self,
        question: str,
        schema_info: str,
        conversation_history: Optional[List[Dict]] = None,
    ) -> str:
        """Generate SQL query from natural language"""
        try:
            system_message = f"""You are a SQL expert. Generate SQL queries based on the schema.
            Schema information:\n{schema_info}
            
            Rules:
            1. Only generate SELECT queries
            2. Always include proper aliases
            3. Use clear table names
            4. Format the query for readability"""

            return self.generate_response(
                prompt=question,
                system_message=system_message,
                conversation_history=conversation_history,
            )
        except Exception as e:
            logger.error(f"Error generating SQL query: {str(e)}")
            raise

    def clear_memory(self):
        """Clear conversation memory"""
        self.memory.clear()

    def get_memory(self) -> List[Dict]:
        """Get conversation memory"""
        return self.memory.buffer

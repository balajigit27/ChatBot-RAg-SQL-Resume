import logging
import time
import json
from typing import List, Dict, Optional, Tuple
from sqlalchemy.orm import Session
from app.models import Conversation, ConversationMessage, User
from app.schemas.conversation import ConversationMessageResponse
from app.services.llm_service import LLMService
from app.services.rag_service import VectorStoreService
from app.services.sql_service import SQLService
from app.core.config import settings

logger = logging.getLogger(__name__)


class ConversationService:
    """Service for managing conversations"""

    def __init__(self):
        self.llm_service = LLMService()
        self.vector_store_service = VectorStoreService()
        self.sql_service = SQLService()

    def create_conversation(
        self, db: Session, user_id: int, title: str, description: Optional[str] = None
    ) -> Conversation:
        """Create a new conversation"""
        try:
            conversation = Conversation(
                user_id=user_id,
                title=title,
                description=description,
            )
            db.add(conversation)
            db.commit()
            db.refresh(conversation)
            logger.info(f"Created conversation {conversation.id} for user {user_id}")
            return conversation
        except Exception as e:
            db.rollback()
            logger.error(f"Error creating conversation: {str(e)}")
            raise

    def get_conversation(self, db: Session, conversation_id: int, user_id: int) -> Optional[Conversation]:
        """Get conversation by ID (ensure user owns it)"""
        try:
            return db.query(Conversation).filter(
                Conversation.id == conversation_id,
                Conversation.user_id == user_id,
            ).first()
        except Exception as e:
            logger.error(f"Error getting conversation: {str(e)}")
            raise

    def get_user_conversations(
        self, db: Session, user_id: int, limit: int = 20, offset: int = 0
    ) -> List[Conversation]:
        """Get all conversations for a user"""
        try:
            return db.query(Conversation).filter(
                Conversation.user_id == user_id
            ).order_by(Conversation.updated_at.desc()).limit(limit).offset(offset).all()
        except Exception as e:
            logger.error(f"Error getting user conversations: {str(e)}")
            raise

    def add_message(
        self,
        db: Session,
        conversation_id: int,
        role: str,
        content: str,
        metadata: Optional[dict] = None,
    ) -> ConversationMessage:
        """Add message to conversation"""
        try:
            message = ConversationMessage(
                conversation_id=conversation_id,
                role=role,
                content=content,
                metadata=metadata,
            )
            db.add(message)
            db.commit()
            db.refresh(message)
            return message
        except Exception as e:
            db.rollback()
            logger.error(f"Error adding message: {str(e)}")
            raise

    def get_conversation_history(
        self, db: Session, conversation_id: int, limit: int = 50
    ) -> List[ConversationMessage]:
        """Get conversation history"""
        try:
            return db.query(ConversationMessage).filter(
                ConversationMessage.conversation_id == conversation_id
            ).order_by(ConversationMessage.created_at.desc()).limit(limit).all()
        except Exception as e:
            logger.error(f"Error getting conversation history: {str(e)}")
            raise

    def process_chat_message(
        self,
        db: Session,
        conversation_id: int,
        user_id: int,
        message: str,
        use_rag: bool = True,
        use_sql: bool = False,
        knowledge_base_id: Optional[int] = None,
    ) -> Tuple[str, Dict]:
        """Process chat message and generate response"""
        try:
            start_time = time.time()

            # Add user message
            user_msg = self.add_message(db, conversation_id, "user", message)

            # Get conversation history
            history = self.get_conversation_history(db, conversation_id)
            context_messages = [
                {"role": msg.role, "content": msg.content}
                for msg in reversed(history[:-1])  # Exclude the message we just added
            ]

            response_text = ""
            sources = []
            metadata = {}

            # Process with RAG if enabled
            if use_rag:
                try:
                    search_results = self.vector_store_service.search(
                        message,
                        top_k=settings.rag_search_limit,
                        namespace=f"kb_{knowledge_base_id}" if knowledge_base_id else "default",
                    )
                    context_docs = [doc for doc, _ in search_results]
                    sources = [
                        {
                            "content": doc[:200],
                            "relevance": score,
                        }
                        for doc, score in search_results
                    ]

                    response_text = self.llm_service.generate_rag_response(
                        message,
                        context_docs,
                        context_messages,
                    )
                    metadata["rag_enabled"] = True
                    metadata["sources_count"] = len(sources)
                except Exception as e:
                    logger.warning(f"RAG processing failed: {str(e)}")
                    response_text = self.llm_service.generate_response(message, conversation_history=context_messages)
            # Process with SQL if enabled
            elif use_sql:
                try:
                    schema_info = self.sql_service.get_schema_info()
                    sql_query = self.llm_service.generate_sql_query(
                        message,
                        schema_info,
                        context_messages,
                    )

                    if self.sql_service.validate_query(sql_query):
                        query_results = self.sql_service.execute_query(sql_query, db)
                        result_text = json.dumps(query_results, indent=2, default=str)
                        response_text = f"Query executed successfully:\n\n{result_text}\n\nSQL Query:\n{sql_query}"
                        metadata["sql_query"] = sql_query
                        metadata["sql_enabled"] = True
                    else:
                        response_text = f"Generated SQL query is invalid: {sql_query}"
                except Exception as e:
                    logger.warning(f"SQL processing failed: {str(e)}")
                    response_text = self.llm_service.generate_response(message, conversation_history=context_messages)
            else:
                response_text = self.llm_service.generate_response(message, conversation_history=context_messages)

            # Add assistant message
            assistant_msg = self.add_message(
                db,
                conversation_id,
                "assistant",
                response_text,
                metadata,
            )

            execution_time = time.time() - start_time

            return response_text, {
                "message_id": assistant_msg.id,
                "execution_time": execution_time,
                "sources": sources if sources else None,
                "metadata": metadata,
            }
        except Exception as e:
            logger.error(f"Error processing chat message: {str(e)}")
            raise

    def delete_conversation(self, db: Session, conversation_id: int, user_id: int) -> bool:
        """Delete a conversation"""
        try:
            conversation = self.get_conversation(db, conversation_id, user_id)
            if conversation:
                db.delete(conversation)
                db.commit()
                logger.info(f"Deleted conversation {conversation_id}")
                return True
            return False
        except Exception as e:
            db.rollback()
            logger.error(f"Error deleting conversation: {str(e)}")
            raise

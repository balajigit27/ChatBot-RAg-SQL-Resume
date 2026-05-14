from app.db.base import Base, engine
from app.models import User, Conversation, ConversationMessage, Document, DocumentChunk, KnowledgeBase


def init_db():
    """Initialize database tables"""
    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    init_db()
    print("Database initialized successfully!")

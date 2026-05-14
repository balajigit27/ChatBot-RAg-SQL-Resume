import logging
import os
import hashlib
from typing import Optional, List
from sqlalchemy.orm import Session
from app.models import Document, KnowledgeBase, DocumentChunk
from app.services.rag_service import DocumentProcessingService, VectorStoreService
from app.core.config import settings

logger = logging.getLogger(__name__)


class KnowledgeBaseService:
    """Service for managing knowledge bases"""

    def __init__(self):
        self.doc_processor = DocumentProcessingService()
        self.vector_store = VectorStoreService()

    def create_knowledge_base(
        self,
        db: Session,
        creator_id: int,
        name: str,
        description: Optional[str] = None,
        is_public: bool = False,
    ) -> KnowledgeBase:
        """Create a new knowledge base"""
        try:
            kb = KnowledgeBase(
                creator_id=creator_id,
                name=name,
                description=description,
                is_public=is_public,
            )
            db.add(kb)
            db.commit()
            db.refresh(kb)
            logger.info(f"Created knowledge base {kb.id}")
            return kb
        except Exception as e:
            db.rollback()
            logger.error(f"Error creating knowledge base: {str(e)}")
            raise

    def get_knowledge_base(self, db: Session, kb_id: int) -> Optional[KnowledgeBase]:
        """Get knowledge base by ID"""
        try:
            return db.query(KnowledgeBase).filter(KnowledgeBase.id == kb_id).first()
        except Exception as e:
            logger.error(f"Error getting knowledge base: {str(e)}")
            raise

    def upload_document(
        self,
        db: Session,
        kb_id: int,
        file_path: str,
        filename: str,
    ) -> Document:
        """Upload and process document"""
        try:
            # Calculate file hash for deduplication
            file_hash = self._calculate_file_hash(file_path)

            # Check if document already exists
            existing = db.query(Document).filter(
                Document.content_hash == file_hash
            ).first()

            if existing:
                logger.warning(f"Document {filename} already exists")
                raise ValueError(f"Document already uploaded: {existing.filename}")

            # Get file info
            file_size = os.path.getsize(file_path)
            file_type = os.path.splitext(filename)[1].lower()

            # Create document record
            document = Document(
                knowledge_base_id=kb_id,
                filename=filename,
                file_path=file_path,
                file_type=file_type,
                file_size=file_size,
                content_hash=file_hash,
                is_processed=False,
            )

            db.add(document)
            db.commit()
            db.refresh(document)

            # Process document
            self._process_document(db, document)

            logger.info(f"Uploaded document {document.id}: {filename}")
            return document
        except Exception as e:
            db.rollback()
            logger.error(f"Error uploading document: {str(e)}")
            raise

    def _calculate_file_hash(self, file_path: str) -> str:
        """Calculate SHA256 hash of file"""
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()

    def _process_document(self, db: Session, document: Document):
        """Process document: extract text, chunk, and embed"""
        try:
            # Load document
            file_path = document.file_path
            file_type = document.file_type

            texts = []
            if file_type == ".pdf":
                texts = self.doc_processor.load_pdf(file_path)
            elif file_type == ".docx":
                texts = self.doc_processor.load_docx(file_path)
            elif file_type in [".txt", ".md"]:
                texts = self.doc_processor.load_text(file_path)
            else:
                raise ValueError(f"Unsupported file type: {file_type}")

            # Chunk documents
            all_text = " ".join(texts)
            chunks = self.doc_processor.chunk_text(all_text)

            # Create metadata for each chunk
            namespace = f"kb_{document.knowledge_base_id}"
            metadata = [
                {
                    "document_id": document.id,
                    "chunk_index": i,
                    "filename": document.filename,
                }
                for i in range(len(chunks))
            ]

            # Add to vector store
            embedding_ids = self.vector_store.add_documents(chunks, metadata, namespace)

            # Create chunk records in database
            for i, (chunk, emb_id) in enumerate(zip(chunks, embedding_ids)):
                doc_chunk = DocumentChunk(
                    document_id=document.id,
                    chunk_index=i,
                    content=chunk,
                    embedding_id=emb_id,
                )
                db.add(doc_chunk)

            # Mark document as processed
            document.is_processed = True
            db.commit()

            logger.info(f"Processed document {document.id}: {len(chunks)} chunks created")
        except Exception as e:
            document.processing_error = str(e)
            db.commit()
            logger.error(f"Error processing document {document.id}: {str(e)}")
            raise

    def delete_document(self, db: Session, document_id: int) -> bool:
        """Delete document and its embeddings"""
        try:
            document = db.query(Document).filter(Document.id == document_id).first()
            if not document:
                return False

            # Get chunks to delete embeddings
            chunks = db.query(DocumentChunk).filter(
                DocumentChunk.document_id == document_id
            ).all()

            embedding_ids = [chunk.embedding_id for chunk in chunks if chunk.embedding_id]

            # Delete from vector store
            if embedding_ids:
                namespace = f"kb_{document.knowledge_base_id}"
                self.vector_store.delete_documents(embedding_ids, namespace)

            # Delete chunks and document
            for chunk in chunks:
                db.delete(chunk)
            db.delete(document)
            db.commit()

            logger.info(f"Deleted document {document_id}")
            return True
        except Exception as e:
            db.rollback()
            logger.error(f"Error deleting document: {str(e)}")
            raise

    def get_knowledge_base_documents(
        self, db: Session, kb_id: int, skip: int = 0, limit: int = 20
    ) -> List[Document]:
        """Get documents in knowledge base"""
        try:
            return db.query(Document).filter(
                Document.knowledge_base_id == kb_id
            ).offset(skip).limit(limit).all()
        except Exception as e:
            logger.error(f"Error getting knowledge base documents: {str(e)}")
            raise

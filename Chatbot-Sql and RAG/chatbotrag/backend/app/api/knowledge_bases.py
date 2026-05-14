import logging
import os
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import User
from app.schemas.knowledge_base import (
    KnowledgeBaseCreate,
    KnowledgeBaseResponse,
    KnowledgeBaseDetailResponse,
    DocumentUploadResponse,
)
from app.api.dependencies import get_current_user
from app.services.knowledge_base_service import KnowledgeBaseService
from app.core.config import settings

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/knowledge-bases", tags=["Knowledge Bases"])
kb_service = KnowledgeBaseService()

# Ensure upload directory exists
os.makedirs(settings.upload_directory, exist_ok=True)


@router.post("", response_model=KnowledgeBaseResponse, status_code=status.HTTP_201_CREATED)
async def create_knowledge_base(
    data: KnowledgeBaseCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create a new knowledge base"""
    try:
        kb = kb_service.create_knowledge_base(
            db,
            current_user.id,
            data.name,
            data.description,
            data.is_public,
        )
        return kb
    except Exception as e:
        logger.error(f"Error creating knowledge base: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.get("/{kb_id}", response_model=KnowledgeBaseDetailResponse)
async def get_knowledge_base(
    kb_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get knowledge base with documents"""
    try:
        kb = kb_service.get_knowledge_base(db, kb_id)
        if not kb:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Knowledge base not found")

        # Check permissions
        if kb.creator_id != current_user.id and not kb.is_public and not current_user.is_superuser:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")

        return kb
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting knowledge base: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.post("/{kb_id}/documents", response_model=DocumentUploadResponse)
async def upload_document(
    kb_id: int,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Upload document to knowledge base"""
    try:
        # Verify ownership
        kb = kb_service.get_knowledge_base(db, kb_id)
        if not kb or kb.creator_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")

        # Validate file extension
        file_ext = os.path.splitext(file.filename)[1].lower()
        if file_ext not in settings.allowed_extensions:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File type not supported. Allowed: {', '.join(settings.allowed_extensions)}",
            )

        # Save file
        file_path = os.path.join(settings.upload_directory, f"{kb_id}_{file.filename}")
        with open(file_path, "wb") as f:
            contents = await file.read()
            f.write(contents)

        # Upload document
        document = kb_service.upload_document(db, kb_id, file_path, file.filename)

        return DocumentUploadResponse(
            id=document.id,
            filename=document.filename,
            file_size=document.file_size,
            is_processing=True,
            message="Document uploaded and queued for processing",
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading document: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.delete("/{kb_id}/documents/{doc_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(
    kb_id: int,
    doc_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete document from knowledge base"""
    try:
        kb = kb_service.get_knowledge_base(db, kb_id)
        if not kb or kb.creator_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")

        success = kb_service.delete_document(db, doc_id)
        if not success:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting document: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

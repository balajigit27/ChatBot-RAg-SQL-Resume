import logging
from typing import List, Tuple, Optional
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Pinecone as LangchainPinecone
from langchain_community.vectorstores import Weaviate as LangchainWeaviate
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_community.document_loaders import Docx2txtLoader
import pinecone
from app.core.config import settings

logger = logging.getLogger(__name__)


class EmbeddingService:
    """Service for generating embeddings"""

    def __init__(self):
        self.embeddings = OpenAIEmbeddings(
            openai_api_key=settings.openai_api_key,
            model="text-embedding-3-small",
            dimensions=settings.embeddings_dimension,
        )

    def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for texts"""
        return self.embeddings.embed_documents(texts)

    def get_embedding(self, text: str) -> List[float]:
        """Generate embedding for a single text"""
        return self.embeddings.embed_query(text)


class DocumentProcessingService:
    """Service for processing and chunking documents"""

    def __init__(self):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
            separators=["\n\n", "\n", " ", ""],
        )

    def load_pdf(self, file_path: str) -> List[str]:
        """Load and extract text from PDF"""
        try:
            loader = PyPDFLoader(file_path)
            pages = loader.load()
            return [page.page_content for page in pages]
        except Exception as e:
            logger.error(f"Error loading PDF {file_path}: {str(e)}")
            raise

    def load_text(self, file_path: str) -> List[str]:
        """Load text file"""
        try:
            loader = TextLoader(file_path)
            document = loader.load()
            return [doc.page_content for doc in document]
        except Exception as e:
            logger.error(f"Error loading text file {file_path}: {str(e)}")
            raise

    def load_docx(self, file_path: str) -> List[str]:
        """Load Word document"""
        try:
            loader = Docx2txtLoader(file_path)
            document = loader.load()
            return [doc.page_content for doc in document]
        except Exception as e:
            logger.error(f"Error loading DOCX file {file_path}: {str(e)}")
            raise

    def chunk_text(self, text: str) -> List[str]:
        """Split text into chunks"""
        return self.text_splitter.split_text(text)

    def chunk_documents(self, texts: List[str]) -> List[str]:
        """Process and chunk multiple texts"""
        all_chunks = []
        for text in texts:
            chunks = self.chunk_text(text)
            all_chunks.extend(chunks)
        return all_chunks


class VectorStoreService:
    """Service for managing vector stores (Pinecone, Weaviate, FAISS)"""

    def __init__(self):
        self.embedding_service = EmbeddingService()
        self.vector_store_type = settings.vector_store_type
        self._initialize_vector_store()

    def _initialize_vector_store(self):
        """Initialize the appropriate vector store"""
        if self.vector_store_type == "pinecone":
            self._init_pinecone()
        elif self.vector_store_type == "weaviate":
            self._init_weaviate()

    def _init_pinecone(self):
        """Initialize Pinecone"""
        try:
            pc = pinecone.Pinecone(api_key=settings.pinecone_api_key)
            self.pinecone_index = pc.Index(settings.pinecone_index_name)
            logger.info("Pinecone initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing Pinecone: {str(e)}")
            raise

    def _init_weaviate(self):
        """Initialize Weaviate"""
        try:
            import weaviate

            self.weaviate_client = weaviate.Client(
                url=settings.weaviate_url,
                additional_headers={"X-OpenAI-Api-Key": settings.openai_api_key},
            )
            logger.info("Weaviate initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing Weaviate: {str(e)}")
            raise

    def add_documents(
        self, texts: List[str], metadata: List[dict], namespace: str = "default"
    ) -> List[str]:
        """Add documents to vector store"""
        try:
            embeddings = self.embedding_service.get_embeddings(texts)
            ids = []

            if self.vector_store_type == "pinecone":
                vectors = []
                for i, (text, emb) in enumerate(zip(texts, embeddings)):
                    vector_id = f"{namespace}_{i}"
                    vectors.append((vector_id, emb, metadata[i]))
                    ids.append(vector_id)

                self.pinecone_index.upsert(vectors=vectors, namespace=namespace)
            elif self.vector_store_type == "weaviate":
                for i, (text, emb) in enumerate(zip(texts, embeddings)):
                    obj = {
                        "content": text,
                        "embedding": emb,
                        **metadata[i],
                    }
                    self.weaviate_client.data_object.create(obj, settings.weaviate_class_name)
                    ids.append(str(i))

            logger.info(f"Added {len(texts)} documents to vector store")
            return ids
        except Exception as e:
            logger.error(f"Error adding documents to vector store: {str(e)}")
            raise

    def search(
        self, query: str, top_k: int = 5, namespace: str = "default"
    ) -> List[Tuple[str, float]]:
        """Search for similar documents"""
        try:
            query_embedding = self.embedding_service.get_embedding(query)

            if self.vector_store_type == "pinecone":
                results = self.pinecone_index.query(
                    vector=query_embedding,
                    top_k=top_k,
                    namespace=namespace,
                    include_metadata=True,
                )
                return [
                    (match["metadata"].get("content", ""), match["score"])
                    for match in results["matches"]
                ]
            elif self.vector_store_type == "weaviate":
                results = self.weaviate_client.query.get(
                    settings.weaviate_class_name,
                    ["content", "metadata"],
                ).with_near_vector({"vector": query_embedding}).with_limit(top_k).do()

                return [
                    (obj["content"], 1.0) for obj in results.get("data", {}).get("Get", {}).get(settings.weaviate_class_name, [])
                ]
        except Exception as e:
            logger.error(f"Error searching vector store: {str(e)}")
            raise

    def delete_documents(self, ids: List[str], namespace: str = "default"):
        """Delete documents from vector store"""
        try:
            if self.vector_store_type == "pinecone":
                self.pinecone_index.delete(ids=ids, namespace=namespace)
            logger.info(f"Deleted {len(ids)} documents from vector store")
        except Exception as e:
            logger.error(f"Error deleting documents: {str(e)}")
            raise

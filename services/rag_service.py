import chromadb
from typing import List, Dict, Any
import os
import logging
from core.config import settings

logger = logging.getLogger(__name__)

class RAGService:
    def __init__(self):
        self.client = chromadb.PersistentClient(path="./storage/vectors")
        self.collection = self.client.get_or_create_collection(
            name="screening_documents",
            metadata={"description": "Job descriptions and evaluation rubrics"}
        )
        
    async def ingest_documents(self, documents: List[Dict[str, str]]):
        """Ingest documents into vector database"""
        try:
            texts = [doc["content"] for doc in documents]
            metadatas = [{"type": doc["type"], "source": doc["source"]} for doc in documents]
            ids = [f"{doc['type']}_{i}" for i, doc in enumerate(documents)]
            
            # Check if documents already exist
            try:
                existing = self.collection.get(ids=ids)
                if existing['ids']:
                    logger.info("Documents already exist, skipping ingestion")
                    return
            except:
                pass
            
            self.collection.add(
                documents=texts,
                metadatas=metadatas,
                ids=ids
            )
            logger.info(f"Successfully ingested {len(documents)} documents")
        except Exception as e:
            logger.error(f"Error ingesting documents: {str(e)}")
            logger.info("Using fallback context instead")
    
    async def retrieve_context(self, query: str, document_type: str, n_results: int = 2) -> str:
        """Retrieve relevant context for a query"""
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results,
                where={"type": document_type}
            )
            
            if results['documents'] and results['documents'][0]:
                context = "\n\n".join(results['documents'][0])
                return context
            else:
                logger.warning(f"No context found for document type: {document_type}")
                return self._get_fallback_context(document_type)
        except Exception as e:
            logger.error(f"Error retrieving context: {str(e)}")
            return self._get_fallback_context(document_type)
    
    def _get_fallback_context(self, document_type: str) -> str:
        """Fallback context when RAG fails"""
        fallbacks = {
            "job_description": "Backend Engineer position requiring API development, database management, and cloud services experience.",
            "cv_rubric": "Evaluate technical skills match (40%), experience level (25%), achievements (20%), and cultural fit (15%).",
            "case_study": "AI-powered job screening system implementation with PDF processing and evaluation capabilities.",
            "project_rubric": "Evaluate correctness (30%), code quality (25%), resilience (20%), documentation (15%), and creativity (10%)."
        }
        return fallbacks.get(document_type, "No context available")
    
    async def retrieve_cv_context(self, cv_text: str, job_title: str) -> Dict[str, str]:
        """Retrieve context for CV evaluation"""
        query = f"{job_title} backend engineer requirements"
        
        job_context = await self.retrieve_context(query, "job_description")
        rubric_context = await self.retrieve_context(cv_text, "cv_rubric")
        
        return {
            "job_description_context": job_context,
            "scoring_rubric_context": rubric_context
        }
    
    async def retrieve_project_context(self, project_text: str) -> Dict[str, str]:
        """Retrieve context for project evaluation"""
        case_study_context = await self.retrieve_context(project_text, "case_study")
        project_rubric_context = await self.retrieve_context(project_text, "project_rubric")
        
        return {
            "case_study_context": case_study_context,
            "project_rubric_context": project_rubric_context
        }
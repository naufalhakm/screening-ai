import asyncio
import json
from sqlalchemy.orm import Session
from database.connection import SessionLocal
from database.models import EvaluationJob
from .ai_service import AIService
from .file_service import FileService
from .rag_service import RAGService
from utils.prompts import PromptTemplates
import logging

logger = logging.getLogger(__name__)

class EvaluationService:
    def __init__(self):
        self.ai_service = AIService()
        self.file_service = FileService()
        self.rag_service = RAGService()
    
    def start_evaluation(self, job_id: str, job_title: str, cv_path: str, report_path: str):
        asyncio.run(self._evaluate_async(job_id, job_title, cv_path, report_path))
    
    async def _evaluate_async(self, job_id: str, job_title: str, cv_path: str, report_path: str):
        db = SessionLocal()
        
        try:
            # Update status
            job = db.query(EvaluationJob).filter(EvaluationJob.id == job_id).first()
            job.status = "processing"
            db.commit()
            
            # Extract text
            cv_text = await self.file_service.extract_text(cv_path)
            project_text = await self.file_service.extract_text(report_path)
            
            # CV Evaluation with RAG
            cv_context = await self.rag_service.retrieve_cv_context(cv_text, job_title)
            cv_prompt_data = PromptTemplates.get_cv_prompt(cv_text, cv_context)
            cv_response = await self.ai_service.generate_text(
                cv_prompt_data["prompt"], 
                cv_prompt_data["system"], 
                cv_prompt_data["temperature"]
            )
            cv_result = self.ai_service.extract_json(cv_response) or {
                "cv_match_rate": 0.5, 
                "cv_feedback": cv_response
            }
            
            # Project Evaluation with RAG
            project_context = await self.rag_service.retrieve_project_context(project_text)
            project_prompt_data = PromptTemplates.get_project_prompt(project_text, project_context)
            project_response = await self.ai_service.generate_text(
                project_prompt_data["prompt"], 
                project_prompt_data["system"], 
                project_prompt_data["temperature"]
            )
            project_result = self.ai_service.extract_json(project_response) or {
                "project_score": 3.0,
                "project_feedback": project_response
            }
            
            # Final Summary
            summary_prompt_data = PromptTemplates.get_summary_prompt(cv_result, project_result)
            summary_response = await self.ai_service.generate_text(
                summary_prompt_data["prompt"], 
                summary_prompt_data["system"], 
                summary_prompt_data["temperature"]
            )
            summary_result = self.ai_service.extract_json(summary_response) or {
                "overall_summary": summary_response
            }
            
            # Calculate final score
            cv_score = cv_result.get("cv_match_rate", 0.5)
            project_score = project_result.get("project_score", 3.0)
            
            # Normalize project score if it's already 0-1 scale
            if project_score <= 1.0:
                project_normalized = project_score
            else:
                project_normalized = project_score / 5.0
            
            final_score = (cv_score * 0.2) + (project_normalized * 0.8)
            
            # Structure results according to API specification
            final_result = {
                "cv_evaluation": {
                    "cv_match_rate": cv_result.get("cv_match_rate", 0.5),
                    "technical_skills_score": cv_result.get("technical_skills_score", 3.0),
                    "experience_score": cv_result.get("experience_score", 3.0),
                    "achievements_score": cv_result.get("achievements_score", 3.0),
                    "cultural_fit_score": cv_result.get("cultural_fit_score", 3.0),
                    "cv_feedback": cv_result.get("cv_feedback", "No feedback available"),
                    "strengths": cv_result.get("strengths", []),
                    "improvement_areas": cv_result.get("improvement_areas", [])
                },
                "project_evaluation": {
                    "project_score": project_result.get("project_score", 3.0),
                    "correctness_score": project_result.get("correctness_score", 3.0),
                    "code_quality_score": project_result.get("code_quality_score", 3.0),
                    "error_handling_score": project_result.get("error_handling_score", 3.0),
                    "documentation_score": project_result.get("documentation_score", 3.0),
                    "creativity_score": project_result.get("creativity_score", 3.0),
                    "project_feedback": project_result.get("project_feedback", "No feedback available"),
                    "technical_strengths": project_result.get("technical_strengths", []),
                    "technical_weaknesses": project_result.get("technical_weaknesses", [])
                },
                "final_summary": {
                    "overall_summary": summary_result.get("overall_summary", "No summary available"),
                    "hiring_recommendation": summary_result.get("hiring_recommendation", "Neutral"),
                    "key_strengths": summary_result.get("key_strengths", []),
                    "main_improvements": summary_result.get("main_improvements", []),
                    "next_steps": summary_result.get("next_steps", [])
                },
                "final_score": round(final_score, 2)
            }
            
            job.status = "completed"
            job.result = json.dumps(final_result)
            db.commit()
            
            logger.info(f"Evaluation completed for job {job_id}")
            
        except Exception as e:
            logger.error(f"Evaluation failed for job {job_id}: {str(e)}")
            job.status = "failed"
            job.error_message = str(e)
            db.commit()
        
        finally:
            db.close()
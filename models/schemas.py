from pydantic import BaseModel
from typing import Optional

class UploadResponse(BaseModel):
    cv_id: str
    report_id: str

class EvaluationRequest(BaseModel):
    job_title: str
    cv_id: str
    report_id: str

class EvaluationResponse(BaseModel):
    id: str
    status: str

class CVEvaluation(BaseModel):
    cv_match_rate: float
    technical_skills_score: float
    experience_score: float
    achievements_score: float
    cultural_fit_score: float
    cv_feedback: str
    strengths: list
    improvement_areas: list

class ProjectEvaluation(BaseModel):
    project_score: float
    correctness_score: float
    code_quality_score: float
    error_handling_score: float
    documentation_score: float
    creativity_score: float
    project_feedback: str
    technical_strengths: list
    technical_weaknesses: list

class FinalSummary(BaseModel):
    overall_summary: str
    hiring_recommendation: str
    key_strengths: list
    main_improvements: list
    next_steps: list

class EvaluationResult(BaseModel):
    cv_evaluation: CVEvaluation
    project_evaluation: ProjectEvaluation
    final_summary: FinalSummary
    final_score: float

class ResultResponse(BaseModel):
    id: str
    status: str
    result: Optional[EvaluationResult] = None
    error_message: Optional[str] = None
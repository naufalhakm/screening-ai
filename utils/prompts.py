from dataclasses import dataclass
from typing import Dict, Any

@dataclass
class PromptTemplates:
    # CV Evaluation Prompt
    CV_EVALUATION_SYSTEM = """You are an expert technical recruiter specializing in backend engineering roles. 
    Analyze CVs objectively against job requirements and provide accurate, constructive feedback."""
    
    CV_EVALUATION_PROMPT = """
    [INST] Analyze this candidate's CV against the job requirements and provide detailed evaluation.

    JOB DESCRIPTION CONTEXT:
    {job_description_context}

    SCORING RUBRIC CONTEXT:
    {scoring_rubric_context}

    CANDIDATE CV (parsed):
    {candidate_cv}

    Evaluate the candidate based on these criteria:
    1. Technical Skills Match (40% weight) - Relevance of technical skills to job requirements
    2. Experience Level & Relevance (25% weight) - Years and quality of relevant experience  
    3. Relevant Achievements & Impact (20% weight) - Demonstrable results and accomplishments
    4. Cultural Fit Indicators (15% weight) - Teamwork, communication, adaptability

    Provide specific scores and detailed feedback. Be objective and evidence-based.

    Return ONLY valid JSON format:
    {{
        "cv_match_rate": float (0.0-1.0),
        "technical_skills_score": float (1-5),
        "experience_score": float (1-5),
        "achievements_score": float (1-5),
        "cultural_fit_score": float (1-5),
        "cv_feedback": "string (specific, constructive feedback with examples)",
        "strengths": ["string", "string", "string"],
        "improvement_areas": ["string", "string", "string"]
    }}
    [/INST]
    """

    # Project Evaluation Prompt
    PROJECT_EVALUATION_SYSTEM = """You are a senior software engineer reviewing technical project submissions.
    Focus on code quality, architecture, error handling, and implementation correctness."""
    
    PROJECT_EVALUATION_PROMPT = """
    [INST] Evaluate this technical project report against the case study requirements.

    CASE STUDY BRIEF CONTEXT:
    {case_study_context}

    PROJECT SCORING RUBRIC:
    {project_rubric_context}

    CANDIDATE PROJECT REPORT:
    {project_report}

    Evaluate based on these technical criteria:
    1. Correctness & Prompt Chaining (30% weight) - Does it solve the problem correctly?
    2. Code Quality & Structure (25% weight) - Clean, modular, maintainable code
    3. Resilience & Error Handling (20% weight) - Proper error handling and edge cases
    4. Documentation Quality (15% weight) - Clear documentation and explanations
    5. Creativity & Bonus Features (10% weight) - Innovative solutions and extra features

    Provide specific technical feedback with examples from the project.

    Return ONLY valid JSON format:
    {{
        "project_score": float (1-5),
        "correctness_score": float (1-5),
        "code_quality_score": float (1-5),
        "error_handling_score": float (1-5),
        "documentation_score": float (1-5),
        "creativity_score": float (1-5),
        "project_feedback": "string (detailed technical feedback with specific examples)",
        "technical_strengths": ["string", "string", "string"],
        "technical_weaknesses": ["string", "string", "string"]
    }}
    [/INST]
    """

    # Final Summary Prompt
    FINAL_SUMMARY_SYSTEM = """You are a hiring manager synthesizing candidate evaluation results.
    Provide balanced, actionable insights for hiring decisions."""
    
    FINAL_SUMMARY_PROMPT = """
    [INST] Synthesize the candidate evaluation results into a comprehensive hiring recommendation.

    CV EVALUATION RESULTS:
    {cv_evaluation_results}

    PROJECT EVALUATION RESULTS:  
    {project_evaluation_results}

    Create a final summary that includes:
    - Overall candidate assessment and fit for the role
    - Key technical strengths and qualifications
    - Main areas for improvement and development needs
    - Specific hiring recommendation with rationale
    - Suggested next steps in the hiring process

    Be concise but comprehensive. Focus on actionable insights.

    Return ONLY valid JSON format:
    {{
        "overall_summary": "string (3-5 sentences comprehensive assessment)",
        "hiring_recommendation": "string (Strongly Recommend / Recommend / Neutral / Not Recommend)",
        "key_strengths": ["string", "string", "string"],
        "main_improvements": ["string", "string"],
        "next_steps": ["string", "string"]
    }}
    [/INST]
    """

    @classmethod
    def get_cv_prompt(cls, cv_text: str, context: Dict[str, str]) -> Dict[str, Any]:
        return {
            "system": cls.CV_EVALUATION_SYSTEM,
            "prompt": cls.CV_EVALUATION_PROMPT.format(
                job_description_context=context.get("job_description_context", ""),
                scoring_rubric_context=context.get("scoring_rubric_context", ""),
                candidate_cv=cv_text
            ),
            "temperature": 0.3
        }

    @classmethod
    def get_project_prompt(cls, project_text: str, context: Dict[str, str]) -> Dict[str, Any]:
        return {
            "system": cls.PROJECT_EVALUATION_SYSTEM,
            "prompt": cls.PROJECT_EVALUATION_PROMPT.format(
                case_study_context=context.get("case_study_context", ""),
                project_rubric_context=context.get("project_rubric_context", ""),
                project_report=project_text
            ),
            "temperature": 0.3
        }

    @classmethod
    def get_summary_prompt(cls, cv_results: Dict, project_results: Dict) -> Dict[str, Any]:
        return {
            "system": cls.FINAL_SUMMARY_SYSTEM,
            "prompt": cls.FINAL_SUMMARY_PROMPT.format(
                cv_evaluation_results=str(cv_results),
                project_evaluation_results=str(project_results)
            ),
            "temperature": 0.4
        }
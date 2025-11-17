from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from database.connection import get_db
from database.models import UploadedFile, EvaluationJob
from models.schemas import UploadResponse, EvaluationRequest, EvaluationResponse, ResultResponse, EvaluationResult
from services.file_service import FileService
from services.evaluation_service import EvaluationService
from core.config import settings
import uuid
import json

router = APIRouter()
file_service = FileService()
evaluation_service = EvaluationService()

@router.post("/upload", response_model=UploadResponse)
async def upload_files(
    cv: UploadFile = File(...),
    project_report: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # Validate files
    if not cv.filename.lower().endswith('.pdf'):
        raise HTTPException(400, "CV must be a PDF file")
    if not project_report.filename.lower().endswith('.pdf'):
        raise HTTPException(400, "Project report must be a PDF file")
    
    # Read and validate size
    cv_content = await cv.read()
    project_content = await project_report.read()
    
    if len(cv_content) > settings.MAX_FILE_SIZE:
        raise HTTPException(400, "CV file too large")
    if len(project_content) > settings.MAX_FILE_SIZE:
        raise HTTPException(400, "Project report file too large")
    
    try:
        # Generate IDs and save files
        cv_id = str(uuid.uuid4())
        report_id = str(uuid.uuid4())
        
        cv_path = await file_service.save_file(cv_content, f"{cv_id}_{cv.filename}")
        project_path = await file_service.save_file(project_content, f"{report_id}_{project_report.filename}")
        
        # Save to database
        cv_file = UploadedFile(
            id=cv_id,
            filename=cv.filename,
            file_path=cv_path,
            file_type="cv",
            file_size=len(cv_content)
        )
        
        project_file = UploadedFile(
            id=report_id,
            filename=project_report.filename,
            file_path=project_path,
            file_type="project_report",
            file_size=len(project_content)
        )
        
        db.add(cv_file)
        db.add(project_file)
        db.commit()
        
        return UploadResponse(cv_id=cv_id, report_id=report_id)
        
    except Exception as e:
        db.rollback()
        raise HTTPException(500, f"File upload failed: {str(e)}")

@router.post("/evaluate", response_model=EvaluationResponse)
async def start_evaluation(
    request: EvaluationRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    # Validate files exist
    cv_file = db.query(UploadedFile).filter(UploadedFile.id == request.cv_id).first()
    if not cv_file:
        raise HTTPException(404, "CV file not found")
    
    report_file = db.query(UploadedFile).filter(UploadedFile.id == request.report_id).first()
    if not report_file:
        raise HTTPException(404, "Project report file not found")
    
    # Create job
    job_id = str(uuid.uuid4())
    evaluation_job = EvaluationJob(
        id=job_id,
        job_title=request.job_title,
        cv_id=request.cv_id,
        report_id=request.report_id,
        status="queued"
    )
    
    db.add(evaluation_job)
    db.commit()
    
    # Start background task
    background_tasks.add_task(
        evaluation_service.start_evaluation,
        job_id,
        request.job_title,
        cv_file.file_path,
        report_file.file_path
    )
    
    return EvaluationResponse(id=job_id, status="queued")

@router.get("/result/{job_id}", response_model=ResultResponse)
async def get_evaluation_result(job_id: str, db: Session = Depends(get_db)):
    job = db.query(EvaluationJob).filter(EvaluationJob.id == job_id).first()
    if not job:
        raise HTTPException(404, "Evaluation job not found")
    
    response = ResultResponse(id=job_id, status=job.status)
    
    if job.status == "completed" and job.result:
        try:
            result_data = json.loads(job.result) if isinstance(job.result, str) else job.result
            response.result = EvaluationResult(**result_data)
        except Exception as e:
            response.error_message = f"Failed to parse result: {str(e)}"
    
    elif job.status == "failed":
        response.error_message = job.error_message
    
    return response
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app import practice_service
from app.certificate_pdf import generate_certificate_pdf
from app.config import settings
from app.database import get_db
from app.deps import get_current_user
from app.models import User
from app.practice.deps import get_code_executor
from app.practice.executor import CodeExecutionUnavailable, CodeExecutor
from app.practice_schemas import (
    AssessmentAttemptRequest,
    AssessmentAttemptResult,
    AssessmentRead,
    CertificateIssueRequest,
    CertificateRead,
    ExecutionRequest,
    ExecutionResult,
    ProjectRead,
    ProjectSubmissionCreate,
    ProjectSubmissionRead,
)

router = APIRouter(tags=["practice"])


@router.get("/practice/status")
def code_execution_status(current_user: User = Depends(get_current_user)):
    enabled = settings.code_execution_enabled
    provider = settings.code_execution_provider.lower()
    docker_required = provider != "piston"
    if enabled:
        message = f"Executor {provider.capitalize()} configuré"
    else:
        message = "Exécution désactivée : configurez un executor isolé puis activez CODE_EXECUTION_ENABLED=true"
    return {
        "enabled": enabled,
        "provider": provider,
        "docker_required": docker_required,
        "message": message,
    }


@router.post("/practice/execute", response_model=ExecutionResult)
async def execute_code(
    payload: ExecutionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    executor: CodeExecutor = Depends(get_code_executor),
):
    try:
        result = await executor.execute(payload.language, payload.code)
    except CodeExecutionUnavailable:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Code execution service is unavailable")
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error))
    return ExecutionResult(**vars(result))


@router.get("/projects", response_model=list[ProjectRead])
def list_projects(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return practice_service.list_projects(db, current_user)


@router.get("/projects/{slug}", response_model=ProjectRead)
def read_project(slug: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    project = practice_service.get_project(db, current_user, slug)
    if project is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    if not project.is_unlocked:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=project.locked_reason)
    return project


@router.post("/projects/{project_id}/submit", response_model=ProjectSubmissionRead, status_code=status.HTTP_201_CREATED)
def submit_project(
    project_id: int,
    payload: ProjectSubmissionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        submission = practice_service.create_submission(db, current_user, project_id, payload.content)
    except practice_service.ProjectLocked as error:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(error))
    if submission is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    return submission


@router.get("/project-submissions", response_model=list[ProjectSubmissionRead])
def read_submissions(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return practice_service.list_user_submissions(db, current_user)


@router.get("/assessments", response_model=list[AssessmentRead])
def list_assessments(
    learning_path_id: int | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return practice_service.list_assessments(db, learning_path_id)


@router.get("/assessments/{assessment_id}", response_model=AssessmentRead)
def read_assessment(assessment_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    assessment = practice_service.get_assessment(db, assessment_id)
    if assessment is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assessment not found")
    return assessment


@router.post("/assessments/{assessment_id}/attempt", response_model=AssessmentAttemptResult)
def attempt_assessment(
    assessment_id: int,
    payload: AssessmentAttemptRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = practice_service.submit_assessment(db, current_user, assessment_id, payload.answers)
    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assessment not found")
    return result


@router.post("/certificates/issue", response_model=CertificateRead)
def issue_certificate(
    payload: CertificateIssueRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return practice_service.issue_certificate(db, current_user, payload.learning_path_id)
    except LookupError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Learning path not found")
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error))


@router.get("/certificates/mine", response_model=list[CertificateRead])
def my_certificates(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return practice_service.list_user_certificates(db, current_user)


@router.get("/certificates/verify/{uid}", response_model=CertificateRead)
def verify_certificate(uid: str, db: Session = Depends(get_db)):
    certificate = practice_service.get_certificate(db, uid)
    if certificate is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Certificate not found")
    return practice_service.certificate_read(certificate)


@router.get("/certificates/{uid}/pdf")
def certificate_pdf(uid: str, db: Session = Depends(get_db)):
    certificate = practice_service.get_certificate(db, uid)
    if certificate is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Certificate not found")
    return Response(
        content=generate_certificate_pdf(certificate),
        media_type="application/pdf",
        headers={"Content-Disposition": f"inline; filename=data-quest-{uid}.pdf"},
    )

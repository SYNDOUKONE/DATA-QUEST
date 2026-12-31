import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.learning_service import module_is_completed
from app.practice_schemas import (
    AssessmentAttemptResult,
    AssessmentRead,
    AssessmentQuestionPublic,
    CertificateRead,
    ProjectRead,
    ProjectSubmissionRead,
)
from app.models import (
    Assessment,
    AssessmentAttempt,
    Certificate,
    Course,
    LearningPath,
    Module,
    Project,
    ProjectSubmission,
    School,
    User,
    UserProgress,
)


class ProjectLocked(Exception):
    pass


def project_access(db: Session, user: User, project: Project) -> tuple[bool, list[str], list[str]]:
    module_ids = list(dict.fromkeys(project.module_ids or []))
    if not module_ids:
        return True, [], []
    modules = db.scalars(select(Module).where(Module.id.in_(module_ids))).all()
    modules_by_id = {module.id: module for module in modules}
    required_modules = [modules_by_id[module_id].title if module_id in modules_by_id else f"Module #{module_id}" for module_id in module_ids]
    incomplete_modules = [
        modules_by_id[module_id].title if module_id in modules_by_id else f"Module #{module_id}"
        for module_id in module_ids
        if module_id not in modules_by_id or not module_is_completed(db, user, modules_by_id[module_id])
    ]
    return not incomplete_modules, required_modules, incomplete_modules


def project_read(db: Session, user: User, project: Project) -> ProjectRead:
    unlocked, required_modules, incomplete_modules = project_access(db, user, project)
    if not unlocked:
        reason = "Terminez les modules requis : " + ", ".join(incomplete_modules)
        return ProjectRead(
            id=project.id,
            slug=project.slug,
            title=project.title,
            description=reason,
            school_name=project.school.name,
            module_ids=project.module_ids or [],
            required_modules=required_modules,
            is_unlocked=False,
            locked_reason=reason,
            objectives=[],
            prerequisites=[],
            dataset={},
            instructions="",
            deliverables=[],
            rubric={},
        )
    return ProjectRead(
        id=project.id,
        slug=project.slug,
        title=project.title,
        description=project.description,
        school_name=project.school.name,
        module_ids=project.module_ids or [],
        required_modules=required_modules,
        is_unlocked=True,
        objectives=project.objectives,
        prerequisites=project.prerequisites,
        dataset=project.dataset,
        instructions=project.instructions,
        deliverables=project.deliverables,
        rubric=project.rubric,
    )


def list_projects(db: Session, user: User) -> list[ProjectRead]:
    projects = db.scalars(select(Project).where(Project.is_published.is_(True)).order_by(Project.id)).all()
    return [project_read(db, user, project) for project in projects]


def get_project(db: Session, user: User, slug: str) -> ProjectRead | None:
    project = db.scalar(select(Project).where(Project.slug == slug, Project.is_published.is_(True)))
    return project_read(db, user, project) if project is not None else None


def ensure_project_unlocked(db: Session, user: User, project: Project) -> None:
    unlocked, _, incomplete_modules = project_access(db, user, project)
    if not unlocked:
        raise ProjectLocked("Terminez les modules requis : " + ", ".join(incomplete_modules))


def create_submission(db: Session, user: User, project_id: int, content: str) -> ProjectSubmissionRead | None:
    project = db.scalar(select(Project).where(Project.id == project_id, Project.is_published.is_(True)))
    if project is None:
        return None
    ensure_project_unlocked(db, user, project)
    submission = ProjectSubmission(user_id=user.id, project_id=project.id, content=content)
    db.add(submission)
    db.commit()
    db.refresh(submission)
    return ProjectSubmissionRead(
        id=submission.id,
        project_id=submission.project_id,
        content=submission.content,
        status=submission.status,
        submitted_at=submission.submitted_at,
        reviewed_at=submission.reviewed_at,
    )


def list_user_submissions(db: Session, user: User) -> list[ProjectSubmissionRead]:
    submissions = db.scalars(
        select(ProjectSubmission).where(ProjectSubmission.user_id == user.id).order_by(ProjectSubmission.submitted_at.desc())
    ).all()
    return [
        ProjectSubmissionRead(
            id=submission.id,
            project_id=submission.project_id,
            content=submission.content,
            status=submission.status,
            submitted_at=submission.submitted_at,
            reviewed_at=submission.reviewed_at,
        )
        for submission in submissions
    ]


def assessment_read(assessment: Assessment) -> AssessmentRead:
    return AssessmentRead(
        id=assessment.id,
        learning_path_id=assessment.learning_path_id,
        title=assessment.title,
        description=assessment.description,
        passing_score=assessment.passing_score,
        questions=[
            AssessmentQuestionPublic(
                id=str(question["id"]),
                prompt=question["prompt"],
                options=question.get("options"),
            )
            for question in assessment.questions
        ],
    )


def get_assessment(db: Session, assessment_id: int) -> AssessmentRead | None:
    assessment = db.get(Assessment, assessment_id)
    return assessment_read(assessment) if assessment is not None else None


def list_assessments(db: Session, learning_path_id: int | None = None) -> list[AssessmentRead]:
    query = select(Assessment).order_by(Assessment.id)
    if learning_path_id is not None:
        query = query.where(Assessment.learning_path_id == learning_path_id)
    return [assessment_read(assessment) for assessment in db.scalars(query).all()]


def submit_assessment(
    db: Session,
    user: User,
    assessment_id: int,
    answers: dict[str, str],
) -> AssessmentAttemptResult | None:
    assessment = db.get(Assessment, assessment_id)
    if assessment is None:
        return None
    corrections = []
    correct_count = 0
    for question in assessment.questions:
        question_id = str(question["id"])
        expected = str(question["correct_answer"])
        given = answers.get(question_id, "")
        is_correct = given.strip().casefold() == expected.strip().casefold()
        correct_count += int(is_correct)
        corrections.append(
            {
                "id": question_id,
                "is_correct": is_correct,
                "correct_answer": expected,
                "explanation": question.get("explanation", ""),
            }
        )
    score = round((correct_count / len(assessment.questions)) * 100) if assessment.questions else 0
    passed = score >= assessment.passing_score
    attempt = AssessmentAttempt(
        user_id=user.id,
        assessment_id=assessment.id,
        score=score,
        passed=passed,
    )
    db.add(attempt)
    db.commit()
    return AssessmentAttemptResult(
        assessment_id=assessment.id,
        score=score,
        passed=passed,
        corrections=corrections,
    )


def certificate_read(certificate: Certificate) -> CertificateRead:
    return CertificateRead(
        id=certificate.id,
        certificate_uid=certificate.certificate_uid,
        learning_path_title=certificate.learning_path.title,
        learner_name=certificate.user.username,
        issued_at=certificate.issued_at,
        verification_url=f"{settings.certificate_base_url.rstrip('/')}/{certificate.certificate_uid}",
    )


def issue_certificate(db: Session, user: User, learning_path_id: int) -> CertificateRead:
    learning_path = db.get(LearningPath, learning_path_id)
    if learning_path is None:
        raise LookupError("Learning path not found")

    existing = db.scalar(
        select(Certificate).where(Certificate.user_id == user.id, Certificate.learning_path_id == learning_path.id)
    )
    if existing is not None:
        return certificate_read(existing)

    modules = db.scalars(
        select(Module)
        .join(Course, Module.course_id == Course.id)
        .where(Course.learning_path_id == learning_path.id)
    ).all()
    if not modules or any(not module_is_completed(db, user, module) for module in modules):
        raise ValueError("Module completion required")

    assessments = db.scalars(select(Assessment).where(Assessment.learning_path_id == learning_path.id)).all()
    for assessment in assessments:
        passed = db.scalar(
            select(AssessmentAttempt.id).where(
                AssessmentAttempt.user_id == user.id,
                AssessmentAttempt.assessment_id == assessment.id,
                AssessmentAttempt.passed.is_(True),
            )
        )
        if passed is None:
            raise ValueError("Assessment passing score required")

    projects = db.scalars(
        select(Project).join(School, Project.school_id == School.id).where(
            School.id == learning_path.school_id,
            Project.is_published.is_(True),
        )
    ).all()
    for project in projects:
        approved = db.scalar(
            select(ProjectSubmission.id).where(
                ProjectSubmission.user_id == user.id,
                ProjectSubmission.project_id == project.id,
                ProjectSubmission.status == "approved",
            )
        )
        if approved is None:
            raise ValueError("Approved project submission required")

    certificate = Certificate(
        user_id=user.id,
        learning_path_id=learning_path.id,
        certificate_uid=uuid.uuid4().hex,
        issued_at=datetime.now(timezone.utc),
    )
    db.add(certificate)
    db.commit()
    db.refresh(certificate)
    return certificate_read(certificate)


def get_certificate(db: Session, uid: str) -> Certificate | None:
    return db.scalar(select(Certificate).where(Certificate.certificate_uid == uid))


def list_user_certificates(db: Session, user: User) -> list[CertificateRead]:
    certificates = db.scalars(
        select(Certificate).where(Certificate.user_id == user.id).order_by(Certificate.issued_at.desc())
    ).all()
    return [certificate_read(certificate) for certificate in certificates]

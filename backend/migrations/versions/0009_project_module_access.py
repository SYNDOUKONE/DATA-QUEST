"""Link projects to their required modules.

Revision ID: 0009
Revises: 0008
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0009"
down_revision: str | None = "0008"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

PROJECT_MODULES = {
    "python-data-cleaning": ("python-academy", ("Variables", "Lists", "Pandas")),
    "pyspark-etl-pipeline": ("big-data-engineering", ("Apache Spark", "PySpark", "ETL and ELT")),
    "rag-chatbot": ("generative-ai", ("Embeddings", "Vector databases", "RAG")),
    "deploy-ml-fastapi": ("mlops-cloud", ("FastAPI", "Model deployment", "Monitoring")),
}


def upgrade() -> None:
    op.add_column("projects", sa.Column("module_ids", sa.JSON(), nullable=True))
    bind = op.get_bind()
    schools = sa.table("schools", sa.column("id", sa.Integer), sa.column("slug", sa.String))
    learning_paths = sa.table("learning_paths", sa.column("id", sa.Integer), sa.column("school_id", sa.Integer))
    courses = sa.table("courses", sa.column("id", sa.Integer), sa.column("learning_path_id", sa.Integer))
    modules = sa.table("modules", sa.column("id", sa.Integer), sa.column("course_id", sa.Integer), sa.column("title", sa.String))
    projects = sa.table("projects", sa.column("id", sa.Integer), sa.column("slug", sa.String), sa.column("module_ids", sa.JSON))

    for slug, (school_slug, titles) in PROJECT_MODULES.items():
        school_id = bind.execute(sa.select(schools.c.id).where(schools.c.slug == school_slug)).scalar()
        if school_id is None:
            continue
        module_ids = []
        for title in titles:
            module_id = bind.execute(
                sa.select(modules.c.id)
                .select_from(modules)
                .join(courses, modules.c.course_id == courses.c.id)
                .join(learning_paths, courses.c.learning_path_id == learning_paths.c.id)
                .where(learning_paths.c.school_id == school_id, modules.c.title == title)
            ).scalar()
            if module_id is not None:
                module_ids.append(module_id)
        bind.execute(projects.update().where(projects.c.slug == slug).values(module_ids=module_ids))

    bind.execute(projects.update().where(projects.c.module_ids.is_(None)).values(module_ids=[]))
    with op.batch_alter_table("projects") as batch_op:
        batch_op.alter_column("module_ids", nullable=False)


def downgrade() -> None:
    with op.batch_alter_table("projects") as batch_op:
        batch_op.drop_column("module_ids")

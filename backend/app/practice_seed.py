from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Assessment, LearningPath, Project, School

PROJECTS = [
    {
        "school": "python-academy",
        "slug": "python-data-cleaning",
        "title": "Python data cleaning pipeline",
        "description": "Nettoyez et structurez un dataset avec Python et Pandas.",
        "objectives": ["Charger et inspecter un dataset", "Traiter les valeurs manquantes", "Produire un dataset propre"],
        "prerequisites": ["Variables", "Listes", "Pandas"],
        "dataset": {"name": "sales.csv", "format": "csv", "rows": 100},
        "instructions": "Créez un script Python qui charge le dataset, corrige les types, traite les valeurs manquantes et exporte le résultat.",
        "deliverables": ["Script Python", "Dataset nettoyé", "Rapport d’erreurs"],
        "rubric": {"quality": 40, "correctness": 40, "documentation": 20},
    },
    {
        "school": "big-data-engineering",
        "slug": "pyspark-etl-pipeline",
        "title": "PySpark ETL pipeline",
        "description": "Construisez un pipeline ETL distribué avec PySpark.",
        "objectives": ["Transformer des données à grande échelle", "Créer un pipeline reproductible"],
        "prerequisites": ["Apache Spark", "PySpark", "ETL and ELT"],
        "dataset": {"name": "events.parquet", "format": "parquet"},
        "instructions": "Écrivez un job PySpark qui nettoie, agrège et exporte les événements.",
        "deliverables": ["Job PySpark", "Configuration", "Rapport de performance"],
        "rubric": {"scalability": 40, "correctness": 40, "documentation": 20},
    },
    {
        "school": "generative-ai",
        "slug": "rag-chatbot",
        "title": "RAG chatbot",
        "description": "Créez un chatbot RAG avec des sources documentaires.",
        "objectives": ["Indexer des documents", "Répondre avec citations"],
        "prerequisites": ["Embeddings", "Vector databases", "RAG"],
        "dataset": {"name": "knowledge-base", "format": "markdown"},
        "instructions": "Construisez un pipeline d’indexation et une interface de question-réponse avec citations.",
        "deliverables": ["Index", "API RAG", "Guide d’utilisation"],
        "rubric": {"relevance": 50, "safety": 30, "documentation": 20},
    },
    {
        "school": "mlops-cloud",
        "slug": "deploy-ml-fastapi",
        "title": "Deploy ML model with FastAPI",
        "description": "Déployez un modèle ML derrière une API FastAPI.",
        "objectives": ["Servir un modèle", "Surveiller les requêtes"],
        "prerequisites": ["FastAPI", "Model deployment", "Monitoring"],
        "dataset": {"name": "model.joblib", "format": "joblib"},
        "instructions": "Créez une API de prédiction, ajoutez la validation et documentez le déploiement.",
        "deliverables": ["API FastAPI", "Tests", "Guide Docker"],
        "rubric": {"reliability": 40, "security": 30, "documentation": 30},
    },
]

ASSESSMENTS = [
    {
        "path": "python-fondamentaux",
        "title": "Python Fundamentals Exam",
        "description": "Validation des bases Python.",
        "passing_score": 70,
        "questions": [
            {"id": "q1", "prompt": "Quel type a la valeur 20 ?", "options": ["str", "int", "float"], "correct_answer": "int", "explanation": "20 est un entier."},
            {"id": "q2", "prompt": "Quel index a le premier élément d’une liste ?", "options": ["0", "1"], "correct_answer": "0", "explanation": "Les index commencent à 0."},
        ],
    },
    {
        "path": "sql-fondamentaux",
        "title": "SQL Fundamentals Exam",
        "description": "Validation des bases SQL.",
        "passing_score": 70,
        "questions": [
            {"id": "q1", "prompt": "Quelle clause filtre les lignes ?", "options": ["WHERE", "ORDER BY"], "correct_answer": "WHERE", "explanation": "WHERE filtre les lignes."},
        ],
    },
]


def seed_practice_content(db: Session) -> None:
    for data in PROJECTS:
        if db.scalar(select(Project).where(Project.slug == data["slug"])) is not None:
            continue
        school = db.scalar(select(School).where(School.slug == data["school"]))
        if school is None:
            continue
        db.add(Project(school_id=school.id, **{key: value for key, value in data.items() if key != "school"}))

    for data in ASSESSMENTS:
        learning_path = db.scalar(select(LearningPath).where(LearningPath.slug == data["path"]))
        if learning_path is None:
            continue
        existing = db.scalar(
            select(Assessment).where(
                Assessment.learning_path_id == learning_path.id,
                Assessment.title == data["title"],
            )
        )
        if existing is None:
            db.add(Assessment(learning_path_id=learning_path.id, **{key: value for key, value in data.items() if key != "path"}))

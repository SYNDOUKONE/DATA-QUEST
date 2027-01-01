from copy import deepcopy
import re
import unicodedata
from typing import Any

from app.module_examples import example_for

CATALOG_EN = {
    "python-academy": {
        "name": "Python Academy",
        "description": "Python programming, object-oriented programming, NumPy and Pandas.",
        "path_title": "Python: the fundamentals",
        "path_description": "Learn Python programming and data manipulation step by step.",
    },
    "sql-academy": {
        "name": "SQL Academy",
        "description": "SQL, PostgreSQL and relational databases.",
        "path_title": "SQL: querying data",
        "path_description": "Learn to query and model data with SQL and PostgreSQL.",
    },
    "data-science": {
        "name": "Data Science",
        "description": "Statistics, Pandas, visualization and data analysis.",
        "path_title": "Data Science: analyze and understand",
        "path_description": "Explore data, statistics and visualization techniques.",
    },
    "machine-learning": {
        "name": "Machine Learning",
        "description": "Predictive models, evaluation and Scikit-learn.",
        "path_title": "Machine Learning: build models",
        "path_description": "Build, train and evaluate machine learning models.",
    },
    "deep-learning": {
        "name": "Deep Learning",
        "description": "Neural networks, CNNs, RNNs, Transformers and PyTorch.",
        "path_title": "Deep Learning: understand networks",
        "path_description": "Understand and build deep learning neural networks.",
    },
    "big-data-engineering": {
        "name": "Big Data Engineering",
        "description": "Hadoop, Spark, Kafka, Airflow and distributed pipelines.",
        "path_title": "Big Data Engineering: orchestrate at scale",
        "path_description": "Build distributed data pipelines and streaming systems.",
    },
    "generative-ai": {
        "name": "Generative AI",
        "description": "LLMs, RAG, agents, fine-tuning and AI evaluation.",
        "path_title": "Generative AI: build with LLMs",
        "path_description": "Create applications with large language models and retrieval.",
    },
    "mlops-cloud": {
        "name": "MLOps & Cloud",
        "description": "Docker, FastAPI, MLflow, Kubernetes and cloud.",
        "path_title": "MLOps & Cloud: deploy to production",
        "path_description": "Deploy, operate and monitor machine learning systems in the cloud.",
    },
}

SCHOOL_GUIDES = {
    "python-academy": {
        "explanation_fr": "Ce module vous aide à comprendre {module} et à écrire du code Python lisible, testable et réutilisable.",
        "explanation_en": "This module helps you understand {module} and write readable, testable and reusable Python code.",
        "key_fr": "Commencez par un petit exemple, observez le résultat, puis modifiez une variable pour vérifier votre compréhension.",
        "key_en": "Start with a small example, observe the result, then change a value to verify your understanding.",
    },
    "sql-academy": {
        "explanation_fr": "Ce module vous apprend à utiliser {module} pour interroger des données relationnelles avec précision.",
        "explanation_en": "This module teaches you to use {module} to query relational data precisely.",
        "key_fr": "Lisez la requête ligne par ligne et vérifiez le résultat sur un petit jeu de données.",
        "key_en": "Read the query line by line and check the result on a small dataset.",
    },
    "data-science": {
        "explanation_fr": "Ce module vous donne les outils pour explorer {module}, nettoyer les données et tirer des conclusions fiables.",
        "explanation_en": "This module gives you the tools to explore {module}, clean data and draw reliable conclusions.",
        "key_fr": "Documentez vos hypothèses et validez vos résultats sur plusieurs échantillons.",
        "key_en": "Document your assumptions and validate your results on several samples.",
    },
    "machine-learning": {
        "explanation_fr": "Ce module vous présente {module} et vous aide à construire puis évaluer un modèle fiable.",
        "explanation_en": "This module introduces {module} and helps you build and evaluate a reliable model.",
        "key_fr": "Séparez toujours les données d’entraînement et de test avant d’évaluer vos performances.",
        "key_en": "Always separate training and test data before evaluating your performance.",
    },
    "deep-learning": {
        "explanation_fr": "Ce module explique {module} à travers le fonctionnement des réseaux de neurones et des frameworks modernes.",
        "explanation_en": "This module explains {module} through neural networks and modern frameworks.",
        "key_fr": "Suivez les formes des tenseurs et testez chaque couche sur un exemple minimal.",
        "key_en": "Track tensor shapes and test each layer on a minimal example.",
    },
    "big-data-engineering": {
        "explanation_fr": "Ce module vous montre comment {module} s’intègre dans une architecture de données distribuée et résiliente.",
        "explanation_en": "This module shows how {module} fits into a distributed and resilient data architecture.",
        "key_fr": "Pensez partition, réplication, idempotence et observabilité avant de passer à l’échelle.",
        "key_en": "Consider partitioning, replication, idempotency and observability before scaling.",
    },
    "generative-ai": {
        "explanation_fr": "Ce module vous aide à comprendre {module} et à construire une application IA évaluable et maîtrisée.",
        "explanation_en": "This module helps you understand {module} and build an evaluable, controlled AI application.",
        "key_fr": "Testez les cas limites, documentez les sources et ne faites jamais confiance à une réponse sans vérification.",
        "key_en": "Test edge cases, document sources and never trust an answer without verification.",
    },
    "mlops-cloud": {
        "explanation_fr": "Ce module vous présente {module} pour industrialiser, déployer et surveiller une application Data & AI.",
        "explanation_en": "This module introduces {module} to industrialize, deploy and monitor a Data & AI application.",
        "key_fr": "Automatisez les vérifications et gardez une trace des versions et des incidents.",
        "key_en": "Automate checks and keep a record of versions and incidents.",
    },
}

DETAILED_EN = {
    "Variables": {
        "title": "Variables and data types",
        "content": [
            {"type": "heading", "text": "Objective"},
            {"type": "paragraph", "text": "A variable gives a name to a value. Python infers its type from the assigned value."},
            {"type": "code", "language": "python", "text": "age = 20\nprice = 9.99\nname = \"QUESTY\"\nprint(type(age))"},
            {"type": "paragraph", "text": "Here, age is an int, price a float and name a str. Types determine the available operations."},
        ],
        "exercises": [
            {
                "kind": "single_choice",
                "prompt": "What Python type does the variable `age = 20` have?",
                "options": ["str", "int", "float", "bool"],
                "correct_answer": "int",
                "explanation": "20 is an integer literal, so Python assigns the int type.",
            },
            {
                "kind": "true_false",
                "prompt": "The variable `price = 9.99` contains a floating-point number.",
                "options": ["True", "False"],
                "correct_answer": "True",
                "explanation": "A number with a decimal part is represented by a float.",
            },
        ],
    },
    "Loops": {
        "title": "Conditions and loops",
        "content": [
            {"type": "heading", "text": "Repeat without repeating yourself"},
            {"type": "paragraph", "text": "An if executes a block only when a condition is true. A for loop repeats an action for each item."},
            {"type": "code", "language": "python", "text": "for number in range(3):\n    print(number)"},
            {"type": "paragraph", "text": "range(3) produces 0, 1 and 2. Python indentation delimits the loop block."},
        ],
        "exercises": [
            {
                "kind": "single_choice",
                "prompt": "What does `for i in range(3): print(i)` display?",
                "options": ["0 1 2", "1 2 3", "0 1 2 3", "3"],
                "correct_answer": "0 1 2",
                "explanation": "range(3) stops before 3 and starts at 0.",
            },
            {
                "kind": "fill_blank",
                "prompt": "Complete the condition to check that age is greater than or equal to 18: `if age ___ 18:`.",
                "options": None,
                "correct_answer": ">=",
                "explanation": "The >= operator means greater than or equal to.",
            },
        ],
    },
    "Lists": {
        "title": "Lists and dictionaries",
        "content": [
            {"type": "heading", "text": "Store several values"},
            {"type": "paragraph", "text": "A list keeps an ordered sequence. A dictionary associates keys with values."},
            {"type": "code", "language": "python", "text": "fruits = [\"pomme\", \"banane\"]\nuser = {\"name\": \"Ada\", \"age\": 30}\nprint(fruits[0])\nprint(user[\"name\"])"},
            {"type": "paragraph", "text": "List indexes start at 0. Dictionaries use keys instead of numeric positions."},
        ],
        "exercises": [
            {
                "kind": "single_choice",
                "prompt": "What is `fruits[0]` with `fruits = [\"pomme\", \"banane\"]`?",
                "options": ["banana", "apple", "0", "fruits"],
                "correct_answer": "apple",
                "explanation": "The first item of a Python list has index 0.",
            },
            {
                "kind": "true_false",
                "prompt": "With `user = {\"name\": \"Ada\"}`, does `user[\"name\"]` return \"Ada\"?",
                "options": ["True", "False"],
                "correct_answer": "True",
                "explanation": "You access a dictionary value with its key.",
            },
        ],
    },
}


def _question(
    kind: str,
    prompt_fr: str,
    prompt_en: str,
    options_fr: list[str] | None,
    options_en: list[str] | None,
    answer_fr: str,
    answer_en: str,
    explanation_fr: str,
    explanation_en: str,
) -> dict[str, dict[str, Any]]:
    return {
        "fr": {
            "kind": kind,
            "prompt": prompt_fr,
            "options": options_fr,
            "correct_answer": answer_fr,
            "explanation": explanation_fr,
        },
        "en": {
            "kind": kind,
            "prompt": prompt_en,
            "options": options_en,
            "correct_answer": answer_en,
            "explanation": explanation_en,
        },
    }


SCHOOL_QUESTIONS = {
    "python-academy": [
        _question("single_choice", "Quelle instruction Python permet d’afficher une valeur ?", "Which Python statement displays a value?", ["print()", "echo()", "console.log()", "printf()"], ["print()", "echo()", "console.log()", "printf()"], "print()", "print()", "print() affiche une valeur dans la console.", "print() displays a value in the console."),
        _question("single_choice", "Quel mot-clé Python définit une fonction ?", "Which Python keyword defines a function?", ["def", "func", "function", "lambda"], ["def", "func", "function", "lambda"], "def", "def", "def introduit la déclaration d’une fonction.", "def introduces a function declaration."),
        _question("true_false", "En Python, l’indentation délimite un bloc de code.", "In Python, indentation delimits a code block.", ["Vrai", "Faux"], ["True", "False"], "Vrai", "True", "Python utilise l’indentation pour structurer les blocs.", "Python uses indentation to structure blocks."),
        _question("single_choice", "Quelle construction Python gère une exception ?", "Which Python construct handles an exception?", ["try/except", "if/else", "for/while", "import/export"], ["try/except", "if/else", "for/while", "import/export"], "try/except", "try/except", "try/except capture une exception sans interrompre brutalement le programme.", "try/except catches an exception without abruptly stopping the program."),
    ],
    "sql-academy": [
        _question("single_choice", "Quelle clause SQL sélectionne les colonnes à afficher ?", "Which SQL clause selects the columns to display?", ["SELECT", "WHERE", "ORDER BY", "GROUP BY"], ["SELECT", "WHERE", "ORDER BY", "GROUP BY"], "SELECT", "SELECT", "SELECT définit les colonnes renvoyées par la requête.", "SELECT defines the columns returned by the query."),
        _question("single_choice", "Quelle clause filtre les lignes ?", "Which clause filters rows?", ["WHERE", "SELECT", "FROM", "LIMIT"], ["WHERE", "SELECT", "FROM", "LIMIT"], "WHERE", "WHERE", "WHERE conserve uniquement les lignes qui satisfont la condition.", "WHERE keeps only rows that satisfy the condition."),
        _question("single_choice", "Quelle clause combine plusieurs tables ?", "Which clause combines multiple tables?", ["JOIN", "WHERE", "ORDER BY", "DISTINCT"], ["JOIN", "WHERE", "ORDER BY", "DISTINCT"], "JOIN", "JOIN", "JOIN relie des lignes de tables selon une condition.", "JOIN relates rows from tables according to a condition."),
        _question("single_choice", "Quelle clause regroupe les lignes pour une agrégation ?", "Which clause groups rows for aggregation?", ["GROUP BY", "WHERE", "SELECT", "JOIN"], ["GROUP BY", "WHERE", "SELECT", "JOIN"], "GROUP BY", "GROUP BY", "GROUP BY crée des groupes utilisés par les fonctions d’agrégation.", "GROUP BY creates groups used by aggregate functions."),
    ],
    "data-science": [
        _question("single_choice", "Quelle structure Pandas organise des données tabulaires ?", "Which Pandas structure organizes tabular data?", ["DataFrame", "Series", "Array", "Dictionary"], ["DataFrame", "Series", "Array", "Dictionary"], "DataFrame", "DataFrame", "Un DataFrame est un tableau à deux dimensions avec indices et colonnes.", "A DataFrame is a two-dimensional table with indexes and columns."),
        _question("single_choice", "Quelle méthode Pandas supprime les lignes avec des valeurs manquantes ?", "Which Pandas method removes rows with missing values?", ["dropna()", "fillna()", "head()", "sort_values()"], ["dropna()", "fillna()", "head()", "sort_values()"], "dropna()", "dropna()", "dropna() supprime les lignes contenant des valeurs manquantes.", "dropna() removes rows containing missing values."),
        _question("single_choice", "À quoi sert une séparation entraînement/test ?", "What is a train/test split used for?", ["Évaluer sur des données non vues", "Augmenter le dataset", "Stocker les graphiques", "Afficher les colonnes"], ["Evaluate on unseen data", "Increase the dataset", "Store plots", "Display columns"], "Évaluer sur des données non vues", "Evaluate on unseen data", "Le jeu de test simule des données non vues pour estimer la généralisation.", "The test set simulates unseen data to estimate generalization."),
        _question("single_choice", "Quelle bibliothèque Python est utilisée pour créer des graphiques ?", "Which Python library is used to create plots?", ["Matplotlib", "SQLite", "Flask", "Git"], ["Matplotlib", "SQLite", "Flask", "Git"], "Matplotlib", "Matplotlib", "Matplotlib fournit des outils de visualisation en deux dimensions.", "Matplotlib provides two-dimensional visualization tools."),
    ],
    "machine-learning": [
        _question("single_choice", "Quel apprentissage utilise des exemples étiquetés ?", "Which learning approach uses labeled examples?", ["Apprentissage supervisé", "Apprentissage non supervisé", "Renforcement pur", "Aucun apprentissage"], ["Supervised learning", "Unsupervised learning", "Pure reinforcement", "No learning"], "Apprentissage supervisé", "Supervised learning", "Les exemples supervisés fournissent une cible ou une étiquette.", "Supervised examples provide a target or label."),
        _question("single_choice", "Que signifie le surapprentissage ?", "What does overfitting mean?", ["Le modèle mémorise trop bien les données d’entraînement", "Le modèle est trop simple", "Le dataset est vide", "Le modèle ne prédit rien"], ["The model memorizes training data too well", "The model is too simple", "The dataset is empty", "The model predicts nothing"], "Le modèle mémorise trop bien les données d’entraînement", "The model memorizes training data too well", "Le surapprentissage réduit la capacité à généraliser à de nouvelles données.", "Overfitting reduces the ability to generalize to new data."),
        _question("single_choice", "Quel jeu sert à estimer les performances sur des données nouvelles ?", "Which set estimates performance on new data?", ["Jeu de test", "Jeu d’entraînement", "Jeu de validation des entrées", "Jeu de configuration"], ["Test set", "Training set", "Input validation set", "Configuration set"], "Jeu de test", "Test set", "Le jeu de test n’est pas utilisé pour ajuster les paramètres.", "The test set is not used to fit parameters."),
        _question("single_choice", "Quelle méthode Scikit-learn ajuste un modèle ?", "Which Scikit-learn method fits a model?", ["fit()", "predict()", "plot()", "save()"], ["fit()", "predict()", "plot()", "save()"], "fit()", "fit()", "fit() apprend les paramètres à partir des données.", "fit() learns parameters from the data."),
    ],
    "deep-learning": [
        _question("single_choice", "À quoi sert une fonction d’activation ?", "What is an activation function used for?", ["Introduire de la non-linéarité", "Stocker le dataset", "Créer un repository Git", "Afficher du SQL"], ["Introduce non-linearity", "Store the dataset", "Create a Git repository", "Display SQL"], "Introduire de la non-linéarité", "Introduce non-linearity", "Les fonctions d’activation permettent au réseau d’apprendre des relations complexes.", "Activation functions let the network learn complex relationships."),
        _question("single_choice", "Que fait la rétropropagation ?", "What does backpropagation do?", ["Elle propage le gradient pour ajuster les poids", "Elle sauvegarde les images", "Elle crée une base SQL", "Elle installe Docker"], ["It propagates the gradient to adjust weights", "It saves images", "It creates a SQL database", "It installs Docker"], "Elle propage le gradient pour ajuster les poids", "It propagates the gradient to adjust weights", "La rétropropagation calcule les gradients utilisés par l’optimiseur.", "Backpropagation computes gradients used by the optimizer."),
        _question("single_choice", "Quel type de réseau est particulièrement adapté aux images ?", "Which network type is especially suited to images?", ["CNN", "RNN seulement", "Arbre de décision", "Régression logistique"], ["CNN", "RNN only", "Decision tree", "Logistic regression"], "CNN", "CNN", "Les CNN exploitent la structure spatiale des images.", "CNNs exploit the spatial structure of images."),
        _question("single_choice", "Quelle bibliothèque fournit des tenseurs et l’autodifférenciation avec PyTorch ?", "Which library provides tensors and automatic differentiation with PyTorch?", ["PyTorch", "Pandas", "SQLAlchemy", "Docker"], ["PyTorch", "Pandas", "SQLAlchemy", "Docker"], "PyTorch", "PyTorch", "PyTorch fournit des tenseurs et un moteur de différentiation automatique.", "PyTorch provides tensors and an automatic differentiation engine."),
    ],
    "big-data-engineering": [
        _question("single_choice", "Que signifie « distribué » pour un système de données ?", "What does distributed mean for a data system?", ["Les travaux sont répartis sur plusieurs machines", "Les données sont effacées", "Le code est compilé", "Le réseau est désactivé"], ["Work is spread across several machines", "Data is deleted", "Code is compiled", "The network is disabled"], "Les travaux sont répartis sur plusieurs machines", "Work is spread across several machines", "La distribution permet de traiter des volumes avec plusieurs nœuds.", "Distribution lets several nodes process large volumes."),
        _question("single_choice", "Quel moteur est associé au traitement distribué avec PySpark ?", "Which engine is associated with distributed processing with PySpark?", ["Apache Spark", "SQLite", "Flask", "Git"], ["Apache Spark", "SQLite", "Flask", "Git"], "Apache Spark", "Apache Spark", "PySpark fournit une API Python au moteur Spark.", "PySpark provides a Python API to the Spark engine."),
        _question("single_choice", "À quoi servent les partitions ?", "What are partitions used for?", ["Répartir les données et les travaux", "Chiffrer le mot de passe", "Créer une page web", "Afficher les badges"], ["Spread data and work", "Encrypt the password", "Create a web page", "Display badges"], "Répartir les données et les travaux", "Spread data and work", "Les partitions permettent de paralléliser les traitements.", "Partitions allow parallel processing."),
        _question("single_choice", "Que signifie ETL ?", "What does ETL mean?", ["Extraire, transformer, charger", "Exporter, tester, licence", "Effacer, transformer, lire", "Écrire, tester, supprimer"], ["Extract, transform, load", "Export, test, license", "Erase, transform, read", "Write, test, delete"], "Extraire, transformer, charger", "Extract, transform, load", "ETL décrit le pipeline de préparation des données.", "ETL describes the data preparation pipeline."),
    ],
    "generative-ai": [
        _question("single_choice", "Qu’est-ce qu’un token pour un modèle de langage ?", "What is a token for a language model?", ["Une unité de texte traitée par le modèle", "Une clé API", "Un type de base de données", "Un langage de programmation"], ["A unit of text processed by the model", "An API key", "A database type", "A programming language"], "Une unité de texte traitée par le modèle", "A unit of text processed by the model", "Les modèles découpent le texte en tokens avant de le traiter.", "Models split text into tokens before processing it."),
        _question("single_choice", "À quoi servent les embeddings ?", "What are embeddings used for?", ["Représenter du texte sous forme vectorielle", "Stocker des mots de passe", "Créer des conteneurs", "Compiler du SQL"], ["Represent text as vectors", "Store passwords", "Create containers", "Compile SQL"], "Représenter du texte sous forme vectorielle", "Represent text as vectors", "Les embeddings permettent de comparer la similarité sémantique.", "Embeddings allow semantic similarity comparison."),
        _question("single_choice", "Que fait une architecture RAG ?", "What does a RAG architecture do?", ["Elle récupère des documents avant de générer une réponse", "Elle supprime tous les prompts", "Elle remplace la base vectorielle par un mot de passe", "Elle désactive le modèle"], ["It retrieves documents before generating an answer", "It removes all prompts", "It replaces the vector database with a password", "It disables the model"], "Elle récupère des documents avant de générer une réponse", "It retrieves documents before generating an answer", "RAG appuie la génération sur des sources récupérées.", "RAG grounds generation in retrieved sources."),
        _question("single_choice", "Qu’est-ce qu’une hallucination IA ?", "What is an AI hallucination?", ["Une réponse plausible mais fausse ou non sourcée", "Une erreur de compilation", "Une partition perdue", "Une clé API expirée"], ["A plausible but false or unsourced answer", "A compilation error", "A lost partition", "An expired API key"], "Une réponse plausible mais fausse ou non sourcée", "A plausible but false or unsourced answer", "Une hallucination doit être vérifiée avec des sources fiables.", "A hallucination must be checked against reliable sources."),
    ],
    "mlops-cloud": [
        _question("single_choice", "À quoi sert Docker ?", "What is Docker used for?", ["Packager une application et ses dépendances", "Créer une base relationnelle", "Dessiner un graphe", "Chiffrer un JWT"], ["Package an application and its dependencies", "Create a relational database", "Draw a graph", "Encrypt a JWT"], "Packager une application et ses dépendances", "Package an application and its dependencies", "Docker package une application et ses dépendances dans une image.", "Docker packages an application and its dependencies into an image."),
        _question("single_choice", "Quel framework Python est utilisé pour créer une API REST ?", "Which Python framework is used to create a REST API?", ["FastAPI", "PySpark", "NumPy", "Kubernetes"], ["FastAPI", "PySpark", "NumPy", "Kubernetes"], "FastAPI", "FastAPI", "FastAPI facilite la création d’API Python avec validation.", "FastAPI makes it easy to create Python APIs with validation."),
        _question("single_choice", "Que signifie CI/CD ?", "What does CI/CD mean?", ["Intégration et déploiement continus", "Cryptage et compression de données", "Configuration et consommation de données", "Création et suppression de conteneurs"], ["Continuous integration and delivery", "Data encryption and compression", "Data configuration and consumption", "Container creation and deletion"], "Intégration et déploiement continus", "Continuous integration and delivery", "CI/CD automatise les vérifications et la livraison.", "CI/CD automates checks and delivery."),
        _question("single_choice", "Pourquoi surveiller un modèle en production ?", "Why monitor a model in production?", ["Détecter les dérives et les erreurs", "Augmenter le nombre de badges", "Changer la langue du code", "Supprimer les tests"], ["Detect drift and errors", "Increase the number of badges", "Change the code language", "Remove tests"], "Détecter les dérives et les erreurs", "Detect drift and errors", "La surveillance aide à détecter les dérives et les incidents.", "Monitoring helps detect drift and incidents."),
    ],
}


def _slugify(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", normalized.lower()).strip("-")


def _render(value: Any, spec: dict, module_title: str) -> Any:
    if isinstance(value, str):
        return value.replace("{module}", module_title).replace("{school}", spec["name"])
    if isinstance(value, list):
        return [_render(item, spec, module_title) for item in value]
    if isinstance(value, dict):
        return {key: _render(item, spec, module_title) for key, item in value.items()}
    return value


def _objective_question(spec: dict, module_title: str) -> dict[str, dict[str, Any]]:
    correct_fr = f"Comprendre et appliquer {module_title}"
    correct_en = f"Understand and apply {module_title}"
    return _question(
        "single_choice",
        f"Quel est l’objectif principal du module {module_title} ?",
        f"What is the main objective of the {module_title} module?",
        [correct_fr, "Mémoriser sans pratique", "Passer directement au certificat", "Copier une solution"],
        [correct_en, "Memorize without practice", "Go directly to the certificate", "Copy a solution"],
        correct_fr,
        correct_en,
        f"Le module {module_title} combine compréhension, exemple guidé et pratique.",
        f"The {module_title} module combines understanding, a guided example and practice.",
    )


def build_lesson_payload(spec: dict, module_title: str, detailed: dict | None = None) -> dict[str, Any]:
    guide = SCHOOL_GUIDES[spec["slug"]]
    if detailed is not None:
        english = DETAILED_EN[module_title]
        title_fr = detailed["title"]
        title_en = english["title"]
        content_fr = deepcopy(detailed["content"])
        content_en = deepcopy(english["content"])
        exercises = [
            {"fr": deepcopy(exercise), "en": deepcopy(english_exercise)}
            for exercise, english_exercise in zip(detailed["exercises"], english["exercises"], strict=True)
        ]
        exercises.extend(deepcopy(SCHOOL_QUESTIONS[spec["slug"]][:3]))
        lesson_slug = detailed["slug"]
    else:
        title_fr = module_title
        title_en = module_title
        content_fr = [
            {"type": "heading", "text": f"Objectifs : {module_title}"},
            {"type": "paragraph", "text": guide["explanation_fr"]},
            {"type": "code", "language": spec["example_language"], "text": example_for(spec, module_title)},
            {"type": "heading", "text": "Méthode et points clés"},
            {"type": "paragraph", "text": guide["key_fr"]},
        ]
        content_en = [
            {"type": "heading", "text": f"Objectives: {module_title}"},
            {"type": "paragraph", "text": guide["explanation_en"]},
            {"type": "code", "language": spec["example_language"], "text": example_for(spec, module_title)},
            {"type": "heading", "text": "Method and key points"},
            {"type": "paragraph", "text": guide["key_en"]},
        ]
        exercises = [_objective_question(spec, module_title), *deepcopy(SCHOOL_QUESTIONS[spec["slug"]][:4])]
        lesson_slug = f"{spec['slug']}-{_slugify(module_title)}"

    content_fr = _render(content_fr, spec, module_title)
    content_en = _render(content_en, spec, module_title)
    exercises = _render(exercises, spec, module_title)
    return {
        "slug": lesson_slug,
        "title": title_fr,
        "title_en": title_en,
        "content": content_fr,
        "content_translations": {"en": {"title": title_en, "content": content_en}},
        "exercises": exercises,
    }

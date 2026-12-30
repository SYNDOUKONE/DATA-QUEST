from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Course, Exercise, Lesson, LearningPath, Module, School


def seed_database(db: Session) -> None:
    if db.scalar(select(School).where(School.slug == "python-academy")) is not None:
        return

    school = School(
        slug="python-academy",
        name="Python Academy",
        description="Apprenez Python depuis les variables jusqu’aux structures de données.",
        position=1,
    )
    db.add(school)
    db.flush()

    learning_path = LearningPath(
        school_id=school.id,
        slug="python-fondamentaux",
        title="Python : les fondamentaux",
        description="Un parcours guidé pour écrire vos premiers programmes Python en confiance.",
        level="Débutant",
        position=1,
    )
    db.add(learning_path)
    db.flush()

    course = Course(
        learning_path_id=learning_path.id,
        slug="python-debutant",
        title="Python pour débutants",
        description="Variables, conditions, boucles et structures de données essentielle.",
        position=1,
    )
    db.add(course)
    db.flush()

    first_module = Module(
        course_id=course.id,
        title="Premiers pas avec Python",
        description="Écrivez et comprenez vos premières instructions.",
        position=1,
    )
    second_module = Module(
        course_id=course.id,
        title="Structures de données",
        description="Organisez et manipulez vos données avec Python.",
        position=2,
    )
    db.add_all([first_module, second_module])
    db.flush()

    variables_lesson = Lesson(
        module_id=first_module.id,
        slug="variables-types",
        title="Variables et types de données",
        position=1,
        xp_reward=10,
        content=[
            {"type": "heading", "text": "Objectif"},
            {
                "type": "paragraph",
                "text": "Une variable donne un nom à une valeur. Python déduit son type à partir de la valeur affectée.",
            },
            {
                "type": "code",
                "language": "python",
                "text": "age = 20\nprice = 9.99\nname = \"QUESTY\"\nprint(type(age))",
            },
            {
                "type": "paragraph",
                "text": "Ici, age est un int, price un float et name une str. Les types déterminent les opérations possibles.",
            },
        ],
    )
    loops_lesson = Lesson(
        module_id=first_module.id,
        slug="conditions-boucles",
        title="Conditions et boucles",
        position=2,
        xp_reward=10,
        content=[
            {"type": "heading", "text": "Répéter sans se répéter"},
            {
                "type": "paragraph",
                "text": "Un if exécute un bloc seulement si une condition est vraie. Une boucle for répète une action pour chaque élément.",
            },
            {
                "type": "code",
                "language": "python",
                "text": "for number in range(3):\n    print(number)",
            },
            {
                "type": "paragraph",
                "text": "range(3) produit les valeurs 0, 1 et 2. L’indentation Python délimite le bloc de la boucle.",
            },
        ],
    )
    structures_lesson = Lesson(
        module_id=second_module.id,
        slug="listes-dictionnaires",
        title="Listes et dictionnaires",
        position=1,
        xp_reward=10,
        content=[
            {"type": "heading", "text": "Stocker plusieurs valeurs"},
            {
                "type": "paragraph",
                "text": "Une liste conserve une séquence ordonnée. Un dictionnaire associe des clés à des valeurs.",
            },
            {
                "type": "code",
                "language": "python",
                "text": "fruits = [\"pomme\", \"banane\"]\nuser = {\"name\": \"Ada\", \"age\": 30}\nprint(fruits[0])\nprint(user[\"name\"])",
            },
            {
                "type": "paragraph",
                "text": "Les index de liste commencent à 0. Les dictionnaires utilisent des clés, pas des positions numériques.",
            },
        ],
    )
    db.add_all([variables_lesson, loops_lesson, structures_lesson])
    db.flush()

    db.add_all(
        [
            Exercise(
                lesson_id=variables_lesson.id,
                kind="single_choice",
                prompt="Quel type Python a la variable `age = 20` ?",
                options=["str", "int", "float", "bool"],
                correct_answer="int",
                explanation="20 est un entier littéral ; Python affecte donc le type int.",
                position=1,
                xp_reward=20,
            ),
            Exercise(
                lesson_id=variables_lesson.id,
                kind="true_false",
                prompt="La variable `price = 9.99` contient un flottant.",
                options=["Vrai", "Faux"],
                correct_answer="Vrai",
                explanation="Un nombre avec une partie décimale est représenté par un float.",
                position=2,
                xp_reward=20,
            ),
            Exercise(
                lesson_id=loops_lesson.id,
                kind="single_choice",
                prompt="Que affiche `for i in range(3): print(i)` ?",
                options=["0 1 2", "1 2 3", "0 1 2 3", "3"],
                correct_answer="0 1 2",
                explanation="range(3) s’arrête avant 3 et commence à 0.",
                position=1,
                xp_reward=20,
            ),
            Exercise(
                lesson_id=loops_lesson.id,
                kind="fill_blank",
                prompt="Complétez la condition pour vérifier que age est supérieur ou égal à 18 : `if age ___ 18:`.",
                options=None,
                correct_answer=">=",
                explanation="L’opérateur >= signifie supérieur ou égal à.",
                position=2,
                xp_reward=20,
            ),
            Exercise(
                lesson_id=structures_lesson.id,
                kind="single_choice",
                prompt="Que vaut `fruits[0]` avec `fruits = [\"pomme\", \"banane\"]` ?",
                options=["banane", "pomme", "0", "fruits"],
                correct_answer="pomme",
                explanation="Le premier élément d’une liste Python a l’index 0.",
                position=1,
                xp_reward=20,
            ),
            Exercise(
                lesson_id=structures_lesson.id,
                kind="true_false",
                prompt="Avec `user = {\"name\": \"Ada\"}`, l’expression `user[\"name\"]` retourne \"Ada\".",
                options=["Vrai", "Faux"],
                correct_answer="Vrai",
                explanation="On accède à une valeur de dictionnaire avec sa clé entre crochets.",
                position=2,
                xp_reward=20,
            ),
        ]
    )
    db.commit()

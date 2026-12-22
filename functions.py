from statistics import mean
from typing import Literal
from schemas import Goal, Level, Tech, Recommendation, Stage, Session, Group, Comparison

# goal, preferred level, minimum minutes, preferred group limit, technology, activity
METHODS = {
    "Case Study": ("analysis", "basic", 30, 24, "board",
                   "У групах зіставте два відкриті джерела. Відокремте факти від припущень."),
    "Debate": ("argumentation", "advanced", 45, 20, "video",
               "Пари захищають протилежні тези. Обміняйтеся ролями й перевірте докази."),
    "AAR": ("reflection", "advanced", 20, 16, "board",
            "Зіставте мету попереднього заняття з результатом. Визначте причини розбіжностей."),
    "Socratic dialogue": ("argumentation", "basic", 20, 12, "lms",
                          "У парах уточніть тезу, запитайте про докази та знайдіть контрприклад."),
}


def recommend_teaching_method(goal: Goal, learners: int, minutes: int,
                              level: Level = "advanced",
                              technologies: list[Tech] | None = None) -> list[Recommendation]:
    """Rank teaching methods by goal, class size, minutes, level and available technology."""
    if not 1 <= learners <= 200 or not 20 <= minutes <= 240:
        raise ValueError("Допустимо 1–200 слухачів і 20–240 хвилин.")
    ranked = []
    for name, (target, preferred, minimum, limit, tech, _) in METHODS.items():
        if minutes < minimum or (learners == 1 and name in ("Debate", "Socratic dialogue")):
            continue
        criteria = [
            (target == goal, 50, "мета"),
            (preferred == level, 20, "рівень"),
            (learners <= limit, 15, "розмір групи"),
            (tech in (technologies or []), 15, tech),
        ]
        matches = [(weight, label) for ok, weight, label in criteria if ok]
        ranked.append(Recommendation(method=name, points=sum(w for w, _ in matches),
                                     reasons=[f"{label} +{w}" for w, label in matches]))
    return sorted(ranked, key=lambda item: -item.points)


def design_learning_session(topic: str, goal: Goal, learners: int, minutes: int,
                            level: Level = "advanced",
                            technologies: list[Tech] | None = None,
                            method: str | None = None,
                            language: Literal["uk", "en"] = "uk") -> Session:
    """Plan a session in Ukrainian or English. Omit method for the top recommendation."""
    if not topic.strip():
        raise ValueError("Вкажіть тему.")
    choices = recommend_teaching_method(goal, learners, minutes, level, technologies)
    selected = choices[0].method if method is None else method
    if selected not in [item.method for item in choices]:
        raise ValueError("Доступні методи: " + ", ".join(item.method for item in choices))
    _, _, _, limit, tech, activity = METHODS[selected]
    if learners == 1:
        activity = "Самостійно оцініть аргументи у двох відкритих джерелах." if selected == "Case Study" else activity
    elif learners > limit:
        activity = f"Працюйте в підгрупах до {limit} осіб. " + activity
    medium = tech if tech in (technologies or []) else "папір"
    outcome = {"analysis": "Назвіть факт і припущення та поясніть різницю.",
               "argumentation": "Подайте тезу, доказ і відповідь на заперечення.",
               "reflection": "Визначте одну зміну й критерій її успіху."}[goal]
    intro, review, closing = minutes // 10, minutes // 5, minutes // 10
    if language == "en":
        activity = {
            "Case Study": "Compare two public sources and distinguish facts from assumptions.",
            "Debate": "In pairs, defend opposite claims. Swap roles and check the evidence.",
            "AAR": "Compare the previous session’s goal with its outcome. Explain the gaps.",
            "Socratic dialogue": "In pairs, clarify a claim, request evidence and find a counterexample.",
        }[selected]
        if learners > limit:
            activity = f"Work in groups of up to {limit}. " + activity
        medium = tech if tech in (technologies or []) else "paper"
        outcome = {"analysis": "Identify a fact and an assumption. Explain the difference.",
                   "argumentation": "Give a claim, evidence and a response to an objection.",
                   "reflection": "Identify one change and a measure of success."}[goal]
        return Session(topic=topic.strip(), method=selected, minutes=minutes, stages=[
            Stage(minutes=intro, activity=f"Opening task on “{topic.strip()}”. " + outcome),
            Stage(minutes=minutes-intro-review-closing, activity=activity + f" Medium: {medium}."),
            Stage(minutes=review, activity="Check conclusions against sources. Get instructor feedback."),
            Stage(minutes=closing, activity="Individual assessment. " + outcome),
        ])
    return Session(topic=topic.strip(), method=selected, minutes=minutes, stages=[
        Stage(minutes=intro, activity=f"Вхідне завдання за темою «{topic.strip()}». " + outcome),
        Stage(minutes=minutes-intro-review-closing, activity=activity + f" Засіб: {medium}."),
        Stage(minutes=review, activity="Перевірте висновок за джерелами. Отримайте відгук викладача."),
        Stage(minutes=closing, activity="Індивідуальна перевірка. " + outcome),
    ])


def summarize(before, after):
    if not before or len(before) != len(after):
        raise ValueError("Потрібні непорожні парні оцінки однакової довжини в кожній групі.")
    if any(not 0 <= score <= 100 for score in before + after):
        raise ValueError("Оцінки мають бути в межах 0–100.")
    return mean(before), mean(after), mean(y-x for x, y in zip(before, after))


def evaluate_learning_effectiveness(control_pre: list[float], control_post: list[float],
                                    experimental_pre: list[float],
                                    experimental_post: list[float]) -> Comparison:
    """Compare paired scores (0-100) by group. Preserve learner order within each group."""
    c = summarize(control_pre, control_post)
    e = summarize(experimental_pre, experimental_post)

    def report(n, values):
        pre, post, gain = [round(x, 2) for x in values]
        return Group(n=n, pre=pre, post=post, gain=gain)

    return Comparison(control=report(len(control_pre), c),
                      experimental=report(len(experimental_pre), e),
                      difference=round(e[2]-c[2], 2),
                      limitation="Різниця приростів у балах не доводить причинного впливу методу.")

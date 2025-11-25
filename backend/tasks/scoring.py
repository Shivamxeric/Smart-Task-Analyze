from datetime import date
from typing import List, Dict, Tuple, Set


class CircularDependencyError(Exception):
    pass


def build_dependency_graph(tasks: List[Dict]) -> Dict[str, List[str]]:
    graph = {}
    for task in tasks:
        tid = task.get("id") or task.get("title")
        deps = task.get("dependencies") or []
        graph[tid] = deps
    return graph


def detect_cycles(graph: Dict[str, List[str]]) -> Set[str]:
    visited = set()
    stack = set()
    in_cycle = set()

    def dfs(node: str):
        if node in stack:
            in_cycle.add(node)
            return
        if node in visited:
            return
        visited.add(node)
        stack.add(node)
        for neigh in graph.get(node, []):
            dfs(neigh)
        stack.remove(node)

    for node in graph.keys():
        dfs(node)

    return in_cycle


def days_until_due(due_date) -> int:
    if not due_date:
        return 9999
    today = date.today()
    delta = (due_date - today).days
    return delta


def compute_urgency_score(due_date) -> float:
    d = days_until_due(due_date)
    if d < 0:
        return 15.0
    if d == 0:
        return 12.0
    if d == 1:
        return 10.0
    if d <= 7:
        return 8.0 - 0.5 * (d - 2)
    return max(0.0, 4.0 - 0.1 * (d - 7))


def compute_dependency_boost(task: Dict, tasks_by_id: Dict[str, Dict]) -> float:
    tid = task.get("id") or task.get("title")
    count = 0
    for t in tasks_by_id.values():
        deps = t.get("dependencies") or []
        if tid in deps:
            count += 1
    return float(count * 2.0)


def label_priority(score: float) -> str:
    if score >= 25:
        return "High"
    if score >= 15:
        return "Medium"
    return "Low"


def score_task(task: Dict, strategy: str, tasks_by_id: Dict[str, Dict], in_cycle: Set[str]) -> Tuple[float, str]:
    importance = task.get("importance", 5) or 5
    estimated_hours = task.get("estimated_hours") or 0
    due_date = task.get("due_date")
    tid = task.get("id") or task.get("title")

    urgency = compute_urgency_score(due_date)
    dep_boost = compute_dependency_boost(task, tasks_by_id)
    quick_win_bonus = 2.0 if estimated_hours and estimated_hours <= 2 else 0.0
    effort_penalty = 0.5 * (estimated_hours or 0)

    explanation_parts = []

    if strategy == "fastest_wins":
        score = -effort_penalty + quick_win_bonus + urgency * 0.3 + importance * 0.3
        explanation_parts.append("Prioritized for low effort (Fastest Wins mode).")
    elif strategy == "high_impact":
        score = importance * 3.0 + urgency * 0.5 + dep_boost
        explanation_parts.append("Prioritized for high importance (High Impact mode).")
    elif strategy == "deadline_driven":
        score = urgency * 2.5 + importance + quick_win_bonus
        explanation_parts.append("Prioritized based on due date (Deadline Driven mode).")
    else:
        score = (
            importance * 2.0
            + urgency * 1.5
            + dep_boost
            - effort_penalty
            + quick_win_bonus
        )
        explanation_parts.append("Balanced importance, urgency, effort, and dependencies (Smart Balance mode).")

    if estimated_hours and estimated_hours <= 2:
        explanation_parts.append("Low estimated effort (quick win).")
    if importance >= 8:
        explanation_parts.append("High importance task.")
    if urgency >= 10:
        explanation_parts.append("Very urgent due date.")
    if dep_boost > 0:
        explanation_parts.append("Unblocks other dependent tasks.")
    if tid in in_cycle:
        explanation_parts.append("Warning: involved in circular dependency.")

    return score, " ".join(explanation_parts).strip()


def analyze_tasks(tasks: List[Dict], strategy: str = "smart_balance") -> List[Dict]:
    tasks_by_id = {}
    for t in tasks:
        tid = t.get("id") or t.get("title")
        t["id"] = tid
        tasks_by_id[tid] = t

    graph = build_dependency_graph(tasks)
    in_cycle = detect_cycles(graph)

    scored = []
    for t in tasks:
        score, explanation = score_task(t, strategy, tasks_by_id, in_cycle)
        t_out = t.copy()
        t_out["score"] = round(score, 2)
        t_out["priority_label"] = label_priority(score)
        t_out["explanation"] = explanation
        scored.append(t_out)

    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored
